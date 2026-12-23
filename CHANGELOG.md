# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Added the standalone `set_background()` API, `WallpaperStyle` enum, and `getwinbg background set` command for setting validated BMP, JPEG, and PNG wallpapers.
- Added Windows wallpaper style persistence, native wallpaper application, rollback of style settings on failure, and mocked API and CLI tests.
- Added public, domain-specific exceptions for background retrieval/actions, wallpaper setting, and export failures while preserving standard exception compatibility.

### Changed
- Kept `get_background()` as a supported API and removed its deprecation warning and scheduled-removal notice.

## [0.1.8] - 2026-12-23

### Added
- Added image width, height, and simplified aspect ratio to background metadata and CLI field output.
- Added safe background export through `Background.export()` and the `getwinbg background export` command.
- Added custom filenames and timestamped filenames for exported backgrounds.
- Added optional JSON metadata sidecars containing file details, SHA-256 checksums, and image dimensions without exposing the source's absolute path.
- Added SHA-256 verification to validate exported copies.
- Added explicit `--overwrite` and `--skip-existing` options for handling existing files.
- Added the public `ExportResult` dataclass to report export details, checksums, verification status, and skipped exports.

### Changed
- Moved image metadata extraction into a reusable internal helper.
- Introduced a nested `background` command group to keep export-specific options separate from the default retrieval command.
- Updated CLI help and documentation for background export and its options.

## [0.1.7] - 2026-12-01

### Added
- Added the `--field` option (`-f`) to the `background` command for retrieving individual metadata values.
- Added support for nested metadata field lookup using dot notation.
- Added automatic discovery of available metadata field paths in unknown-field error messages.
- Added JSON-compatible output for non-string values, including numbers, booleans, null values, dictionaries, and lists.
- Added automated tests covering field retrieval, nested lookup, output serialization, invalid fields, retrieval errors, and option compatibility.

### Changed
- Updated the README with examples and usage details for selective metadata output.
- Expanded the CLI documentation with the complete metadata field reference, nested paths, output formats, error behavior, and option restrictions.
- Updated CLI help option tests to include `--field`.

### Improved
- Improved command-line integration by allowing individual metadata values to be captured or piped directly into other commands.
- Maintained consistent metadata access by reusing the existing `Background.metadata` property.
- Improved CLI validation by preventing `--field` from being combined with other output and action options.

## [0.1.6] - 2026-11-29

### Added
- Added a dedicated GitHub Actions test workflow to automatically run the test suite on Windows.
- Added automated tests for the public Python API, background manager, CLI, and application entry point.
- Added `pytest` to the development dependencies.
- Added detailed background file metadata retrieval through the `Background.metadata` property.
- Added `Background.json()` to return formatted JSON metadata.
- Added the `--json` option (`-j`) to the `background` command for machine-readable metadata output.
- Added metadata collection for file identification, MIME information, size, SHA-256 digest, timestamps, file-system information, and available Windows file attributes.

### Changed
- Updated the type-checking workflow to install development dependencies through the `dev` optional dependency group.
- Updated CLI action handlers to initialize their own `Background` instances when no instance is provided.
- Improved path-only terminal output by enabling soft wrapping for long paths.
- Updated the README and Sphinx documentation with JSON output examples and metadata API references.
- Updated `.gitignore` to exclude the local `.vscode/` configuration directory.

### Improved
- Improved project reliability through automated tests covering core functionality, error handling, and CLI behavior.
- Improved integration possibilities by providing structured metadata through both the Python API and CLI.
- Improved CI configuration with Windows-based execution, path filters, concurrency controls, restricted permissions, and manual workflow dispatch.
- Introduced a metadata schema version to support future changes to the metadata structure.

## [0.1.5] - 2026-11-28

### Added

- Added the `--path-only` option to the `background` command to print the resolved desktop background path without additional terminal formatting.
- Added support for using path-only output in shell variables, redirection, pipelines, and automation workflows.
- Added a dedicated changelog page to the Sphinx documentation, integrating the root `CHANGELOG.md` as the single source of release history.

### Changed

- Updated CLI banner handling to display the application banner only when appropriate.
- Moved banner presentation into the `background` command for standard command execution.
- Updated the README with the new path-only functionality, usage examples, and a link to the published changelog.
- Reorganized the CLI documentation to distinguish global options, background command behavior, and action options.
- Refined the Python API documentation to better describe the `Background` class, its properties, and available operations.
- Updated the getting-started guide with clearer installation instructions, API examples, and scripting guidance.
- Reorganized the documentation landing page with improved descriptions, navigation, and quick-start references.

### Improved

- Improved terminal output by allowing users to retrieve the background path without the application banner or Rich-formatted panel.
- Improved CLI usability by clarifying the behavior and precedence of `--path-only` over the reveal, open, and copy options.
- Improved documentation consistency across the README, Python API reference, CLI reference, and getting-started guide.
- Improved access to project release history through the published documentation website.

## [0.1.4] - 2026-11-27

