#!/usr/bin/env python3
"""Validate that a corrected SRT preserves the original cue structure.

Usage:
    python3 validate_srt.py ORIGINAL.srt CORRECTED.srt

Checks:
  - both files parse as SubRip;
  - same cue count;
  - same cue indices, in the same order;
  - identical timestamp lines;
  - no empty cue text.

It also prints every cue whose text changed.

Exit status:
  0  structure preserved;
  1  structural mismatch or parse error;
  2  usage error.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

TIMESTAMP_RE = re.compile(
    r"^\d{2}:\d{2}:\d{2},\d{3}\s*-->\s*\d{2}:\d{2}:\d{2},\d{3}(?:\s+.*)?$"
)


@dataclass
class Cue:
    index: str
    timestamp: str
    text: str


def parse_srt(path: Path) -> list[Cue]:
    raw = path.read_text(encoding="utf-8-sig")
    blocks = re.split(r"\r?\n\r?\n+", raw.strip())
    cues: list[Cue] = []

    for block_number, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if not lines:
            continue
        if len(lines) < 2:
            raise ValueError(
                f"{path}: malformed block #{block_number}: {block!r}"
            )

        index = lines[0].strip()
        timestamp = lines[1].strip()

        if not index.isdigit():
            raise ValueError(
                f"{path}: block #{block_number}: cue index is not numeric: {index!r}"
            )
        if not TIMESTAMP_RE.match(timestamp):
            raise ValueError(
                f"{path}: block #{block_number}: malformed timestamp line: "
                f"{timestamp!r}"
            )

        text = "\n".join(lines[2:])
        if not text.strip():
            raise ValueError(f"{path}: cue {index} has empty text")

        cues.append(Cue(index=index, timestamp=timestamp, text=text))

    if not cues:
        raise ValueError(f"{path}: no cues found")

    return cues


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    original_path = Path(argv[1])
    corrected_path = Path(argv[2])

    try:
        original = parse_srt(original_path)
        corrected = parse_srt(corrected_path)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    errors: list[str] = []

    if len(original) != len(corrected):
        errors.append(
            f"cue count differs: original={len(original)} "
            f"corrected={len(corrected)}"
        )

    for position, (before, after) in enumerate(
        zip(original, corrected), start=1
    ):
        if before.index != after.index:
            errors.append(
                f"cue #{position}: index differs: "
                f"{before.index!r} != {after.index!r}"
            )
        if before.timestamp != after.timestamp:
            errors.append(
                f"cue #{position} ({before.index}): timestamp differs:\n"
                f"  original:  {before.timestamp}\n"
                f"  corrected: {after.timestamp}"
            )

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    changed = [
        (position, before, after)
        for position, (before, after) in enumerate(
            zip(original, corrected), start=1
        )
        if before.text != after.text
    ]

    print(f"OK: {len(original)} cues; structure preserved.")

    if not changed:
        print("No cue text changed.")
        return 0

    print(f"Changed cues: {len(changed)}")
    for position, before, after in changed:
        print(f"\n--- cue #{position} ({before.index}) {before.timestamp}")
        print(f"- {before.text}")
        print(f"+ {after.text}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
