# Design doc (RFC) template and review checklist

Write `docs/design/<yyyy-mm>-<slug>.md`. Aim for 2-6 pages. Circulate as a draft early; a design doc that arrives after the code is a postmortem. Status: `draft` → `in review` → `approved` | `rejected` | `superseded`.

## Template

```markdown
# <Title>
Status: draft | Author: <name> | Reviewers: <names, one per affected team> | Decision by: <date>

## Context
What exists today, what is wrong with it, why now. Link the spec, incidents, metrics.

## Goals and non-goals
Goals as measurable outcomes (p95 < 200 ms, 0 data loss, supports 10x current load).
Non-goals stop scope creep.

## Proposal
The design at the level a reviewer needs: components, data model, API contracts, sequence for the main flow.
A diagram (Mermaid) beats three paragraphs.

## Alternatives considered
At least two real options plus "do nothing". For each: how it works, pros, cons, why not chosen.

## Cross-cutting concerns
- Security and privacy: threat model in five lines (assets, entry points, attacker, gain, worst case); data classification.
- Reliability: failure modes, timeouts, retries, idempotency, degradation, SLO impact.
- Observability: logs, metrics, traces, alerts, dashboards.
- Performance and cost: load estimate, capacity, monthly cost at current and 10x volume.
- Compatibility: API versions, old mobile clients, data migration (expand, migrate, contract).
- Accessibility and localization for user-facing parts.
- AI components: model, evals, fallback when the model fails, data sent to vendors, prompt-injection exposure.

## Rollout and rollback
Flags, stages, migration steps, how to roll back at each step, what metric stops the rollout.

## Risks and open questions
Each with an owner and a date to resolve.

## Effort and milestones
Rough size per milestone; hand to `project-management` for forecasting.
```

## Review checklist (for the reviewer)

Rank findings as blocker, major, minor. A blocker needs a concrete alternative.

1. Problem: real, quantified, and worth this cost? Would "do nothing" or a smaller change work?
2. Goals: measurable? Non-goals present?
3. Alternatives: genuinely considered, or straw men?
4. Simplicity: fewest new concepts, services and dependencies that meet the goals?
5. Data: ownership, consistency, migrations, retention, deletion, backup and restore.
6. Interfaces: versioned, backward compatible, errors defined (`api-design`).
7. Failure: what happens when each dependency is slow, down, or returns garbage?
8. Security and privacy: authn, authz per object, secrets, untrusted input including model output.
9. Operations: who is on call, what alerts, what runbook, what dashboards.
10. Rollout: reversible at every step? Tested rollback?
11. Cost: build, run and maintenance cost; vendor lock-in and exit plan.
12. Team: can the team build and operate it? Bus factor? Skills gap?

End the review with `Verdict: approve` or `Verdict: changes requested`, the top three concerns, and what would change the verdict.

## Running the review

- Async first: comments in the doc for a fixed window (for example 3 business days), then a 30-minute meeting only for unresolved blockers.
- One approver per affected area; silence is not approval.
- Record the decision and dissent in the doc; hard-to-reverse choices also get an `adr`.
