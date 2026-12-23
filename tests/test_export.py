import hashlib
import json
import os
import re
from pathlib import Path
from unittest.mock import Mock

import pytest
from PIL import Image

import getwinbg.api as api
import getwinbg.wallpaper.export as export_module
from getwinbg.exceptions import (
    ExportDestinationExistsError,
    ExportError,
    ExportSourceChangedError,
    ExportSourceNotFoundError,
    ExportValidationError,
    ExportVerificationError,
    GetWinBGError,
    InvalidExportFilenameError,
)
from getwinbg.wallpaper.export import ExportResult, export_file


def test_export_creates_destination_and_preserves_source(
    tmp_path: Path,
) -> None:
    source = tmp_path / "source.data"
    source.write_bytes(b"wallpaper contents")
    destination_dir = tmp_path / "new" / "wallpapers"

    result = export_file(source, destination_dir)

    assert result.destination.read_bytes() == source.read_bytes()
    assert result.destination.name == source.name
    assert source.read_bytes() == b"wallpaper contents"
    assert result.verified is False
    assert result.source_sha256 is None


def test_export_missing_source_raises_domain_exception(tmp_path: Path) -> None:
    with pytest.raises(ExportSourceNotFoundError):
        export_file(tmp_path / "missing.jpg", tmp_path / "exports")


def test_export_custom_filename_and_timestamp(tmp_path: Path) -> None:
    source = tmp_path / "wallpaper.jpg"
    source.write_bytes(b"image")

    custom = export_file(source, tmp_path / "custom", filename="Renamed.webp")
    timed = export_file(source, tmp_path / "timed", timestamp=True)

    assert custom.destination.name == "Renamed.webp"
    assert re.fullmatch(
        r"wallpaper_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}\.jpg", timed.destination.name
    )


@pytest.mark.parametrize(
    "filename",
    [
        "",
        ".",
        "..",
        "../wallpaper.jpg",
        "bad:name.jpg",
        "CON.txt",
        "COM¹.log",
        "name. ",
    ],
)
def test_export_rejects_invalid_windows_filenames(
    tmp_path: Path, filename: str
) -> None:
    source = tmp_path / "wallpaper.jpg"
    source.write_bytes(b"image")

    with pytest.raises(InvalidExportFilenameError, match="filename") as error:
        export_file(source, tmp_path / "exports", filename=filename)
    assert isinstance(error.value, ValueError)
    assert isinstance(error.value, ExportError)


def test_export_collision_overwrite_and_skip_existing(tmp_path: Path) -> None:
    source = tmp_path / "wallpaper.jpg"
    source.write_bytes(b"new")
    destination = tmp_path / "exports"
    destination.mkdir()
    existing = destination / source.name
    existing.write_bytes(b"old")

    with pytest.raises(ExportDestinationExistsError):
        export_file(source, destination)

    skipped = export_file(
        source, destination, skip_existing=True, include_metadata=True
    )
    assert skipped.skipped
    assert skipped.metadata_path is None
    assert existing.read_bytes() == b"old"

    replaced = export_file(source, destination, overwrite=True)
    assert not replaced.skipped
    assert existing.read_bytes() == b"new"


def test_export_rejects_source_as_destination(tmp_path: Path) -> None:
    source = tmp_path / "wallpaper.jpg"
    source.write_bytes(b"image")

    with pytest.raises(ExportValidationError, match="same file"):
        export_file(source, tmp_path, filename=source.name)


