"""Command-line interface for getwinbg."""

from getwinbg.__version__ import __version__
from getwinbg.api import Background
from getwinbg.cli.app import app, main
from getwinbg.cli.presentation import application_cli, background_cli, console
from getwinbg.wallpaper.export import ExportResult
from getwinbg.wallpaper.models import WallpaperStyle
from getwinbg.wallpaper.setting import set_background

__all__ = [
    "Background",
    "ExportResult",
    "WallpaperStyle",
    "__version__",
    "app",
    "application_cli",
    "background_cli",
    "console",
    "main",
    "set_background",
]
