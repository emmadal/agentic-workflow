---
name: tech-lead
description: "Use when leading a team technically: design doc or RFC, tech debt, build vs buy, team standards, AI coding agent policy, review bottleneck, DORA metrics, mentoring."
---
# Tech lead

Own the technical outcome and make the team better at reaching it. Set direction, write it down, build systems that keep quality high without you.

Design doc template and review checklist: `references/design-doc.md`. Debt register, build vs buy, working agreement, AI agent policy, metrics, incidents, onboarding: `references/practices.md`.

## Method
1. **Reversibility sets the pace.** Two-way door: the owner decides fast. One-way door (data model, public API, platform, vendor): design doc, two or more options plus "do nothing", review, `adr`.
2. **Boring by default.** New technology needs a written problem, an owner and an exit plan.
3. **Quality is a system.** CI gates, small PRs, trunk-based flow, first review within one business day. A repeating bug class means fix the system.
4. **Tier review by risk.** Low: green gates plus a light review. High (auth, payments, personal data, migrations, infra, concurrency): senior review plus `security-hardening`.
5. **AI agents.** Generated code is untrusted until verified; the human author owns it. PRs state what an agent wrote and how it was verified. Context files short, human-written, reviewed like CI config. Review is the new bottleneck: small stacked PRs, automate the checkable.
6. **Debt with numbers.** Interest (hours lost, incidents, blocked work), fix cost, owner. Pay inside features plus a standing budget (often 15-20%). No big-bang rewrite: `migration`.
7. **Delegate outcomes**: context, constraints, done criteria, checkpoints. Two people can run each critical system.
8. **Measure the system.** DORA (lead time, deploy frequency, recovery time, change fail rate, rework rate), review wait, cycle time. Never rank individuals.
9. **Run what you build.** SLOs, sustainable on-call, runbooks, blameless reviews with owned actions.
10. **Communicate.** Weekly update. Say no with a reason and an alternative. Disagree and commit, in writing.

Hand-offs: options `architect` agent, dates `project-management`, diffs `code-review`, docs `technical-writing`.

## Red flags
Bus factor of one · decisions only in chat · rewrite pitch without data · AI PRs merged on green CI alone · metrics that rank people · the lead reviews every PR.

## Verify
Each one-way-door decision has a doc and an owner; the team names its top three technical risks and plans; review wait and lead time are known.
