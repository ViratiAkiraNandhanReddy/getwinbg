import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest
from PIL import Image

import getwinbg.wallpaper.metadata as metadata_module
import getwinbg.wallpaper.retrieval as background_module
from getwinbg.exceptions import BackgroundActionError, BackgroundRetrievalError
from getwinbg.wallpaper.retrieval import _BackgroundManager


def _set_system_parameters_info(
    monkeypatch: pytest.MonkeyPatch, function: Mock
) -> None:
    user32 = SimpleNamespace(SystemParametersInfoW=function)
    monkeypatch.setattr(
        background_module.ctypes,
        "windll",
        SimpleNamespace(user32=user32),
        raising=False,
    )


def test_fetch_path_reads_windows_wallpaper(monkeypatch: pytest.MonkeyPatch) -> None:
    def retrieve(_action: int, size: int, buffer: Any, _flags: int) -> int:
        assert size == background_module._BUFFER_SIZE
        buffer.value = r"C:\wallpapers\desktop.jpg"
        return 1

    function = Mock(side_effect=retrieve)
    _set_system_parameters_info(monkeypatch, function)

    assert _BackgroundManager()._fetch_path() == r"C:\wallpapers\desktop.jpg"
    function.assert_called_once()


def test_fetch_path_raises_when_windows_call_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_system_parameters_info(monkeypatch, Mock(return_value=0))

    with pytest.raises(BackgroundRetrievalError, match="Failed to retrieve"):
        _BackgroundManager()._fetch_path()


def test_fetch_path_raises_when_no_wallpaper_is_set(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_system_parameters_info(monkeypatch, Mock(return_value=1))

    with pytest.raises(BackgroundRetrievalError, match="No desktop background"):
        _BackgroundManager()._fetch_path()


def test_normalize_path_trims_whitespace_and_expands_home() -> None:
    assert _BackgroundManager._normalize_path("  ~/wallpaper.jpg  ") == str(
        Path.home() / "wallpaper.jpg"
    )
    assert _BackgroundManager._normalize_path("   ") == ""


def test_validate_path_requires_an_existing_file(tmp_path: Path) -> None:
    file_path = tmp_path / "wallpaper.jpg"
    file_path.touch()
    directory_path = tmp_path / "folder"
    directory_path.mkdir()

    assert _BackgroundManager._validate_path(str(file_path))
    assert not _BackgroundManager._validate_path(str(directory_path))
    assert not _BackgroundManager._validate_path(str(tmp_path / "missing.jpg"))
    assert not _BackgroundManager._validate_path("")


@pytest.mark.parametrize(
    ("dimensions", "aspect_ratio"),
    [
        ((1920, 1080), "16:9"),
        ((1080, 1920), "9:16"),
        ((1080, 1080), "1:1"),
        ((1280, 1024), "5:4"),
    ],
)
def test_get_metadata_includes_image_dimensions_and_ratio(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    dimensions: tuple[int, int],
    aspect_ratio: str,
) -> None:
    image_path = tmp_path / "wallpaper.data"
    Image.new("RGB", dimensions).save(image_path, format="PNG")
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: str(image_path))

    metadata = manager.get_metadata()

    assert metadata["image"] == {
        "width": dimensions[0],
        "height": dimensions[1],
        "aspect_ratio": aspect_ratio,
    }
    assert metadata["path"] == str(image_path.resolve())
    assert metadata["size_bytes"] == image_path.stat().st_size
    assert isinstance(metadata["sha256"], str)


def test_get_metadata_keeps_other_fields_when_image_is_invalid(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    image_path = tmp_path / "wallpaper.png"
    image_path.write_bytes(b"not an image")
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: str(image_path))

    metadata = manager.get_metadata()

    assert metadata["image"] == {
        "width": None,
        "height": None,
        "aspect_ratio": None,
    }
    assert metadata["path"] == str(image_path.resolve())
    assert isinstance(metadata["sha256"], str)


