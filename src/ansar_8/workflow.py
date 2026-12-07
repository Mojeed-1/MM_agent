"""Bounded supervisor workflow coordinating the specialist agents."""

from dataclasses import asdict, dataclass
from time import perf_counter
from typing import Literal
from uuid import uuid4

from ansar_8.agents import (
    ResearchAgent,
    ResearchResult,
    ReviewAgent,
    WritingAgent,
)


@dataclass(frozen=True)
class AgentTrace:
    agent: str
    status: str
    duration_ms: float
    detail: str


@dataclass(frozen=True)
class WorkflowResult:
    request_id: str
    status: Literal["complete", "needs_review"]
    answer: str
    sources: tuple[dict[str, str], ...]
    trace: tuple[AgentTrace, ...]
    review_revisions: int

    def to_dict(self) -> dict:
        return {
            "request_id": self.request_id,
            "status": self.status,
            "answer": self.answer,
            "sources": list(self.sources),
            "trace": [asdict(item) for item in self.trace],
            "review_revisions": self.review_revisions,
        }


class AgentWorkflow:
    def __init__(
        self,
        researcher: ResearchAgent,
        writer: WritingAgent,
        reviewer: ReviewAgent,
        max_review_revisions: int = 1,
    ):
        if not 0 <= max_review_revisions <= 3:
            raise ValueError("max_review_revisions must be between 0 and 3")
        self._researcher = researcher
        self._writer = writer
        self._reviewer = reviewer
        self._max_review_revisions = max_review_revisions

    @staticmethod
    def _timed(agent_name, function):
        started = perf_counter()
        result = function()
        elapsed_ms = round((perf_counter() - started) * 1000, 2)
        return result, elapsed_ms

    def run(self, question: str) -> WorkflowResult:
        request_id = str(uuid4())
        trace = []

        research, elapsed = self._timed(
            self._researcher.name,
            lambda: self._researcher.run(question),
        )
        trace.append(AgentTrace(
            self._researcher.name,
            "complete",
            elapsed,
            f"Selected {len(research.sources)} approved source(s).",
        ))

        answer, elapsed = self._timed(
            self._writer.name,
            lambda: self._writer.run(question, research),
        )
        trace.append(AgentTrace(
            self._writer.name,
            "complete",
            elapsed,
            f"Produced {len(answer)} characters.",
        ))

        revisions = 0
        review, elapsed = self._timed(
            self._reviewer.name,
            lambda: self._reviewer.run(answer, research),
        )
        trace.append(AgentTrace(
            self._reviewer.name,
            "passed" if review.passed else "needs_revision",
            elapsed,
            "; ".join(review.findings) if review.findings else "Citation checks passed.",
        ))

        while not review.passed and revisions < self._max_review_revisions:
            revisions += 1
            answer, elapsed = self._timed(
                self._writer.name,
                lambda: self._writer.run(
                    question,
                    ResearchResult(
                        research.sources,
                        research.notes + "\nRevision requirements: "
                        + "; ".join(review.findings),
                    ),
                ),
            )
            trace.append(AgentTrace(
                self._writer.name,
                "revised",
                elapsed,
                f"Revision {revisions} of {self._max_review_revisions}.",
            ))
            review, elapsed = self._timed(
                self._reviewer.name,
                lambda: self._reviewer.run(answer, research),
            )
            trace.append(AgentTrace(
                self._reviewer.name,
                "passed" if review.passed else "needs_revision",
                elapsed,
                "; ".join(review.findings) if review.findings else "Citation checks passed.",
            ))

        status = "complete" if review.passed else "needs_review"
        return WorkflowResult(
            request_id=request_id,
            status=status,
            answer=answer,
            sources=tuple(
                {"id": source.id, "title": source.title}
                for source in research.sources
            ),
            trace=tuple(trace),
            review_revisions=revisions,
        )
