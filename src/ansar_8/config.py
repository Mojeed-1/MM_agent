"""Environment-backed application settings."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    agent_mode: str = "demo"
    model_name: str = "gpt-4o-mini"
    model_api_key: str | None = None
    model_base_url: str = "https://api.openai.com/v1"
    model_timeout_seconds: float = 20.0
    max_question_chars: int = 2_000
    max_review_revisions: int = 1

    @classmethod
    def from_env(cls) -> "Settings":
        mode = os.getenv("AGENT_MODE", "demo").strip().lower()
        if mode not in {"demo", "openai"}:
            raise ValueError("AGENT_MODE must be 'demo' or 'openai'")

        timeout = float(os.getenv("MODEL_TIMEOUT_SECONDS", "20"))
        if timeout <= 0:
            raise ValueError("MODEL_TIMEOUT_SECONDS must be greater than zero")

        max_question_chars = int(os.getenv("MAX_QUESTION_CHARS", "2000"))
        if not 1 <= max_question_chars <= 10_000:
            raise ValueError("MAX_QUESTION_CHARS must be between 1 and 10000")

        max_review_revisions = int(os.getenv("MAX_REVIEW_REVISIONS", "1"))
        if not 0 <= max_review_revisions <= 3:
            raise ValueError("MAX_REVIEW_REVISIONS must be between 0 and 3")

        return cls(
            agent_mode=mode,
            model_name=os.getenv("MODEL_NAME", "gpt-4o-mini"),
            model_api_key=os.getenv("MODEL_API_KEY"),
            model_base_url=os.getenv("MODEL_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
            model_timeout_seconds=timeout,
            max_question_chars=max_question_chars,
            max_review_revisions=max_review_revisions,
        )

    def validate(self) -> None:
        if self.agent_mode == "openai" and not self.model_api_key:
            raise ValueError("MODEL_API_KEY is required when AGENT_MODE=openai")
