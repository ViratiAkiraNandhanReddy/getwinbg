from getwinbg.api import Background, get_background
from getwinbg.exceptions import (
    BackgroundActionError,
    BackgroundError,
    BackgroundRetrievalError,
    ExportDestinationExistsError,
    ExportError,
    ExportSourceChangedError,
    ExportSourceNotFoundError,
    ExportValidationError,
    ExportVerificationError,
    GetWinBGError,
    InvalidExportFilenameError,
    InvalidWallpaperImageError,
    InvalidWallpaperStyleError,
    WallpaperError,
    WallpaperImageNotFoundError,
    WallpaperSettingError,
)
from getwinbg.wallpaper.export import ExportResult
from getwinbg.wallpaper.models import WallpaperStyle
from getwinbg.wallpaper.setting import set_background

__all__ = [
    "Background",
    "BackgroundActionError",
    "BackgroundError",
    "BackgroundRetrievalError",
    "ExportDestinationExistsError",
    "ExportError",
    "ExportResult",
    "ExportSourceChangedError",
    "ExportSourceNotFoundError",
    "ExportValidationError",
    "ExportVerificationError",
    "GetWinBGError",
    "InvalidExportFilenameError",
    "InvalidWallpaperImageError",
    "InvalidWallpaperStyleError",
    "WallpaperError",
    "WallpaperImageNotFoundError",
    "WallpaperSettingError",
    "WallpaperStyle",
    "get_background",
    "set_background",
]
