# Documentation templates

Delete sections that do not apply. Replace every `<placeholder>`. Run every command before publishing.

## README (repository front door)

```markdown
# <name>
<One sentence: what it is and who it is for.>

<Optional badge line: build, version, license. No more than four.>

## Quick start
<Shortest path to a visible result, 3-5 commands, copy-pasteable, with expected output.>

## Install
Requirements: <runtime and version>, <OS>. <Install command per supported platform.>

## Usage
<The two or three most common tasks, each with a minimal example.>

## Configuration
| Variable | Default | Description |
|----------|---------|-------------|

## Documentation
Links to tutorial, how-to guides, reference, explanation.

## Contributing
<How to set up, test and send a change; link CONTRIBUTING.md.>

## License
<SPDX id, link to LICENSE.>
```

Test: a newcomer goes from clone to a working result in under 15 minutes on a clean machine.

## How-to guide

````markdown
# <Verb> <object> (for example "Rotate an API key")
<One line: what this achieves and when you need it.>

**Before you start:** <permissions, versions, prior steps>.

1. <One action.> 
   ```bash
   <command>
   ```
   You see: `<expected output>`.
2. <Next action.>

## Verify
<Command or observable result that proves it worked.>

## Troubleshooting
| Symptom | Cause | Fix |
|---------|-------|-----|

## Related
<Links to reference and explanation pages.>
````

## Tutorial

```markdown
# Build <something concrete> with <product>
In this tutorial you build <result> (screenshot or output). Time: <n> minutes.
You learn: <3 bullets>.
Prerequisites: <exact versions>.

## 1. <Step with a visible result>
...
## Next steps
<One recommended next tutorial or how-to.>
```

Rules: one path, no optional branches, every step ends with something the learner can see. Explanations stay one sentence; link out for more.

## Reference (API, CLI, configuration)

Generate from the source of truth (OpenAPI 3.1 or 3.2 document, Protobuf, CLI parser, type definitions) and add human examples on top. For each operation or option:

```markdown
### `<name>`
<What it does, one sentence.>
**Parameters / flags:** table with name, type, required, default, constraints, description.
**Returns / output:** shape and an example.
**Errors:** each error code or exit code, meaning, how to fix.
**Example:** request and response (or command and output), complete.
**Since:** <version>. **Deprecated:** <version, replacement, removal date> if any.
```

## Runbook (operations)

```markdown
# Runbook: <alert name or task>
**Severity / SLO affected:** <...>. **Owner:** <team>. **Last tested:** <date>.
## What this alert means
<User impact in one sentence.>
## Check
1. Dashboard: <link>. Look for <signal>.
2. Logs or traces: <query>.
## Mitigate (do these first)
1. <Rollback / flag off / scale / failover command, with expected result.>
## Diagnose
<Likely causes in order of frequency, each with how to confirm.>
## Escalate
<Who, when, how.>
## After
<Post-incident review link, follow-ups.>
```

Every alert links its runbook. A runbook no one has executed in a drill is a draft.

## Troubleshooting entry

```markdown
### <Exact error message or symptom, as the user sees it>
**Cause:** <...> **Fix:** <steps> **Prevent:** <setting or practice>.
```

Use the exact error string in the heading so search and agents find it.

## Release notes (for users)

```markdown
# <Product> <version> | <date>
## Highlights
<1-3 changes users will notice, each with why it matters and a link.>
## Breaking changes
<What breaks, who is affected, exact migration steps.>
## Improvements / Fixes
<Grouped, user language, no internal ticket jargon.>
## Deprecations
<What, replacement, removal date.>
```

## Changelog (for developers, Keep a Changelog style)

```markdown
# Changelog
All notable changes are documented here. This project follows Semantic Versioning.

## [Unreleased]
### Added
### Changed
### Deprecated
### Removed
### Fixed
### Security

## [1.4.0] - 2026-11-12
### Added
- <Change, in the imperative or past tense, consistent across the file.> (#123)
```

Newest first, ISO dates, link each version to its diff. Generate drafts from conventional commits, then edit for humans.

## llms.txt (index for AI agents, llmstxt.org format)

```markdown
# <Project>

> <One or two sentences: what it is and who it is for.>

<Optional short paragraph: key concepts or constraints an agent must know.>

## Docs
- [Quick start](https://example.com/docs/quick-start.md): install and first result
- [API reference](https://example.com/docs/api.md): every endpoint with examples

## Optional
- [Changelog](https://example.com/changelog.md): version history
```

Curate: link the pages that answer real questions, in Markdown form, with a one-line description each. Regenerate on every docs release; a stale index misleads agents.
