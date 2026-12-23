"""Application-level Typer command and entry point."""

import typer
from rich.text import Text

from getwinbg.__version__ import __version__
from getwinbg.cli.background import background_app
from getwinbg.cli.options import VersionOption
from getwinbg.cli.presentation import application_cli, console

app = typer.Typer(
    name="getwinbg",
    help=(
        "Your all-in-one toolkit for exploring Windows wallpapers — "
        "from current desktop backgrounds and built-in presets to "
        "cached Bing images and Spotlight collections."
    ),
    no_args_is_help=True,
)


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


app.add_typer(background_app)
