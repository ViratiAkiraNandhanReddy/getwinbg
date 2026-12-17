import json
from pathlib import Path
from typing import Annotated

import typer
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from getwinbg.__version__ import __version__
from getwinbg.api import Background
from getwinbg.export import ExportResult

console = Console()

app = typer.Typer(
    name="getwinbg",
    help=(
        "Your all-in-one toolkit for exploring Windows wallpapers — "
        "from current desktop backgrounds and built-in presets to "
        "cached Bing images and Spotlight collections."
    ),
    no_args_is_help=True,
)

background_app = typer.Typer(
    name="background",
    help="Retrieve, inspect, and export the current desktop background.",
    invoke_without_command=True,
)

_BANNER = r"""
                     $$\                   $$\           $$\                 
                     $$ |                  \__|          $$ |                
 $$$$$$\   $$$$$$\ $$$$$$\   $$\  $$\  $$\ $$\ $$$$$$$\  $$$$$$$\   $$$$$$\  
$$  __$$\ $$  __$$\\_$$  _|  $$ | $$ | $$ |$$ |$$  __$$\ $$  __$$\ $$  __$$\ 
$$ /  $$ |$$$$$$$$ | $$ |    $$ | $$ | $$ |$$ |$$ |  $$ |$$ |  $$ |$$ /  $$ |
$$ |  $$ |$$   ____| $$ |$$\ $$ | $$ | $$ |$$ |$$ |  $$ |$$ |  $$ |$$ |  $$ |
\$$$$$$$ |\$$$$$$$\  \$$$$  |\$$$$$\$$$$  |$$ |$$ |  $$ |$$$$$$$  |\$$$$$$$ |
 \____$$ | \_______|  \____/  \_____\____/ \__|\__|  \__|\_______/  \____$$ |
$$\   $$ |                                                         $$\   $$ |
\$$$$$$  |                                                         \$$$$$$  |
 \______/                                                           \______/ 
"""

_TITLE = "getwinbg"
_BORDER_STYLE = "cyan"
_ERROR_BORDER_STYLE = "red"


class CommandCLI:
    """Shared presentation helpers for individual CLI command handlers."""

    def __init__(self, console: Console) -> None:
        self.console = console

    def show_error(self, message: str, error: Exception) -> None:
        """Display a consistent error message in the CLI."""
        self.console.print(
            Panel(
                f"[bold red]{message}[/bold red]\n[dim]{error}[/dim]",
                title=_TITLE,
                border_style=_ERROR_BORDER_STYLE,
            )
        )


class ApplicationCLI(CommandCLI):
    """Presentation layer for application-wide CLI output."""

    def show_banner(self) -> None:
        """Display the application banner and version."""
        self.console.print()
        self.console.print(
            Align.center(
                Text(
                    _BANNER.strip("\n"),
                    style="bold cyan",
                )
            )
        )
        self.console.print(
            Align.center(
                Text.from_markup(
                    "Your toolkit for exploring Windows wallpapers  •  "
                    "[link=https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/"
                    f"tag/v{__version__}]v{__version__}[/link]",
                    style="dim",
                )
            )
        )
        self.console.print()


def _metadata_field_names(metadata: dict[str, object]) -> list[str]:
    """Return all metadata keys, including nested dot-notation paths."""
    names: list[str] = []

    def collect(value: object, prefix: str = "") -> None:
        if not isinstance(value, dict):
            return
        for key, child in value.items():
            name = f"{prefix}.{key}" if prefix else key
            names.append(name)
            collect(child, name)

    collect(metadata)
    return names


