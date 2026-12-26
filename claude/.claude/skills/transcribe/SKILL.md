---
name: transcribe
description: Transcribe an audio or video file into SRT subtitles and plain TXT using FunASR (SenseVoice or Fun-ASR-Nano). Use when the user asks to transcribe, generate subtitles, or convert speech to text from audio/video files (转写、生成字幕、语音转文字、视频转写、音频转写).
argument-hint: "<media-path> [--model sensevoice|funasr-nano] [options]"
---

# Transcribe Audio / Video

## Purpose

Transcribe a local audio or video file into paired `.srt` and `.txt` files with
a bundled FunASR script. Supports audio (WAV, MP3, FLAC, OGG, ...) and video
(MP4, MOV, MKV, WEBM, ...). Video and non-WAV audio are decoded through
`ffmpeg` automatically; do not pre-extract audio unless the script fails.

This skill only does transcription. Do not summarize, proofread, translate, or
edit the transcript unless the user also asks (see Related Skills below).

## Core Principles

1. **Use the bundled script**: always run `<skill-dir>/scripts/transcribe.py`.
2. **Never modify the source media** or delete user files.
3. **Keep output names predictable**: default output is `<basename>.srt` and
   `<basename>.txt` beside the input file.
4. **Use the requested options**: honor explicit model, language, hotwords,
   output directory, and file name format from the user.

## Arguments

The skill accepts one required path and optional options:

- `media-path` — audio or video file path. Required.
- `--model sensevoice|funasr-nano` — default `sensevoice`.
  - `sensevoice`: fast, good for Chinese; default language `zh`.
  - `funasr-nano`: Fun-ASR-Nano, higher accuracy for Chinese/English/Japanese
    and Chinese dialects, supports `--hotwords`; default language `中文`.
- `--language LANG` — optional. SenseVoice codes such as `zh`, `en`, `ja`;
  Fun-ASR-Nano names such as `中文`, `英文`, `日文`.
- `--hotwords WORD ...` — optional (Fun-ASR-Nano only).
- `--out-dir DIR` — output directory; default is the input file's directory.
- `--name-format FORMAT` — output base name without extension. Placeholders:
  `{basename}` (input file stem), `{model}`, `{time}` (`YYYYMMDD-HHMMSS`).
  Default `{basename}`.
- `--raw` — also write the raw model result JSON (`<name>.json`).
- `--device DEVICE` — default `mps` for both models; VAD always runs on CPU.

Examples:

```text
/transcribe video.mp4
/transcribe audio.m4a --model funasr-nano
/transcribe talk.mp4 --model funasr-nano --name-format "{basename}_{model}_{time}"
/transcribe lesson.mp4 --name-format "{basename}_{time}" --out-dir ./out --raw
```

## Procedure

### 1. Resolve the input

- Resolve `media-path` to an absolute path.
- Verify the file exists. If it does not, tell the user and stop.

### 2. Resolve options

- If the user names a model or asks for higher accuracy/dialects/multilingual
  output, use `funasr-nano`. Otherwise default to `sensevoice`.
- If the user asks to include the model and/or transcription time in the file
  name, pass `--name-format "{basename}_{model}_{time}"` (or only the requested
  parts, e.g. `{basename}_{model}` / `{basename}_{time}`).
- Default output directory is the input file's directory unless the user
  specifies another one.
- If the default output files already exist and the user did not ask to
  overwrite them, add `_{model}_{time}` to the name format or confirm with the
  user before overwriting.

### 3. Run the script

Replace `<skill-dir>` with the directory containing this `SKILL.md`:

```bash
python3 "<skill-dir>/scripts/transcribe.py" "<media-path>" \
  --model sensevoice \
  --out-dir "<out-dir>" \
  --name-format "{basename}"
```

Append the optional flags only when requested or needed.

Requirements: `python3` with `funasr`/`torch`, and `ffmpeg` in `PATH` for video
or non-WAV audio. If `ffmpeg` is missing and the input is a video, report that
`ffmpeg` is required instead of guessing.

Long recordings may take several minutes. Wait for the command to finish; do
not retry or run duplicate transcriptions in parallel.

### 4. Report the result

- Report the output `.srt` and `.txt` paths (and `.json` if `--raw` was used)
  and the segment count printed by the script.
- If the script fails, report the actual error message and stop; do not claim
  a transcript was produced.

## Related Skills

After transcription, the user may want to continue with:

- `transcript-proofread` — correct ASR errors in the paired TXT/SRT.
- `transcript-summary` — summarize the transcript.
- `video-chapters` — add chapter markers to the video from a summary.
