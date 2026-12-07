from fastapi.testclient import TestClient

from ansar_8.agents import ResearchAgent, ReviewAgent, ResearchResult, WritingAgent
from ansar_8.api import create_app
from ansar_8.config import Settings
from ansar_8.sources import SOURCE_BY_ID
from ansar_8.workflow import AgentWorkflow


def demo_workflow(max_review_revisions=1):
    return AgentWorkflow(
        researcher=ResearchAgent(),
        writer=WritingAgent(),
        reviewer=ReviewAgent(),
        max_review_revisions=max_review_revisions,
    )


def test_workflow_researches_writes_and_reviews_with_citations():
    result = demo_workflow().run("Explain orchestration patterns")

    assert result.status == "complete"
    assert result.sources
    assert "[W8-PATTERNS]" in result.answer
    assert [item.agent for item in result.trace] == [
        "researcher", "writer", "reviewer"
    ]


def test_unknown_question_returns_a_bounded_no_evidence_answer():
    result = demo_workflow().run("What is the weather on Mars tomorrow?")

    assert result.status == "complete"
    assert result.sources == ()
    assert "couldn't find supporting material" in result.answer


def test_reviewer_flags_missing_citations():
    source = SOURCE_BY_ID["W8-STATE"]
    research = ResearchResult((source,), source.text)

    review = ReviewAgent().run("Shared state carries data between steps.", research)

    assert not review.passed
    assert "does not cite" in review.findings[0]


def test_workflow_marks_failed_review_for_human_review_after_bound():
    class BadWriter:
        name = "writer"

        def run(self, question, research):
            return "An unsupported answer."

    workflow = AgentWorkflow(
        researcher=ResearchAgent(),
        writer=BadWriter(),
        reviewer=ReviewAgent(),
        max_review_revisions=1,
    )

    result = workflow.run("Explain shared state")

    assert result.status == "needs_review"
    assert result.review_revisions == 1
    assert [item.status for item in result.trace].count("needs_revision") == 2


def test_http_api_runs_workflow_and_returns_trace():
    app = create_app(Settings())

    with TestClient(app) as client:
        response = client.post(
            "/run",
            json={"question": "How should I evaluate agent systems?"},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "complete"
    assert payload["sources"]
    assert payload["trace"][0]["agent"] == "researcher"


def test_http_api_rejects_blank_question():
    with TestClient(create_app(Settings())) as client:
        response = client.post("/run", json={"question": "   "})

    assert response.status_code == 422


def test_http_api_applies_configured_question_limit():
    settings = Settings(max_question_chars=12)
    with TestClient(create_app(settings)) as client:
        response = client.post("/run", json={"question": "x" * 13})

    assert response.status_code == 422
    assert response.json()["detail"] == "Question exceeds 12 characters"
