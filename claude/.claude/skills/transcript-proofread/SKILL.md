---
name: transcript-proofread
description: Proofread Buzz-generated TXT and SRT transcripts, fix transcription errors consistently in both files, and present a correction list in chat without writing a Markdown report file. Use when the user asks to proofread, correct, clean up, or fix ASR/transcription errors in transcript files.
argument-hint: "<input-path> [paired-path]"
---

# Transcript Proofread

## Purpose

Proofread automatic speech recognition (ASR) transcripts produced by Buzz or a similar tool, in paired TXT and SRT form. Correct transcription errors in both files consistently, preserve structure and timestamps, and report every error and its correction in the chat response. Do not write a Markdown report file.

This is a correction workflow. It is NOT summarization, translation, rewriting, style editing, or content generation.

## Core Principles

1. **Minimal edit**: change only what is demonstrably a transcription error.
2. **Meaning preservation**: the corrected text must say what the speaker said, in the speaker's own register.
3. **Dual-format consistency**: TXT and SRT are two renderings of one transcription. A correction must be reflected in both files wherever the same text occurs.
4. **Structure preservation**: never change SRT cue indices, timestamps, cue count, or ordering; never re-time.
5. **No fabrication**: never guess a name, number, or term into the text. If the evidence is insufficient, leave it unchanged and flag it.
6. **Traceability**: every changed string must appear in the correction list. No unlogged edits.
7. **In-place edits without backups**: modify source files directly in place; do not create `.bak` or other backup files beside the source files.
8. **No collateral editing**: keep false starts, repetitions, colloquialisms, and dialect; do not normalize style. Removing non-semantic filler interjections and cue-ending punctuation are the only intentional cleanups, and they follow the "Subtitle Cleanup Rules" section.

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
- If the two files are in different directories, edit each source file in place.

Before reading, confirm the files exist and are readable. State the resolved input pair in the chat response.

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
- remove fillers beyond the interjection cleanup defined in "Subtitle Cleanup Rules"; remove false starts or repetitions that reflect actual speech;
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

### Subtitle Cleanup Rules

In addition to ASR error corrections, apply these two cleanups and log them in the correction list like any other change.

**Cue-ending punctuation (SRT)**

- Remove trailing punctuation from the last text line of each SRT cue: `。`, `，`, `、`, `；`, `：`, `！`, `？`, `…`, `,`, `.`, `!`, `?`, `;`, `:`.
- Remove only punctuation at the very end of the cue text. Do not touch punctuation inside a cue or opening quotes/brackets.
- Trim trailing whitespace left after removal.
- Never delete a cue or leave its text empty; if a cue contains only punctuation, keep it unchanged and flag it.
- This is an SRT formatting rule: do not strip punctuation at line or sentence ends in TXT. It is exempt from the TXT↔SRT identical-text rule.

**Filler interjections (TXT and SRT)**

- Remove hesitation/filler interjections such as 嗯、啊、哦、呃、额、唔、噢 (including repeated or stretched forms like 嗯嗯、啊啊) when they carry no meaning: utterance-initial hesitation, filled pauses between clauses, or standalone verbal tics.
- Also remove the pause punctuation that becomes orphaned with the filler (e.g. `嗯，我们开始` → `我们开始`).
- Keep interjections that carry meaning or pragmatic function, for example:
  - 嗯/哦 as an affirmative or acknowledgement response (e.g. answering a question);
  - 哦 as a realization marker (e.g. `哦，原来是这样`);
  - sentence-final modal particles such as 啊、哦、呀 that shape tone or mood (e.g. `好啊`, `可以哦`);
  - exclamations or emotional interjections (e.g. `啊！好疼`);
  - interjections embedded in a word or fixed expression.
- If a filler-only occurrence would leave a cue or TXT line empty, keep it unchanged and flag it.
- When unsure whether an interjection is filler or meaningful, keep it and put it in 待人工确认.
- Apply the same filler removals in TXT and SRT.

Do not correct:

- dialect, accent, or colloquial forms that are valid speech (outside the Subtitle Cleanup Rules);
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
- **Keep**: plausible speech, dialect, meaningful interjection, or intentional repetition.
- **Flag**: a likely error whose correction is uncertain.

