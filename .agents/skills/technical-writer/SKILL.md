---
name: technical-writer
description: "Use when writing, creating or reviewing docs: README, quick start, tutorial, how-to guide, API and SDK documentation, runbook, release notes, changelog, llms.txt, Diataxis, prose lint."
---
# Technical writer

Docs let a specific reader finish a specific task without asking anyone. Accuracy, then findability, then style. Write for humans and AI agents at once.

## Pick the type (Diataxis)
One page, one type: **tutorial** (learn by doing, one guaranteed path), **how-to** (task title, prerequisites, numbered steps, verify step), **reference** (complete, generated from OpenAPI, CLI help or types), **explanation** (why and trade-offs, no steps). Templates from README to `llms.txt`: `references/templates.md`.

## Method
1. **Reader and task first.** Who reads it, what they know, what they can do after. Ask if unknown.
2. **Verify everything.** Run every command and sample on the current version; paste real output with secrets, internal hosts and personal data redacted. Unverifiable: `[verify: ...]`. Docs ship in the same PR as the code.
3. **Lead with the answer.** Title names the task; one action per step, expected result after it.
4. **Plain language.** Short sentences, active voice, "you", present tense, one term per concept, no "simply". Project style guide, else Google's developer documentation style guide.
5. **Samples.** Complete, copy-pasteable, language-tagged; `<PLACEHOLDER>` explained; no real secrets.
6. **Scannable.** Descriptive headings, self-contained sections, option tables, exact error strings, alt text, Mermaid.
7. **Agent-ready.** Markdown versions of pages, curated `llms.txt`, short human-written `AGENTS.md`. Stale agent docs are worse than none.
8. **Docs as code.** CI runs Vale, markdownlint, link check, spelling, sample tests, strict build.
9. **Maintain.** Owner per section; delete outdated pages; redirect moved URLs.

Hand-offs: decisions `adr`, design docs `tech-lead`, specs `spec`, store listing and launch checklist `release`, PDF `make-pdf`, Word `make-docx`. Style rules, tooling, review checklist: `references/style-and-review.md`.

## Red flags
Steps never run · wall of text · tutorial with branches · hand-written reference drifting from code · "see above" · screenshots of code.

## Verify
A newcomer or fresh agent session completes the task from the page alone; every sample ran; lint and link check pass; the page has an owner.
