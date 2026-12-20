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
4. **Information density**: Remove verbal filler and redundant expressions, but preserve meaningful details, key examples, and the author's own experiences.
5. **Traceability**: Preserve timestamps for important arguments when the source contains timestamps.
6. **No Wiki operations**: Do not query, create, modify, or reorganize personal Wiki pages.
7. **Source preservation**: Never modify or overwrite the original transcript.
8. **Summary, not detailed notes**: The goal is to let a reader understand the arguments without reading the original transcript. It is not a replacement for the transcript. The core points should keep the logical nodes and key examples that support them, not retell the source paragraph by paragraph or subtitle by subtitle.
9. **Quality over count**: Section size is driven by the number of argument modules in the source and by whether each item is understandable on its own, not by hitting a fixed item count. Soft limits are review triggers, not targets to fill or cut toward.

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

- List the major argument modules in the source.
- For each module, note the claim, the reasoning or evidence, and the conclusion.
- Organize the core points by these modules, not by SRT paragraphs or timestamps.

Then write the summary using the following Markdown structure.

## Summary Granularity Budget

Only the content summary uses explicit numeric ranges. Other sections are governed by judgment criteria and soft limits.

### Content summary (内容概要)

- Short transcript (< 10 minutes or < 3000 Chinese characters): 150–250 字.
- Medium transcript (10–30 minutes or 3000–8000 Chinese characters): 250–400 字.
- Long transcript (> 30 minutes or > 8000 Chinese characters): 400–600 字.
- Adjust upward only if the source has unusually dense argumentation; adjust downward only if the source is highly repetitive.

### Other sections

Core points and important concepts are governed by the criteria and soft limits defined in their respective sections below. Do not force them to a fixed count.

## Output Structure

Use the following Markdown structure:

# {Title}

## 1. 内容概要

Summarize the central topic, purpose, and main conclusion within the budget above.

The summary should be understandable on its own and should cover the main conclusion, not just the opening topic.

## 2. 核心观点

List the most important conclusion-level claims, one item per argument module, with enough detail that each item can stand alone.

- The number of items is determined by the number of argument modules in the source. Do not force a fixed count.
- Each item begins with a bold claim followed by the source time range when available, e.g. `**{claim}**（00:00–01:28）`.
- The body explains the viewpoint in the same detail as a content-structure walkthrough: how the discussion develops, important details, and 1–2 key examples, counterexamples, or the author's own experiences per module when they carry real information. Do not reduce items to abstract labels.
- Each item must be understandable on its own, without reading the rest of the summary.
- Weave the reasoning and supporting evidence into the explanation naturally; do not use a separate premise → reasoning → evidence → conclusion breakdown.
- Do not mechanically follow every subtitle or transcript paragraph, and do not retell the source section by section.
- Soft limit: if there are more than 10 items, review whether a single module has been split too finely or whether some items are repetitive and can be merged.

## 3. 重要概念

Extract important technical terms, theories, people, events, and other concepts.

- Include only concepts that are genuinely necessary for understanding the source. Do not include terms that appear but do not affect comprehension.
- For each concept, explain its meaning in the context of the source.
- Preserve the original terminology when appropriate.
- Explain how it relates to the main topic.
- Define each concept only once. Do not repeatedly redefine it in later sections.
- Soft limit: if there are more than 15 concepts, review whether some can be explained inline in the body instead of being listed separately.

## 4. 结论

Summarize the author's final position and the conclusions reached.

- State only the final position.
- Do not repeat the full reasoning process.
- Do not introduce new arguments.

## 5. 值得进一步研究的问题

List questions that arise naturally from the content.

- Include only questions that are grounded in gaps, tensions, or unresolved issues in the source.
- Do not invent controversies merely to fill this section.
- Soft limit: if there are more than 6 questions, review whether some are minor variations of the same issue.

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

## Division of Labor (Deduplication)

- **Core points**: each item owns its claim, development, key examples, and reasoning once; do not repeat the claim in a separate structure or argument section.
- **Conclusion**: only the final position, not the reasoning process.
- **Concepts**: define once; use the term thereafter without redefining it.
- Deduplication means division of labor, not aggressive compression. Do not delete key examples just to shorten the summary.

## Step 4: Quality check

Before saving, check each item:

- [ ] The entire transcript has been considered.
- [ ] The summary covers all major sections and major argument modules.
- [ ] The content summary falls within the range for the appropriate length tier.
- [ ] Core points are organized by argument modules, each item starts with a bold claim and a source time range when available, and each item is understandable on its own.
- [ ] Each core point explains how the discussion develops and includes 1–2 key examples or author experiences per module where they carry real information, rather than a bare label.
- [ ] Core points are not organized paragraph-by-paragraph, and any count above 10 items has been reviewed for over-splitting or mergeable repetition.
- [ ] Important concepts include only concepts necessary for understanding the source, are defined once, and any count above 15 has been reviewed for inline explanation instead of separate listing.
- [ ] Further questions are grounded in the source and any count above 6 has been reviewed for minor variations.
- [ ] 3–5 timestamps have been spot-checked against the source; no fabricated timestamps.
- [ ] Source link format is consistent: Vault double link or external relative link, not mixed.
- [ ] Author opinions, factual statements, and the summarizer's interpretation are distinguished.
- [ ] No unsupported information or external research has been introduced.
- [ ] Incomplete or uncertain transcript passages are handled conservatively; no reconstruction.
- [ ] If the destination file already exists, the user has been asked whether to replace it, create a new version, or cancel.
- [ ] The original transcript has not been modified, and no Wiki page has been created.
- [ ] The summary is clearly shorter than the source but still preserves the major argument modules. If the summary approaches the source length, check whether it has degenerated into paragraph-by-paragraph retelling. If the summary is much shorter than the source but the main arguments are hard to follow, check whether it has been compressed too aggressively.

## Output

Save the summary as a new Markdown file.

Output location (keep the folder structure):

- If the transcript files are in `{parent}/{dirname}/`, save the summary as `{parent}/{dirname}-summary.md`.
- The summary is named after the directory containing the transcript, not the transcript filename, and is placed in that directory's parent.
- Example: transcripts in `A/.../B/` → summary at `A/.../B-summary.md`.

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

{按长度分档：主题、目的、主要结论。}

## 2. 核心观点

1. **{结论性主张}**（{HH:MM:SS–HH:MM:SS}）
   {详细阐述：该观点如何展开、关键细节、1–2 个有信息量的例子/反例/作者经历、与相邻观点的关系。}
2. ...

## 3. 重要概念

- **{概念}**：{在原文语境中的含义，与主题的关系。}

## 4. 结论

{作者最终立场，不重复论证过程。}

## 5. 值得进一步研究的问题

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
- Do not compress the summary to the point where key examples and main argument modules are lost.
