"""Safe export of a desktop background file."""

import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from getwinbg.exceptions import (
    ExportDestinationExistsError,
    ExportSourceChangedError,
    ExportSourceNotFoundError,
    ExportValidationError,
    ExportVerificationError,
    InvalidExportFilenameError,
)
from getwinbg.wallpaper.metadata import (
    _METADATA_SCHEMA_VERSION,
    _get_image_metadata,
)


@dataclass(frozen=True)
class ExportResult:
    """Details about an exported background file."""

    source: Path
    destination: Path
    metadata_path: Path | None
    size_bytes: int
    source_sha256: str | None
    destination_sha256: str | None
    verified: bool | None
    skipped: bool


def _validate_filename(filename: str) -> None:
    if (
        not filename
        or filename in {".", ".."}
        or any(character in filename for character in '<>:"/\\|?*')
        or any(ord(character) < 32 for character in filename)
        or filename.endswith((" ", "."))
    ):
        raise InvalidExportFilenameError(f"Invalid export filename: {filename!r}")

    device_name = filename.split(".", maxsplit=1)[0].rstrip(" .").upper()
    if device_name in {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} or re.fullmatch(
        r"(?:COM|LPT)(?:[1-9]|[¹²³])", device_name
    ):
        raise InvalidExportFilenameError(
            f"Invalid Windows reserved filename: {filename!r}"
        )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _source_fingerprint(file_stat: os.stat_result) -> tuple[int, int, int, int, int]:
    return (
        file_stat.st_dev,
        file_stat.st_ino,
        file_stat.st_size,
        file_stat.st_mtime_ns,
        file_stat.st_ctime_ns,
    )


def _file_identity(file_stat: os.stat_result) -> tuple[int, int]:
    return file_stat.st_dev, file_stat.st_ino


def _write_metadata(
    temporary_path: Path,
    *,
    filename: str,
    size_bytes: int,
    sha256: str,
    image_path: Path,
) -> None:
    document = {
        "schema_version": _METADATA_SCHEMA_VERSION,
        "file": {
            "name": filename,
            "size_bytes": size_bytes,
            "sha256": sha256,
        },
        "image": _get_image_metadata(image_path),
        "export": {"filename": filename},
    }
    with temporary_path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(document, file, indent=2, ensure_ascii=False)
        file.write("\n")
        file.flush()
        os.fsync(file.fileno())


