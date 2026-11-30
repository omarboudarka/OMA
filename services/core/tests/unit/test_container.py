from dataclasses import fields

from oma_core.entrypoints.container import Container, build_fake_container


def test_container_holds_one_adapter_per_port() -> None:
    assert {field.name for field in fields(Container)} == {
        "llm",
        "parser",
        "storage",
        "queue",
        "vectors",
        "auth",
        "flags",
        "telemetry",
    }


def test_fake_container_provides_every_port() -> None:
    container = build_fake_container()

    for field in fields(Container):
        assert getattr(container, field.name) is not None


def test_each_fake_container_is_independent() -> None:
    assert build_fake_container().storage is not build_fake_container().storage
