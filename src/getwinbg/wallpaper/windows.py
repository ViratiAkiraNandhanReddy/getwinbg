"""Windows desktop wallpaper operations."""

import ctypes
from contextlib import suppress
from ctypes import wintypes
from pathlib import Path
from typing import Final

from getwinbg.exceptions import WallpaperSettingError
from getwinbg.wallpaper.models import WallpaperStyle

_SPI_SETDESKWALLPAPER: Final[int] = 0x0014
_SPIF_UPDATEINIFILE: Final[int] = 0x0001
_SPIF_SENDCHANGE: Final[int] = 0x0002
_DESKTOP_KEY: Final[str] = r"Control Panel\Desktop"
_WALLPAPER_STYLE: Final[dict[WallpaperStyle, str]] = {
    WallpaperStyle.CENTER: "0",
    WallpaperStyle.STRETCH: "2",
    WallpaperStyle.FIT: "6",
    WallpaperStyle.FILL: "10",
    WallpaperStyle.TILE: "0",
    WallpaperStyle.SPAN: "22",
}


def _apply_wallpaper_path(path: Path) -> None:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    system_parameters_info = user32.SystemParametersInfoW
    system_parameters_info.argtypes = [
        wintypes.UINT,
        wintypes.UINT,
        wintypes.LPCVOID,
        wintypes.UINT,
    ]
    system_parameters_info.restype = wintypes.BOOL
    succeeded = system_parameters_info(
        _SPI_SETDESKWALLPAPER,
        0,
        ctypes.c_wchar_p(str(path)),
        _SPIF_UPDATEINIFILE | _SPIF_SENDCHANGE,
    )
    if not succeeded:
        error_code = ctypes.get_last_error()
        if error_code:
            error = ctypes.WinError(error_code)
            raise WallpaperSettingError(str(error)) from error
        raise WallpaperSettingError("Windows could not apply the desktop wallpaper.")


def set_wallpaper(path: Path, style: WallpaperStyle) -> None:
    """Apply a wallpaper path and its positioning style using Windows APIs."""
    import winreg

    try:
        registry_key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            _DESKTOP_KEY,
            0,
            winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE,
        )
    except OSError as error:
        raise WallpaperSettingError(
            "Could not open the Windows wallpaper settings."
        ) from error

    with registry_key as key:
        previous_values: dict[str, tuple[str, int] | None] = {}
        for name in ("WallpaperStyle", "TileWallpaper"):
            try:
                previous_values[name] = winreg.QueryValueEx(key, name)
            except FileNotFoundError:
                previous_values[name] = None
            except OSError as error:
                raise WallpaperSettingError(
                    f"Could not read the previous {name} wallpaper setting."
                ) from error

        try:
            winreg.SetValueEx(
                key, "WallpaperStyle", 0, winreg.REG_SZ, _WALLPAPER_STYLE[style]
            )
            winreg.SetValueEx(
                key,
                "TileWallpaper",
                0,
                winreg.REG_SZ,
                "1" if style is WallpaperStyle.TILE else "0",
            )
            _apply_wallpaper_path(path)
        except BaseException as update_error:
            restore_error: OSError | None = None
            for name, previous in previous_values.items():
                try:
                    if previous is None:
                        with suppress(FileNotFoundError):
                            winreg.DeleteValue(key, name)
                    else:
                        winreg.SetValueEx(key, name, 0, previous[1], previous[0])
                except OSError as restore_exception:
                    restore_error = restore_error or restore_exception
            if restore_error is not None:
                raise WallpaperSettingError(
                    "Wallpaper update failed and the previous style settings "
                    "could not be restored."
                ) from restore_error
            if isinstance(update_error, OSError) and not isinstance(
                update_error, WallpaperSettingError
            ):
                raise WallpaperSettingError(str(update_error)) from update_error
            raise
