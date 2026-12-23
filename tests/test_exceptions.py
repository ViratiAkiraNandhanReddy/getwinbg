import pytest

from getwinbg.exceptions import (
    ExportDestinationExistsError,
    ExportError,
    ExportSourceChangedError,
    ExportValidationError,
    ExportVerificationError,
    GetWinBGError,
    InvalidExportFilenameError,
    InvalidWallpaperImageError,
    InvalidWallpaperStyleError,
    WallpaperError,
    WallpaperSettingError,
)


@pytest.mark.parametrize(
    ("error_type", "builtin_type", "domain_type"),
    [
        (WallpaperSettingError, OSError, WallpaperError),
        (InvalidWallpaperImageError, ValueError, WallpaperError),
        (InvalidWallpaperStyleError, ValueError, WallpaperError),
        (ExportSourceChangedError, OSError, ExportError),
        (ExportVerificationError, OSError, ExportError),
        (ExportValidationError, ValueError, ExportError),
        (InvalidExportFilenameError, ValueError, ExportError),
        (ExportDestinationExistsError, FileExistsError, ExportError),
    ],
)
def test_domain_exceptions_preserve_builtin_and_domain_types(
    error_type: type[Exception],
    builtin_type: type[Exception],
    domain_type: type[Exception],
) -> None:
    error = error_type("operation failed")

    assert isinstance(error, builtin_type)
    assert isinstance(error, domain_type)
    assert isinstance(error, GetWinBGError)
