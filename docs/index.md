# getwinbg documentation

`getwinbg` is a typed Python package and command-line utility for retrieving
the current Windows desktop background path. It can display the path, reveal
or open the image, copy the path to the clipboard, or print a plain path for
scripting.

```{toctree}
:maxdepth: 2
:caption: Contents

getting-started
api
cli
changelog
```

## At a glance

The documentation is organized by task:

* **Getting started** covers supported platforms, installation, and a first
  Python or CLI invocation, including setting a background.
* **Python API** documents `Background`, `set_background()`, and the
  deprecated compatibility function.
* **CLI reference** documents global options, the `background` commands, and
  their output and failure behavior.

The package supports Windows and requires Python 3.13 or newer. It reads the
current user's configured desktop background and can set a local image as
wallpaper; it does not download wallpaper images.

## Quick start

Install the package from PyPI:

```console
$ pip install getwinbg
```

Read the current background path with Python:

```python
from getwinbg import Background

background = Background()
print(background.path)
```

Or use the command line:

```console
$ getwinbg background
```

See [Getting started](getting-started) for installation details, the
[Python API](api) for the programmatic interface, and the
[CLI reference](cli) for command usage.

```{seealso}
* [getwinbg on PyPI](https://pypi.org/project/getwinbg/)
* [Source code on GitHub](https://github.com/ViratiAkiraNandhanReddy/getwinbg)
* [Project changelog](https://getwinbg.readthedocs.io/en/latest/changelog/)
```
