from pathlib import Path
from typing import Any

import pytest
import typer
from rich.ansi import AnsiDecoder
from typer.testing import CliRunner

import getwinbg.cli as cli


class FakeBackground:
    def __init__(self, path: str, events: list[str]) -> None:
        self.path = path
        self.events = events

    def reveal(self) -> None:
        self.events.append("reveal")

    def open(self) -> None:
        self.events.append("open")

    def copy(self) -> None:
        self.events.append("copy")


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


def test_background_displays_path_and_runs_actions_in_order(
    monkeypatch: pytest.MonkeyPatch,
    runner: CliRunner,
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "wallpaper.jpg"
    file_path.touch()
    events: list[str] = []
    fake = FakeBackground(str(file_path), events)
    monkeypatch.setattr(cli, "Background", lambda: fake)
    monkeypatch.setattr(
        cli.application_cli, "show_banner", lambda: events.append("banner")
    )
    monkeypatch.setattr(
        cli.background_cli, "display", lambda path: events.append(f"display:{path}")
    )

    result = runner.invoke(cli.app, ["background", "--reveal", "--open", "--copy"])

    assert result.exit_code == 0, result.output
    assert events == [
        "banner",
        f"display:{file_path.resolve()}",
        "reveal",
        "open",
        "copy",
    ]
    assert "Copied the desktop background path" in result.output


def test_path_only_prints_only_resolved_path_and_skips_actions(
    monkeypatch: pytest.MonkeyPatch,
    runner: CliRunner,
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "wallpaper.jpg"
    file_path.touch()
    events: list[str] = []
    fake = FakeBackground(str(file_path), events)
    monkeypatch.setattr(cli, "Background", lambda: fake)
    monkeypatch.setattr(
        cli.application_cli, "show_banner", lambda: events.append("banner")
    )
    monkeypatch.setattr(
        cli.background_cli, "display", lambda path: events.append("display")
    )

    result = runner.invoke(
        cli.app,
        ["background", "--path-only", "--reveal", "--open", "--copy"],
    )

    assert result.exit_code == 0, result.output
    assert result.output.strip() == str(file_path.resolve())
    assert events == []


def test_background_retrieval_error_exits_with_message(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    def fail() -> Any:
        raise RuntimeError("wallpaper unavailable")

    monkeypatch.setattr(cli, "Background", fail)
    monkeypatch.setattr(cli.application_cli, "show_banner", lambda: None)

    result = runner.invoke(cli.app, ["background"])

    assert result.exit_code == 1
    assert "Could not retrieve the desktop background." in result.output
    assert "wallpaper unavailable" in result.output


@pytest.mark.parametrize(
    ("option", "action", "message"),
    [
        ("--reveal", "reveal", "Could not reveal the desktop background."),
        ("--open", "open", "Could not open the desktop background."),
        ("--copy", "copy", "Could not copy the desktop background path."),
    ],
)
def test_action_errors_exit_with_command_specific_message(
    monkeypatch: pytest.MonkeyPatch,
    runner: CliRunner,
    tmp_path: Path,
    option: str,
    action: str,
    message: str,
) -> None:
    file_path = tmp_path / "wallpaper.jpg"
    file_path.touch()
    events: list[str] = []
    fake = FakeBackground(str(file_path), events)

    def fail() -> None:
        raise RuntimeError("action failed")

    setattr(fake, action, fail)
    monkeypatch.setattr(cli, "Background", lambda: fake)
    monkeypatch.setattr(cli.application_cli, "show_banner", lambda: None)
    monkeypatch.setattr(cli.background_cli, "display", lambda _path: None)

    result = runner.invoke(cli.app, ["background", option])

    assert result.exit_code == 1
    assert message in result.output
    assert "action failed" in result.output


def test_version_option_prints_installed_version(runner: CliRunner) -> None:
    result = runner.invoke(cli.app, ["--version"])

    assert result.exit_code == 0
    assert result.output.strip() == f"getwinbg {cli.__version__}"


def test_background_help_lists_supported_options(runner: CliRunner) -> None:
    result = runner.invoke(cli.app, ["background", "--help"])

    assert result.exit_code == 0
    output = "\n".join(line.plain for line in AnsiDecoder().decode(result.output))
    for option in ("--reveal", "--open", "--copy", "--path-only"):
        assert option in output


def test_application_cli_shows_banner_when_invoked_without_command(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []
    monkeypatch.setattr(
        cli.application_cli, "show_banner", lambda: calls.append("shown")
    )
    context = typer.Context(typer.main.get_command(cli.app))

    cli.main(context)

    assert calls == ["shown"]


def test_application_cli_does_not_show_banner_for_version(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []
    monkeypatch.setattr(
        cli.console, "print", lambda *args, **kwargs: calls.append("print")
    )

    with pytest.raises(typer.Exit):
        cli.main(typer.Context(typer.main.get_command(cli.app)), version=True)

    assert calls == ["print"]
