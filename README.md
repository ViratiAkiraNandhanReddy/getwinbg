# getwinbg

Retrieve the current Windows desktop background from Python or the command
line.

`getwinbg` is a lightweight, typed Windows utility that retrieves and exports
the current desktop background, or sets a new one from a validated local
image. It can also reveal or open the active wallpaper, or copy its path to
the clipboard.

[Read the full documentation](https://getwinbg.readthedocs.io/).
See the [project changelog](https://getwinbg.readthedocs.io/en/latest/changelog/)
for release history.

## Features

* Retrieve the current Windows desktop background path
* Reveal the background in File Explorer
* Open the background with its default application
* Copy the background path to the Windows clipboard
* Export a copy of the background with optional metadata and SHA-256 verification
* Set a local BMP, JPEG, or PNG image as the desktop background with six styles
* Print only the background path for use in scripts
* Python API and command-line interface
* Fully typed package (`py.typed`)

## Requirements

* Windows
* Python 3.13 or newer

## Installation

Install the latest release from PyPI:

```bash
pip install getwinbg
```

To install the current source checkout:

```bash
git clone https://github.com/ViratiAkiraNandhanReddy/getwinbg.git
cd getwinbg
pip install .
```

## Usage

### CLI

Display the current desktop background:

```bash
getwinbg background
```

Reveal the background file in File Explorer:

```bash
getwinbg background --reveal
```

Open the file with its default image application:

```bash
getwinbg background --open
```

Copy the path as text to the Windows clipboard:

```bash
getwinbg background --copy
```

Print only the path, without the banner or formatted panel:

```bash
getwinbg background --path-only
```

Print detailed file metadata as JSON for scripts and other applications:

```bash
getwinbg background --json
```

Print one metadata value without the banner or formatted panel:

```bash
getwinbg background --field size_bytes
getwinbg background -f timestamps.modified.utc
getwinbg background --field file_system.is_file
```

Use the exact keys from `--json`; nested objects use dot notation. For example,
the size key is `size_bytes`, timestamps are under `timestamps.created`,
`timestamps.modified`, and `timestamps.accessed`, and file-system details are
under `file_system`. The Windows file attributes, when available, are under
`file_system.attributes`. Field names are case-sensitive and there are no
aliases such as `size` or top-level `is_file`.

Strings print without quotes; other values use JSON representation, including
`null`, booleans, numbers, dictionaries, and lists. For example,
`--field file_system.is_file` prints `true` or `false`. Unknown fields produce
an error that includes the available field names; a missing field argument is
reported by Typer. Metadata retrieval errors exit with status `1`; unknown or
missing fields exit with status `2`.

`--field` cannot be combined with `--json`, `--path-only`, `--reveal`,
`--open`, or `--copy`. For the complete field reference, types, nested paths,
and error behavior, see the [CLI documentation](docs/cli.md#print-one-metadata-field).

Export is a nested command, keeping export-only options out of the default
`getwinbg background --help`. The destination directory is created if needed;
existing files are not replaced unless `--overwrite` is specified, and
`--skip-existing` leaves an existing export untouched:

```bash
getwinbg background export "D:\Wallpapers"
getwinbg background export "D:\Wallpapers" --filename "Desktop.jpg"
getwinbg background export "D:\Wallpapers" --include-metadata --verify
getwinbg background export "D:\Wallpapers" --timestamp
```

`--filename` and `--timestamp` are mutually exclusive. Export cannot be
combined with retrieval-output or desktop-action options because it is a
separate command. The metadata sidecar contains file and image details without
the source's absolute path. Use `getwinbg background export --help` for the
export options.

Set the desktop background with the default fill style or choose a supported
positioning style:

```bash
getwinbg background set "D:\Wallpapers\Desktop.jpg"
getwinbg background set "D:\Wallpapers\Desktop.jpg" --style fit
getwinbg background set "D:\Wallpapers\Desktop.png" --style span
```

Available styles are `fill`, `fit`, `stretch`, `center`, `tile`, and `span`.
The image is validated before changing Windows settings; the setting operation
is available on Windows only.

Use `-r`, `-o`, and `-c` as short forms for `--reveal`, `--open`, and
`--copy`. These action options can be combined; they run in reveal, open, and
copy order after the path is displayed. Copying places the path as text on the
clipboard; it does not copy the image file. `--path-only` is intended for
capturing or piping the path and takes precedence over the action options.
Use `getwinbg --version` to print the installed package version and
`getwinbg --help` or `getwinbg background --help` to inspect command help.

Example output from `getwinbg background`:

```text
                     $$\                   $$\           $$\                 
                     $$ |                  \__|          $$ |                
 $$$$$$\   $$$$$$\ $$$$$$\   $$\  $$\  $$\ $$\ $$$$$$$\  $$$$$$$\   $$$$$$\  
$$  __$$\ $$  __$$\\_$$  _|  $$ | $$ | $$ |$$ |$$  __$$\ $$  __$$\ $$  __$$\ 
$$ /  $$ |$$$$$$$$ | $$ |    $$ | $$ | $$ |$$ |$$ |  $$ |$$ |  $$ |$$ /  $$ |
$$ |  $$ |$$   ____| $$ |$$\ $$ | $$ | $$ |$$ |$$ |  $$ |$$ |  $$ |$$ |  $$ |
\$$$$$$$ |\$$$$$$$\  \$$$$  |\$$$$$\$$$$  |$$ |$$ |  $$ |$$$$$$$  |\$$$$$$$ |
 \____$$ | \_______|  \____/  \_____\____/ \__|\__|  \__|\_______/  \____$$ |
$$\   $$ |                                                         $$\   $$ |
\$$$$$$  |                                                         \$$$$$$  |
 \______/                                                           \______/ 

             Retrieve Windows background image paths  •  vX.X.X

╭───────────────────────────────── getwinbg ─────────────────────────────────╮
│ Current desktop background                                                 │
│                                                                            │
│ C:\Users\User\Pictures\wallpaper.jpg                                       │
╰────────────────────────────────────────────────────────────────────────────╯
```

### Python API

The recommended API is the `Background` class:

```python
from getwinbg import Background, WallpaperStyle, set_background

background = Background()
print(background.path)
print(background.json())

background.reveal()
background.open()
background.copy()

result = background.export(
    "D:/Wallpapers",
    filename="Desktop.jpg",
    include_metadata=True,
    verify=True,
)
print(result.destination, result.verified)

set_background("D:/Wallpapers/Desktop.jpg", style=WallpaperStyle.FIT)
```

`Background.json()` returns the metadata as formatted JSON, while
`Background.metadata` provides the same details as a JSON-serializable
dictionary. The details include the resolved path, file naming and MIME
information, size, SHA-256 digest, timestamps, and available file-system
attributes. JSON metadata also includes an `image` object with dimensions and
a simplified aspect ratio, such as `{"width": 1920, "height": 1080, "aspect_ratio": "16:9"}`.
`Background.export()` copies the wallpaper without modifying the original and
returns an `ExportResult` with the source and destination, byte size,
verification checksums, and optional metadata-sidecar path.

Example output:

```text
C:\Users\User\Pictures\wallpaper.jpg
```

`get_background()` returns the current desktop background path as a string.
The `Background` class is also available when you need metadata or file
operations:

```python
from getwinbg import get_background

path = get_background()
```

## Development

Install the development dependencies and run the checks:

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
ty check
```

Build the documentation locally:

```bash
pip install -r docs/requirements.txt
python -m sphinx -W --keep-going docs docs/_build/html
```

## License

`getwinbg` is released under the [MIT License](LICENSE).