### Added

- Added the `--copy` (`-c`) option to copy the current desktop background path to the Windows clipboard.
- Added `Background.copy()` to the public Python API.
- Added clipboard integration using the native Windows `clip` command.

### Changed

- Extended `_BackgroundManager` with clipboard functionality.
- Updated the `background` command to support copying the background path alongside the existing reveal and open operations.
- Updated the README to document the new clipboard functionality and command option.

### Improved

- Improved the `background` command with an additional way to access and reuse the current desktop background path.
- Maintained support for combining `--copy` with the existing `--reveal` (`-r`) and `--open` (`-o`) options.

## [0.1.3] - 2026-11-23

### Added

- Added the `--open` (`-o`) option to open the current desktop background with its default application.
- Added `Background.open()` to the public Python API.
- Added `Background.reveal()` to the public Python API.
- Added dedicated CLI presentation components: `CommandCLI`, `ApplicationCLI`, and `BackgroundCLI`.
- Added API, CLI, and getting-started documentation pages.
- Added Sphinx autodoc support for documenting the public Python API.

### Changed

- Extended `_BackgroundManager` with dedicated methods for opening and revealing background files.
- Refactored the `background` command to delegate display and file operations to `BackgroundCLI`.
- Centralized CLI error presentation through the shared `CommandCLI` component.
- Updated the README with the new command options, Python API usage, requirements, and development instructions.
- Expanded the Sphinx documentation with a getting-started guide, API reference, and CLI reference.
- Updated the documentation index with navigation and quick-start instructions.

### Improved

- Improved background file operation error reporting with descriptive messages.
- Improved CLI organization by separating application-level and command-specific presentation logic.
- Preserved the existing `--reveal` (`-r`) option while supporting combined `--reveal` and `--open` operations.
- Improved documentation coverage for installation, usage, API methods, and CLI options.

### Deprecated

- Marked `get_background()` as deprecated, recommending `Background().path` instead.
- Scheduled removal of `get_background()` for version `0.2.0`.

## [0.1.2] - 2026-11-16

### Added

- Added optional File Explorer integration to reveal the current desktop background and select its file.
- Added a Ruff GitHub Actions workflow to automate linting and code quality checks on pushes and pull requests.
- Added manual workflow dispatch support for running Ruff checks on demand.
- Added workflow concurrency controls to cancel outdated Ruff runs.

### Changed

- Promoted preset functionality from the `utils` package to a dedicated `presets.py` module.
- Simplified clickable background path generation by using the resolved path directly.

### Improved

- Improved File Explorer integration with descriptive CLI feedback.
- Updated Ruff workflow path filters to run checks only when relevant Python files or configuration changes are made.

### Fixed

- Improved handling of desktop background reveal operations by providing descriptive error reporting and a non-zero exit status when an error occurs.

## [0.1.1] - 2026-11-09

### Added

- Branded CLI interface with a centered ASCII-art banner.
- Project description and clickable version link in CLI output.
- Rich-formatted panel for displaying the current desktop background path.
- Clickable filesystem path in the background command output.
- Formatted error reporting for background retrieval failures.
- Ruff linting and formatting configuration.
- ty static type checking configuration.
- Optional development dependency group (`dev`).

### Changed

- Replaced Setuptools with Hatchling as the package build backend.
- Migrated to dynamic package versioning using `src/getwinbg/__version__.py`.
- Centralized version management across the package, CLI, and documentation.
- Replaced plain-text CLI output with Rich terminal formatting.
- Improved project metadata, classifiers, and package configuration.
- Updated project URLs with documentation and changelog references.
- Updated Sphinx configuration to retrieve the package version dynamically.
- Updated documentation requirements to include the installable `getwinbg` package.
- Updated README examples to reflect the redesigned CLI interface.

### Removed

- Removed the previous `version.py` module.
- Removed obsolete Setuptools-specific configuration.

### Fixed

- Improved CLI failure handling by displaying descriptive error messages and returning a non-zero exit status when background retrieval fails.

## [0.1.0] - 2026-06-20

### Added

- Initial public release of `getwinbg`.
- Current Windows desktop background retrieval.
- Python API via `get_background()`.
- Command-line interface via `getwinbg background`.
- Typed package support (`py.typed`).
- Project packaging with `pyproject.toml`.
- Trusted Publishing workflow for PyPI releases.
- Project documentation and usage examples.
- Windows desktop background retrieval using `SystemParametersInfoW`.
- Background path normalization and validation.
- Initial project architecture for future wallpaper providers.
- Repository configuration files (`.editorconfig`, `.gitignore`).

[unreleased]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/compare/v0.1.8...HEAD

[0.1.8]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.8
[0.1.7]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.7
[0.1.6]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.6
[0.1.5]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.5
[0.1.4]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.4
[0.1.3]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.3
[0.1.2]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.2
[0.1.1]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.1
[0.1.0]: https://github.com/ViratiAkiraNandhanReddy/getwinbg/releases/tag/v0.1.0

