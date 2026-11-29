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
path, file name and type, size, SHA-256 digest, timestamps, and available 
file-system attributes.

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
