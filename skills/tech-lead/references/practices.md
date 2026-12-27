# Tech lead practices and templates (current as of December 2026)

## Tech debt register

```markdown
| ID | Debt | Interest (cost now) | Fix cost | Risk if ignored | Owner | Plan | Status |
|----|------|--------------------|----------|-----------------|-------|------|--------|
| TD1 | Orders service has no integration tests | 2 escaped bugs/month, ~6 h/week manual QA | 5 days | Payment regression | Ana | Add tests per touched endpoint + 2-day spike in sprint 3 | Open |
| TD2 | Node 20 runtime past end of life | Security patches stop | 3 days | Unpatched CVEs | Lee | Upgrade with `migration` skill, canary first | Planned |
```

- Interest is what the debt costs today. Rank by interest ÷ fix cost.
- Pay it as part of features (touch it, test it, improve it) plus a standing budget. Agree the budget with product once, not every sprint.
- Show impact after paydown (fewer incidents, faster lead time) to keep the budget.

## Build vs buy

| Factor | Build | Buy / adopt |
|---|---|---|
| Core differentiator? | Yes: build | No: buy |
| Total cost (3 years) | people + infra + on-call | license + integration + vendor management |
| Time to value | | |
| Lock-in and exit plan | | data export, contract terms, open standards |
| Security and compliance | | SOC 2 or ISO 27001 report, data residency, DPA |
| Maintenance and on-call | | vendor SLA, support quality |

Open-source dependency checks: maintained (recent releases, more than one maintainer), license compatible, provenance and signatures where the ecosystem supports them, no install scripts you do not need, OpenSSF Scorecard as a signal.

## Working agreement (team standards)

```markdown
- Definition of done: criteria met, tests, docs, observability, flag or backward compatible, reviewed, deployed to staging.
- PRs: about 400 changed lines max, the repo-wide limit in `git-workflow` (review quality drops past that); one logical change; draft until CI is green.
- Review: first response within 1 business day; author resolves or explains every comment; two reviewers for high-risk tiers.
- Branching: trunk-based, short-lived branches, no direct pushes to main, no force-push on shared branches.
- On-call: rotation of at least 5 people, handoff notes, paid or time-off compensation, actionable alerts only.
- Meetings: async by default; decisions written down.
- AI agents: see the agent policy below.
```

## AI coding agent policy

Agentic coding is normal practice in 2026. The tech lead's job is to make it safe and actually faster end to end, not only faster at typing. Research and field reports agree that review, integration and decisions become the bottleneck, and that strong engineering foundations (small batches, version control discipline, a good internal platform, clear AI policy, accessible internal data) decide whether AI improves delivery.

```markdown
# Agent policy | owner <tech lead> | reviewed <date>
## Allowed without extra approval
Tests, refactors behind tests, docs, scaffolding, dependency bumps through the normal bot, bug fixes with a regression test.
## Needs a design doc or issue first
New services, schema changes, public API changes, new dependencies, infra changes.
## Risk tiers for review
- Tier 1 (low): docs, tests, internal tools. Gates green + one reviewer.
- Tier 2 (normal): product code. Gates green + one reviewer who ran it or read the tests closely.
- Tier 3 (high): auth, payments, personal data, crypto, migrations, CI/CD, infra, concurrency. Senior reviewer + security review; agent output treated as untrusted.
## Evidence in every agent-assisted PR
What the agent did, what the human verified (commands run, tests added, manual checks), known gaps.
## Permissions
Agents run with least privilege: no production credentials, no direct pushes to main, destructive commands need approval, network and secrets scoped. Review MCP servers and plugins like dependencies.
## Context files
AGENTS.md and similar: short, written by humans, reviewed like CI config. Remove instructions that no longer earn their tokens.
## Security references
OWASP Top 10 for LLM Applications (2025) and OWASP Top 10 for Agentic Applications (2026); the agentic list covers goal hijack through injected content, tool misuse, identity and privilege abuse, agentic supply chain, unexpected code execution, memory and context poisoning, insecure inter-agent communication, cascading failures, human-agent trust exploitation, rogue agents.
```

Signals the policy works: review wait time flat or falling, change fail rate and rework rate flat or falling while throughput rises, no secret or production incident from an agent.

## Delivery metrics

- DORA software delivery metrics (dora.dev): change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate.
- Add: PR review wait time (first response, approval), PR size distribution, flaky test rate, build time, time to first PR for new hires.
- Use them to find the bottleneck, pick one experiment, measure again after 2-4 weeks. Never as targets for individuals (Goodhart).

## Incidents

Roles for a serious incident: incident commander (coordinates, decides), operations lead (hands on keyboard), communications lead (status page, stakeholders), scribe (timeline). The tech lead is often commander, rarely the one typing.

1. Mitigate first: rollback, flag off, scale, failover.
2. Communicate on a fixed cadence (every 30 minutes for major incidents).
3. Blameless review within 5 business days: timeline, impact, contributing factors, what went well, actions with owners and dates. Track actions to done.

## Onboarding (30 days)

- Day 1: access, local setup works from the README in under an hour (fix the README if not), buddy assigned.
- Week 1: first small PR merged; shadow on-call or a deploy.
- Weeks 2-3: a scoped feature with a design note; pair with two different people.
- Week 4: own a small area; give feedback on onboarding docs (`technical-writer`).

## Growing people

- Delegate the problem with context and constraints, not the solution. Agree checkpoints.
- Stretch assignments with support: lead a design doc, run an incident review, own a migration.
- Feedback: specific, timely, about behavior and impact. Praise in public, correct in private.
- Staff-level work: write strategy and design docs, unblock other teams, mentor; measure your impact by the team's output.
