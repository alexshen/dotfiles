---
name: video-chapters
description: Choose chapter titles from the core viewpoints in a video transcript summary and set chapter markers in a given video. Reads each core viewpoint together with its adjacent time range, builds non-overlapping chapters, and embeds them into MP4/MOV/MKV/WEBM with ffmpeg stream copy. Use when the user asks to set, add, generate, or replace video chapters, chapter markers, or a chapter list from a transcript summary.
argument-hint: "<video-path> [summary-path]"
---

# Video Chapters

## Purpose

Derive a chapter list from the core viewpoints of a video transcript summary and write those chapters into the given video file.

The summary's core viewpoints carry the semantic structure of the recording
(`transcript-summary` writes each core viewpoint followed immediately by its
corresponding video time range, e.g. `**{claim}.**（00:00–01:28）`). Use that
pairing to pick chapter titles and chapter start times, then embed the chapters
without re-encoding the video.

The model chooses the chapter titles and resolves ambiguous selections. The
bundled script only performs mechanical validation, muxing, and verification.

## Core Principles

1. **Summary is the source**: chapter timestamps and titles come from the
   summary's core viewpoints. Never invent timestamps or claims.
2. **One viewpoint, one chapter by default**: each selected core viewpoint
   becomes one chapter; merge or skip only for a stated reason.
3. **Start times define chapters**: a chapter starts at its viewpoint's range
   start. The range end is context, not the chapter boundary; chapter ends are
   contiguous and derived from the next chapter start (or the video duration).
4. **Concise titles, faithful meaning**: distill the bold claim into a short
   chapter title in the summary's language without changing its claim.
5. **Video is modified safely**: remux with stream copy, verify chapters and
   streams, then atomically replace the target. Never re-encode by default.
6. **Never silently overwrite existing chapters**: show existing chapters and
   ask before replacing them.
7. **No backup files**: do not create `.bak` or other backup files beside the
   video. Use temporary files only and clean them up.
8. **Do not modify the summary or transcript**: read only.

## Input

Accept:

- The video file: `.mp4`, `.m4v`, `.mov`, `.mkv`, `.webm`, or any container
  ffmpeg can remux with stream copy.
- The transcript summary Markdown produced by `transcript-summary` (or a
  summary with the same core-viewpoint format).

Argument resolution:

- `argument-hint: "<video-path> [summary-path]"`
- Arguments may be given in either order; identify the video by extension and
  the Markdown file as the summary.
- If the summary path is omitted, resolve it before starting:
  1. `<video-dir>/<video-stem>-summary.md`
  2. If the video is inside a transcript folder `{parent}/{dirname}/`,
     `{parent}/{dirname}-summary.md` (the `transcript-summary` output location)
  3. A Markdown file in the video's directory or its parent that contains a
     core-viewpoint section and matches the video/transcript name.
  - If exactly one candidate matches, use it.
  - If several candidates match or none matches, ask the user for the summary
    path. Never silently pick an unrelated summary.
- If the video is missing, unreadable, or has no video stream, stop and report.
- Probe the video before choosing chapters:
  ```bash
  ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$VIDEO"
  ffprobe -v error -show_chapters -of json "$VIDEO"
  ```

## Step 1: Read the summary's core viewpoints

Read the entire summary before selecting chapters.

1. Locate the core-viewpoint section, normally `## 2. 核心观点`. If the heading
   is numbered differently, use the heading containing `核心观点`.
2. Read every numbered item in that section. Each item has the form:
   - a bold claim, e.g. `**跟大佬、跟博主下单的散户只是「局外人」。**`
   - immediately followed by the video time range for that claim, e.g.
     `（00:00–01:28）` or `（00:01:10–00:01:50）`
   - followed by a detailed explanation (may span multiple paragraphs).
3. For each item record:
   - the bold claim text;
   - the time range start and end;
   - the explanation (needed to choose a faithful short title).
4. Accept time range variants: full-width or ASCII parentheses, en dash,
   hyphen, em dash, `~`, or `至` between two timestamps; `MM:SS` or
   `HH:MM:SS`.
5. If the summary has no core-viewpoint section, or no item carries a time
   range, stop and report. Do not derive chapters from other sections or by
   reading the transcript on your own.
6. If an individual core viewpoint has no timestamp, do not invent one. Skip
   it and list it in the final report as skipped.

## Step 2: Choose chapter titles and start times

### Select chapters