def export_file(
    source: str | Path,
    destination: str | Path,
    *,
    filename: str | None = None,
    include_metadata: bool = False,
    verify: bool = False,
    overwrite: bool = False,
    skip_existing: bool = False,
    timestamp: bool = False,
) -> ExportResult:
    """Copy a background file safely into a destination directory."""
    if overwrite and skip_existing:
        raise ExportValidationError(
            "overwrite and skip_existing cannot both be enabled."
        )
    if filename is not None and timestamp:
        raise ExportValidationError("filename and timestamp cannot both be specified.")

    source_path = Path(source)
    if not source_path.exists() or not source_path.is_file():
        raise ExportSourceNotFoundError(
            f"Background source is not a regular file: {source_path}"
        )

    export_name = filename if filename is not None else source_path.name
    if timestamp:
        path = Path(export_name)
        export_name = (
            f"{path.stem}_{datetime.now().astimezone():%Y-%m-%d_%H-%M-%S}{path.suffix}"
        )
    _validate_filename(export_name)

    destination_dir = Path(destination)
    output_path = destination_dir / export_name
    source_resolved = source_path.resolve(strict=True)
    destination_resolved = output_path.resolve()
    if source_resolved == destination_resolved or (
        output_path.exists() and output_path.samefile(source_path)
    ):
        raise ExportValidationError("Source and destination refer to the same file.")

    sidecar_path = output_path.with_suffix(".json") if include_metadata else None
    if sidecar_path == output_path:
        raise ExportValidationError(
            "Metadata sidecar path conflicts with the export filename."
        )
    if sidecar_path is not None and (
        source_resolved == sidecar_path.resolve()
        or (sidecar_path.exists() and sidecar_path.samefile(source_path))
    ):
        raise ExportValidationError(
            "Metadata sidecar would overwrite the background source."
        )

    destination_dir.mkdir(parents=True, exist_ok=True)
    if not destination_dir.is_dir():
        raise NotADirectoryError(
            f"Export destination is not a directory: {destination_dir}"
        )

    if output_path.exists() and not output_path.is_file():
        raise IsADirectoryError(
            f"Export destination is not a regular file: {output_path}"
        )
    if (
        sidecar_path is not None
        and sidecar_path.exists()
        and not sidecar_path.is_file()
    ):
        raise IsADirectoryError(
            f"Metadata destination is not a regular file: {sidecar_path}"
        )
    if skip_existing and output_path.exists():
        return ExportResult(
            source=source_resolved,
            destination=output_path,
            metadata_path=None,
            size_bytes=output_path.stat().st_size,
            source_sha256=None,
            destination_sha256=None,
            verified=None,
            skipped=True,
        )
    if not overwrite and output_path.exists():
        raise ExportDestinationExistsError(
            f"Export destination already exists: {output_path}"
        )
    if not overwrite and sidecar_path is not None and sidecar_path.exists():
        raise ExportDestinationExistsError(
            f"Metadata destination already exists: {sidecar_path}"
        )

    image_fd, image_temp_name = tempfile.mkstemp(
        prefix=f".{output_path.name}.", suffix=".tmp", dir=destination_dir
    )
    image_temp = Path(image_temp_name)
    metadata_temp: Path | None = None
    image_committed = False
    metadata_committed = False
    old_image: Path | None = None
    old_metadata: Path | None = None

    try:
        source_digest = hashlib.sha256() if verify or include_metadata else None
        with os.fdopen(image_fd, "wb") as target, source_path.open("rb") as source_file:
            source_before = os.fstat(source_file.fileno())
            while chunk := source_file.read(1024 * 1024):
                target.write(chunk)
                if source_digest is not None:
                    source_digest.update(chunk)
            source_after = os.fstat(source_file.fileno())
            source_path_after = source_path.stat()
            if _source_fingerprint(source_before) != _source_fingerprint(
                source_after
            ) or _file_identity(source_after) != _file_identity(source_path_after):
                raise ExportSourceChangedError(
                    "Background source changed during export."
                )
            target.flush()
            os.fsync(target.fileno())

        source_sha256 = source_digest.hexdigest() if source_digest is not None else None
        destination_sha256 = _sha256(image_temp) if verify or include_metadata else None
        if verify and source_sha256 != destination_sha256:
            raise ExportVerificationError(
                "SHA-256 verification failed for the exported background."
            )

        size_bytes = image_temp.stat().st_size
        if include_metadata:
            if sidecar_path is None:
                raise RuntimeError("Metadata destination was not initialized.")
            metadata_fd, metadata_temp_name = tempfile.mkstemp(
                prefix=f".{sidecar_path.name}.", suffix=".tmp", dir=destination_dir
            )
            os.close(metadata_fd)
            metadata_temp = Path(metadata_temp_name)
            _write_metadata(
                metadata_temp,
                filename=output_path.name,
                size_bytes=size_bytes,
                sha256=destination_sha256 or _sha256(image_temp),
                image_path=image_temp,
            )

        if overwrite:
            if output_path.exists():
                backup_fd, backup_name = tempfile.mkstemp(
                    prefix=f".{output_path.name}.backup.", dir=destination_dir
                )
                os.close(backup_fd)
                backup_path = Path(backup_name)
                try:
                    output_path.replace(backup_path)
                except Exception:
                    backup_path.unlink(missing_ok=True)
                    raise
                old_image = backup_path
            if sidecar_path is not None and sidecar_path.exists():
                backup_fd, backup_name = tempfile.mkstemp(
                    prefix=f".{sidecar_path.name}.backup.", dir=destination_dir
                )
                os.close(backup_fd)
                backup_path = Path(backup_name)
                try:
                    sidecar_path.replace(backup_path)
                except Exception:
                    backup_path.unlink(missing_ok=True)
                    raise
                old_metadata = backup_path
            image_temp.replace(output_path)
            image_committed = True
            if sidecar_path is not None and metadata_temp is not None:
                metadata_temp.replace(sidecar_path)
                metadata_committed = True
        else:
            _install_without_overwrite(image_temp, output_path)
            image_committed = True
            if sidecar_path is not None and metadata_temp is not None:
                _install_without_overwrite(metadata_temp, sidecar_path)
                metadata_committed = True

    except Exception:
        if image_committed:
            output_path.unlink(missing_ok=True)
        if metadata_committed and sidecar_path is not None:
            sidecar_path.unlink(missing_ok=True)
        if old_image is not None and old_image.exists():
            old_image.replace(output_path)
        if (
            old_metadata is not None
            and old_metadata.exists()
            and sidecar_path is not None
        ):
            old_metadata.replace(sidecar_path)
        raise
    finally:
        image_temp.unlink(missing_ok=True)
        if metadata_temp is not None:
            metadata_temp.unlink(missing_ok=True)

    if old_image is not None:
        old_image.unlink(missing_ok=True)
    if old_metadata is not None:
        old_metadata.unlink(missing_ok=True)
    return ExportResult(
        source=source_resolved,
        destination=output_path,
        metadata_path=sidecar_path,
        size_bytes=size_bytes,
        source_sha256=source_sha256,
        destination_sha256=destination_sha256,
        verified=verify,
        skipped=False,
    )


def _install_without_overwrite(staged_path: Path, destination_path: Path) -> None:
    if os.name == "nt":
        staged_path.rename(destination_path)
    else:
        os.link(staged_path, destination_path)
