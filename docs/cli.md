# Command-line interface

The `getwinbg` command retrieves the current Windows desktop background.
Use the built-in help to inspect the installed command syntax:

```console
$ getwinbg --help
$ getwinbg background --help
```

## Global options

| Option | Description |
| --- | --- |
| `--version` | Print the installed `getwinbg` version and exit. |
| `--help` | Show help for the application or command. |

## `background` command

### Display the background

```console
$ getwinbg background
```

In normal mode, the command displays the application banner and a formatted
panel containing the resolved path to the current desktop background.

### Print metadata as JSON

```console
$ getwinbg background --json
$ getwinbg background -j
```

`--json` (or `-j`) writes only JSON to standard output, including the resolved
path, file name and type, size, SHA-256 digest, image dimensions and aspect
ratio, timestamps, and available file-system attributes.

### Print one metadata field

```console
$ getwinbg background --field size_bytes
$ getwinbg background -f sha256
$ getwinbg background --field timestamps.modified.utc
$ getwinbg background --field file_system.is_file
```

`--field FIELD` (short form `-f FIELD`) selects a value from the same
`Background.metadata` dictionary returned by `--json`. It suppresses the
application banner and Rich panel. On success, standard output contains only
the selected value and a trailing newline; this makes the option suitable for
capturing or piping a value:

```console
$ getwinbg background --field size_bytes > background-size.txt
$ getwinbg background -f path
C:\Users\User\Pictures\wallpaper.jpg
```

Field names are the exact metadata keys, including their spelling and
underscores; the CLI does not provide alternate aliases. For example, request
`size_bytes`, not `size`, and `file_system.is_file`, not `is_file`. A JSON
object can be traversed with dot notation. Each part between dots must be a
key in the current object. Arrays are returned as values and are not indexed
with dot notation. Field lookup uses the complete metadata property rather
than collecting fields independently; metadata generation calculates the
SHA-256 digest by reading the background file, even when the requested field
is unrelated to the digest.

#### Available metadata fields

The metadata structure has the following fields. A field's returned type is
shown in parentheses; optional values can be `null`.

| Field | Value |
| --- | --- |
| `schema_version` | Metadata schema version (integer). |
| `path` | Resolved absolute background file path (string). |
| `name` | File name, including extension (string). |
| `stem` | File name without its final extension (string). |
| `suffix` | Final extension, including the leading dot (string). |
| `suffixes` | File extensions from the name, including leading dots (list of strings). |
| `parent` | Resolved parent directory (string). |
| `uri` | File URI for the background (string). |
| `mime_type` | MIME media type guessed from the file name (string or `null`). |
| `mime_encoding` | MIME content encoding guessed from the file name (string or `null`). |
| `size_bytes` | File size in bytes (integer). |
| `sha256` | Lowercase hexadecimal SHA-256 digest of the file contents (string). |
| `image` | Object containing image dimensions and aspect ratio. |
| `timestamps` | Object containing creation, modification, and access timestamps. |
| `file_system` | Object containing file-system information and attributes. |

Use these nested paths under `image`:

| Field | Value |
| --- | --- |
| `image.width` | Image width in pixels (integer or `null`). |
| `image.height` | Image height in pixels (integer or `null`). |
| `image.aspect_ratio` | Simplified width-to-height ratio (string or `null`). |

Use the following nested paths under `timestamps`:

| Field | Value |
| --- | --- |
| `timestamps.created.unix` | Creation time as Unix seconds (number). |
| `timestamps.created.utc` | Creation time as a UTC ISO 8601 string. |
| `timestamps.modified.unix` | Last modification time as Unix seconds (number). |
| `timestamps.modified.utc` | Last modification time as a UTC ISO 8601 string. |
| `timestamps.accessed.unix` | Last access time as Unix seconds (number). |
| `timestamps.accessed.utc` | Last access time as a UTC ISO 8601 string. |

Use these nested paths under `file_system`:

| Field | Value |
| --- | --- |
| `file_system.device` | Device identifier (integer). |
| `file_system.inode` | File index/inode (integer). |
| `file_system.hard_links` | Number of hard links (integer). |
| `file_system.mode` | Symbolic file mode (string). |
| `file_system.mode_octal` | Octal file mode (string). |
| `file_system.is_file` | Whether the path is a regular file (boolean). |
| `file_system.is_symlink` | Whether the original path is a symbolic link (boolean). |
| `file_system.is_readable` | Whether the current process can read the file (boolean). |
| `file_system.is_writable` | Whether the current process can write the file (boolean). |
| `file_system.attributes` | Windows attributes object, or `null` when unavailable. |

When `file_system.attributes` is an object, its fields are:

| Field | Value |
| --- | --- |
| `file_system.attributes.raw` | Raw Windows file-attributes bitmask (integer). |
| `file_system.attributes.read_only` | Read-only attribute flag (boolean). |
| `file_system.attributes.hidden` | Hidden attribute flag (boolean). |
| `file_system.attributes.system` | System attribute flag (boolean). |
| `file_system.attributes.directory` | Directory attribute flag (boolean). |
| `file_system.attributes.archive` | Archive attribute flag (boolean). |
| `file_system.attributes.device` | Device attribute flag (boolean). |
| `file_system.attributes.normal` | Normal attribute flag (boolean). |
| `file_system.attributes.temporary` | Temporary attribute flag (boolean). |
| `file_system.attributes.sparse_file` | Sparse-file attribute flag (boolean). |
| `file_system.attributes.reparse_point` | Reparse-point attribute flag (boolean). |
| `file_system.attributes.compressed` | Compressed attribute flag (boolean). |
| `file_system.attributes.offline` | Offline attribute flag (boolean). |
| `file_system.attributes.not_content_indexed` | Not-content-indexed attribute flag (boolean). |
| `file_system.attributes.encrypted` | Encrypted attribute flag (boolean). |

