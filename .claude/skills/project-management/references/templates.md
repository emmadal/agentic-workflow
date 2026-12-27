# Project management templates

Copy, fill, delete what does not apply. Keep each to one screen. Write absolute dates with the weekday ("Mon 4 Jan 2027") and a time zone when people span zones.

## Charter (one page)

```markdown
# <Project> charter | v<n> | <date> | owner <name>
**Problem:** who is hurt, how much, why now (one paragraph, with a number).
**Outcome:** metric, baseline, target, by when. Example: checkout drop-off 38% to 30% by 31 Mar.
**Deadline type:** fixed date, flexible scope | fixed scope, flexible date. Reason.
**Appetite:** <n> weeks, <n> people.
**In scope:** 3-7 bullets. **Non-goals:** 3+ bullets.
**Team and roles:** sponsor (accountable), lead, engineering, design, QA, support.
**Milestones:** M1 <demoable outcome> | exit criteria | forecast range.
**Top risks:** 3 lines, each with owner and mitigation.
**Decision rights:** who decides scope, date, budget, launch.
**Cadence:** status <day>, demo <day>, RAID review <day>.
```

## Kickoff agenda (60 minutes)

```markdown
1. Why now: problem, outcome metric, appetite (5 min, sponsor)
2. Scope: in, out, non-goals; open questions with owners (15 min)
3. Milestones and first forecast range; what would move it (10 min)
4. Roles: DACI for the top decisions, RACI only where needed (10 min)
5. Top risks and dependencies into the RAID log (10 min)
6. Working agreement: cadence, channels, status day, definition of done (5 min)
7. Decisions and actions read back: owner, date (5 min)
```

## Roadmap (Now, Next, Later)

```markdown
| Now (committed, this quarter) | Next (planned, ranked) | Later (ideas, no dates) |
|-------------------------------|------------------------|-------------------------|
| <outcome>: <milestone>, 85% date | <outcome> | <problem worth solving> |
```

Only Now carries dates, and every date is a forecast range. Items move right to left as evidence arrives; review monthly with the sponsor.

## Weekly status

```markdown
# <Project> status | week of <date> | <RAG>
**Decision needed:** <question>, options A/B/C, recommendation, from <owner> by <date>. (Or "None.")
**Forecast:** 85% confident by <date> (last week <date>). Change because <reason>.
**Since last status:** outcomes, each with evidence (PR, demo link, metric).
**Next:** 3 bullets with owners.
**Risks and issues:** top 3 from RAID, with trend (new, up, down, closed).
**Metrics:** throughput <n>/week, cycle time p85 <n> days, WIP <n>, blocked <n> days.
```

RAG rules (write them in the charter so nobody argues later):
- Green: on track for the 85% forecast and the outcome metric.
- Amber: forecast or quality at risk; recovery plan with owner and date included.
- Red: target not achievable without a decision (scope, date, people, budget).

## RAID log

```markdown
| ID | Type | Description | Prob (1-5) | Impact (1-5) | Owner | Mitigation / next action | Trigger or due | Status |
|----|------|-------------|-----------|--------------|-------|--------------------------|----------------|--------|
| R1 | Risk | Payment provider sandbox unstable | 3 | 4 | Ana | Contract-test mocks; escalate to vendor | 2 failed days in a week | Open |
| A1 | Assumption | Legal approves copy by 15 Jan | - | 4 | Tom | Send draft 8 Jan | 15 Jan | Validating |
| I1 | Issue | Staging DB full | - | 3 | Lee | Expand volume | Today | In progress |
| D1 | Dependency | Auth team ships token refresh | - | 5 | Kim (auth) | Weekly sync; fallback: keep old flow | Need by 22 Jan | On track |
```

Sort risks by probability × impact. Close or merge stale rows every week.

## Change request

```markdown
# CR-<n>: <title> | requested by <name> | <date>
**Change:** what is added, removed or altered. **Why:** value, with evidence.
**Impact:** forecast moves from <date> to <date> (85%) | scope removed: <items> | people: <+n>.
**Options:** A accept and move date · B accept and drop <item> · C defer to next phase.
**Recommendation:** <option> because <reason>. **Decision:** <owner>, <date>, <option>.
```

## Go/no-go

```markdown
| Check | Owner | Evidence | Go? |
|-------|-------|----------|-----|
| Acceptance criteria met | PM | test report link | |
| Test plan exit criteria | QA | `test-plan` report | |
| Security review done | Security | findings triaged | |
| Rollback rehearsed | Eng | runbook link, rehearsal date | |
| Monitoring and alerts live | SRE | dashboard link | |
| Support and comms ready | Support | brief, FAQ, status page | |
| Legal, privacy, store review | Legal | approval | |
```

Any "no" without an accepted, owned exception means no-go. Record the decision and who made it.

## Post-project review (blameless)

```markdown
# <Project> review | <date> | facilitator <name>
**Outcome:** metric target vs actual. Delivered vs planned scope. Forecast accuracy (first 85% date vs actual).
**What worked** (repeat): 3 bullets.
**What hurt** (change): 3 bullets, each with root cause, not a person.
**Actions:** owner, due date, how we will know it worked.
```
