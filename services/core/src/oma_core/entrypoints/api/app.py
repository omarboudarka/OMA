"""HTTP entrypoint. Run with `uvicorn oma_core.entrypoints.api.app:app`."""

from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from oma_core.entrypoints.container import Container, build_fake_container


class Health(BaseModel):
    status: Literal["ok"] = "ok"


def create_app(container: Container) -> FastAPI:
    app = FastAPI(title="OMA core")
    app.state.container = container

    @app.get("/health")
    def health() -> Health:
        return Health()

    return app


# No real adapters exist yet, so the served app runs on fakes too.
app = create_app(build_fake_container())
