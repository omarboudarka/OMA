from fastapi.testclient import TestClient

from oma_core.entrypoints.api.app import create_app
from oma_core.entrypoints.container import build_fake_container


def test_health_returns_ok() -> None:
    response = TestClient(create_app(build_fake_container())).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_app_keeps_the_container_it_was_built_with() -> None:
    container = build_fake_container()

    app = create_app(container)

    assert app.state.container is container
