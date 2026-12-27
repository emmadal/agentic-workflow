# Project management practices (current as of December 2026)

## Frameworks and how to use them

- **PMBOK Guide 8th edition (PMI, November 2025)** keeps the principles-and-performance-domains model of the 7th edition in a slimmer form (PMI states six principles and seven performance domains) and expects you to tailor process to the project. It also brings back process guidance, organized by focus area, as options to tailor rather than steps to run in order. Use it as a checklist of areas to cover. Check PMI for exam alignment before advising certification candidates.
- **Agile and flow (Scrum, Kanban).** Most software projects run iteratively. Kanban flow metrics are the most useful planning data a PM has: throughput, cycle time, work item age, work in progress.
- **Shape Up style appetite.** Fix time and team, vary scope. A circuit breaker at the end of the cycle: unfinished work is re-pitched, not auto-extended.
- **Outcome roadmaps.** Now / Next / Later with each item tied to a metric. Dates only where an external commitment requires one (contract, event, regulation).
- **Hybrid.** Fixed external milestones (regulatory date, launch event) with agile delivery inside. Make the fixed points explicit in the charter.

## Forecasting

1. Prefer probabilistic forecasting from throughput over effort estimates. Count finished items per week (any consistent item size; right-size by splitting anything bigger than about a week of work).
2. Run `scripts/forecast.py`:
   - "When?": `python3 scripts/forecast.py --throughput 4,6,3,5,7,4,5,6,3,5 --remaining 42 --start 2027-01-04`
   - "How much by a date?": `python3 scripts/forecast.py --throughput-file weekly_done.txt --periods 8`
   - `--json` for dashboards; `--seed` for reproducible numbers in a report.
3. Report the 85% line for commitments; show 50% only as "possible, not promised".
4. Backlog growth: add expected new items. If scope grew 20% in past projects, forecast `--remaining` × 1.2 and say so.
5. Fewer than 10 samples or a changed team: say the forecast is low confidence. No history at all: three-point estimates (optimistic, likely, pessimistic) per milestone, PERT mean `(o + 4m + p) / 6`, and replace with throughput data after 3-5 weeks.
6. Re-forecast weekly. A forecast that moves more than one period in a week is a status item, not a footnote.

## Delivery health metrics

- Flow: throughput, cycle time p85, work item age, WIP, blocked time, percentage of unplanned work.
- DORA software delivery metrics (dora.dev): change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate. Throughput and instability are both tracked; AI-assisted teams in DORA's 2025 research shipped more but saw instability rise, so watch change fail rate and rework rate when throughput jumps.
- Never use metrics to rank individuals. Use them to find system bottlenecks (review queue, environments, approvals).

## Stakeholders and communication

- Map stakeholders by influence and interest; agree cadence and channel per group (sponsor weekly, users monthly, company at milestones).
- Decision roles: DACI (Driver, Approver, Contributors, Informed) for decisions; RACI for recurring work. Exactly one Approver or Accountable.
- Bad news early, with options. A red status that arrives with two costed options is a management tool; one that arrives late is a failure.
- Meetings: agenda with the decision needed, timebox, pre-read; minutes with decisions and actions (`secretary` skill).

## Risk management

- Identify from: dependencies, new technology, vendors, regulation, single points of knowledge, data migration, app store review, peak season.
- Responses: avoid, reduce, transfer, accept. Every accepted risk has an owner who signed off.
- Triggers turn risks into issues; define them up front ("two failed vendor builds in one week").
- Regulation: check whether AI features fall under the EU AI Act or sector rules, and whether personal data changes need a privacy review. Flag for legal; do not give legal advice.

## AI and agents in project work

- Good uses: draft status from tracker exports, summarize long threads, propose RAID entries from meeting notes, generate first-pass test or launch checklists.
- Guardrails: a human verifies every date, owner and number; agent output is a draft, not a source of truth; no confidential or personal data to external tools without approval and a data agreement.
- Agentic coding raises throughput and shifts the bottleneck to review, integration and decisions. Plan review capacity and decision latency explicitly; they are now the critical path on many teams.

## Anti-patterns

- Gantt chart with precise dates for uncertain work.
- Status meetings that only read the tracker aloud.
- "We'll catch up" without a changed plan.
- Adding people late to a late project without a ramp-up cost in the forecast.
- Hidden buffers in every estimate instead of one visible project buffer.