def test_get_metadata_keeps_other_fields_when_image_is_corrupted(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    image_path = tmp_path / "wallpaper.png"
    Image.new("RGB", (10, 10)).save(image_path)
    image_path.write_bytes(image_path.read_bytes()[:-12])
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: str(image_path))

    metadata = manager.get_metadata()

    assert metadata["image"] == {
        "width": None,
        "height": None,
        "aspect_ratio": None,
    }
    assert metadata["path"] == str(image_path.resolve())
    assert isinstance(metadata["sha256"], str)


def test_get_metadata_keeps_other_fields_when_image_cannot_be_read(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    image_path = tmp_path / "wallpaper.png"
    Image.new("RGB", (10, 10)).save(image_path)
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: str(image_path))
    monkeypatch.setattr(
        metadata_module.Image,
        "open",
        Mock(side_effect=PermissionError("access denied")),
    )

    metadata = manager.get_metadata()

    assert metadata["image"] == {
        "width": None,
        "height": None,
        "aspect_ratio": None,
    }
    assert metadata["path"] == str(image_path.resolve())
    assert isinstance(metadata["sha256"], str)


def test_get_metadata_preserves_missing_file_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    missing_path = tmp_path / "missing.png"
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: str(missing_path))

    with pytest.raises(FileNotFoundError):
        manager.get_metadata()


def test_get_path_normalizes_and_validates_retrieved_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    file_path = tmp_path / "wallpaper.jpg"
    file_path.touch()
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "_fetch_path", lambda: f"  {file_path}  ")

    assert manager.get_path() == str(file_path)


def test_get_path_rejects_invalid_retrieved_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "_fetch_path", lambda: "")

    with pytest.raises(BackgroundRetrievalError, match="Invalid background path"):
        manager.get_path()


def test_reveal_runs_explorer_for_current_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: r"C:\wallpapers\desktop.jpg")
    run = Mock()
    monkeypatch.setattr(background_module.subprocess, "run", run)

    manager.reveal()

    run.assert_called_once_with(
        ["explorer", "/select,", r"C:\wallpapers\desktop.jpg"],
        check=False,
    )


def test_reveal_wraps_process_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: r"C:\wallpapers\desktop.jpg")
    monkeypatch.setattr(
        background_module.subprocess,
        "run",
        Mock(side_effect=OSError("explorer unavailable")),
    )

    with pytest.raises(BackgroundActionError, match="Failed to reveal") as error:
        manager.reveal()

    assert isinstance(error.value.__cause__, OSError)


def test_open_uses_default_application(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: r"C:\wallpapers\desktop.jpg")
    startfile = Mock()
    monkeypatch.setattr(background_module.os, "startfile", startfile, raising=False)

    manager.open()

    startfile.assert_called_once_with(r"C:\wallpapers\desktop.jpg")


def test_open_wraps_os_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: r"C:\wallpapers\desktop.jpg")
    monkeypatch.setattr(
        background_module.os,
        "startfile",
        Mock(side_effect=OSError("no application")),
        raising=False,
    )

    with pytest.raises(
        BackgroundActionError, match=r"Could not open.*desktop.jpg"
    ) as error:
        manager.open()

    assert isinstance(error.value.__cause__, OSError)


def test_copy_sends_path_to_clipboard(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: r"C:\wallpapers\desktop.jpg")
    run = Mock()
    monkeypatch.setattr(background_module.subprocess, "run", run)

    manager.copy()

    run.assert_called_once_with(
        ["clip"],
        input=r"C:\wallpapers\desktop.jpg",
        text=True,
        check=True,
    )


def test_copy_wraps_clipboard_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _BackgroundManager()
    monkeypatch.setattr(manager, "get_path", lambda: r"C:\wallpapers\desktop.jpg")
    monkeypatch.setattr(
        background_module.subprocess,
        "run",
        Mock(side_effect=subprocess.CalledProcessError(1, ["clip"])),
    )

    with pytest.raises(BackgroundActionError, match="Failed to copy") as error:
        manager.copy()

    assert isinstance(error.value.__cause__, subprocess.CalledProcessError)
