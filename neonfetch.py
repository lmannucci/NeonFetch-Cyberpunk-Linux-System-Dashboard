#!/usr/bin/env python3
"""NeonFetch • a synthwave Linux system dashboard."""
import argparse
import json
import os
import platform
import shutil
import sys
import time
import unicodedata
from pathlib import Path

THEMES = {
    "sunset": (221, 209, 205, 141, 81, 51),
    "glacier": (195, 159, 123, 87, 75, 117),
    "matrix": (229, 192, 154, 118, 83, 49),
}
ART = [
    "   ✦                  ·",
    "          ▄█████▄        ✧",
    "        ▄█████████▄",
    "       ▐███████████▌  ·",
    "  ·    ▀▀▀▀▀▀▀▀▀▀▀▀▀",
    "       ▀▀▀▀▀▀▀▀▀▀▀▀▀    ▏",
    "    ╷   ▀▀▀▀▀▀▀▀▀▀▀   ▄█▌",
    "   ▐█▌    ▀▀▀▀▀▀▀  ▐▌ █▐▌",
    " ▄ ▐▐▌ ▄▄    ▄  ▄█ ▐█▄█▐▌▄",
    "▄█▄███▄███▄▄███▄██▄███████",
    "━━━━━━━╱━━╱━━━━╲━━╲━━━━━━━",
    "     ╱   ╱      ╲   ╲",
    "━━━╱━━━━╱━━━━━━━━╲━━━━╲━━━",
    " ╱     ╱          ╲     ╲",
]


def read(path):
    try:
        return Path(path).read_text(errors="replace")
    except OSError:
        return ""


def memory(text):
    fields = {}
    for line in text.splitlines():
        key, _, value = line.partition(":")
        if key in ("MemAvailable", "MemTotal"):
            fields[key] = int(value.split()[0]) * 1024
    if len(fields) != 2:
        return None
    total = fields["MemTotal"]
    return total - fields["MemAvailable"], total


def ticks():
    fields = read("/proc/stat").split("\n", 1)[0].split()[1:9]
    values = list(map(int, fields))
    return sum(values), sum(values[3:5])


def usage(before, after):
    elapsed = after[0] - before[0]
    if elapsed <= 0:
        return None
    return max(0, min(elapsed, elapsed - after[1] + before[1])), elapsed


def collect(previous):
    current = ticks()
    try:
        distro = platform.freedesktop_os_release()["PRETTY_NAME"]
    except (OSError, KeyError):
        distro = "Linux"
    cpu = next((s.partition(":")[2].strip() for s in read("/proc/cpuinfo").splitlines()
                if s.startswith("model name")), platform.machine())
    raw = read("/proc/uptime").split()
    uptime = int(float(raw[0])) if raw else None
    disk = shutil.disk_usage("/")
    return {
        "OS": distro, "Kernel": platform.release(), "Arch": platform.machine(),
        "Uptime": None if uptime is None else f"{uptime//86400}d {uptime//3600%24}h {uptime//60%60}m {uptime%60}s",
        "Shell": os.path.basename(os.getenv("SHELL", "")) or None,
        "Session": os.getenv("XDG_CURRENT_DESKTOP") or os.getenv("XDG_SESSION_TYPE") or "TTY",
        "Terminal": os.getenv("TERM_PROGRAM") or os.getenv("TERM"),
        "CPU": cpu, "Threads": os.cpu_count(),
        "Load": usage(previous, current), "Memory": memory(read("/proc/meminfo")),
        "Disk /": (disk.used, disk.total),
    }, current


def clip(value, width):
    result = ""
    for char in str(value):
        if not char.isprintable():
            char = " "
        width -= 2 if unicodedata.east_asian_width(char) in "WF" else 1
        if width < 0:
            break
        result += char
    return result


def render(data, width, theme, color, compact):
    palette = THEMES[theme]

    def paint(s, n):
        return f"\033[38;5;{palette[n]}m{s}\033[0m" if color and s else s

    art = width >= 78 and not compact
    width -= 30 if art else 0
    if width < 18:
        return clip("Widen terminal", width)
    lines = [paint("NEON", 1) + paint("FETCH", 5) + paint("  /  " + theme.upper(), 3)
             if width >= 22 else "NEONFETCH", paint("─"*min(width, 48), 3)]
    for key, value in data.items():
        space = width - 10
        label = paint(key.ljust(10), 4)
        if isinstance(value, tuple) and value[1]:
            used, total = value
            pct = round(100*used/total)
            detail = "" if key == "Load" else f"  {used/2**30:.1f}/{total/2**30:.1f} GiB"
            length = min(16, space - 5 - len(detail))
            filled = round(length*pct/100)
            bar = (paint("▰"*filled, 2) + paint("▱"*(length-filled), 3) + " ") if length >= 4 else ""
            lines.append(label + bar + clip(f"{pct:3d}%" + detail, space if not bar else space-length-1))
        else:
            lines.append(label + clip(value if value is not None else "—", space))
    if art:
        lines = [paint(ART[i].ljust(30), min(5, i*6//14)) + line for i, line in enumerate(lines)]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme", choices=THEMES, default="sunset")
    parser.add_argument("--compact", action="store_true", help="hide the skyline")
    parser.add_argument("--no-color", action="store_true", help="disable ANSI colors")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--watch", action="store_true", help="refresh every second until Ctrl+C")
    mode.add_argument("--json", action="store_true", help="print machine-readable statistics")
    args = parser.parse_args()
    tty = sys.stdout.isatty() and os.getenv("TERM") != "dumb"
    if args.watch and not tty:
        parser.error("--watch requires an interactive terminal")
    color = tty and not args.no_color and "NO_COLOR" not in os.environ
    previous = ticks()
    time.sleep(.15)
    try:
        if args.watch:
            print("\033[?1049h\033[?25l", end="")
        while True:
            data, previous = collect(previous)
            if args.json:
                print(json.dumps(data, indent=2))
                return
            width, height = shutil.get_terminal_size((100, 24))
            frame = render(data, width-1, args.theme, color, args.compact)
            if not args.watch:
                print(frame)
                return
            if height < 15:
                frame = clip("Need 15 rows • Ctrl+C exits", width-1)
            print("\033[H\033[2J" + frame, end="", flush=True)
            time.sleep(1)
    finally:
        if args.watch:
            print("\033[?25h\033[?1049l", end="", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, BrokenPipeError):
        pass
