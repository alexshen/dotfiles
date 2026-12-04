---
name: transcript-summary
description: Generate a structured, faithful summary from a video or audio transcript in TXT, SRT, or Markdown format. Use when the user asks to summarize, analyze, or extract key points from a transcript.
---

# Transcript Summary

## Purpose

Generate a structured summary of a video, lecture, interview, podcast, or other audio/video transcript.

The goal is to help the user understand the content, arguments, important concepts, and conclusions without having to read the entire transcript.

This skill is a summarization workflow, NOT a personal Wiki ingestion workflow.

## Core Principles

1. **Faithfulness**: Accurately represent the source. Never invent information, arguments, examples, or conclusions.
2. **Preserve reasoning**: Retain the author's reasoning process, not just isolated conclusions.
3. **Distinguish claims**: Clearly distinguish the author's opinions, factual statements, examples, and the model's own interpretation.
4. **Information density**: Remove verbal filler and redundant expressions, but preserve meaningful details.
5. **Traceability**: Preserve timestamps for important arguments when the source contains timestamps.
6. **No Wiki operations**: Do not query, create, modify, or reorganize personal Wiki pages.
7. **Source preservation**: Never modify or overwrite the original transcript.
8. **Summary, not detailed notes**: The goal is to let a reader understand the arguments without reading the original transcript. It is not a replacement for the transcript. The content structure should keep only the logical nodes that support the core points, not retell the source paragraph by paragraph or subtitle by subtitle.

## Input

Accept the following formats:

- `.txt`: Plain transcription text.
- `.srt`: SubRip subtitles with timestamps.
- `.md`: Markdown transcript.

If multiple formats of the same recording exist:

- Prefer TXT or Markdown for reading and summarization.
- Use SRT to identify timestamps for important content.
- Do not treat TXT and SRT as separate sources of information.

If only SRT is available, summarize it directly.

If the transcript is incomplete, corrupted, or contains obvious recognition errors, mention the limitation. Do not silently reconstruct uncertain passages.

## Workflow

### Step 1: Read the source

Read the entire transcript before generating the summary.

Identify:

- Main topic and purpose.
- Overall structure.
- Major arguments and supporting evidence.
- Important concepts and terminology.
- Examples, cases, and data.
- Final conclusions.

For long transcripts, process the content in chronological chunks, then synthesize the results into one coherent summary.

Do not summarize only the beginning or the last portion of a long transcript.

### Step 2: Understand the structure

Identify the logical organization of the content.

Possible structures include:

- Problem → Analysis → Solution.
- Background → Theory → Application.
- Claim → Evidence → Counterargument.
- Question → Discussion → Conclusion.
- Chronological narrative.

Do not force the source into a structure that does not fit.

### Step 3: Generate the summary

Before writing, first extract a brief **argument skeleton**:

- List 3–6 major argument modules.
- For each module, note the claim, the reasoning or evidence, and the conclusion.
- Organize the content structure by these modules, not by SRT paragraphs or timestamps.

Then write the summary using the following Markdown structure.

## Output Structure

Use the following Markdown structure:

# {Title}

## 1. 内容概要

Summarize the central topic, purpose, and main conclusion in approximately 150–300 Chinese characters. Do not exceed 400 Chinese characters.

Adjust the length only when the source is extremely short or extremely long, and keep it concise.

## 2. 核心观点

List the most important arguments or conclusions.

- Include 5–8 points.
- For each point, state the argument clearly in 1–3 sentences.
- Include the reasoning or evidence briefly.
- Add a timestamp when available.
- Do not expand the full reasoning chain here; leave that to Section 5.

## 3. 内容结构

Organize the discussion according to the source's actual logical structure.

- Use 3–6 H3 headings for major argument modules.
- Explain the development of the discussion, important details, examples, and relationships between arguments.
- Do not mechanically follow every subtitle or transcript paragraph.
- Do not retell the source section by section. Keep only the logical nodes that support the core points.

## 4. 重要概念

Extract important technical terms, theories, people, events, and other concepts.

- Include 5–10 concepts that are genuinely necessary for understanding the source.
- For each concept, explain its meaning in the context of the source.
- Preserve the original terminology when appropriate.
- Explain how it relates to the main topic.
- Define each concept only once. Do not repeatedly redefine it in later sections.

## 5. 关键论证与证据

Identify the most important reasoning chains.

- Include 3–5 key arguments.
- Where applicable, describe:
  - The author's premise.
  - The intermediate reasoning.
  - The supporting evidence or examples.
  - The resulting conclusion.
- You may refer to a core point by number, but do not repeat the same claim at length.
- Do not present an unsupported opinion as an established fact.

## 6. 结论

Summarize the author's final position and the conclusions reached.

- State only the final position.
- Do not repeat the full reasoning process.
- Do not introduce new arguments.

## 7. 值得进一步研究的问题

List 3–5 questions that arise naturally from the content.

These may include:

- Unresolved issues.
- Potential weaknesses in the argument.
- Concepts requiring further study.
- Connections to other theories or fields.

