import runpy

import pytest

import getwinbg.cli as cli


def test_module_entrypoint_calls_cli_app(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    monkeypatch.setattr(cli, "app", lambda: calls.append("called"))

    runpy.run_module("getwinbg.__main__", run_name="__main__")

    assert calls == ["called"]
