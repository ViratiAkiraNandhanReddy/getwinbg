"""Windows desktop background retrieval."""

import ctypes
import hashlib
import math
import mimetypes
import os
import stat
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from PIL import Image

_SPI_GET_DESKTOP_WALLPAPER: Final[int] = 0x0073
_BUFFER_SIZE: Final[int] = 512
_METADATA_SCHEMA_VERSION: Final[int] = 1

_FILE_ATTRIBUTES: dict[int, str] = {
    0x0001: "read_only",
    0x0002: "hidden",
    0x0004: "system",
    0x0010: "directory",
    0x0020: "archive",
    0x0040: "device",
    0x0080: "normal",
    0x0100: "temporary",
    0x0200: "sparse_file",
    0x0400: "reparse_point",
    0x0800: "compressed",
    0x1000: "offline",
    0x2000: "not_content_indexed",
    0x4000: "encrypted",
}


def _get_image_metadata(path: Path) -> dict[str, int | str | None]:
    try:
        with Image.open(path) as image_file:
            width, height = image_file.size
            if width <= 0 or height <= 0:
                raise ValueError("Invalid image dimensions.")
            image_file.verify()
    except (
        EOFError,
        Image.DecompressionBombError,
        OSError,
        SyntaxError,
        ValueError,
    ):
        return {"width": None, "height": None, "aspect_ratio": None}

    divisor = math.gcd(width, height)
    return {
        "width": width,
        "height": height,
        "aspect_ratio": f"{width // divisor}:{height // divisor}",
    }


class _BackgroundManager:
    """Retrieve the current Windows desktop background."""

    def get_path(self) -> str:
        """Return the current desktop background path."""

        path = self._normalize_path(self._fetch_path())

        if not self._validate_path(path):
            raise Exception(f"Invalid background path: {path}")

        return path

    def get_metadata(self) -> dict[str, object]:
        """Return JSON-serializable metadata for the current background file."""

        source_path = Path(self.get_path())
        path = source_path.resolve()
        mime_type, mime_encoding = mimetypes.guess_type(path.name)
        with path.open("rb") as file:
            sha256 = hashlib.file_digest(file, "sha256").hexdigest()

        file_stat = path.stat()
        attributes_value = getattr(file_stat, "st_file_attributes", None)
        attributes = (
            {
                "raw": attributes_value,
                **{
                    name: bool(attributes_value & flag)
                    for flag, name in _FILE_ATTRIBUTES.items()
                },
            }
            if attributes_value is not None
            else None
        )

        return {
            "schema_version": _METADATA_SCHEMA_VERSION,
            "path": str(path),
            "name": path.name,
            "stem": path.stem,
            "suffix": path.suffix,
            "suffixes": path.suffixes,
            "parent": str(path.parent),
            "uri": path.as_uri(),
            "mime_type": mime_type,
            "mime_encoding": mime_encoding,
            "size_bytes": file_stat.st_size,
            "sha256": sha256,
            "image": _get_image_metadata(path),
            "timestamps": {
                name: {
                    "unix": timestamp,
                    "utc": datetime.fromtimestamp(
                        timestamp,
                        tz=UTC,
                    ).isoformat(),
                }
                for name, timestamp in (
                    ("created", file_stat.st_birthtime),
                    ("modified", file_stat.st_mtime),
                    ("accessed", file_stat.st_atime),
                )
            },
            "file_system": {
                "device": file_stat.st_dev,
                "inode": file_stat.st_ino,
                "hard_links": file_stat.st_nlink,
                "mode": stat.filemode(file_stat.st_mode),
                "mode_octal": oct(file_stat.st_mode),
                "is_file": stat.S_ISREG(file_stat.st_mode),
                "is_symlink": source_path.is_symlink(),
                "is_readable": os.access(path, os.R_OK),
                "is_writable": os.access(path, os.W_OK),
                "attributes": attributes,
            },
        }

    def _fetch_path(self) -> str:
        """Retrieve the raw background path from Windows."""

        buffer = ctypes.create_unicode_buffer(_BUFFER_SIZE)

        success = ctypes.windll.user32.SystemParametersInfoW(
            _SPI_GET_DESKTOP_WALLPAPER,
            len(buffer),
            buffer,
            0,
        )

        if not success:
            raise Exception("Failed to retrieve the current desktop background.")

        path: str = buffer.value  # type: ignore

        if not path:
            raise Exception("No desktop background is currently set.")

        return path

    @staticmethod
    def _normalize_path(path: str) -> str:
        """Normalize a background path."""

        path = path.strip()

        if not path:
            return ""

        return str(Path(path).expanduser())

    @staticmethod
    def _validate_path(path: str) -> bool:
        """Validate that a background path exists and is a file."""

        if not path:
            return False

        background_path = Path(path)

        return background_path.exists() and background_path.is_file()

    def reveal(self) -> None:
        """Ask File Explorer to reveal the background file."""

        path = self.get_path()

        try:
            subprocess.run(
                ["explorer", "/select,", path],
                check=False,
            )
        except Exception as error:
            raise Exception(
                "Failed to reveal the current desktop background in File Explorer."
            ) from error

    def open(self) -> None:
        """Open the background file with its default application."""

        path = self.get_path()

        try:
            os.startfile(path)
        except Exception as error:
            raise Exception(f"Could not open the desktop background: {path}") from error

    def copy(self) -> None:
        """Copy the desktop background path to the Windows clipboard."""

        path = self.get_path()

        try:
            subprocess.run(
                ["clip"],
                input=str(path),
                text=True,
                check=True,
            )
        except Exception as error:
            raise Exception(
                "Failed to copy the current desktop background path to the clipboard."
            ) from error
