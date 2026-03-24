from __future__ import annotations

from app.main import app


def run_full_pipeline(text: str):
    from app.api.routes import run_full_pipeline as _run_full_pipeline

    return _run_full_pipeline(text)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