Windows attribute fields are available only when the metadata contains the
attributes object. If `file_system.attributes` is `null`, requesting a child
such as `file_system.attributes.hidden` is an unknown-field error.

#### Output values

Strings are printed as plain text without surrounding quotes. Other values
follow JSON representation: numbers are printed as numbers, booleans as
`true`/`false`, null values as `null`, and dictionaries or lists as JSON.
For example:

```console
$ getwinbg background --field mime_type
image/jpeg
$ getwinbg background --field file_system.is_file
true
$ getwinbg background --field suffixes
[".jpg"]
```

The metadata does not include convenience aliases such as `size`,
`created`, or `is_readable` at the top level. Use their actual paths,
including `size_bytes`, `timestamps.created.utc`, and
`file_system.is_readable`.

#### Invalid and missing fields

An unrecognized field exits with status `2`, writes an error to standard error,
and includes the available field paths in the message. Available paths are
derived from the metadata for the current file:

```console
$ getwinbg background --field invalid
Unknown metadata field 'invalid'. Available fields: schema_version, path, name, ...
```

The displayed field list includes nested paths. If an intermediate field is
not an object (for example, `file_system.attributes` is `null`), its child
paths are not available. Omitting the field name is a Typer command-line
argument error and also exits with status `2`:

```console
$ getwinbg background --field
Error: Option '--field' requires an argument.
```

If metadata retrieval fails, the command reports the retrieval error to
standard error and exits with status `1`.

#### Compatibility with other options

`--field` is mutually exclusive with all other output and action options:
`--json`/`-j`, `--path-only`, `--reveal`/`-r`, `--open`/`-o`, and
`--copy`/`-c`. For example, this is rejected:

```console
$ getwinbg background --field size_bytes --json
Error: Invalid value for --field: --field cannot be combined with --json, --path-only, --reveal, --open, or --copy.
```

Run the command with one output mode at a time. This restriction applies only
when `--field` is specified; the existing behavior of the other modes is
unchanged.

### Export the background

```console
$ getwinbg background export "D:\Wallpapers"
$ getwinbg background export "D:\Wallpapers" --filename "Desktop.jpg"
$ getwinbg background export "D:\Wallpapers" --include-metadata --verify
$ getwinbg background export "D:\Wallpapers" --timestamp
```

`background export DIRECTORY` copies the current background into the
directory, creating it when needed and preserving the source filename by
default.
`--filename NAME` chooses another filename without converting the image.
Windows-invalid names, reserved device names, and path components are rejected.
`--timestamp` adds a local-time `YYYY-MM-DD_HH-MM-SS` suffix before the
extension; it cannot be combined with `--filename`.

By default, an existing image or metadata file is never replaced. Use
`--overwrite` to replace it, or `--skip-existing` to leave an existing image
untouched and report a skipped export. These two options are mutually
exclusive. `--include-metadata` creates a JSON sidecar with the same filename
stem; it includes the exported filename, byte size, SHA-256, and available
image dimensions without exposing the source's absolute path. `--verify`
compares streaming SHA-256 checksums before committing the exported file.

Export options are scoped to this subcommand and do not appear in
`getwinbg background --help`. Invalid option combinations exit with status
`2`; file-system or export errors exit with status `1`. A skipped export exits
successfully. Use `getwinbg background export --help` to see its concise
options.

### Set the background

```console
$ getwinbg background set "C:\Wallpapers\desktop.jpg"
$ getwinbg background set "C:\Wallpapers\desktop.jpg" --style fit
$ getwinbg background set "C:\Wallpapers\desktop.png" --style span
```

`background set IMAGE` sets a validated local BMP, JPEG, or PNG file as the
desktop background. The image must be readable and valid before any Windows
setting is changed. The `--style` option accepts `fill` (default), `fit`,
`stretch`, `center`, `tile`, or `span`; invalid style values are rejected by
the CLI. Setting a wallpaper is supported only on Windows.

On success, the command displays the resolved image path and selected style.
Validation or Windows API errors are displayed with a non-zero exit status.
These options are isolated to the `set` subcommand; use
`getwinbg background set --help` for its focused usage.

### Print only the path

```console
$ getwinbg background --path-only
```

`--path-only` suppresses the banner and panel and prints only the resolved
path. On success, the path is the command's sole standard output, making this
mode suitable for shell variables, redirection, and pipelines. For example:

```console
$ getwinbg background --path-only > background-path.txt
```

This mode takes precedence over the action options below: when `--path-only`
is supplied, `--reveal`, `--open`, and `--copy` are not performed.

### Action options

| Long option | Short option | Behavior |
| --- | --- | --- |
| `--reveal` | `-r` | Ask File Explorer to select the background file. |
| `--open` | `-o` | Open the file with its default application. |
| `--copy` | `-c` | Copy the path as text to the Windows clipboard. |

For example, reveal the file:

```console
$ getwinbg background --reveal
```

The action options can be combined. They run in reveal, open, and copy order,
after the background path is displayed:

```console
$ getwinbg background --reveal --open --copy
```

`--copy` places the path text on the clipboard; it does not copy the image
file. Options can also be given using their short forms, for example:

```console
$ getwinbg background -r -o -c
```

## Output and errors

If the background cannot be retrieved, or a requested action fails, the CLI
displays a formatted error and exits with status `1`. In path-only mode, a
successful call prints only the path; errors are still reported as errors
and do not produce a valid-path result.
