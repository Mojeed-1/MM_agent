"""Small trusted knowledge base used by the offline demonstration agents."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    text: str
    keywords: frozenset[str]


SOURCES = (
    Source(
        "W8-PATTERNS",
        "Orchestration patterns",
        "Common orchestration patterns include a supervisor that routes work to "
        "specialists, a fixed sequential pipeline, hierarchical teams, explicit "
        "hand-offs, and bounded critique or review loops. Choose the simplest "
        "pattern that satisfies the task.",
        frozenset({
            "agent", "agents", "multi-agent", "multiagent", "pattern", "patterns",
            "supervisor", "route", "routing", "sequential", "pipeline", "hierarchical",
            "handoff", "hand-off", "critique", "debate", "orchestration",
        }),
    ),
    Source(
        "W8-STATE",
        "Shared state and context",
        "Workflow state is structured information carried between steps. Agent context "
        "is the smaller, relevant subset supplied for one decision. Use explicit schemas, "
        "provenance, bounded inputs, and a defined conflict-resolution rule.",
        frozenset({
            "state", "shared", "context", "contexts", "schema", "schemas", "provenance",
            "message", "messages", "communication", "memory",
        }),
    ),
    Source(
        "W8-FRAMEWORKS",
        "Framework selection",
        "LangGraph emphasizes explicit stateful graphs and control flow. CrewAI offers "
        "role- and task-oriented crews. AutoGen supports configurable agent conversations. "
        "Compare versions and implementations on the same task; a single agent may be enough.",
        frozenset({
            "langgraph", "crewai", "autogen", "framework", "frameworks", "compare",
            "comparison", "choose", "choice", "single", "enough",
        }),
    ),
    Source(
        "W8-RELIABILITY",
        "Reliability and budgets",
        "Set timeouts, retry only transient errors with bounded backoff, validate model "
        "and tool outputs, cap steps and tool calls, and define an explicit partial or "
        "human-review fallback. Make side-effecting calls idempotent.",
        frozenset({
            "reliability", "retries", "retry", "fallback", "timeout", "timeouts",
            "failure", "failures", "idempotent", "budget", "budgets", "latency", "cost",
        }),
    ),
    Source(
        "W8-EVALUATION",
        "Tracing and evaluation",
        "Trace agent and tool trajectories, outcomes, errors, duration, and cost. Evaluate "
        "components and end-to-end results on representative cases. Compare quality, "
        "latency, and cost against a single-agent baseline.",
        frozenset({
            "trace", "tracing", "observability", "evaluation", "evaluate", "quality",
            "trajectory", "trajectories", "langsmith", "langfuse", "latency", "cost",
        }),
    ),
    Source(
        "W8-SECURITY",
        "Agent security",
        "Apply least privilege, validate tool arguments outside the model, treat tool and "
        "retrieved content as untrusted, sandbox execution, protect secrets, and require "
        "human approval for consequential actions.",
        frozenset({
            "security", "secure", "guardrail", "guardrails", "injection", "prompt",
            "sandbox", "sandboxing", "permission", "permissions", "least", "privilege",
            "secret", "secrets", "tool", "tools",
        }),
    ),
    Source(
        "W8-DEPLOYMENT",
        "API deployment",
        "Deploy behind an API with authentication, input limits, clear errors, health "
        "checks, environment-based configuration, managed secrets, and monitoring.",
        frozenset({
            "deploy", "deployment", "fastapi", "docker", "compose", "api", "monitoring",
            "monitor", "secret", "secrets", "configuration", "production",
        }),
    ),
    Source(
        "W8-CAPSTONE",
        "Capstone deliverable",
        "The capstone deliverable is a deployed multi-agent application with documentation, "
        "an evaluation report, and a live demonstration. Present a normal path, a failure or "
        "guardrail path, and measured trade-offs.",
        frozenset({
            "capstone", "deliverable", "presentation", "present", "demo", "demonstration",
            "documentation", "report", "week",
        }),
    ),
)

SOURCE_BY_ID = {source.id: source for source in SOURCES}
