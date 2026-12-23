"""Typed CLI arguments and options."""

from pathlib import Path
from typing import Annotated

import typer

from getwinbg.wallpaper.models import WallpaperStyle

VersionOption = Annotated[
    bool,
    typer.Option(
        "--version",
        help="Display the current version of getwinbg.",
    ),
]

MetadataJsonOption = Annotated[
    bool,
    typer.Option(
        "--json",
        "-j",
        help="Output detailed background file metadata as JSON.",
    ),
]

MetadataFieldOption = Annotated[
    str | None,
    typer.Option(
        "--field",
        "-f",
        help="Output one background metadata field, supporting dot notation.",
    ),
]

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

ExportDirectoryArgument = Annotated[
    Path,
    typer.Argument(
        help="Directory to export the current background into.",
        metavar="DIRECTORY",
    ),
]

FilenameOption = Annotated[
    str | None,
    typer.Option(
        "--filename",
        help="Set the exported wallpaper filename.",
    ),
]

IncludeMetadataOption = Annotated[
    bool,
    typer.Option(
        "--include-metadata",
        help="Write a JSON metadata sidecar.",
    ),
]

VerifyOption = Annotated[
    bool,
    typer.Option(
        "--verify",
        help="Verify the exported file with SHA-256.",
    ),
]

OverwriteOption = Annotated[
    bool,
    typer.Option(
        "--overwrite",
        help="Replace an existing export file.",
    ),
]

SkipExistingOption = Annotated[
    bool,
    typer.Option(
        "--skip-existing",
        help="Skip export if the destination exists.",
    ),
]

TimestampOption = Annotated[
    bool,
    typer.Option(
        "--timestamp",
        help="Add a filesystem-safe timestamp to the filename.",
    ),
]

WallpaperImageArgument = Annotated[
    Path,
    typer.Argument(
        help="Image file to use as the desktop background.",
        metavar="IMAGE",
    ),
]

WallpaperStyleOption = Annotated[
    WallpaperStyle,
    typer.Option(
        "--style",
        help="Wallpaper positioning style.",
        case_sensitive=False,
    ),
]
