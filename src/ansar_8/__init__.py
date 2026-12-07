"""A small, observable multi-agent learning project."""


def main() -> None:
    """Run the local multi-agent API."""
    import uvicorn

    uvicorn.run("ansar_8.api:app", host="127.0.0.1", port=8000)
