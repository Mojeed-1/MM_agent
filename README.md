# ANSAR_8 Multi-Agent Systems

A small, runnable project demonstrating a **supervisor + specialists** workflow:

1. A research agent selects relevant material from an approved knowledge base.
2. A writing agent produces a beginner-friendly, evidence-based answer.
3. A reviewer checks citations and either accepts the answer or requests a bounded revision.
4. The workflow returns its sources, agent trace, timing, and review status.

The default `demo` mode is deterministic, runs locally, and requires no API key. An
optional OpenAI-compatible model mode is available through environment variables.
The bundled source collection is limited to the Week 8 course topics; unsupported
questions receive an explicit no-evidence answer.

## Requirements

- Python 3.13
- `uv` for dependency management (recommended), or `pip`

## Run locally

From this folder:

```powershell
uv sync
uv run uvicorn ansar_8.api:app --reload
```

Or, after installing the project:

```powershell
python -m pip install -e .
ansar-8
```

Open the interactive API docs at <http://127.0.0.1:8000/docs>.

## Try the workflow

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/run `
  -ContentType 'application/json' `
  -Body '{"question":"How should I choose between LangGraph and CrewAI?"}'
```

The JSON response includes:

- `answer`: the final answer or an explicit no-evidence response
- `sources`: approved source identifiers used by the researcher
- `trace`: researcher, writer, and reviewer status and duration
- `review_revisions`: bounded review-loop attempts

`GET /health` reports service health and the configured mode.

## Optional model-backed mode

Use an OpenAI-compatible chat-completions endpoint. Set the API key in the process
environment; do not commit credentials or put them in prompts.

```powershell
$env:AGENT_MODE = 'openai'
$env:MODEL_API_KEY = 'your-key'
$env:MODEL_NAME = 'gpt-4o-mini'
$env:MODEL_BASE_URL = 'https://api.openai.com/v1'
uv run uvicorn ansar_8.api:app --reload
```

The researcher may only select IDs from the local approved source catalog. A failed
provider request is returned as an explicit service error; it does not silently fall
back to demo mode. Model-backed requests can incur provider charges.

## Run tests

```powershell
uv run pytest
```

Tests cover the normal workflow, unsupported questions, citation review, bounded
escalation, and API validation.

## Run with Docker Compose

```powershell
docker compose up --build
```

Demo mode is used unless `AGENT_MODE` is changed. For model mode, provide
`MODEL_API_KEY` through the deployment environment or a local, untracked `.env`
file. Never bake real credentials into an image or commit them.

## Project layout

```text
src/ansar_8/
  agents.py        # researcher, writer, reviewer
  api.py           # FastAPI app and request validation
  config.py        # environment-backed settings
  model_client.py  # optional OpenAI-compatible client
  sources.py       # small approved Week 8 knowledge base
  workflow.py      # supervisor orchestration, trace, bounded review
tests/
  test_workflow.py
```

## Design and safety notes

- The workflow uses explicit specialist boundaries and exposes its trace.
- Review attempts are bounded; unresolved citation issues return `needs_review`.
- Question size, provider timeout, and review revisions have limits.
- Tool/retrieved content should be treated as untrusted in any extension of this demo.
- The optional model client is deliberately narrow; do not expose credentials to agents
  or add side-effecting tools without authorization checks and human approval.
- Citation checks are a basic demonstration, not proof that a claim is true. Extend the
  evaluation suite with representative and adversarial examples before production use.

## Next learning steps

1. Add a real evaluation dataset and compare against a single-agent baseline.
2. Add structured output validation and prompt-injection test cases.
3. Add tracing export, authentication, rate limiting, and operational dashboards.
4. Compare this supervisor workflow with a sequential graph in a second framework.