- Convert every timestamped core viewpoint into a candidate chapter keyed by
  its start time.
- Sort candidates chronologically by start time, regardless of their order in
  the summary.
- Default to one chapter per core viewpoint. Keep this default; only merge or
  skip with a concrete reason:
  - Two viewpoints share the same start time: merge them into one chapter and
    choose one representative title.
  - Two viewpoints are the same claim or overlap so heavily that one chapter
    boundary would be meaningless: merge them.
  - A start time would create a tiny chapter (for example under ~20–30
    seconds) or a chapter that is a minor aside rather than an argument
    module: review whether to merge it with a neighbour or skip it.
  - A start time is at or beyond the video duration: skip it and report the
    inconsistency.
- Do not force a fixed chapter count. Typical recordings yield one chapter per
  argument module (often roughly one chapter every 1.5–3 minutes of
  substantive content); review very dense lists for over-splitting.
- Never silently drop a candidate: the final report must list skipped and
  merged viewpoints with the reason.

### Craft titles

- Base each title on the viewpoint's bold claim, using the supporting
  sentences only to disambiguate.
- Write a single-line plain-text title: no Markdown, no bold markers, no
  leading numbering or bullets, no trailing period/colon.
- Keep the summary's language. Preserve key terms, proper nouns, and quoted
  phrases in their original form (e.g. `「局外人」`).
- Keep titles concise. If the bold claim is a long full sentence, shorten it
  to a chapter phrase (for example drop "作者认为" framing or redundant
  qualifiers) without adding a claim that is not present in the viewpoint.
- Make titles unique. If two selected chapters would share a title,
  disambiguate using terms from each viewpoint.

### Check boundaries against the video

- Chapter start times must be strictly increasing and inside `[0, duration)`.
- Do not use the viewpoint's range end as the chapter end. The script makes
  each chapter end at the next chapter start; the last chapter ends at the
  video duration.
- If any timestamp in the selected viewpoints exceeds the video duration, stop
  and ask the user whether the video and summary belong together. Do not mux.
- If the video duration is much larger than the last core viewpoint's end
  (e.g. more than about 2 minutes of unaccounted content), mention the gap
  and confirm with the user before treating the extra tail as part of the
  last chapter.
- If the first chapter starts after `00:00:00`, leave it there and note the
  uncovered opening. Do not invent an opening chapter unless the user asks
  for one and provides a title.

## Step 3: Preview and apply

Write the chosen chapters to a temporary JSON file outside the video
directory (for example inside `mktemp -d`):

```json
[
  {"start": "00:00", "title": "跟单的散户只是「局外人」"},
  {"start": "01:28", "title": "近半年的下跌已经分出胜负"}
]
```

`start` is the chapter start time from the summary (`MM:SS` or `HH:MM:SS`).
Do not include an `end` field.

Preview and validate without modifying the video:

```bash
python3 <skill-dir>/scripts/set_chapters.py "$VIDEO" "$CHAPTERS_JSON" --dry-run
```

Check the preview:

- chapters are chronological, non-overlapping, and cover the intended
  modules;
- titles are concise, unique, and faithful;
- the first chapter and last chapter boundaries make sense.

Existing chapters:

- `set_chapters.py` refuses to run when the video already has chapters and
  prints them.
- If chapters already exist, show them to the user and ask whether to replace
  them, write a copy with new chapters, or cancel. Only pass
  `--replace-existing` after the user confirms replacement.

Apply:

```bash
python3 <skill-dir>/scripts/set_chapters.py "$VIDEO" "$CHAPTERS_JSON"
```

- Default mode replaces the video in place through a verified temporary file
  and atomic rename, with no backup file.
- If the user asks to keep the original untouched, add `--output PATH` to
  write a new video file with chapters and leave the original unchanged. Do
  not use `--output` unless the user wants a separate copy.
- Never fall back to re-encoding unless the user explicitly asks for it. If
  stream-copy muxing fails (unsupported container/stream combination), report
  the error; the original video is untouched.
- Delete the temporary chapters JSON and its temporary directory after the
  run.

## Step 4: Verify and report

The script already verifies the output with ffprobe: chapter count, titles,
start/end times, and unchanged media streams. If needed, re-read with:

```bash
ffprobe -v error -show_chapters -of json "$VIDEO"
```

Present the result in the chat; do not reply with only "done". Include:

1. The resolved video path and summary path, and whether the video was
   modified in place or written to a new output path.
