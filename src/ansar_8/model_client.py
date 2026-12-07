"""Minimal OpenAI-compatible chat-completions client using the Python standard library."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ansar_8.config import Settings


class ModelServiceError(RuntimeError):
    """Raised when the configured model service cannot return a usable response."""


class OpenAICompatibleClient:
    def __init__(self, settings: Settings):
        settings.validate()
        self._settings = settings

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        payload = json.dumps({
            "model": self._settings.model_name,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }).encode("utf-8")
        request = Request(
            f"{self._settings.model_base_url}/chat/completions",
            data=payload,
            headers={
                "Authorization": f"Bearer {self._settings.model_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self._settings.model_timeout_seconds) as response:
                body = json.loads(response.read())
        except HTTPError as exc:
            raise ModelServiceError(
                f"Model service returned HTTP {exc.code}"
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise ModelServiceError("Model service could not be reached") from exc
        except json.JSONDecodeError as exc:
            raise ModelServiceError("Model service returned invalid JSON") from exc

        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ModelServiceError("Model service response had an unexpected shape") from exc
        if not isinstance(content, str) or not content.strip():
            raise ModelServiceError("Model service returned empty content")
        return content.strip()
