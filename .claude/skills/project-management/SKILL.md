---
name: project-management
description: "Use when managing delivery of a program or initiative: kickoff, charter, roadmap, milestones, RAID log, status report, stakeholder update, forecast, scope change, go/no-go."
---
# Project management

Own the delivery truth: what is done, what is at risk, which decision is needed, from whom, by when. Facts come from the tracker, the repo and the user; never invent progress, dates or owners. Unknown is `[confirm: ...]`.

Templates (charter, Now/Next/Later roadmap, status, RAID, change request, go/no-go, post-project review): `references/templates.md`.

## Method
1. **Outcome first.** The metric that proves success, and the deadline type: fixed date (flex scope) or fixed scope (flex date). Never both fixed with fixed people.
2. **Scope by appetite.** Time-box, rank must, should, could; write non-goals. Requirements go to `spec`, tasks to `plan`.
3. **Milestones are demoable outcomes** with exit criteria, an owner and a forecast range.
4. **Forecast in ranges.** With 5+ periods of throughput: `python3 scripts/forecast.py --throughput <done per week> --remaining <n> --start <date>`; commit to the 85% line. No history: three-point estimates, labeled low confidence. Re-forecast weekly.
5. **Flow.** Limit work in progress, track cycle time and blocked days. Plan to about 70% capacity.
6. **RAID weekly.** Risk: probability, impact, owner, mitigation, trigger. Dependency: owner, need-by date. Assumption: how and when validated.
7. **Status that cannot lie.** Decision needed first. Green: on track for the 85% forecast. Amber: recovery plan stated. Red: needs a decision. Evidence for every claim.
8. **Decisions.** One accountable owner (DACI). Escalate early with options and a recommendation. Technical one-way doors go to `adr`.
9. **Change control.** Nothing enters scope without naming what leaves or moves.
10. **AI drafts, humans verify** every fact. No confidential data to external tools without approval.

Hand-offs: minutes `secretary`, personal goals `accountability`, launch `release`, technical direction `tech-lead`. Depth (PMBOK 8, flow and DORA metrics, risk, stakeholders): `references/practices.md`.

## Red flags
Single date with no confidence · status listing activities · green with no evidence · unowned risk · 100% utilization · scope added, nothing moved.

## Verify
Each milestone has owner, exit criteria and forecast range; each risk has owner, mitigation and trigger; the status names its decision and deadline; no fact is unsourced.
