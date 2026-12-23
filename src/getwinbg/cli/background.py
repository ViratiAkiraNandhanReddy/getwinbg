"""Commands for retrieving, exporting, and setting the desktop background."""

from pathlib import Path

import typer

from getwinbg.api import Background
from getwinbg.cli.options import (
    CopyOption,
    ExportDirectoryArgument,
    FilenameOption,
    IncludeMetadataOption,
    MetadataFieldOption,
    MetadataJsonOption,
    OpenOption,
    OverwriteOption,
    PathOnlyOption,
    RevealOption,
    SkipExistingOption,
    TimestampOption,
    VerifyOption,
    WallpaperImageArgument,
    WallpaperStyleOption,
)
from getwinbg.cli.presentation import (
    application_cli,
    background_cli,
    console,
)
from getwinbg.wallpaper.models import WallpaperStyle
from getwinbg.wallpaper.setting import set_background

background_app = typer.Typer(
    name="background",
    help="Retrieve, inspect, and export the current desktop background.",
    invoke_without_command=True,
)


@background_app.callback()
def background(
    context: typer.Context,
    reveal_background: RevealOption = False,
    open_background: OpenOption = False,
    copy_path: CopyOption = False,
    path_only: PathOnlyOption = False,
    output_json: MetadataJsonOption = False,
    metadata_field: MetadataFieldOption = None,
) -> None:
    """Retrieve the current desktop background."""
    if context.invoked_subcommand is not None:
        if (
            reveal_background
            or open_background
            or copy_path
            or path_only
            or output_json
            or metadata_field is not None
        ):
            raise typer.BadParameter(
                "Retrieval options cannot be combined with a background subcommand.",
                param_hint="background",
            )
        return

    if metadata_field is not None:
        if (
            output_json
            or path_only
            or reveal_background
            or open_background
            or copy_path
        ):
            raise typer.BadParameter(
                "--field cannot be combined with --json, --path-only, "
                "--reveal, --open, or --copy.",
                param_hint="--field",
            )
        background_cli.output_field(metadata_field)
        return

    if output_json:
        background_cli.output_json()
        return

    if not path_only:
        application_cli.show_banner()

    try:
        current_background = Background()
        background_path = Path(current_background.path).resolve()
    except Exception as error:
        background_cli.show_error("Could not retrieve the desktop background.", error)
        raise typer.Exit(code=1) from error

    if path_only:
        console.print(background_path, markup=False, highlight=False, soft_wrap=True)
        return

    background_cli.show_background_path(background_path)

    if reveal_background:
        background_cli.reveal()

    if open_background:
        background_cli.open()

    if copy_path:
        background_cli.copy()


@background_app.command("export")
def export_background(
    destination_dir: ExportDirectoryArgument,
    filename: FilenameOption = None,
    include_metadata: IncludeMetadataOption = False,
    verify: VerifyOption = False,
    overwrite: OverwriteOption = False,
    skip_existing: SkipExistingOption = False,
    timestamp: TimestampOption = False,
) -> None:
    """Export a copy of the current desktop background."""
    if overwrite and skip_existing:
        raise typer.BadParameter(
            "--overwrite and --skip-existing cannot be combined.",
            param_hint="--overwrite",
        )
    if filename is not None and timestamp:
        raise typer.BadParameter(
            "--filename and --timestamp cannot be combined.",
            param_hint="--filename",
        )

    application_cli.show_banner()
    try:
        export_result = Background().export(
            destination_dir,
            filename=filename,
            include_metadata=include_metadata,
            verify=verify,
            overwrite=overwrite,
            skip_existing=skip_existing,
            timestamp=timestamp,
        )
    except Exception as error:
        background_cli.show_error("Could not export the desktop background.", error)
        raise typer.Exit(code=1) from error
    background_cli.show_export(export_result)


@background_app.command("set")
def set_background_command(
    image_path: WallpaperImageArgument,
    wallpaper_style: WallpaperStyleOption = WallpaperStyle.FILL,
) -> None:
    """Set the desktop background from a local image file."""
    try:
        set_background(image_path, style=wallpaper_style)
    except Exception as error:
        background_cli.show_error("Unable to set the desktop background.", error)
        raise typer.Exit(code=1) from error
    background_cli.show_set(image_path.expanduser().resolve(), wallpaper_style)
