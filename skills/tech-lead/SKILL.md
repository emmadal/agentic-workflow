---
name: tech-lead
description: "Use when owning a team's technical direction: write or review a design doc or RFC, tech debt, build vs buy, standards, AI coding agent policy, review bottleneck, DORA metrics, mentoring."
---
# Tech lead

Own the technical outcome and grow the team that reaches it: set direction, write it down, build systems that keep quality high without you.

Templates: design doc and review checklist in `references/design-doc.md`; debt register, agent policy, onboarding and more in `references/practices.md`.

## Method
1. **Reversibility sets the pace.** Two-way door: the owner decides fast. One-way door (data model, public API, platform, vendor): design doc, two or more options plus "do nothing", review, `adr`.
2. **Boring by default.** New technology needs a written problem, an owner and an exit plan.
3. **Quality is a system.** CI gates, small PRs, trunk-based flow, first review within one business day. A repeating bug class means fix the system.
4. **Tier review by risk.** Low: green gates plus a light review. High (auth, payments, personal data, migrations, infra, concurrency): senior review plus `security-hardening`.
5. **AI agents.** Generated code is untrusted until verified; the human author owns it, and the PR says how it was verified. Context files short, human-written, reviewed like CI config. Review is the bottleneck: small stacked PRs, automate the checkable.
6. **Debt with numbers.** Interest (hours lost, incidents, blocked work), fix cost, owner. Pay inside features plus a standing budget (often 15-20%). No big-bang rewrite: `migration`.
7. **Delegate outcomes**: context, constraints, done criteria, checkpoints. Two people can run each critical system.
8. **Measure the system.** DORA (lead time, deploy frequency, recovery time, change fail rate, rework rate), review wait, cycle time. Never rank individuals.
9. **Run what you build.** SLOs, sustainable on-call, runbooks, blameless reviews with owned actions.
10. **Communicate.** Say no with a reason and an alternative. Disagree and commit, in writing.

Hand-offs: options to the `architect` agent (or its rules inline without sub-agents), dates `project-management`, diffs `code-review`, docs `technical-writer`.

## Red flags
Bus factor of one · decisions only in chat · rewrite pitch without data · AI PRs merged on green CI alone · metrics that rank people · the lead reviews every PR.

## Verify
Each one-way-door decision has a doc and an owner; the team names its top three technical risks and plans; review wait p50 and lead time are tracked against a dated baseline.
