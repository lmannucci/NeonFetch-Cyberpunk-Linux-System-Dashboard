# NeonFetch

A synthwave system dashboard for Linux. Print a snapshot in your shell or watch CPU, memory and disk usage update once a second.

![NeonFetch skyline with sample data in Sunset, Glacier and Matrix colors](preview.gif)

*The preview cycles through three themes with simulated readings. Each run uses your chosen theme.*

## Quick start

From the project directory, run

```sh
python3 neonfetch.py
python3 neonfetch.py --watch --theme glacier
```

Requires Linux, Python 3.10 or later and a UTF-8 terminal. No pip packages or root privileges are needed. For the full skyline, use a 256-color terminal at least 79 columns wide. Smaller windows automatically hide the artwork.

## Install as a command

```sh
install -Dm755 neonfetch.py "$HOME/.local/bin/neonfetch"
```

With `~/.local/bin` on your PATH, try these commands.

| Command | Result |
| --- | --- |
| `neonfetch` | Print a Sunset snapshot |
| `neonfetch --theme matrix` | Use a green palette |
| `neonfetch --watch` | Refresh every second until Ctrl+C. Requires 15 rows. |
| `neonfetch --compact` | Hide the skyline at any width |
| `neonfetch --no-color` | Disable colors. Setting NO_COLOR also works. |
| `neonfetch --json` | Export a snapshot for scripts |

To show a snapshot whenever you open an interactive Bash terminal, add this line to `~/.bashrc` after installation.

```bash
[[ $- == *i* && -t 1 ]] && neonfetch --theme sunset
```

## Reading the numbers

- **Load** measures busy CPU time across logical processors using two samples of `/proc/stat`. The first sample interval is about 150 ms. Idle and I/O wait count as idle.
- **Memory** shows total minus available RAM from `/proc/meminfo`.
- **Disk /** measures the filesystem mounted at the root directory.
- **Shell** comes from `$SHELL` and may differ from the running shell. In containers, some readings may reflect the host.

JSON reports Load as [busy ticks, total ticks] over the sample interval. Memory and Disk / use [used bytes, total bytes]. Missing readings can be null. All collection happens locally.

## Tests

Run `python3 -m unittest -v` from the repository root. A GitHub Actions workflow runs the tests on Linux for pushes and pull requests.
