# Python API

The public API is available from the `getwinbg` package. The recommended
interface is the `Background` class.

## `Background`

```{eval-rst}
.. autoclass:: getwinbg.Background
   :members:
   :undoc-members:
```

Create an instance and read its `path` property. The property returns the
current background path as a string and validates that it refers to an
existing file:

```python
from getwinbg import Background

background = Background()
path = background.path
```

`Background.json()` returns formatted JSON. `Background.metadata` returns the
same details as a JSON-serializable dictionary, including the resolved path,
file naming and MIME information, size, SHA-256 digest, timestamps, and
available file-system attributes, plus an `image` object containing pixel
dimensions and a simplified aspect ratio when supported:

```python
json_text = background.json()
metadata = background.metadata
```

For example, `metadata["image"]` may be
`{"width": 1920, "height": 1080, "aspect_ratio": "16:9"}`. Unsupported,
corrupted, or unreadable image data sets these values to `None`; missing
background files continue to follow the normal metadata retrieval error
behavior.

### File and clipboard operations

The instance also provides methods to act on the current background:

| Method | Behavior |
| --- | --- |
| `reveal()` | Ask File Explorer to select the image file. |
| `open()` | Open the image with its default Windows application. |
| `copy()` | Copy the path as text to the Windows clipboard. |

Example:

```python
background.reveal()
background.open()
background.copy()
```

Each operation retrieves and validates the current path before acting. An
exception is raised if retrieval or the requested operation fails. `copy()`
copies the path text, not the image file.

### Set the desktop background

Setting a wallpaper is a separate operation from retrieving the active
background. `set_background()` accepts a local BMP, JPEG, or PNG file and
defaults to the `fill` positioning style:

```python
from getwinbg import WallpaperStyle, set_background

set_background("C:/Wallpapers/desktop.jpg")
set_background("C:/Wallpapers/desktop.png", style=WallpaperStyle.FIT)
```

`WallpaperStyle` is a string enum with `FILL`, `FIT`, `STRETCH`, `CENTER`,
`TILE`, and `SPAN` values. It is also available directly from `getwinbg`.
The image is opened and validated before the Windows setting is changed.
Missing files raise `FileNotFoundError`; directories raise
`IsADirectoryError`; invalid or unsupported image data and styles raise
`ValueError`; access and Windows API failures raise `OSError` subclasses.
This operation is Windows-only.

```{eval-rst}
.. autofunction:: getwinbg.set_background

.. autoclass:: getwinbg.WallpaperStyle
   :members:
```

### Export a copy

`Background.export()` copies the current background file into a directory
without modifying the original:

```python
result = background.export(
    "D:/Wallpapers",
    filename="Desktop.jpg",
    include_metadata=True,
    verify=True,
)
print(result.destination)
print(result.verified)
```

The destination directory is created when needed. The source name and
extension are preserved unless `filename` or `timestamp` is provided;
filenames are validated using Windows rules and files are not overwritten by
default. `overwrite` explicitly replaces an existing export, while
`skip_existing` returns a skipped result. These options cannot both be set,
and `filename` cannot be combined with `timestamp`.

`include_metadata` writes a UTF-8 JSON sidecar containing the exported file's
name, size, SHA-256, and the available image metadata. It does not include
the source's absolute path. `verify` streams SHA-256 checksums and raises an
exception if the staged copy does not match the source.

The returned `ExportResult` is also available as `getwinbg.ExportResult` and
contains `source`, `destination`, optional `metadata_path`, `size_bytes`,
optional `source_sha256` and `destination_sha256`, `verified` (`True`,
`False`, or `None` when verification was not requested or the copy was
skipped), and `skipped`. Invalid filenames and option combinations raise
`ValueError`; filesystem failures use the corresponding `OSError` subclasses.

```{eval-rst}
.. autoclass:: getwinbg.wallpaper.export.ExportResult
   :members:
```

## Deprecated compatibility API

`get_background()` remains available for compatibility and returns the
current background path as a string:

```python
from getwinbg import get_background

path = get_background()
```

This function is deprecated and is scheduled for removal in version 0.2.0.
Use `Background().path` instead.

## Exceptions

getwinbg-specific exceptions are available from the package root and inherit
from `GetWinBGError`. Exceptions representing familiar Python failures also
inherit from the corresponding built-in type, so existing handlers for
`OSError`, `ValueError`, `FileNotFoundError`, and `FileExistsError` continue
to work.

| Exception | Use |
| --- | --- |
| `BackgroundError` | Base class for current-background retrieval and action failures. |
| `BackgroundRetrievalError` | Windows could not provide a valid active background path. |
| `BackgroundActionError` | Revealing, opening, or copying the active background failed. |
| `WallpaperError` | Base class for wallpaper validation and setting failures. |
| `WallpaperSettingError` | Windows could not apply the wallpaper or its style. |
| `InvalidWallpaperImageError` | The selected file is not a valid supported wallpaper image. |
| `InvalidWallpaperStyleError` | The requested wallpaper style is invalid. |
| `WallpaperImageNotFoundError` | The selected wallpaper image does not exist. |
| `ExportError` | Base class for operational wallpaper export failures. |
| `ExportSourceNotFoundError` | The source file for export does not exist. |
| `ExportSourceChangedError` | The source changed while it was being copied. |
| `ExportVerificationError` | The exported file did not match the source checksum. |
| `ExportDestinationExistsError` | An export or metadata destination already exists. |
| `ExportValidationError` | Export options conflict or refer to the same file. |
| `InvalidExportFilenameError` | The export filename is invalid for Windows. |

```python
from getwinbg import ExportVerificationError, GetWinBGError

try:
    result = background.export("D:/Wallpapers", verify=True)
except ExportVerificationError:
    print("The exported file failed integrity verification.")
except GetWinBGError as error:
    print(f"Wallpaper operation failed: {error}")
```