class BackgroundCLI(CommandCLI):
    """Presentation and interaction layer for the ``background`` command."""

    def json(self, background: Background | None = None) -> None:
        """Write background metadata as machine-readable JSON."""
        try:
            background = background or Background()
            typer.echo(background.json())
        except Exception as error:
            typer.echo(
                f"Could not retrieve desktop background metadata: {error}",
                err=True,
            )
            raise typer.Exit(code=1) from error

    def field(self, field: str, background: Background | None = None) -> None:
        """Write one metadata value without presentation formatting."""
        try:
            background = background or Background()
            metadata = background.metadata
        except Exception as error:
            typer.echo(
                f"Could not retrieve desktop background metadata: {error}",
                err=True,
            )
            raise typer.Exit(code=1) from error

        value: object = metadata
        for part in field.split("."):
            if not isinstance(value, dict) or part not in value:
                available = ", ".join(_metadata_field_names(metadata))
                typer.echo(
                    f"Unknown metadata field '{field}'. Available fields: {available}",
                    err=True,
                )
                raise typer.Exit(code=2)
            value = value[part]

        typer.echo(
            value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
        )

    def display(self, path: Path) -> None:
        """Display the path of the current desktop background."""
        self.console.print(
            Panel(
                "[bold green]Current desktop background[/bold green]\n\n"
                f"[link={path.as_uri()}]{path}[/link]",
                title=_TITLE,
                border_style=_BORDER_STYLE,
            )
        )

    def reveal(self, background: Background | None = None) -> None:
        """Ask File Explorer to reveal the background file."""
        try:
            background = background or Background()
            background.reveal()
        except Exception as error:
            self.show_error("Could not reveal the desktop background.", error)
            raise typer.Exit(code=1) from error

        self.console.print(
            "[dim]Requested File Explorer to reveal the desktop background.[/dim]"
        )

    def open(self, background: Background | None = None) -> None:
        """Open the background file with its default application."""
        try:
            background = background or Background()
            background.open()
        except Exception as error:
            self.show_error("Could not open the desktop background.", error)
            raise typer.Exit(code=1) from error

        self.console.print(
            "[dim]"
            "Requested the default application to open the desktop background."
            "[/dim]"
        )

    def copy(self, background: Background | None = None) -> None:
        """Copy the desktop background path to the Windows clipboard."""
        try:
            background = background or Background()
            background.copy()
        except Exception as error:
            self.show_error("Could not copy the desktop background path.", error)
            raise typer.Exit(code=1) from error

        self.console.print(
            "[dim]Copied the desktop background path to the clipboard.[/dim]"
        )

    def show_export(self, result: ExportResult) -> None:
        """Display the result of a wallpaper export."""
        if result.skipped:
            self.console.print(
                f"[yellow]Skipped existing file:[/yellow] {result.destination}"
            )
            return

        details = (
            "[bold green]Wallpaper exported successfully.[/bold green]\n\n"
            f"Source:      {result.source}\n"
            f"Destination: {result.destination}\n"
            f"Size:        {result.size_bytes:,} bytes"
        )
        if result.metadata_path is not None:
            details += f"\nMetadata:    {result.metadata_path}"
        if result.verified is True:
            details += (
                f"\nSource SHA-256:      {result.source_sha256}"
                f"\nDestination SHA-256: {result.destination_sha256}"
                "\nVerification:        PASSED"
            )
        self.console.print(Panel(details, title=_TITLE, border_style=_BORDER_STYLE))


application_cli = ApplicationCLI(console)
background_cli = BackgroundCLI(console)

VersionOption = Annotated[
    bool,
    typer.Option(
        "--version",
        help="Display the current version of getwinbg.",
    ),
]

JsonOption = Annotated[
    bool,
    typer.Option(
        "--json",
        "-j",
        help="Output detailed background file metadata as JSON.",
    ),
]

FieldOption = Annotated[
    str | None,
    typer.Option(
        "--field",
        "-f",
        help="Output one background metadata field, supporting dot notation.",
    ),
]


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: VersionOption = False,
) -> None:
    """getwinbg CLI."""
    if version:
        console.print(Text(f"getwinbg {__version__}"))
        raise typer.Exit()

    if ctx.invoked_subcommand is None:
        application_cli.show_banner()