2. The chapter list in order, each as `{编号}. {标题}（{HH:MM:SS}–{HH:MM:SS}）`,
   with the end times derived from the next chapter start / video duration.
3. The number of chapters.
4. Any skipped or merged core viewpoints and the reason.
5. Whether existing chapters were replaced, and any duration/mismatch notes.
6. A statement that streams were copied without re-encoding and no backup
   file was created.

## Helper Script

`scripts/set_chapters.py`:

```text
Usage:
  python3 set_chapters.py VIDEO CHAPTERS.json [--output PATH]
                          [--replace-existing] [--dry-run]
```

- `CHAPTERS.json`: non-empty JSON list of `{"start": "...", "title": "..."}`.
  Times: `MM:SS` or `HH:MM:SS`, optional fractional seconds. No `end` field.
- Chapters are contiguous: each ends at the next start; the last ends at the
  probed video duration.
- Uses `ffprobe`/`ffmpeg`; remuxes with `-c copy`, preserves global metadata,
  drops an old embedded chapter track when replacing chapters, and verifies
  chapter list and stream signatures before atomically replacing the target.
- `--replace-existing`: required when the input video already has chapters.
- `--output PATH`: write a new file instead of replacing VIDEO in place.
- `--dry-run`: validate and print the chapter plan without muxing.
- Exit status: `0` success, `1` validation/probe/mux failure, `2` usage error.

## Example

Summary core viewpoints:

```markdown
## 2. 核心观点

1. **跟大佬、跟博主下单的散户只是「局外人」。**（00:00–01:28）...
2. **近半年的下跌已经分出胜负。**（01:28–02:26）...
3. **渔民要持续捕捞并为寒冬留存货；看见鱼不等于抓得到。**（02:26–04:57）...
4. **钓鱼、包鱼塘、网鱼是三种结构不同的交易方式。**（04:57–10:30）...
5. **包鱼塘（套牢）不适合散户：买时以为在钓鱼，实际在包塘。**（06:54–09:44）...
```

Chosen chapters (one per viewpoint, sorted by start):

```json
[
  {"start": "00:00", "title": "跟单的散户只是「局外人」"},
  {"start": "01:28", "title": "近半年的下跌已经分出胜负"},
  {"start": "02:26", "title": "渔民要持续捕捞并为寒冬留存货"},
  {"start": "04:57", "title": "钓鱼、包鱼塘、网鱼是三种交易方式"},
  {"start": "06:54", "title": "包鱼塘（套牢）不适合散户"}
]
```

Note how viewpoint 4's range (`04:57–10:30`) and viewpoint 5's range
(`06:54–09:44`) overlap in the summary; chapters use only the start times, so
chapter 4 ends at `06:54` and chapter 5 starts there. The last chapter ends at
the video duration.

Report line format:

```text
1. 跟单的散户只是「局外人」（00:00:00–00:01:28）
2. 近半年的下跌已经分出胜负（00:01:28–00:02:26）
...
```

## Quality Checklist

Before delivering, check each item:

- [ ] Video and summary were resolved and stated.
- [ ] The entire summary's core-viewpoint section was read.
- [ ] Every chapter start time comes from a core viewpoint's adjacent time range.
- [ ] All timestamped core viewpoints are accounted for; skipped or merged ones have a reason.
- [ ] Chapters are chronological with strictly increasing starts.
- [ ] Chapter titles are concise, single-line, unique, and faithful to the viewpoint.
- [ ] Range ends were not used as chapter ends; chapter boundaries are contiguous.
- [ ] Duration mismatch was checked; any out-of-range timestamp stopped the run.
- [ ] Existing chapters were shown and user confirmation obtained before replacement.
- [ ] `set_chapters.py` succeeded and reported unchanged streams.
- [ ] No re-encoding was performed.
- [ ] No backup or temporary files remain beside the video.
- [ ] The final response lists every chapter with its time range and notes in-place vs copy output.

## Restrictions

- Never fabricate timestamps, chapter titles, or claims not present in the summary.
- Never modify the summary or transcript files.
- Never derive chapters from sections other than the core viewpoints unless the user explicitly instructs otherwise.
- Never silently overwrite existing chapters.
- Never create `.bak` or other backup files beside the video.
- Never re-encode the video unless the user explicitly requests it.
- Never mix two different summaries or videos in one run.
- Never use a range end from the summary as a chapter boundary; only start times define boundaries.
- Never leave temporary chapter or metadata files behind.
