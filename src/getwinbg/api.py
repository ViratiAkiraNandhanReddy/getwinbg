"""Public API for getwinbg."""

import json
import warnings
from pathlib import Path

from getwinbg.background import _BackgroundManager
from getwinbg.export import ExportResult, export_file


def get_background() -> str:
    """Return the current Windows desktop background path.

    ### Deprecated
    This function is deprecated and will be removed in **0.2.0** release.

    Use the `Background` class instead.

    ```python
    # old way
    path = get_background()

    # new way
    background = Background()
    path = background.path
    ```
    """

    warnings.warn(
        "get_background() is deprecated and will be removed in 0.2.0. "
        "Use Background().path instead.",
        DeprecationWarning,
        stacklevel=2,
    )

    return Background().path


class Background:
    """Retrieve the current Windows desktop background."""

    def __init__(self) -> None:

        self._manager = _BackgroundManager()

    @property
    def path(self) -> str:
        """Return the current desktop background path."""

        return self._manager.get_path()

    @property
    def metadata(self) -> dict[str, object]:
        """Return JSON-serializable metadata for the current background file."""

        return self._manager.get_metadata()

    def json(self) -> str:
        """Return the current background file metadata as formatted JSON."""

        return json.dumps(self.metadata, indent=2, ensure_ascii=False)

    def export(
        self,
        destination: str | Path,
        *,
        filename: str | None = None,
        include_metadata: bool = False,
        verify: bool = False,
        overwrite: bool = False,
        skip_existing: bool = False,
        timestamp: bool = False,
    ) -> ExportResult:
        """Copy the current background into a directory without changing its source."""

        return export_file(
            self.path,
            destination,
            filename=filename,
            include_metadata=include_metadata,
            verify=verify,
            overwrite=overwrite,
            skip_existing=skip_existing,
            timestamp=timestamp,
        )

    def reveal(self) -> None:
        """Ask File Explorer to reveal the background file."""

        self._manager.reveal()

    def open(self) -> None:
        """Open the background file with its default application."""

        self._manager.open()

    def copy(self) -> None:
        """Copy the desktop background path to the Windows clipboard."""

        self._manager.copy()