RevealOption = Annotated[
    bool,
    typer.Option(
        "--reveal",
        "-r",
        help="Reveal the current desktop background.",
    ),
]

OpenOption = Annotated[
    bool,
    typer.Option(
        "--open",
        "-o",
        help="Open the current desktop background in the default image viewer.",
    ),
]

CopyOption = Annotated[
    bool,
    typer.Option(
        "--copy",
        "-c",
        help="Copy the current desktop background path to the clipboard.",
    ),
]

PathOnlyOption = Annotated[
    bool,
    typer.Option(
        "--path-only",
        help="Print only the current desktop background path.",
    ),
]

ExportDestinationArgument = Annotated[
    Path,
    typer.Argument(
        help="Directory to export the current background into.",
        metavar="DIRECTORY",
    ),
]

FilenameOption = Annotated[
    str | None,
    typer.Option("--filename", help="Set the exported wallpaper filename."),
]

IncludeMetadataOption = Annotated[
    bool,
    typer.Option("--include-metadata", help="Write a JSON metadata sidecar."),
]

VerifyOption = Annotated[
    bool,
    typer.Option("--verify", help="Verify the exported file with SHA-256."),
]

OverwriteOption = Annotated[
    bool,
    typer.Option("--overwrite", help="Replace an existing export file."),
]

SkipExistingOption = Annotated[
    bool,
    typer.Option("--skip-existing", help="Skip export if the destination exists."),
]

TimestampOption = Annotated[
    bool,
    typer.Option(
        "--timestamp", help="Add a filesystem-safe timestamp to the filename."
    ),
]


@background_app.callback()
def background(
    ctx: typer.Context,
    _reveal: RevealOption = False,
    _open: OpenOption = False,
    _copy: CopyOption = False,
    _path_only: PathOnlyOption = False,
    _json: JsonOption = False,
    _field: FieldOption = None,
) -> None:
    """Retrieve the current desktop background."""
    if ctx.invoked_subcommand is not None:
        return

    if _field is not None:
        if _json or _path_only or _reveal or _open or _copy:
            raise typer.BadParameter(
                "--field cannot be combined with --json, --path-only, "
                "--reveal, --open, or --copy.",
                param_hint="--field",
            )
        background_cli.field(_field)
        return

    if _json:
        background_cli.json()
        return

    if not _path_only:
        application_cli.show_banner()

    try:
        background = Background()
        path = Path(background.path).resolve()
    except Exception as error:
        background_cli.show_error("Could not retrieve the desktop background.", error)
        raise typer.Exit(code=1) from error

    if _path_only:
        console.print(path, markup=False, highlight=False, soft_wrap=True)
        return

    background_cli.display(path)

    if _reveal:
        background_cli.reveal()

    if _open:
        background_cli.open()

    if _copy:
        background_cli.copy()


app.add_typer(background_app)


@background_app.command("export")
def export_background(
    destination: ExportDestinationArgument,
    _filename: FilenameOption = None,
    _include_metadata: IncludeMetadataOption = False,
    _verify: VerifyOption = False,
    _overwrite: OverwriteOption = False,
    _skip_existing: SkipExistingOption = False,
    _timestamp: TimestampOption = False,
) -> None:
    """Export a copy of the current desktop background."""
    if _overwrite and _skip_existing:
        raise typer.BadParameter(
            "--overwrite and --skip-existing cannot be combined.",
            param_hint="--overwrite",
        )
    if _filename is not None and _timestamp:
        raise typer.BadParameter(
            "--filename and --timestamp cannot be combined.",
            param_hint="--filename",
        )

    application_cli.show_banner()
    try:
        result = Background().export(
            destination,
            filename=_filename,
            include_metadata=_include_metadata,
            verify=_verify,
            overwrite=_overwrite,
            skip_existing=_skip_existing,
            timestamp=_timestamp,
        )
    except Exception as error:
        background_cli.show_error("Could not export the desktop background.", error)
        raise typer.Exit(code=1) from error
    background_cli.show_export(result)