Only **Apply** changes go into the edited files. **Flag** items go into the 待人工确认 section.

### Step 4: Apply corrections

Do not create backup files beside the source files. Before editing, save an ephemeral snapshot of each source file in a system temporary directory (for example `mktemp -d`), used only for verification in Step 5 and deleted afterwards.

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
python3 <skill-dir>/scripts/validate_srt.py "<snapshot.srt>" "{name}.srt"
```

Replace `<skill-dir>` with the directory containing this `SKILL.md`. `<snapshot.srt>` is the ephemeral pre-edit snapshot created in Step 4. The source file now contains the corrections. The validator checks:

- both files parse as SubRip;
- same cue count;
- same cue indices, in the same order;
- identical timestamp lines;
- no empty cue text;
- lists every cue whose text changed.

Then:

- Run `diff -u "<snapshot.txt>" "{name}.txt"`. Every hunk must correspond to a logged correction.
- If separate corrected copies were requested, compare the untouched source files with `{basename}-proofread.txt` / `{basename}-proofread.srt` instead.
- Confirm no cue was added, removed, merged, split, or re-timed.
- Confirm TXT and SRT use the same replacement for shared text.
- Spot-check every numeric, name, and acronym correction against context.
- Confirm encoding and line endings were preserved.

Any diff that is not in the correction list is a defect: either log it or revert it.

Delete the ephemeral snapshots after verification. Do not leave backup files in the source directory.

### Step 6: Present the correction list

Do not write a `{basename}-proofread.md` (or any report) file. Present the correction list in the chat response. It contains the two tables defined by the Final Response section.

**Output format is mandatory**: both lists must be Markdown tables with the exact header and separator rows shown below. Never render entries as field blocks, bullet lists, or numbered blocks (e.g. `#: 1` / `类型: ...` / `原文: ...` / `────`). Wide tables or long lists are not a reason to switch format; still output every row in the table.

| # | 类型 | 原文 | 修改后 | 位置 | 依据 | 置信度 |
|---|---|---|---|---|---|---|
| 1 | 专有名词 | ... | ... | 00:01:23（cue 12） | ... | 高 |

| # | 位置 | 原文 | 可能应为 | 原因 |
|---|---|---|---|---|
| 1 | ... | ... | ... | ... |

List rules:

- One row per **unique** correction. If the same error occurs N times, give the first location and list the other cue numbers/timestamps, or state "共 N 处".
- `位置` must use the SRT timestamp **and** cue number when available, e.g. `00:01:23（cue 12）`; for TXT-only input use the line number. If both formats contain the text, include both locations when practical.
- Never show only a cue number when a timestamp is available.
- Use `HH:MM:SS` (or `MM:SS` if the recording is under one hour) consistently. Never invent a timestamp.
- `依据` should be short and concrete, for example: "后文 00:12:30 明确读出同一人名"; "上下文为货币金额"; "术语在全片中重复出现".
- Cue-ending punctuation removals and filler removals are logged too; use 类型 `标点` and `语气词` respectively. Group identical removals and list all cue numbers/timestamps or state "共 N 处".
- `置信度`: `高` / `中` / `低`.
  - `高`: unambiguous; apply.
  - `中`: probable; apply only when the change is a word-level homophone or term-spelling fix that cannot change the intended proposition. Otherwise flag.
  - `低`: do not apply; flag.
- Escape `|` inside table cells as `\|`; use `<br>` for line breaks within a cell.
- Do not claim a correction is certain when it is not.
- If no errors are found, say so explicitly. Do not invent changes to fill the list.

## Output Files

Default: modify the source files directly in place, without creating backup files.

For each source file that is modified:

- `{name}.txt` → edit `{name}.txt` in place.
- `{name}.srt` → edit `{name}.srt` in place.

Do not write a `{basename}-proofread.md` report file. Present the correction list in the chat response only.

If only one input format exists, modify that file in place and present the correction list. Do not fabricate the missing format unless the user asks.

Backup rule:

- Do not create `.bak` or other backup files beside the source files. Verification uses ephemeral snapshots in the system temporary directory only, deleted after verification.

If the user explicitly asks for separate corrected copies instead of in-place edits:

