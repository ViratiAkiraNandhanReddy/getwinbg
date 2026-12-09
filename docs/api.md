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

## Deprecated compatibility API

`get_background()` remains available for compatibility and returns the
current background path as a string:

```python
from getwinbg import get_background

path = get_background()
```

This function is deprecated and is scheduled for removal in version 0.2.0.
Use `Background().path` instead.