def test_export_rejects_source_changes_during_copy(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    source = tmp_path / "wallpaper.jpg"
    source.write_bytes(b"wallpaper")
    destination = tmp_path / "exports"
    original_fstat = os.fstat
    calls = 0

    def changed_fstat(file_descriptor: int) -> os.stat_result:
        nonlocal calls
        file_stat = original_fstat(file_descriptor)
        calls += 1
        if calls == 2:
            values = list(file_stat)
            values[6] += 1
            return os.stat_result(values)
        return file_stat

    monkeypatch.setattr(export_module.os, "fstat", changed_fstat)

    with pytest.raises(ExportSourceChangedError, match="source changed"):
        export_file(source, destination, verify=True)

    assert source.read_bytes() == b"wallpaper"
    assert list(destination.iterdir()) == []


def test_export_verification_mismatch_raises_domain_exception(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    source = tmp_path / "wallpaper.jpg"
    source.write_bytes(b"wallpaper")
    destination = tmp_path / "exports"
    monkeypatch.setattr(export_module, "_sha256", lambda _path: "mismatch")

    with pytest.raises(ExportVerificationError) as error:
        export_file(source, destination, verify=True)

    assert isinstance(error.value, GetWinBGError)
    assert isinstance(error.value, OSError)
    assert isinstance(error.value, ExportError)
    assert list(destination.iterdir()) == []


def test_export_metadata_cannot_replace_the_source(tmp_path: Path) -> None:
    source = tmp_path / "wallpaper.json"
    source.write_bytes(b"source")

    with pytest.raises(ExportValidationError, match="sidecar would overwrite"):
        export_file(
            source,
            tmp_path,
            filename="wallpaper.jpg",
            include_metadata=True,
            overwrite=True,
        )

    assert source.read_bytes() == b"source"


def test_export_metadata_is_utf8_and_does_not_expose_source_path(
    tmp_path: Path,
) -> None:
    source = tmp_path / "wallpaper.jpg"
    Image.new("RGB", (10, 20)).save(source, format="PNG")

    result = export_file(
        source,
        tmp_path / "exports",
        filename="壁紙.jpg",
        include_metadata=True,
        verify=True,
    )

    assert result.metadata_path is not None
    content = result.metadata_path.read_text(encoding="utf-8")
    document = json.loads(content)
    assert document["file"]["name"] == "壁紙.jpg"
    assert (
        document["file"]["sha256"]
        == hashlib.sha256(result.destination.read_bytes()).hexdigest()
    )
    assert document["image"] == {
        "width": 10,
        "height": 20,
        "aspect_ratio": "1:2",
    }
    assert str(source) not in content
    assert result.source_sha256 == result.destination_sha256
    assert result.verified is True


def test_export_metadata_collision_leaves_image_untouched(tmp_path: Path) -> None:
    source = tmp_path / "wallpaper.jpg"
    source.write_bytes(b"new")
    destination = tmp_path / "exports"
    destination.mkdir()
    sidecar = destination / "wallpaper.json"
    sidecar.write_text("existing", encoding="utf-8")

    with pytest.raises(ExportDestinationExistsError, match="Metadata"):
        export_file(source, destination, include_metadata=True)

    assert not (destination / source.name).exists()
    assert sidecar.read_text(encoding="utf-8") == "existing"


def test_export_failure_preserves_existing_image_and_metadata(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    source = tmp_path / "source.jpg"
    source.write_bytes(b"new")
    destination = tmp_path / "exports"
    destination.mkdir()
    image = destination / "source.jpg"
    sidecar = destination / "source.json"
    image.write_bytes(b"old image")
    sidecar.write_bytes(b"old metadata")

    def fail_metadata(*_args: object, **_kwargs: object) -> None:
        raise OSError("metadata write failed")

    monkeypatch.setattr(export_module, "_write_metadata", fail_metadata)

    with pytest.raises(OSError, match="metadata write failed"):
        export_file(
            source,
            destination,
            include_metadata=True,
            overwrite=True,
        )

    assert image.read_bytes() == b"old image"
    assert sidecar.read_bytes() == b"old metadata"


def test_export_restores_existing_files_if_sidecar_commit_fails(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    source = tmp_path / "source.jpg"
    source.write_bytes(b"new image")
    destination = tmp_path / "exports"
    destination.mkdir()
    image = destination / "source.jpg"
    sidecar = destination / "source.json"
    image.write_bytes(b"old image")
    sidecar.write_bytes(b"old metadata")
    original_replace = Path.replace

    def fail_metadata_commit(self: Path, target: str | Path) -> Path:
        target_path = Path(target)
        if (
            target_path == sidecar
            and self.name.startswith(".source.json.")
            and ".backup." not in self.name
        ):
            raise OSError("metadata commit failed")
        return original_replace(self, target_path)

    monkeypatch.setattr(Path, "replace", fail_metadata_commit)

    with pytest.raises(OSError, match="metadata commit failed"):
        export_file(
            source,
            destination,
            include_metadata=True,
            overwrite=True,
        )

    assert image.read_bytes() == b"old image"
    assert sidecar.read_bytes() == b"old metadata"


def test_background_export_delegates_to_export_implementation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    manager = Mock()
    manager.get_path.return_value = str(tmp_path / "wallpaper.jpg")
    manager.get_metadata.return_value = {
        "schema_version": 1,
        "image": {"width": 2, "height": 1},
    }
    source = Path(manager.get_path.return_value)
    source.write_bytes(b"image")
    monkeypatch.setattr(api, "_BackgroundManager", lambda: manager)

    result = api.Background().export(
        tmp_path / "exports", include_metadata=True, verify=True
    )

    assert isinstance(result, ExportResult)
    assert result.destination.read_bytes() == b"image"
    manager.get_path.assert_called_once_with()
    manager.get_metadata.assert_not_called()
