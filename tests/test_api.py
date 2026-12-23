import json
import warnings
from unittest.mock import Mock

import pytest

import getwinbg
import getwinbg.api as api
import getwinbg.wallpaper.setting as setting
from getwinbg.wallpaper.models import WallpaperStyle


def test_background_path_delegates_to_manager(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = Mock()
    manager.get_path.return_value = r"C:\wallpapers\desktop.jpg"
    monkeypatch.setattr(api, "_BackgroundManager", lambda: manager)

    background = api.Background()

    assert background.path == r"C:\wallpapers\desktop.jpg"
    manager.get_path.assert_called_once_with()


def test_background_metadata_and_json_include_image_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    metadata = {"image": {"width": 1920, "height": 1080, "aspect_ratio": "16:9"}}
    manager = Mock()
    manager.get_metadata.return_value = metadata
    monkeypatch.setattr(api, "_BackgroundManager", lambda: manager)
    background = api.Background()

    assert background.metadata == metadata
    assert json.loads(background.json()) == metadata


@pytest.mark.parametrize("action", ["reveal", "open", "copy"])
def test_background_actions_delegate_to_manager(
    monkeypatch: pytest.MonkeyPatch, action: str
) -> None:
    manager = Mock()
    monkeypatch.setattr(api, "_BackgroundManager", lambda: manager)

    getattr(api.Background(), action)()

    getattr(manager, action).assert_called_once_with()


def test_get_background_returns_path_without_warning(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    background = Mock()
    background.path = r"C:\wallpapers\desktop.jpg"
    monkeypatch.setattr(api, "Background", lambda: background)

    with warnings.catch_warnings(record=True) as caught_warnings:
        warnings.simplefilter("always")
        assert api.get_background() == r"C:\wallpapers\desktop.jpg"
    assert caught_warnings == []


def test_public_package_exports_supported_api() -> None:
    assert getwinbg.__all__ == [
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
    assert getwinbg.Background is api.Background
    assert getwinbg.WallpaperStyle is WallpaperStyle
    assert getwinbg.get_background is api.get_background
    assert getwinbg.set_background is setting.set_background
