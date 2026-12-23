"""Public API for setting the Windows desktop background."""

import sys
import warnings
from pathlib import Path
from typing import Final

from PIL import Image, UnidentifiedImageError

from getwinbg.exceptions import (
    InvalidWallpaperImageError,
    InvalidWallpaperStyleError,
    WallpaperImageNotFoundError,
    WallpaperSettingError,
)
from getwinbg.wallpaper.models import WallpaperStyle

_SUPPORTED_IMAGE_FORMATS: Final[frozenset[str]] = frozenset({"BMP", "JPEG", "PNG"})


def _validate_image(path: Path) -> None:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with path.open("rb") as file, Image.open(file) as image:
                if image.format not in _SUPPORTED_IMAGE_FORMATS:
                    supported = ", ".join(sorted(_SUPPORTED_IMAGE_FORMATS))
                    raise InvalidWallpaperImageError(
                        f"Unsupported wallpaper format {image.format!r}; "
                        f"supported formats are {supported}."
                    )
                image.verify()
            with path.open("rb") as file, Image.open(file) as image:
                image.load()
    except (
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        UnidentifiedImageError,
        SyntaxError,
    ) as error:
        raise InvalidWallpaperImageError(
            f"Invalid or unsupported wallpaper image: {path}"
        ) from error
    except OSError as error:
        if isinstance(error, PermissionError):
            raise
        raise InvalidWallpaperImageError(
            f"Invalid or unsupported wallpaper image: {path}"
        ) from error


def set_background(
    path: str | Path,
    *,
    style: WallpaperStyle = WallpaperStyle.FILL,
) -> None:
    """Set the Windows desktop background from a local image file.

    The image is validated before Windows settings are changed. Only BMP, JPEG,
    and PNG image formats are supported.
    """
    try:
        wallpaper_style = WallpaperStyle(style)
    except (TypeError, ValueError) as error:
        supported = ", ".join(style.value for style in WallpaperStyle)
        raise InvalidWallpaperStyleError(
            f"Invalid wallpaper style; choose one of: {supported}."
        ) from error

    source_path = Path(path).expanduser()
    if not source_path.exists():
        raise WallpaperImageNotFoundError(
            f"Wallpaper image does not exist: {source_path}"
        )
    if source_path.is_dir():
        raise IsADirectoryError(f"Wallpaper path is not a file: {source_path}")
    if not source_path.is_file():
        raise InvalidWallpaperImageError(
            f"Wallpaper path is not a regular file: {source_path}"
        )

    resolved_path = source_path.resolve(strict=True)
    _validate_image(resolved_path)

    if sys.platform != "win32":
        raise WallpaperSettingError(
            "Setting the desktop background is supported only on Windows."
        )

    from getwinbg.wallpaper.windows import set_wallpaper

    try:
        set_wallpaper(resolved_path, wallpaper_style)
    except WallpaperSettingError:
        raise
    except OSError as error:
        raise WallpaperSettingError(
            "Windows could not configure or apply the desktop wallpaper."
        ) from error
