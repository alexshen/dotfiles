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

Use the following Markdown structure:

# {Title}

## 1. 内容概要

Summarize the central topic, purpose, and main conclusion in approximately 150–300 Chinese characters.

Adjust the length according to the actual content.

## 2. 核心观点

List the most important arguments or conclusions.

For each point:

- State the argument clearly.
- Explain its meaning.
- Include the reasoning or evidence supporting it.
- Add a timestamp when available.

## 3. 内容结构

Organize the discussion according to the source's actual logical structure.

Use H3 headings for major sections.

Explain the development of the discussion, important details, examples, and relationships between arguments.

Do not mechanically follow every subtitle or transcript paragraph.

## 4. 重要概念

Extract important technical terms, theories, people, events, and other concepts.

For each concept:

- Explain its meaning in the context of the source.
- Preserve the original terminology when appropriate.
- Explain how it relates to the main topic.

Only include concepts that are genuinely important to understanding the source.

## 5. 关键论证与证据

Identify the most important reasoning chains.

Where applicable, describe:

- The author's premise.
- The intermediate reasoning.
- The supporting evidence or examples.
- The resulting conclusion.

Do not present an unsupported opinion as an established fact.

## 6. 结论

Summarize the author's final position and the conclusions reached.

Do not introduce new arguments.

## 7. 值得进一步研究的问题

List questions that arise naturally from the content.

These may include:

- Unresolved issues.
- Potential weaknesses in the argument.
- Concepts requiring further study.
- Connections to other theories or fields.

Do not invent controversies merely to fill this section.

## Step 4: Quality check

Before saving, verify:

- The entire transcript has been considered.
- The summary covers all major sections.
- Important arguments and their logical relationships are preserved.
- Author opinions are not presented as objective facts.
- No unsupported information has been introduced.
- Important timestamps are accurate when available.
- Repeated or irrelevant details have been removed.
- The summary is understandable without reading the original transcript.

## Output

Save the summary as a new Markdown file.

Default output location:

`{vault}/summaries/`

Default filename:

`{source-basename}-summary.md`

If the destination directory does not exist, create it.

If a summary with the same filename already exists:

- Do not overwrite it silently.
- Ask the user whether to replace it or create a new version.

Include a source link in the summary when the original transcript is inside the Obsidian Vault.

Example:

`[[transcript-basename]]`

## Restrictions

- Never modify the original transcript.
- Never modify the original SRT file.
- Never create Wiki concept pages.
- Never execute Wiki ingestion or Wiki query workflows.
- Never automatically update Wiki indexes.
- Never fabricate timestamps, quotations, statistics, or source references.
- Do not add external research unless the user explicitly requests it.

