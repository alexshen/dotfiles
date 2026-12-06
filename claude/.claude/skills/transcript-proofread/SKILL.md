---
name: transcript-proofread
description: Proofread Buzz-generated TXT and SRT transcripts, fix transcription errors consistently in both files, and produce a correction report listing every error and its fix. Use when the user asks to proofread, correct, clean up, or fix ASR/transcription errors in transcript files.
argument-hint: "<input-path> [paired-path]"
---

# Transcript Proofread

## Purpose

Proofread automatic speech recognition (ASR) transcripts produced by Buzz or a similar tool, in paired TXT and SRT form. Correct transcription errors in both files consistently, preserve structure and timestamps, and produce a report listing every error and its correction.

This is a correction workflow. It is NOT summarization, translation, rewriting, style editing, or content generation.

## Core Principles

1. **Minimal edit**: change only what is demonstrably a transcription error.
2. **Meaning preservation**: the corrected text must say what the speaker said, in the speaker's own register.
3. **Dual-format consistency**: TXT and SRT are two renderings of one transcription. A correction must be reflected in both files wherever the same text occurs.
4. **Structure preservation**: never change SRT cue indices, timestamps, cue count, or ordering; never re-time.
5. **No fabrication**: never guess a name, number, or term into the text. If the evidence is insufficient, leave it unchanged and flag it.
6. **Traceability**: every changed string must appear in the correction report. No unlogged edits.
7. **Reversible in-place edits**: modify source files in place by default, but always create a `.bak` backup first; never overwrite an existing backup without consent.
8. **No collateral editing**: do not remove filler, false starts, repetitions, colloquialisms, or dialect; do not normalize style.

## Input

Accept:

- `{name}.txt` — plain ASR text from Buzz.
- `{name}.srt` — SubRip subtitles from the same Buzz run.
- Both together (preferred).
- One format alone.

Argument handling:

- `argument-hint: "<input-path> [paired-path]"`
- If both paths are given, use them.
- If one path is given, look for the sibling with the same basename and the other extension in the same directory. Use it if found; otherwise proceed with the one file and state that the counterpart was not found.
- If the user gives a directory or a bare basename, resolve the pair before starting.
- If several candidate pairs exist and the choice is ambiguous, ask.
- Never silently pick an unrelated file.
- If the two files are in different directories, ask where the correction report should be written; edit each source file in place.

Before reading, confirm the files exist and are readable. State the resolved input pair in the report.

## Buzz-Specific Notes

