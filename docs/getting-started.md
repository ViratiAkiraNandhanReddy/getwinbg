# Getting started

`getwinbg` reads the current desktop background configured for the signed-in
Windows user and can set a new background from a local BMP, JPEG, or PNG image.
It validates background paths and image data before acting.

## Requirements

* Microsoft Windows
* Python 3.13 or newer

## Installation

Install the latest published release with pip:

```console
$ python -m pip install getwinbg
```

To install from a source checkout instead:

```console
$ git clone https://github.com/ViratiAkiraNandhanReddy/getwinbg.git
$ cd getwinbg
$ python -m pip install .
```

## Read the background path

The Python API exposes the path as a string through `Background.path`:

```python
from getwinbg import Background

background = Background()
print(background.path)
```

The equivalent CLI command displays the path in a formatted panel and
application banner:

```console
$ getwinbg background
```

If Windows does not have a usable background file configured, the package
raises an error rather than returning an invalid path. CLI commands display
a formatted error and exit with status `1` when retrieval or a requested file
operation fails.

## Set a background

The CLI can set a validated local image using one of six Windows positioning
styles. The default is `fill`:

```console
$ getwinbg background set "C:\Users\you\Pictures\wallpaper.jpg"
$ getwinbg background set "C:\Users\you\Pictures\wallpaper.jpg" --style fit
```

The Python API provides the same operation:

```python
from getwinbg import WallpaperStyle, set_background

set_background("C:/Users/you/Pictures/wallpaper.jpg", style=WallpaperStyle.FIT)
```

See the [CLI reference](cli) for available styles and error behavior, and the
[Python API reference](api) for the public enum and function.

## Use the command line in scripts

For automation, use `--path-only` to write the resolved path without the
banner or formatted panel:

```console
$ getwinbg background --path-only
C:\Users\you\Pictures\wallpaper.jpg
```

On success, this mode writes only the path to standard output. It does not
perform `--reveal`, `--open`, or `--copy`; those options are for the normal
formatted mode. See the [CLI reference](cli) for all options and behavior.

## Development installation

From a source checkout, install the optional development tools from the
repository root:

```console
$ python -m pip install -e ".[dev]"
```

Run the project checks:

```console
$ ruff check .
$ ruff format --check .
$ ty check
```

Build the documentation locally:

```console
$ python -m pip install -r docs/requirements.txt
$ python -m sphinx -W --keep-going docs docs/_build/html
```
