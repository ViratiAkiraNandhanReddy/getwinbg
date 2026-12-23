"""Public models used by getwinbg."""

from enum import StrEnum


class WallpaperStyle(StrEnum):
    """Windows desktop wallpaper positioning styles."""

    FILL = "fill"
    FIT = "fit"
    STRETCH = "stretch"
    CENTER = "center"
    TILE = "tile"
    SPAN = "span"
