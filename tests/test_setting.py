import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import cast
from unittest.mock import MagicMock, Mock

import pytest
from PIL import Image

import getwinbg.wallpaper.setting as setting_module
import getwinbg.wallpaper.windows as wallpaper_module
from getwinbg import (
    InvalidWallpaperImageError,
    InvalidWallpaperStyleError,
    WallpaperError,
    WallpaperImageNotFoundError,
    WallpaperSettingError,
    WallpaperStyle,
    set_background,
)


class FakeRegistry(ModuleType):
    HKEY_CURRENT_USER: int
    KEY_QUERY_VALUE: int
    KEY_SET_VALUE: int
    REG_SZ: int
    OpenKey: Mock
    QueryValueEx: Mock
    SetValueEx: Mock
    DeleteValue: Mock

    def __init__(
        self,
        values: dict[str, tuple[str, int]],
        writes: list[tuple[str, object, int]],
    ) -> None:
        super().__init__("winreg")
        self.HKEY_CURRENT_USER = 0
        self.KEY_QUERY_VALUE = 1
        self.KEY_SET_VALUE = 2
        self.REG_SZ = 1
        self.OpenKey = Mock(return_value=MagicMock())
        self.QueryValueEx = Mock(side_effect=lambda _key, name: values[name])
        self.SetValueEx = Mock(
            side_effect=lambda _key, name, _reserved, kind, value: writes.append(
                (name, value, kind)
            )
        )
        self.DeleteValue = Mock()


@pytest.mark.parametrize(
    ("style", "wallpaper_style", "tile_wallpaper"),
    [
        (WallpaperStyle.FILL, "10", "0"),
        (WallpaperStyle.FIT, "6", "0"),
        (WallpaperStyle.STRETCH, "2", "0"),
        (WallpaperStyle.CENTER, "0", "0"),
        (WallpaperStyle.TILE, "0", "1"),
        (WallpaperStyle.SPAN, "22", "0"),
    ],
)
def test_windows_set_wallpaper_persists_style_and_applies_path(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    style: WallpaperStyle,
    wallpaper_style: str,
    tile_wallpaper: str,
) -> None:
    values = {"WallpaperStyle": ("old-style", 1), "TileWallpaper": ("0", 1)}
    writes: list[tuple[str, object, int]] = []
    monkeypatch.setitem(sys.modules, "winreg", FakeRegistry(values, writes))
    apply_path = Mock()
    monkeypatch.setattr(wallpaper_module, "_apply_wallpaper_path", apply_path)
    image_path = tmp_path / "wallpaper.png"

    wallpaper_module.set_wallpaper(image_path, style)

    assert writes == [
        ("WallpaperStyle", wallpaper_style, 1),
        ("TileWallpaper", tile_wallpaper, 1),
    ]
    apply_path.assert_called_once_with(image_path)


def test_windows_setting_failure_restores_previous_registry_values(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    values = {"WallpaperStyle": ("old-style", 1), "TileWallpaper": ("1", 1)}
    writes: list[tuple[str, object, int]] = []
    fake_registry = FakeRegistry(values, writes)
    monkeypatch.setitem(sys.modules, "winreg", fake_registry)
    monkeypatch.setattr(
        wallpaper_module,
        "_apply_wallpaper_path",
        Mock(side_effect=OSError("Windows API failed")),
    )

    with pytest.raises(WallpaperSettingError, match="Windows API failed"):
        wallpaper_module.set_wallpaper(tmp_path / "wallpaper.png", WallpaperStyle.FILL)

    assert writes[-2:] == [
        ("WallpaperStyle", "old-style", 1),
        ("TileWallpaper", "1", 1),
    ]


def test_system_parameters_info_persists_and_broadcasts_change(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    call = Mock(return_value=1)
    user32 = SimpleNamespace(SystemParametersInfoW=call)
    monkeypatch.setattr(
        wallpaper_module.ctypes, "WinDLL", lambda *_args, **_kwargs: user32
    )
    image_path = tmp_path / "wallpaper image.png"

    wallpaper_module._apply_wallpaper_path(image_path)

    call.assert_called_once()
    action, parameter, path, flags = call.call_args.args
    assert action == wallpaper_module._SPI_SETDESKWALLPAPER
    assert parameter == 0
    assert path.value == str(image_path)
    assert flags == (
        wallpaper_module._SPIF_UPDATEINIFILE | wallpaper_module._SPIF_SENDCHANGE
    )


def test_system_parameters_info_failure_raises_os_error(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    call = Mock(return_value=0)
    user32 = SimpleNamespace(SystemParametersInfoW=call)
    monkeypatch.setattr(
        wallpaper_module.ctypes, "WinDLL", lambda *_args, **_kwargs: user32
    )
    monkeypatch.setattr(wallpaper_module.ctypes, "get_last_error", lambda: 0)

    with pytest.raises(WallpaperSettingError, match="could not apply"):
        wallpaper_module._apply_wallpaper_path(tmp_path / "wallpaper.png")


@pytest.mark.parametrize(
    ("extension", "image_format"),
    [(".bmp", "BMP"), (".jpg", "JPEG"), (".png", "PNG")],
)
def test_set_background_validates_image_and_uses_default_style(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    extension: str,
    image_format: str,
) -> None:
    image_path = tmp_path / f"壁紙 space{extension}"
    Image.new("RGB", (4, 3)).save(image_path, format=image_format)
    set_wallpaper = Mock()
    monkeypatch.setattr(setting_module.sys, "platform", "win32")
    monkeypatch.setattr(wallpaper_module, "set_wallpaper", set_wallpaper)

    set_background(image_path)

    set_wallpaper.assert_called_once_with(image_path.resolve(), WallpaperStyle.FILL)


@pytest.mark.parametrize(
    ("path", "exception"),
    [
        ("missing.png", WallpaperImageNotFoundError),
        (".", IsADirectoryError),
    ],
)
def test_set_background_rejects_missing_or_directory_path(
    tmp_path: Path,
    path: str,
    exception: type[Exception],
) -> None:
    candidate = tmp_path / path if path != "." else tmp_path

    with pytest.raises(exception):
        set_background(candidate)


def test_set_background_rejects_corrupted_or_unsupported_images(
    tmp_path: Path,
) -> None:
    invalid_path = tmp_path / "invalid.jpg"
    invalid_path.write_bytes(b"not an image")

    with pytest.raises(InvalidWallpaperImageError, match="Invalid or unsupported"):
        set_background(invalid_path)


def test_set_background_rejects_unsupported_image_format(tmp_path: Path) -> None:
    image_path = tmp_path / "animated.gif"
    Image.new("RGB", (4, 3)).save(image_path, format="GIF")

    with pytest.raises(
        InvalidWallpaperImageError, match="Unsupported wallpaper format"
    ):
        set_background(image_path)


def test_set_background_rejects_invalid_style(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    image_path = tmp_path / "wallpaper.png"
    Image.new("RGB", (4, 3)).save(image_path)
    set_wallpaper = Mock()
    monkeypatch.setattr(wallpaper_module, "set_wallpaper", set_wallpaper)

    with pytest.raises(
        InvalidWallpaperStyleError, match="Invalid wallpaper style"
    ) as error:
        set_background(image_path, style=cast(WallpaperStyle, object()))
    assert isinstance(error.value, ValueError)
    assert isinstance(error.value, WallpaperError)
    set_wallpaper.assert_not_called()
