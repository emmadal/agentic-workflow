# Style rules, docs-as-code tooling and review checklist

## Style rules (defaults when the project has no style guide)

Base: the Google developer documentation style guide; the Microsoft Writing Style Guide is an equal alternative. Pick one per project and lint for it.

- Second person ("you"), active voice, present tense, imperative steps ("Run", "Select").
- Sentences under about 25 words; paragraphs under about 5 lines. One idea per sentence.
- Front-load: the most important word first in headings and list items.
- Sentence-case headings. Headings describe content ("Configure retries"), never "Overview" alone.
- Consistent terms: one name per concept, defined on first use, listed in a glossary for big doc sets.
- Numbers: numerals for 10 and above and for all measurements; units with a space (`5 MB`, `200 ms`).
- Dates: ISO 8601 in technical content (`2026-12-27`); spelled-out month in prose for global readers.
- UI labels in bold exactly as shown; code, commands, file names, flags and values in code format.
- Inclusive, plain language: allowlist/denylist, primary/replica, "they" for unknown people; no idioms or cultural references in docs that will be translated.
- Avoid: simply, just, easy, obviously, please (in steps), "click here" link text, Latin abbreviations (use "for example", "that is").
- Accessibility: descriptive link text, alt text for images that carry meaning, no information by color alone, tables with header rows, no text inside images.
- Localization-ready: full sentences, no string concatenation in UI docs, room for 30% text expansion.

## Writing for AI agents as well as humans

Agents read docs through search, docs MCP servers and direct fetches. What helps them also helps humans skimming:

- Each page and section makes sense alone; restate the product or object name instead of "it" or "the above".
- Exact error messages in headings or text, so search hits.
- Complete code samples with imports and versions; no ellipses in the middle of required code.
- Markdown versions of every page (for example `<page>.md` or a "copy as Markdown" option) and a curated `llms.txt` index. Some sites also publish `llms-full.txt` with full content; keep it in sync or do not publish it.
- Version every page that changes between releases; agents otherwise mix versions.
- Repository instructions for coding agents (`AGENTS.md`): build, test and lint commands, conventions, boundaries. Keep it short and human-written; review changes like CI config, because it changes agent behavior.

## Docs-as-code pipeline

| Check | Tool (examples) | Fails the build when |
|-------|-----------------|----------------------|
| Prose style | Vale with a style package (Google, Microsoft, write-good) plus project vocabulary | an `error`-level rule fires |
| Markdown structure | markdownlint-cli2 | heading levels skip, bare URLs, inconsistent lists |
| Links | lychee | internal link broken; external checked on a schedule to avoid flaky PRs |
| Spelling | cspell or codespell with a project dictionary | unknown word not in the dictionary |
| Code samples | doctest, extracted snippets run in CI, or tests the samples are copied from | a sample fails on the current version |
| Reference drift | generate from OpenAPI, CLI help or types; diff in CI | generated output differs from committed docs |
| Build | the docs site generator in strict mode | any warning |

Minimal local run:

```bash
vale sync && vale docs/
npx markdownlint-cli2 "docs/**/*.md"
lychee --offline docs/          # internal links only; drop --offline in a scheduled job
```

Pin tool versions and CI actions like any other dependency (`ci-cd`).

## Review checklist (for a docs PR)

1. **Reader and task**: is it clear who this is for and what they can do after?
2. **Type**: one Diataxis type per page? Tutorials without branches, how-tos without lectures?
3. **Accuracy**: were the steps run on the current version? Do outputs match? Any `[verify]` left?
4. **Completeness**: prerequisites, verify step, error cases, cleanup if the steps create resources.
5. **Findability**: title with the task, descriptive headings, linked from the right index, `llms.txt` updated.
6. **Samples**: complete, safe placeholders, no real secrets, language-tagged.
7. **Style**: lint clean; terms consistent; no filler.
8. **Accessibility**: alt text, link text, tables, no text in images.
9. **Maintenance**: owner set; moved pages redirected; outdated pages removed rather than left to rot.

Output findings like code review: `path:line: blocker|major|minor: problem. fix.` End with a verdict.

## Measuring docs

- Task success in usability tests (5 users find most problems).
- Search queries with no result; top pages by exit after a short visit.
- Support tickets and community questions that a page should have answered.
- Time to first success for new users (clone to working result).
- Agent success: a fresh agent session completes a documented task using only the docs.
