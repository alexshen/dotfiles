#!/usr/bin/env python3
"""Write chapter markers into a video file without re-encoding.

Usage:
    python3 set_chapters.py VIDEO CHAPTERS.json [--output PATH]
                            [--replace-existing] [--dry-run]

CHAPTERS.json:
    [
      {"start": "00:00", "title": "First chapter"},
      {"start": "01:28", "title": "Second chapter"}
    ]

Times use MM:SS or HH:MM:SS (optional fractional seconds). Chapters are
contiguous: each chapter ends at the next chapter's start, and the last
chapter ends at the video duration. Do not pass an "end" field.

Behavior:
  - reads duration, streams, and existing chapters with ffprobe;
  - refuses to replace existing chapters unless --replace-existing is given;
  - writes an ffmetadata file, remuxes with -c copy to a temporary file in
    the output directory, verifies chapters and streams with ffprobe, then
    atomically replaces the target;
  - by default replaces VIDEO in place; --output PATH writes a new file and
    leaves VIDEO untouched;
  - never creates backup files.

Exit status:
  0  chapters applied (or validated with --dry-run);
  1  validation, probe, or mux failure;
  2  usage error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

TIME_RE = re.compile(r"^(?:(\d+):)?(\d{1,2}):(\d{2})(?:[.,](\d{1,3}))?$")


def parse_time_ms(text: str) -> int:
    match = TIME_RE.match(text.strip())
    if not match:
        raise ValueError(f"invalid timecode: {text!r}")
    hours_text, minutes_text, seconds_text, frac_text = match.groups()
    hours = int(hours_text) if hours_text is not None else 0
    minutes = int(minutes_text)
    seconds = int(seconds_text)
    if minutes >= 60 or seconds >= 60:
        raise ValueError(f"invalid timecode: {text!r}")
    millis = int((frac_text or "0").ljust(3, "0"))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


def format_ms(ms: int) -> str:
    hours, rem = divmod(ms, 3600000)
    minutes, rem = divmod(rem, 60000)
    seconds, millis = divmod(rem, 1000)
    text = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    if millis:
        text += f".{millis:03d}"
    return text


def escape_ffmetadata(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace("=", "\\=")
        .replace(";", "\\;")
        .replace("#", "\\#")
    )


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"{name} not found in PATH")
    return path


def probe(path: Path) -> dict:
    ffprobe = require_tool("ffprobe")
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-show_chapters",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip() or f"ffprobe failed for {path}"
        )
    data = json.loads(result.stdout or "{}")
    data.setdefault("streams", [])
    data.setdefault("chapters", [])
    return data


def probe_duration_ms(probed: dict, path: Path) -> int:
    duration = probed.get("format", {}).get("duration")
    if duration in (None, "N/A"):
        raise ValueError(f"cannot determine duration of {path}")
    duration_ms = int(round(float(duration) * 1000))
    if duration_ms <= 0:
        raise ValueError(f"invalid duration for {path}: {duration!r}")
    return duration_ms


def is_chapter_stream(stream: dict) -> bool:
    if stream.get("codec_type") != "data":
        return False
    tag = stream.get("codec_tag_string", "")
    handler = stream.get("tags", {}).get("handler_name", "")
    return tag == "text" or handler == "SubtitleHandler"


def stream_signature(probed: dict) -> list[tuple[str, str]]:
    return [
        (stream.get("codec_type", ""), stream.get("codec_name", ""))
        for stream in probed.get("streams", [])
        if not is_chapter_stream(stream)
    ]


def chapter_tuples(chapters: list[dict]) -> list[tuple[int, int, str]]:
    result = []
    for chapter in chapters:
        if "start_time" not in chapter or "end_time" not in chapter:
            raise ValueError("chapter is missing start_time/end_time")
        start_ms = int(round(float(chapter["start_time"]) * 1000))
        end_ms = int(round(float(chapter["end_time"]) * 1000))
        title = chapter.get("tags", {}).get("title", "")
        result.append((start_ms, end_ms, title))
    return result


def format_chapter_line(start_ms: int, end_ms: int, title: str) -> str:
    return f"{format_ms(start_ms)} - {format_ms(end_ms)}  {title}"


def load_chapters(path: Path) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not raw:
        raise ValueError("chapters file must contain a non-empty JSON list")
    items = []
    for index, entry in enumerate(raw, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"chapter #{index}: expected an object")
        extra = set(entry) - {"start", "title"}
        if extra:
            names = ", ".join(sorted(extra))
            raise ValueError(
                f"chapter #{index}: unsupported field(s): {names}"
            )
        start = entry.get("start")
        title = entry.get("title")
        if not isinstance(start, str) or not start.strip():
            raise ValueError(f"chapter #{index}: missing start")
        if not isinstance(title, str):
            raise ValueError(f"chapter #{index}: missing title")
        normalized_title = " ".join(title.split())
        if not normalized_title:
            raise ValueError(f"chapter #{index}: empty title")
        items.append(
            {
                "start_ms": parse_time_ms(start),
                "title": normalized_title,
            }
        )
    return items


def build_chapters(items: list[dict], duration_ms: int) -> list[dict]:
    chapters = []
    previous_start = -1
    for index, item in enumerate(items):
        start_ms = item["start_ms"]
        title = item["title"]
        if start_ms < 0:
            raise ValueError(f"chapter #{index + 1}: negative start")
        if start_ms >= duration_ms:
            raise ValueError(
                f"chapter #{index + 1} ({title!r}): start "
                f"{format_ms(start_ms)} is not within video duration "
                f"{format_ms(duration_ms)}"
            )
        if start_ms <= previous_start:
            raise ValueError(
                f"chapter #{index + 1} ({title!r}): start "
                f"{format_ms(start_ms)} is not after the previous start "
                f"{format_ms(previous_start)}"
            )
        previous_start = start_ms
        chapters.append({"start_ms": start_ms, "title": title})
    for index, chapter in enumerate(chapters):
        if index + 1 < len(chapters):
            chapter["end_ms"] = chapters[index + 1]["start_ms"]
        else:
            chapter["end_ms"] = duration_ms
    return chapters


def write_metadata(chapters: list[dict], path: Path) -> None:
    lines = [";FFMETADATA1"]
    for index, chapter in enumerate(chapters):
        if index:
            lines.append("")
        lines.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={chapter['start_ms']}",
                f"END={chapter['end_ms']}",
                f"title={escape_ffmetadata(chapter['title'])}",
            ]
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="set_chapters.py",
        description="Write chapter markers into a video without re-encoding.",
    )
    parser.add_argument("video", help="input video file")
    parser.add_argument("chapters", help="JSON list of {start, title}")
    parser.add_argument(
        "--output",
        help="write to this path instead of replacing VIDEO in place",
    )
    parser.add_argument(
        "--replace-existing",
        action="store_true",
        help="allow replacing chapters already present in the video",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="validate and print the chapter plan without muxing",
    )
    args = parser.parse_args(argv[1:])

    video_path = Path(args.video).expanduser()
    chapters_path = Path(args.chapters).expanduser()
    if not video_path.is_file():
        print(f"ERROR: video not found: {video_path}", file=sys.stderr)
        return 1
    if not chapters_path.is_file():
        print(f"ERROR: chapters file not found: {chapters_path}", file=sys.stderr)
        return 1

    try:
        source_probe = probe(video_path)
        duration_ms = probe_duration_ms(source_probe, video_path)
        if not any(
            stream.get("codec_type") == "video"
            for stream in source_probe["streams"]
        ):
            raise ValueError(f"no video stream found in {video_path}")
        items = load_chapters(chapters_path)
        chapters = build_chapters(items, duration_ms)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    existing = source_probe.get("chapters", [])

    if args.dry_run:
        print(f"video: {video_path}")
        print(f"duration: {format_ms(duration_ms)}")
        print(f"chapters: {len(chapters)}")
        for chapter in chapters:
            print(
                format_chapter_line(
                    chapter["start_ms"], chapter["end_ms"], chapter["title"]
                )
            )
        if existing and not args.replace_existing:
            print(
                "NOTE: existing chapters would be replaced; "
                "--replace-existing is required to apply."
            )
        return 0

    if existing and not args.replace_existing:
        print(
            f"ERROR: {video_path} already has {len(existing)} "
            "chapter(s); pass --replace-existing to replace them:",
            file=sys.stderr,
        )
        for start_ms, end_ms, title in chapter_tuples(existing):
            print(
                "  " + format_chapter_line(start_ms, end_ms, title),
                file=sys.stderr,
            )
        return 1

    if args.output:
        output_path = Path(args.output).expanduser()
    else:
        output_path = video_path

    if not output_path.parent.is_dir():
        print(
            f"ERROR: output directory does not exist: {output_path.parent}",
            file=sys.stderr,
        )
        return 1
    if not output_path.suffix:
        print(
            f"ERROR: output path needs a container extension: {output_path}",
            file=sys.stderr,
        )
        return 1

    try:
        ffmpeg = require_tool("ffmpeg")
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    tmp_output: Path | None = None
    with tempfile.TemporaryDirectory(prefix="video-chapters-") as tmp_dir:
        metadata_path = Path(tmp_dir) / "chapters.ffmetadata"
        write_metadata(chapters, metadata_path)

        fd, tmp_name = tempfile.mkstemp(
            prefix=f".{output_path.stem}.chapters-",
            suffix=output_path.suffix,
            dir=str(output_path.parent),
        )
        os.close(fd)
        tmp_output = Path(tmp_name)

        command = [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(video_path),
            "-i",
            str(metadata_path),
        ]
        maps = []
        for stream in source_probe["streams"]:
            if is_chapter_stream(stream):
                continue
            maps.extend(["-map", f"0:{stream['index']}"])
        command.extend(maps)
        command.extend(
            [
                "-map_metadata",
                "0",
                "-map_chapters",
                "1",
                "-c",
                "copy",
                str(tmp_output),
            ]
        )

        try:
            result = subprocess.run(command, capture_output=True, text=True)
            if result.returncode != 0:
                raise RuntimeError(
                    result.stderr.strip()
                    or f"ffmpeg failed with status {result.returncode}"
                )

            output_probe = probe(tmp_output)
            output_chapters = chapter_tuples(output_probe.get("chapters", []))
            expected = [
                (chapter["start_ms"], chapter["end_ms"], chapter["title"])
                for chapter in chapters
            ]
            if len(output_chapters) != len(expected):
                raise RuntimeError(
                    "chapter count mismatch after mux: "
                    f"expected {len(expected)}, got {len(output_chapters)}"
                )
            for position, (want, got) in enumerate(
                zip(expected, output_chapters), start=1
            ):
                want_start, want_end, want_title = want
                got_start, got_end, got_title = got
                if (
                    abs(want_start - got_start) > 2
                    or abs(want_end - got_end) > 2
                    or want_title != got_title
                ):
                    raise RuntimeError(
                        f"chapter #{position} mismatch after mux: "
                        f"expected ({format_ms(want_start)}, "
                        f"{format_ms(want_end)}, {want_title!r}), got "
                        f"({format_ms(got_start)}, {format_ms(got_end)}, "
                        f"{got_title!r})"
                    )

            if stream_signature(source_probe) != stream_signature(output_probe):
                raise RuntimeError(
                    "media streams changed during mux: "
                    f"before={stream_signature(source_probe)}, "
                    f"after={stream_signature(output_probe)}"
                )

            mode_source = (
                output_path if output_path.exists() else video_path
            )
            os.chmod(tmp_output, stat.S_IMODE(mode_source.stat().st_mode))
            os.replace(tmp_output, output_path)
            tmp_output = None
        except (OSError, ValueError, RuntimeError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        finally:
            if tmp_output is not None and tmp_output.exists():
                tmp_output.unlink()

    mode = "in place" if output_path.resolve() == video_path.resolve() else "copy"
    print(f"video: {video_path}")
    print(f"output: {output_path} ({mode})")
    print(f"chapters: {len(chapters)}")
    for chapter in chapters:
        print(
            format_chapter_line(
                chapter["start_ms"], chapter["end_ms"], chapter["title"]
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
