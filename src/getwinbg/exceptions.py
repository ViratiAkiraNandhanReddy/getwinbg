"""Public exceptions raised by getwinbg."""


class GetWinBGError(Exception):
    """Base class for getwinbg-specific errors."""


class BackgroundError(GetWinBGError):
    """Base class for desktop background errors."""


class BackgroundRetrievalError(BackgroundError, OSError):
    """The current desktop background could not be retrieved."""


class BackgroundActionError(BackgroundError, OSError):
    """An operation on the current desktop background failed."""


class WallpaperError(GetWinBGError):
    """Base class for desktop wallpaper errors."""


class WallpaperSettingError(WallpaperError, OSError):
    """The desktop wallpaper could not be applied or configured."""


class InvalidWallpaperImageError(WallpaperError, ValueError):
    """The provided file is not a supported, valid wallpaper image."""


class InvalidWallpaperStyleError(WallpaperError, ValueError):
    """The requested wallpaper style is invalid."""


class WallpaperImageNotFoundError(WallpaperError, FileNotFoundError):
    """The wallpaper image file does not exist."""


class ExportError(GetWinBGError):
    """Base class for wallpaper export errors."""


class ExportSourceNotFoundError(ExportError, FileNotFoundError):
    """The source wallpaper file does not exist."""


class ExportValidationError(ExportError, ValueError):
    """The export configuration is invalid."""


class InvalidExportFilenameError(ExportValidationError):
    """The export filename is invalid for Windows."""


class ExportDestinationExistsError(ExportError, FileExistsError):
    """An export destination already exists and cannot be replaced."""


class ExportSourceChangedError(ExportError, OSError):
    """The source wallpaper changed while it was being exported."""


class ExportVerificationError(ExportError, OSError):
    """The exported wallpaper did not match its source checksum."""
