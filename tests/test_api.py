from unittest.mock import Mock

import pytest

import getwinbg
import getwinbg.api as api


def test_background_path_delegates_to_manager(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = Mock()
    manager.get_path.return_value = r"C:\wallpapers\desktop.jpg"
    monkeypatch.setattr(api, "_BackgroundManager", lambda: manager)

    background = api.Background()

    assert background.path == r"C:\wallpapers\desktop.jpg"
    manager.get_path.assert_called_once_with()


@pytest.mark.parametrize("action", ["reveal", "open", "copy"])
def test_background_actions_delegate_to_manager(
    monkeypatch: pytest.MonkeyPatch, action: str
) -> None:
    manager = Mock()
    monkeypatch.setattr(api, "_BackgroundManager", lambda: manager)

    getattr(api.Background(), action)()

    getattr(manager, action).assert_called_once_with()


def test_get_background_warns_and_returns_path(monkeypatch: pytest.MonkeyPatch) -> None:
    background = Mock()
    background.path = r"C:\wallpapers\desktop.jpg"
    monkeypatch.setattr(api, "Background", lambda: background)

    with pytest.warns(DeprecationWarning, match=r"get_background\(\) is deprecated"):
        assert api.get_background() == r"C:\wallpapers\desktop.jpg"


def test_public_package_exports_supported_api() -> None:
    assert getwinbg.__all__ == ["Background", "get_background"]
    assert getwinbg.Background is api.Background
    assert getwinbg.get_background is api.get_background
