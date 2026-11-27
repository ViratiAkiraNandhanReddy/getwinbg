# Getting started

`getwinbg` reads the current desktop background configured for the signed-in
Windows user. It validates that the resulting path refers to an existing
file. The package does not download, set, or otherwise modify wallpapers.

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
