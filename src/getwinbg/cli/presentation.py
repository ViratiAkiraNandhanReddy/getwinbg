"""Rich presentation helpers for CLI output."""

import json
from pathlib import Path

import typer
from rich.align import Align
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.text import Text

from getwinbg.__version__ import __version__
from getwinbg.api import Background
from getwinbg.wallpaper.export import ExportResult
from getwinbg.wallpaper.models import WallpaperStyle

console = Console()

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


class BackgroundCLI(CommandCLI):
    """Presentation and interaction layer for the ``background`` command."""

    def output_json(self, background: Background | None = None) -> None:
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

    def output_field(
        self,
        field_path: str,
        background: Background | None = None,
    ) -> None:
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

        field_value: object = metadata
        for field_name in field_path.split("."):
            if not isinstance(field_value, dict) or field_name not in field_value:
                available = ", ".join(_metadata_field_names(metadata))
                typer.echo(
                    f"Unknown metadata field '{field_path}'. "
                    f"Available fields: {available}",
                    err=True,
                )
                raise typer.Exit(code=2)
            field_value = field_value[field_name]

        typer.echo(
            field_value
            if isinstance(field_value, str)
            else json.dumps(field_value, ensure_ascii=False)
        )

    def show_background_path(self, background_path: Path) -> None:
        """Display the path of the current desktop background."""
        self.console.print(
            Panel(
                "[bold green]Current desktop background[/bold green]\n\n"
                f"[link={background_path.as_uri()}]{background_path}[/link]",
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
                "[yellow]Skipped existing file:[/yellow] "
                f"{escape(str(result.destination))}"
            )
            return

        details = (
            "[bold green]Wallpaper exported successfully.[/bold green]\n\n"
            f"Source:      {escape(str(result.source))}\n"
            f"Destination: {escape(str(result.destination))}\n"
            f"Size:        {result.size_bytes:,} bytes"
        )
        if result.metadata_path is not None:
            details += f"\nMetadata:    {escape(str(result.metadata_path))}"
        if result.verified is True:
            details += (
                f"\nSource SHA-256:      {result.source_sha256}"
                f"\nDestination SHA-256: {result.destination_sha256}"
                "\nVerification:        PASSED"
            )
        self.console.print(Panel(details, title=_TITLE, border_style=_BORDER_STYLE))

    def show_set(self, path: Path, style: WallpaperStyle) -> None:
        """Display successful wallpaper update details."""
        self.console.print(
            Panel(
                "[bold green]Desktop background updated successfully.[/bold green]\n\n"
                f"File:   {escape(str(path))}\n"
                f"Style:  {style.value.title()}",
                title=_TITLE,
                border_style=_BORDER_STYLE,
            )
        )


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


application_cli = ApplicationCLI(console)
background_cli = BackgroundCLI(console)