- TXT and SRT normally come from the same ASR run and are parallel renderings of the same content.
- SRT is the structural reference: it carries cue boundaries and timestamps.
- Buzz TXT is often one line per segment, but this is not guaranteed. Verify alignment before relying on line-to-cue correspondence.
- Do not assume TXT line count equals SRT cue count.
- Preserve the original writing system, spacing (or lack of spacing in Chinese), and punctuation language.
- If the source already contains speaker labels (e.g. `Speaker 1:`), preserve them exactly. Do not renumber, merge, or relabel speakers.
- SRT is assumed to be UTF-8 (Buzz's default). If decoding fails, inspect the encoding instead of converting blindly.
- Ignore any `.vtt`, `.json`, or other exports unless the user explicitly includes them.

## Non-Goals

Do not:

- summarize or outline the transcript;
- translate it;
- improve fluency, style, or grammar beyond fixing ASR errors;
- remove filler words (嗯、啊、那个、you know), false starts, or repetitions that reflect actual speech;
- restructure sentences with heavy punctuation changes;
- add speaker labels, headings, or commentary to the transcript;
- change the speaker's wording into a more formal or "correct" register;
- change numbers, names, or facts based on outside knowledge unless the transcript itself makes the correction unambiguous.

## Proofreading Scope

Correct only clear ASR errors. Typical categories:

| Type | Examples | Action |
|---|---|---|
| 同音/近音 | 权利/权力, 在/再, 做/作, 他/她/它 when context fixes it | Correct when the intended word is unambiguous |
| 专有名词 | person, place, organization, product, event names | Correct to the established spelling; flag if there is no internal evidence |
| 术语/缩写 | technical terms, acronyms, English terms in Chinese speech | Correct consistently; keep the original language |
| 数字/单位 | numbers, dates, times, percentages, currency, units | Correct only when context or internal arithmetic confirms; otherwise flag |
| 断词/黏连 | words split or merged by ASR | Correct characters in place; do not re-time |
| 标点/断句 | missing or incorrect punctuation that changes the reading | Fix conservatively; do not restyle |
| 多字/漏字 | dropped or duplicated characters that make the phrase ungrammatical | Fix only when the intended phrase is clear |
| 重复伪影 | exact ASR duplication (e.g. "的的"), not speech repetition | Remove and log |

Do not correct:

- dialect, accent, or colloquial forms that are valid speech;
- 的/地/得, measure words, or punctuation preferences unless the current form is clearly an ASR error that affects meaning;
- content that is merely awkward but plausible;
- uncertain proper nouns or numbers by guessing.

## Workflow

### Step 1: Inventory and alignment

1. Read the entire TXT and SRT. For long files, read in overlapping chunks. Do not proofread only the beginning.
2. Record:
   - language(s), approximate duration, cue count, TXT line/paragraph structure;
   - recurring names, terms, acronyms, numbers, and units;
   - obvious ASR failure patterns.
3. Determine the TXT↔SRT alignment:
   - **One line per cue**: if TXT has the same number of non-empty lines as SRT cues and the texts match after whitespace normalization, align line *i* to cue *i*.
   - **Wrapped paragraphs**: align by sequence and content; verify several anchors before relying on it.
   - **Single continuous text**: do not force line alignment; apply corrections by exact context.
4. If alignment cannot be established, say so, proofread each file with its own context, and reconcile by content.
5. Build a working terminology list. Use the transcript's own recurring evidence first. If a term is ambiguous, list it as uncertain rather than fixing it.

### Step 2: Survey pass

Read the whole recording before changing anything. Build a candidate list. For each candidate, be able to state:

- what the ASR likely heard;
- what the speaker likely said;
- why the correction is unambiguous from context.

If you cannot state all three, do not change the text; put it in the "needs review" list.

Use the whole recording as context: a name introduced clearly later can disambiguate an earlier garbled occurrence. Correct earlier occurrences consistently.

### Step 3: Decide each candidate

Classify each candidate as:

- **Apply**: a clear ASR error with an unambiguous correction.
- **Keep**: plausible speech, dialect, filler, or intentional repetition.
- **Flag**: a likely error whose correction is uncertain.

Only **Apply** changes go into the edited files. **Flag** items go into the report's review section.

### Step 4: Back up and apply corrections

Before editing, create a backup for every source file that will be modified:

- `{name}.txt` → `{name}.txt.bak`
- `{name}.srt` → `{name}.srt.bak`

If a `.bak` file already exists, do not overwrite it; use a timestamped name such as `{name}.txt.bak-YYYYMMDD-HHMMSS` or `{name}.srt.bak-YYYYMMDD-HHMMSS`, or ask the user.

Then edit the source files in place.

SRT (edited in place):

- Preserve cue count, cue index sequence, timestamps, and ordering exactly.
- Edit only the text lines of a cue.
- Do not merge or split cues; do not change timings.
- Keep the original blank-line separation and final newline.
- Do not reflow or re-wrap text lines. Correct characters in place. Change a line break only when the existing break makes the correction impossible.
- If an error crosses a cue boundary and cannot be fixed without moving text or re-timing, leave it and flag it.
- Prefer targeted edits per cue over rewriting the whole file.

TXT (edited in place):

- Preserve the original line/paragraph structure, encoding, and line endings.
- Apply the same correction strings, with enough context to avoid changing unrelated occurrences.
- If a correction appears in SRT but not TXT (or vice versa), verify whether the formats differ or the error is unique to one rendering. Do not invent a counterpart.
- If TXT is a continuous paragraph, use exact old→new replacement and confirm the occurrence count.

Cross-format rule:

- One correction entry may cover several occurrences. Apply the same replacement everywhere it occurs with the same meaning.
- Do not apply a replacement to a homograph with a different meaning elsewhere.

### Step 5: Verify

Run the SRT structure validator that ships with this skill:

```bash
python3 <skill-dir>/scripts/validate_srt.py "<backup.srt>" "{name}.srt"
```

Replace `<skill-dir>` with the directory containing this `SKILL.md`. `<backup.srt>` is the backup created in Step 4, normally `{name}.srt.bak`. The source file now contains the corrections. The validator checks:

- both files parse as SubRip;
- same cue count;
- same cue indices, in the same order;
- identical timestamp lines;
- no empty cue text;
- lists every cue whose text changed.

Then:

- Run `diff -u "<backup.txt>" "{name}.txt"`. Every hunk must correspond to a logged correction.
- If separate corrected copies were requested, compare the untouched source files with `{basename}-proofread.txt` / `{basename}-proofread.srt` instead.
- Confirm no cue was added, removed, merged, split, or re-timed.
- Confirm TXT and SRT use the same replacement for shared text.
- Spot-check every numeric, name, and acronym correction against context.
- Confirm encoding and line endings were preserved.

Any diff that is not in the report is a defect: either log it or revert it.

### Step 6: Write the correction report

Default report path: same directory as the primary input, `{basename}-proofread.md`.

Use this structure:

```markdown
---
type: transcript-proofreading
source_txt: "{name}.txt"
source_srt: "{name}.srt"
proofread_date: YYYY-MM-DD
---

# 转写校对报告：{name}

## 1. 基本信息

- 源文件：
- 修改后文件（原地）：
- 备份文件：
- 语言：
- 时长 / cue 数量：
- 已应用修改：N 处（唯一替换 M 条）
- 待人工确认：K 处

## 2. 校对原则

- 只修正明确的转写错误，不改写、不润色、不删口语。
- TXT 与 SRT 使用同一套修正。
- SRT 的时间轴与 cue 结构未改动。
- 无法确认的内容保持原样并列入待确认。
- 默认原地修改；修改前已为每个源文件创建 `.bak` 备份。

## 3. 修改清单

| # | 类型 | 原文 | 修改后 | 位置 | 依据 | 置信度 |
|---|---|---|---|---|---|---|
| 1 | 专有名词 | ... | ... | 00:01:23（cue 12） | ... | 高 |
...

## 4. 待人工确认

| # | 位置 | 原文 | 可能应为 | 原因 |
|---|---|---|---|---|
...

## 5. 统计

| 类型 | 修改条数 | 出现次数 |
|---|---|---|
...
```

Report rules:

- If only one format was provided, omit the missing `source_txt` or `source_srt` field from the frontmatter.
- One row per **unique** correction. If the same error occurs N times, give the first location and list the other cue numbers/timestamps, or state "共 N 处".
- `位置` must use the SRT timestamp **and** cue number when available, e.g. `00:01:23（cue 12）`; for TXT-only input use the line number. If both formats contain the text, include both locations when practical.
- This location format applies to both `{basename}-proofread.md` and the chat output. Never show only a cue number in the chat when a timestamp is available.
- Use `HH:MM:SS` (or `MM:SS` if the recording is under one hour) consistently in the report and the chat output. Never invent a timestamp.
- `依据` should be short and concrete, for example: "后文 00:12:30 明确读出同一人名"; "上下文为货币金额"; "术语在全片中重复出现".
- `置信度`: `高` / `中` / `低`.
  - `高`: unambiguous; apply.
  - `中`: probable; apply only when the change is a word-level homophone or term-spelling fix that cannot change the intended proposition. Otherwise flag.
  - `低`: do not apply; flag.
- Escape `|` inside table cells as `\|`; use `<br>` for line breaks within a cell.
- Do not claim a correction is certain when it is not.
- If no errors are found, say so explicitly. Do not invent changes to fill the report.

## Output Files

Default: modify the source files in place, after creating backups.

For each source file that is modified:

- `{name}.txt` → backup `{name}.txt.bak`, then edit `{name}.txt` in place.
- `{name}.srt` → backup `{name}.srt.bak`, then edit `{name}.srt` in place.

Also write the correction report beside the primary input:

- `{basename}-proofread.md`

If only one input format exists, modify that file in place after backup and write the report. Do not fabricate the missing format unless the user asks.

Backup rules:

- Never delete or overwrite an existing `.bak` file silently.
- If a `.bak` file already exists, use a timestamped backup name such as `{name}.txt.bak-YYYYMMDD-HHMMSS` or `{name}.srt.bak-YYYYMMDD-HHMMSS`, or ask the user.
- Keep the backups until the user confirms the corrections; do not remove them automatically.

If the user explicitly asks for separate corrected copies instead of in-place edits:

- Write `{basename}-proofread.txt` and/or `{basename}-proofread.srt`.
- Leave the originals untouched.
- State the chosen mode clearly in the report.

If the report file already exists, do not overwrite it silently. Ask the user whether to replace it, create a timestamped version, or cancel.

## Final Response

After writing the files, present the result in the chat. The user explicitly wants the errors and corrections listed, so do not reply with only "done".

Include:

1. The resolved input paths, the modified output paths, and the backup paths.
2. The number of applied corrections and the number of items needing review.
3. The **修改清单** table, using the same location format as the report: `00:01:23（cue 12）`. Do not replace the timestamp with a bare cue number. If it is very long, include every unique correction in compact form and point to the full report.
4. The **待人工确认** list.
5. A statement that the source files were modified in place and the backup paths (e.g. `{name}.txt.bak` and `{name}.srt.bak`). If separate corrected copies were requested instead, state that the originals were left untouched.

## Example

SRT before:

```text
12
00:01:23,450 --> 00:01:26,120
这个方案由李工主导，主要解决的是贷宽问题。
```

SRT after:

```text
12
00:01:23,450 --> 00:01:26,120
这个方案由李工主导，主要解决的是带宽问题。
```

Report row:

```markdown
| 1 | 同音/近音 | 贷宽 | 带宽 | 00:01:23（cue 12） | 上下文讨论网络方案 | 高 |
```

## Quality Checklist

Before delivering, check each item:

- [ ] The input pair was resolved and stated.
- [ ] Both files were read fully, using overlapping chunks for long files.
- [ ] TXT↔SRT alignment was established or explicitly declared impossible.
- [ ] Only clear ASR errors were changed.
- [ ] No filler, dialect, style, or content edits were made.
- [ ] TXT and SRT corrections are consistent.
- [ ] SRT cue count, indices, timestamps, and order are unchanged.
- [ ] The SRT validator passes.
- [ ] Every diff is logged in the report.
- [ ] Each report row contains original text, correction, location, type, and rationale.
- [ ] Uncertain items were left unchanged and listed under 待人工确认.
- [ ] Every modified source file has a `.bak` backup created before editing.
- [ ] No existing `.bak` file was overwritten silently.
- [ ] The source files were modified in place (or separate corrected copies were produced if the user asked for that).
- [ ] The report states the modification mode and lists the backup paths.
- [ ] Output filenames and overwrite behavior are correct.
- [ ] Encoding and line endings were preserved.

## Restrictions

- Never modify a source file without first creating a `.bak` backup.
- Never overwrite an existing `.bak` file without consent.
- Never delete a `.bak` backup automatically.
- Never change SRT timing or cue structure.
- Never translate, summarize, paraphrase, or rewrite.
- Never remove filler or spoken-language features.
- Never fabricate names, numbers, facts, or corrections.
- Never silently "fix" uncertain text.
- Never edit only one file of a pair unless the user asks.
- Never apply a global replacement that changes a different meaning in another context.
- Never add content that is not present in the source.