Do not invent controversies merely to fill this section.

## Optional Section: 转写质量说明

When the transcript is an automatic transcription, or contains obvious recognition errors, incomplete sentences, or uncertain proper nouns, numbers, or prices, add a short optional section near the beginning:

## 转写质量说明

- List obvious recognition errors or incomplete passages.
- List uncertain proper nouns, numbers, or price levels.
- State whether the summary used conservative paraphrasing for uncertain content.

Rules:

- Do not silently reconstruct uncertain passages.
- Do not fabricate quotations, numbers, or names.
- Recommend checking the video for proper nouns, numbers, and price levels when necessary.

## Timestamp Rules

- Add timestamps only for important arguments, not for every paragraph.
- Use `HH:MM:SS` or `MM:SS` consistently.
- For ranges, use `HH:MM:SS–HH:MM:SS`.
- Timestamps must come from the source file.
- If a timestamp is uncertain, do not add it. Never fabricate timestamps.

## Source Link Rules

- If the original transcript is inside the Obsidian Vault, prefer an Obsidian double link: `[[transcript-basename]]`.
- If the source is outside the Vault, use a relative Markdown link.
- Do not mix the two formats in the same summary.

Example:

`[[transcript-basename]]`

## Deduplication Rules

- **Core points**: only conclusion-level claims, not full arguments.
- **Key arguments**: use premise → reasoning → evidence → conclusion. Refer to core point numbers instead of repeating the claim.
- **Conclusion**: only the final position, not the reasoning process.
- **Concepts**: define once; use the term thereafter without redefining it.

## Step 4: Quality check

Before saving, check each item:

- [ ] The entire transcript has been considered.
- [ ] The summary covers all major sections.
- [ ] The content summary is within 150–300 Chinese characters and does not exceed 400.
- [ ] Core points are 5–8 items, each 1–3 sentences.
- [ ] Content structure uses 3–6 H3 headings and is organized by argument modules, not paragraph-by-paragraph.
- [ ] Important concepts are 5–10 items and only include necessary concepts.
- [ ] Key arguments are 3–5 items with no obvious repetition of core points.
- [ ] Further questions are 3–5 items and arise naturally from the source.
- [ ] 3–5 timestamps have been spot-checked against the source; no fabricated timestamps.
- [ ] Source link format is consistent: Vault double link or external relative link, not mixed.
- [ ] Author opinions, factual statements, and the summarizer's interpretation are distinguished.
- [ ] No unsupported information or external research has been introduced.
- [ ] Incomplete or uncertain transcript passages are handled conservatively; no reconstruction.
- [ ] If the destination file already exists, the user has been asked whether to replace it, create a new version, or cancel.
- [ ] The original transcript has not been modified, and no Wiki page has been created.
- [ ] The summary is significantly shorter than the source. If it exceeds 25% of the source length, check whether it has degenerated into detailed notes.

## Output

Save the summary as a new Markdown file.

Default output location:

`{vault}/summaries/`

Default filename:

`{source-basename}-summary.md`

Filename suggestion:

- Remove overly long `[BV...]` identifiers and transcription timestamps when they make the filename hard to read.
- Keep the video title and `-summary.md`.

If the destination directory does not exist, create it.

If a summary with the same filename already exists:

- Do not overwrite it silently.
- Ask the user whether to replace it, create a new version, or cancel.

Optional frontmatter:

```yaml
---
type: transcript-summary
source: "[[transcript-basename]]"
summary_date: YYYY-MM-DD
status: draft
---
```

Include a source link in the summary when the original transcript is inside the Obsidian Vault.

Example:

`[[transcript-basename]]`

## Example Skeleton

This skeleton shows the expected level of abstraction. It is not a template to fill mechanically.

```markdown
# {Title}

## 1. 内容概要

{150–300 字：主题、目的、主要结论。}

## 2. 核心观点

1. **{结论性主张}**（{timestamp}）
   {1–3 句解释，附简要理由。}
2. ...

## 3. 内容结构

### 3.1 {论证模块一}

{该模块的主张、关键例子、与下一模块的关系。}

### 3.2 {论证模块二}

{...}

## 4. 重要概念

- **{概念}**：{在原文语境中的含义，与主题的关系。}

## 5. 关键论证与证据

**论证一：{名称}**
- 前提：{...}
- 推理：{...}
- 证据/例子：{...}
- 结论：{...}

## 6. 结论

{作者最终立场，不重复论证过程。}

## 7. 值得进一步研究的问题

1. {由原文缺口自然引出的问题。}
```

## Restrictions

- Never modify the original transcript.
- Never modify the original SRT file.
- Never create Wiki concept pages.
- Never execute Wiki ingestion or Wiki query workflows.
- Never automatically update Wiki indexes.
- Never fabricate timestamps, quotations, statistics, or source references.
- Do not add external research unless the user explicitly requests it.
- Do not turn the summary into a paragraph-by-paragraph retelling of the transcript.