- Write `{basename}-proofread.txt` and/or `{basename}-proofread.srt`.
- Leave the originals untouched.
- State the chosen mode clearly in the chat response.

## Final Response

After writing the files, present the result in the chat. The user explicitly wants the errors and corrections listed, so do not reply with only "done".

Include:

1. The resolved input paths and the modified output paths.
2. The number of applied corrections and the number of items needing review.
3. The **修改清单** section (same heading, table header, separator row, columns, escaping, and row order):

   ```markdown
   ## 修改清单

   | # | 类型 | 原文 | 修改后 | 位置 | 依据 | 置信度 |
   |---|---|---|---|---|---|---|
   | 1 | ... | ... | ... | 00:01:23（cue 12） | ... | 高 |
   ```

   Use the location format `00:01:23（cue 12）`. Do not replace the timestamp with a bare cue number. If it is very long, still include every unique correction.

   Hard format rules:
   - The section body must be a Markdown table with the exact header `| # | 类型 | 原文 | 修改后 | 位置 | 依据 | 置信度 |` and separator `|---|---|---|---|---|---|---|`.
   - Every correction must be one table row starting and ending with `|`. Never use field-block/list format such as `#: 1`, `类型: ...`, `原文: ...`, `位置: ...`, or `────────` separators.
   - Never omit, reorder, or rename columns, and never split a correction across multiple lines outside a table row.
   - If the content is too long for comfortable rendering, keep the table format and repeat the header row in additional tables; do not convert rows into lists.
   - Heading must be exactly `## 修改清单`.
4. The **待人工确认** section:

   ```markdown
   ## 待人工确认

   | # | 位置 | 原文 | 可能应为 | 原因 |
   |---|---|---|---|---|
   | 1 | ... | ... | ... | ... |
   ```

   If there are no items, keep the heading and table header and state explicitly that nothing needs review; do not invent rows. The same hard format rules apply: exact heading `## 待人工确认`, exact table header and separator, one table row per item, never field-block/list format.
5. A statement that the source files were modified in place and no backup files were created. If separate corrected copies were requested instead, state that the originals were left untouched.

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

Correction row:

```markdown
| 1 | 同音/近音 | 贷宽 | 带宽 | 00:01:23（cue 12） | 上下文讨论网络方案 | 高 |
```

## Quality Checklist

Before delivering, check each item:

- [ ] The input pair was resolved and stated.
- [ ] Both files were read fully, using overlapping chunks for long files.
- [ ] TXT↔SRT alignment was established or explicitly declared impossible.
- [ ] Only clear ASR errors were changed.
- [ ] Only non-semantic filler interjections were removed; meaningful interjections, dialect, style, and content were preserved.
- [ ] Trailing punctuation was removed from every SRT cue end, and no cue text became empty.
- [ ] TXT and SRT corrections are consistent.
- [ ] SRT cue count, indices, timestamps, and order are unchanged.
- [ ] The SRT validator passes.
- [ ] Every diff is logged in the correction list.
- [ ] Each correction row contains original text, correction, location, type, and rationale.
- [ ] The 修改清单 and 待人工确认 sections are rendered as Markdown tables with the exact headers, not field-block lists.
- [ ] Uncertain items were left unchanged and listed under 待人工确认.
- [ ] No `.bak` or other backup files were created beside the source files.
- [ ] Ephemeral verification snapshots were deleted after verification.
- [ ] The source files were modified in place (or separate corrected copies were produced if the user asked for that).
- [ ] The chat response states the modification mode.
- [ ] No `{basename}-proofread.md` or other report file was created.
- [ ] Encoding and line endings were preserved.

## Restrictions

- Never create `.bak` or other backup files beside the source files.
- Never leave ephemeral verification snapshots behind.
- Never change SRT timing or cue structure.
- Never translate, summarize, paraphrase, or rewrite.
- Never remove spoken-language features other than non-semantic filler interjections; never remove interjections that carry meaning.
- Never strip punctuation inside an SRT cue or between cues; only trailing punctuation at the cue end.
- Never delete a cue or leave cue text empty.
- Never fabricate names, numbers, facts, or corrections.
- Never silently "fix" uncertain text.
- Never edit only one file of a pair unless the user asks.
- Never apply a global replacement that changes a different meaning in another context.
- Never add content that is not present in the source.
