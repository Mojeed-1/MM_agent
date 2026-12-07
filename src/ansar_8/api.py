"""FastAPI application exposing the multi-agent workflow."""

from contextlib import asynccontextmanager
import logging
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from ansar_8.agents import ResearchAgent, ReviewAgent, WritingAgent
from ansar_8.config import Settings
from ansar_8.model_client import ModelServiceError, OpenAICompatibleClient
from ansar_8.workflow import AgentWorkflow


logger = logging.getLogger("ansar_8")


class RunRequest(BaseModel):
    question: str = Field(min_length=1, max_length=10_000)


class SourceResponse(BaseModel):
    id: str
    title: str


class TraceResponse(BaseModel):
    agent: str
    status: str
    duration_ms: float
    detail: str


class RunResponse(BaseModel):
    request_id: str
    status: Literal["complete", "needs_review"]
    answer: str
    sources: list[SourceResponse]
    trace: list[TraceResponse]
    review_revisions: int


def build_workflow(settings: Settings | None = None) -> AgentWorkflow:
    configured = settings or Settings.from_env()
    configured.validate()
    model = (
        OpenAICompatibleClient(configured)
        if configured.agent_mode == "openai"
        else None
    )
    return AgentWorkflow(
        researcher=ResearchAgent(model),
        writer=WritingAgent(model),
        reviewer=ReviewAgent(model),
        max_review_revisions=configured.max_review_revisions,
    )


def create_app(settings: Settings | None = None) -> FastAPI:
    configured = settings or Settings.from_env()
    workflow = build_workflow(configured)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield

    app = FastAPI(
        title="ANSAR_8 Multi-Agent Systems",
        description=(
            "A supervisor coordinates a research agent, writing agent, and citation "
            "reviewer. Demo mode is local and needs no API key."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.workflow = workflow
    app.state.settings = configured

    @app.get("/health")
    def health():
        return {"status": "ok", "agent_mode": configured.agent_mode}

    @app.post("/run", response_model=RunResponse)
    def run(request: RunRequest):
        question = request.question.strip()
        if not question:
            raise HTTPException(status_code=422, detail="Question must not be blank")
        if len(question) > configured.max_question_chars:
            raise HTTPException(
                status_code=422,
                detail=f"Question exceeds {configured.max_question_chars} characters",
            )
        try:
            result = workflow.run(question)
        except ModelServiceError as exc:
            logger.warning("Model request failed: %s", exc)
            raise HTTPException(
                status_code=503,
                detail="The configured model service is unavailable",
            ) from exc
        logger.info(
            "workflow_finished request_id=%s status=%s agents=%s",
            result.request_id,
            result.status,
            len(result.trace),
        )
        return result.to_dict()

    return app


app = create_app()
