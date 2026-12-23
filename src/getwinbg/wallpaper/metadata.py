"""Metadata extraction for desktop background files."""

import hashlib
import math
import mimetypes
import os
import stat
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from PIL import Image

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


def get_file_metadata(source_path: Path) -> dict[str, object]:
    """Return JSON-serializable metadata for a background file."""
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
