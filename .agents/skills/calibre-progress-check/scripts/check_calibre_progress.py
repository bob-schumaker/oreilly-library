#!/usr/bin/env python3
"""Report active Calibre EPUB polishing and approximate optipng progress."""

from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
BOOKS_DIR = REPO_ROOT / "working" / "Books"
IMAGE_SUFFIXES = {".png"}


def natural_key(value: str) -> list[tuple[int, object]]:
    return [
        (1, int(part)) if part.isdigit() else (0, part.casefold())
        for part in re.split(r"(\d+)", value)
    ]


def elapsed_seconds(value: str) -> int | None:
    days = 0
    if "-" in value:
        day_text, value = value.split("-", 1)
        days = int(day_text)
    parts = [int(part) for part in value.split(":")]
    if len(parts) == 3:
        hours, minutes, seconds = parts
    elif len(parts) == 2:
        hours, minutes, seconds = 0, *parts
    else:
        return None
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def format_duration(seconds: float) -> str:
    seconds = max(0, round(seconds))
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {minutes}m"
    if minutes:
        return f"{minutes}m {seconds}s"
    return f"{seconds}s"


def read_processes() -> list[dict[str, object]]:
    result = subprocess.run(
        ["ps", "-axo", "pid=,ppid=,etime=,command="],
        check=True,
        capture_output=True,
        text=True,
    )
    processes = []
    for line in result.stdout.splitlines():
        fields = line.strip().split(None, 3)
        if len(fields) != 4:
            continue
        try:
            pid, ppid = int(fields[0]), int(fields[1])
            argv = shlex.split(fields[3])
        except ValueError:
            continue
        processes.append(
            {
                "pid": pid,
                "ppid": ppid,
                "elapsed": fields[2],
                "seconds": elapsed_seconds(fields[2]),
                "argv": argv,
                "command": fields[3],
            }
        )
    return processes


def epub_argument(process: dict[str, object]) -> Path | None:
    match = re.search(r"(/.*?\.epub)(?:\s|$)", str(process["command"]), re.IGNORECASE)
    if match:
        return Path(match.group(1)).expanduser()
    return None


def image_argument(process: dict[str, object]) -> str | None:
    candidates = [
        argument
        for argument in process["argv"]
        if Path(argument).suffix.lower() in IMAGE_SUFFIXES
    ]
    return Path(candidates[-1]).name if candidates else None


def archive_pngs(epub: Path) -> list[str]:
    with zipfile.ZipFile(epub) as archive:
        return sorted(
            (
                name
                for name in archive.namelist()
                if Path(name).suffix.lower() in IMAGE_SUFFIXES
            ),
            key=lambda name: natural_key(Path(name).name),
        )


def find_epubs(isbn: str) -> list[Path]:
    if not BOOKS_DIR.is_dir():
        return []
    return sorted(BOOKS_DIR.glob(f"**/*{isbn}*.epub"))


def describe_job(parent: dict[str, object], processes: list[dict[str, object]]) -> None:
    epub = epub_argument(parent)
    if epub is None:
        print(f"PID {parent['pid']}: ebook-polish command has no EPUB argument.")
        return

    workers = [
        process
        for process in processes
        if process["ppid"] == parent["pid"]
        and Path(process["argv"][0]).name == "optipng"
    ]
    print(f"EPUB: {epub}")
    print(f"Calibre PID {parent['pid']} elapsed: {parent['elapsed']}")

    if not workers:
        print("Stage: ebook-polish is active; no child optipng workers are running.")
        return

    print(f"Active optipng workers: {len(workers)}")
    try:
        images = archive_pngs(epub)
    except (OSError, zipfile.BadZipFile) as error:
        print(f"PNG inventory unavailable: {error}")
        images = []

    image_positions: dict[str, list[int]] = {}
    for index, name in enumerate(images, start=1):
        image_positions.setdefault(Path(name).name, []).append(index)

    active_positions = []
    active_names = []
    for worker in workers:
        name = image_argument(worker)
        if not name:
            continue
        active_names.append(name)
        positions = image_positions.get(name)
        if positions:
            active_positions.append(positions[0])

    if active_names:
        print("Current images: " + ", ".join(active_names))
    if not images:
        print("Progress estimate unavailable: no PNG inventory could be read.")
        return

    print(f"PNG entries in EPUB: {len(images)}")
    if not active_positions:
        print(
            "Progress estimate unavailable: active filenames did not match EPUB PNG entries."
        )
        return

    low = max(0.0, (min(active_positions) - 1) / len(images) * 100)
    high = max(active_positions) / len(images) * 100
    midpoint = (low + high) / 2
    print(f"Estimated progress range: {low:.0f}–{high:.0f}% (filename-order heuristic)")

    elapsed = parent["seconds"]
    if elapsed and midpoint > 0:
        low_remaining = elapsed * (100 - high) / high
        high_remaining = elapsed * (100 - low) / low if low > 0 else None
        if high_remaining is None:
            eta = format_duration(elapsed * (100 - midpoint) / midpoint)
            print(f"Rough time remaining: about {eta} (elapsed-time extrapolation)")
        else:
            print(
                "Rough time remaining: "
                f"{format_duration(low_remaining)}–{format_duration(high_remaining)} "
                "(elapsed-time extrapolation)"
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "isbn", nargs="?", help="show the active job matching this ISBN"
    )
    args = parser.parse_args()

    try:
        processes = read_processes()
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Could not read process list: {error}", file=sys.stderr)
        return 1

    parents = [
        process
        for process in processes
        if process["argv"] and Path(process["argv"][0]).name == "ebook-polish"
    ]
    if args.isbn:
        parents = [
            process
            for process in parents
            if (epub_argument(process) and args.isbn in str(epub_argument(process)))
        ]

    if not parents:
        if args.isbn:
            matches = find_epubs(args.isbn)
            print(f"No active ebook-polish job found for ISBN {args.isbn}.")
            for match in matches:
                print(f"Found EPUB: {match}")
            if not matches:
                print(f"No matching EPUB found under {BOOKS_DIR}.")
        else:
            print("No active ebook-polish jobs found.")
        return 0

    for index, parent in enumerate(parents):
        if index:
            print()
        describe_job(parent, processes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
