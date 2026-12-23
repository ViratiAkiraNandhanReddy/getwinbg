import json
from pathlib import Path
from typing import Any

import pytest
import typer
from rich.ansi import AnsiDecoder
from typer.testing import CliRunner

import getwinbg.cli as cli
import getwinbg.cli.background as background_commands
import getwinbg.cli.presentation as cli_presentation
from getwinbg.wallpaper.export import ExportResult
from getwinbg.wallpaper.models import WallpaperStyle


class FakeBackground:
    def __init__(
        self,
        path: str,
        events: list[str],
        metadata: dict[str, object] | None = None,
    ) -> None:
        self.path = path
        self.events = events
        self.metadata = metadata or {}

    def json(self) -> str:
        return json.dumps(self.metadata, indent=2)

    def reveal(self) -> None:
        self.events.append("reveal")

    def open(self) -> None:
        self.events.append("open")

    def copy(self) -> None:
        self.events.append("copy")


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


def _patch_background(
    monkeypatch: pytest.MonkeyPatch,
    factory: Any,
) -> None:
    monkeypatch.setattr(background_commands, "Background", factory)
    monkeypatch.setattr(cli_presentation, "Background", factory)


def test_background_displays_path_and_runs_actions_in_order(
    monkeypatch: pytest.MonkeyPatch,
    runner: CliRunner,
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "wallpaper.jpg"
    file_path.touch()
    events: list[str] = []
    fake = FakeBackground(str(file_path), events)
    _patch_background(monkeypatch, lambda: fake)
    monkeypatch.setattr(
        cli.application_cli, "show_banner", lambda: events.append("banner")
    )
    monkeypatch.setattr(
        cli.background_cli,
        "show_background_path",
        lambda path: events.append(f"display:{path}"),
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
    _patch_background(monkeypatch, lambda: fake)
    monkeypatch.setattr(
        cli.application_cli, "show_banner", lambda: events.append("banner")
    )
    monkeypatch.setattr(
        cli.background_cli,
        "show_background_path",
        lambda path: events.append("display"),
    )

    result = runner.invoke(
        cli.app,
        ["background", "--path-only", "--reveal", "--open", "--copy"],
    )

    assert result.exit_code == 0, result.output
    assert result.output.strip() == str(file_path.resolve())
    assert events == []


@pytest.mark.parametrize(
    ("field", "expected"),
    [
        ("name", "wallpaper.jpg"),
        ("timestamps.modified.utc", "2026-01-02T03:04:05+00:00"),
        ("mime_type", "null"),
        ("file_system.is_file", "true"),
        ("image.aspect_ratio", "16:9"),
        ("size_bytes", "1920"),
        ("file_system.attributes", '{"hidden": false}'),
        ("suffixes", '[".jpg"]'),
    ],
)
def test_field_prints_metadata_value_without_formatting(
    monkeypatch: pytest.MonkeyPatch,
    runner: CliRunner,
    field: str,
    expected: str,
) -> None:
    metadata: dict[str, object] = {
        "name": "wallpaper.jpg",
        "timestamps": {"modified": {"utc": "2026-01-02T03:04:05+00:00"}},
        "mime_type": None,
        "file_system": {"is_file": True, "attributes": {"hidden": False}},
        "image": {"width": 1920, "height": 1080, "aspect_ratio": "16:9"},
        "size_bytes": 1920,
        "suffixes": [".jpg"],
    }
    fake = FakeBackground("", [], metadata)
    _patch_background(monkeypatch, lambda: fake)
    monkeypatch.setattr(
        cli.application_cli,
        "show_banner",
        lambda: pytest.fail("field output must not show the banner"),
    )
    monkeypatch.setattr(
        cli.background_cli,
        "show_background_path",
        lambda _path: pytest.fail("field output must not show a Rich panel"),
    )

    result = runner.invoke(cli.app, ["background", "--field", field])

    assert result.exit_code == 0, result.output
    assert result.output == f"{expected}\n"


def test_field_short_option_resolves_top_level_value(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    fake = FakeBackground("", [], {"sha256": "abc123"})
    _patch_background(monkeypatch, lambda: fake)

    result = runner.invoke(cli.app, ["background", "-f", "sha256"])

    assert result.exit_code == 0
    assert result.output == "abc123\n"


def test_field_reports_metadata_retrieval_failure(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    class FailingMetadataBackground:
        @property
        def metadata(self) -> dict[str, object]:
            raise RuntimeError("metadata unavailable")

    _patch_background(monkeypatch, FailingMetadataBackground)

    result = runner.invoke(cli.app, ["background", "--field", "name"])

    assert result.exit_code == 1
    assert "Could not retrieve desktop background metadata" in result.output
    assert "metadata unavailable" in result.output


def test_field_rejects_unknown_nested_field(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    fake = FakeBackground("", [], {"timestamps": {"modified": {"utc": "now"}}})
    _patch_background(monkeypatch, lambda: fake)

    result = runner.invoke(cli.app, ["background", "--field", "timestamps.invalid"])

    assert result.exit_code == 2
    assert "Unknown metadata field 'timestamps.invalid'." in result.output
    assert "timestamps.modified.utc" in result.output


def test_field_reports_unknown_field_for_empty_metadata(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    fake = FakeBackground("", [], {})
    _patch_background(monkeypatch, lambda: fake)

    result = runner.invoke(cli.app, ["background", "--field", "name"])

    assert result.exit_code == 2
    assert "Unknown metadata field 'name'." in result.output
    assert "Available fields:" in result.output


def test_field_rejects_empty_field_name(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    fake = FakeBackground("", [], {"name": "wallpaper.jpg"})
    _patch_background(monkeypatch, lambda: fake)

    result = runner.invoke(cli.app, ["background", "--field", ""])

    assert result.exit_code == 2
    assert "Unknown metadata field ''." in result.output


def test_field_serializes_nested_dictionary(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    fake = FakeBackground("", [], {"timestamps": {"modified": {"utc": "now"}}})
    _patch_background(monkeypatch, lambda: fake)

    result = runner.invoke(cli.app, ["background", "--field", "timestamps.modified"])

    assert result.exit_code == 0
    assert result.output == '{"utc": "now"}\n'


def test_json_output_remains_unformatted_json(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    fake = FakeBackground("", [], {"name": "wallpaper.jpg"})
    _patch_background(monkeypatch, lambda: fake)
    monkeypatch.setattr(
        cli.application_cli,
        "show_banner",
        lambda: pytest.fail("JSON output must not show the banner"),
    )

    result = runner.invoke(cli.app, ["background", "--json"])

    assert result.exit_code == 0
    assert result.output == '{\n  "name": "wallpaper.jpg"\n}\n'


def test_unknown_field_lists_available_fields(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    fake = FakeBackground(
        "", [], {"name": "wallpaper.jpg", "timestamps": {"utc": "now"}}
    )
    _patch_background(monkeypatch, lambda: fake)

    result = runner.invoke(cli.app, ["background", "--field", "invalid"])

    assert result.exit_code == 2
    assert "Unknown metadata field 'invalid'." in result.output
    assert "Available fields: name, timestamps, timestamps.utc" in result.output


@pytest.mark.parametrize(
    "option",
    ["--json", "--path-only", "--reveal", "--open", "--copy"],
)
def test_field_rejects_other_output_and_action_options(
    runner: CliRunner, option: str
) -> None:
    result = runner.invoke(cli.app, ["background", "--field", "name", option])

    assert result.exit_code == 2
    output = "\n".join(line.plain for line in AnsiDecoder().decode(result.output))
    assert "--field cannot be combined" in output


def test_field_requires_an_argument(runner: CliRunner) -> None:
    result = runner.invoke(cli.app, ["background", "--field"])

    assert result.exit_code == 2
    output = "\n".join(line.plain for line in AnsiDecoder().decode(result.output))
    assert "Option '--field' requires an argument." in output


def test_background_retrieval_error_exits_with_message(
    monkeypatch: pytest.MonkeyPatch, runner: CliRunner
) -> None:
    def fail() -> Any:
        raise RuntimeError("wallpaper unavailable")

    _patch_background(monkeypatch, fail)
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
    _patch_background(monkeypatch, lambda: fake)
    monkeypatch.setattr(cli.application_cli, "show_banner", lambda: None)
    monkeypatch.setattr(cli.background_cli, "show_background_path", lambda _path: None)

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
    for option in (
        "--reveal",
        "--open",
        "--copy",
        "--path-only",
        "--field",
    ):
        assert option in output
    for option in (
        "--filename",
        "--include-metadata",
        "--verify",
        "--overwrite",
        "--skip-existing",
        "--timestamp",
    ):
        assert option not in output
    assert "export" in output


def test_export_help_lists_export_options_without_background_options(
    runner: CliRunner,
) -> None:
    result = runner.invoke(cli.app, ["background", "export", "--help"])

    assert result.exit_code == 0
    output = "\n".join(line.plain for line in AnsiDecoder().decode(result.output))
    for option in (
        "DIRECTORY",
        "--filename",
        "--include-metadata",
        "--verify",
        "--overwrite",
        "--skip-existing",
        "--timestamp",
    ):
        assert option in output
    for option in ("--reveal", "--open", "--copy", "--path-only", "--json"):
        assert option not in output


def test_export_cli_calls_api_and_displays_result(
    monkeypatch: pytest.MonkeyPatch,
    runner: CliRunner,
    tmp_path: Path,
) -> None:
    source = tmp_path / "source.jpg"
    destination = tmp_path / "exports" / "named.jpg"
    result = ExportResult(
        source=source,
        destination=destination,
        metadata_path=None,
        size_bytes=5,
        source_sha256="abc",
        destination_sha256="abc",
        verified=True,
        skipped=False,
    )
    calls: list[tuple[Path, dict[str, object]]] = []

    class FakeExportBackground:
        def export(self, path: Path, **options: object) -> ExportResult:
            calls.append((path, options))
            return result

    _patch_background(monkeypatch, FakeExportBackground)
    monkeypatch.setattr(cli.application_cli, "show_banner", lambda: None)

    output_dir = tmp_path / "exports"
    command = runner.invoke(
        cli.app,
        [
            "background",
            "export",
            str(output_dir),
            "--filename",
            "named.jpg",
            "--verify",
            "--include-metadata",
        ],
    )

    assert command.exit_code == 0, command.output
    assert calls == [
        (
            output_dir,
            {
                "filename": "named.jpg",
                "include_metadata": True,
                "verify": True,
                "overwrite": False,
                "skip_existing": False,
                "timestamp": False,
            },
        )
    ]
    assert "Verification:        PASSED" in command.output


@pytest.mark.parametrize(
    "arguments",
    [
        [
            "exports",
            "--overwrite",
            "--skip-existing",
        ],
        [
            "exports",
            "--filename",
            "wallpaper.jpg",
            "--timestamp",
        ],
    ],
)
def test_export_cli_rejects_incompatible_options(
    runner: CliRunner, arguments: list[str]
) -> None:
    command = runner.invoke(cli.app, ["background", "export", *arguments])

    assert command.exit_code == 2


def test_set_help_lists_only_style_option(runner: CliRunner) -> None:
    result = runner.invoke(cli.app, ["background", "set", "--help"])

    assert result.exit_code == 0
    output = "\n".join(line.plain for line in AnsiDecoder().decode(result.output))
    for option in (
        "IMAGE",
        "--style",
        "fill",
        "fit",
        "stretch",
        "center",
        "tile",
        "span",
    ):
        assert option in output
    for option in ("--filename", "--include-metadata", "--overwrite", "--verify"):
        assert option not in output


def test_set_cli_calls_api_and_displays_success(
    monkeypatch: pytest.MonkeyPatch,
    runner: CliRunner,
    tmp_path: Path,
) -> None:
    image = tmp_path / "wallpaper.jpg"
    image.touch()
    calls: list[tuple[Path, WallpaperStyle]] = []
    monkeypatch.setattr(
        background_commands,
        "set_background",
        lambda path, *, style: calls.append((path, style)),
    )

    result = runner.invoke(
        cli.app,
        ["background", "set", str(image), "--style", "fit"],
    )

    assert result.exit_code == 0, result.output
    assert calls == [(image, WallpaperStyle.FIT)]
    assert "Desktop background updated successfully." in result.output
    assert "Style:  Fit" in result.output


def test_set_cli_reports_failure_and_exits_nonzero(
    monkeypatch: pytest.MonkeyPatch,
    runner: CliRunner,
    tmp_path: Path,
) -> None:
    image = tmp_path / "wallpaper.jpg"

    def fail(_path: Path, *, style: WallpaperStyle) -> None:
        raise ValueError(f"invalid image style {style.value}")

    monkeypatch.setattr(background_commands, "set_background", fail)

    result = runner.invoke(cli.app, ["background", "set", str(image)])

    assert result.exit_code == 1
    assert "Unable to set the desktop background." in result.output
    assert "invalid image style fill" in result.output


def test_set_cli_rejects_unknown_style(
    runner: CliRunner,
    tmp_path: Path,
) -> None:
    image = tmp_path / "wallpaper.jpg"

    result = runner.invoke(
        cli.app,
        ["background", "set", str(image), "--style", "invalid"],
    )

    assert result.exit_code == 2
    assert "Invalid value for '--style'" in result.output


@pytest.mark.parametrize("option", ["--json", "--reveal", "--path-only"])
def test_background_retrieval_options_cannot_be_combined_with_subcommands(
    runner: CliRunner,
    tmp_path: Path,
    option: str,
) -> None:
    result = runner.invoke(
        cli.app,
        ["background", option, "set", str(tmp_path / "wallpaper.jpg")],
    )

    assert result.exit_code == 2
    assert "Retrieval options cannot be combined" in result.output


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
