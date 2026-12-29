---
name: security-hardening
description: "Use when reviewing code for vulnerabilities or when it handles login, input validation, auth, secret and token storage, uploads or dependencies: threat model, validate, authorize, scan."
---
# Security hardening

1. **Threat model** the change in five lines: assets, entry points, who the attacker is, what they gain, worst case.
2. **Input**: untrusted until validated for type, size, range and encoding at the boundary. Parameterize queries. Encode output for its context.
3. **AuthN/AuthZ**: check every path and object (IDOR). Deny by default; client checks are UX. Prefer passkeys (WebAuthn) and an OIDC provider over home-made passwords; OAuth 2.1 with PKCE for browser and mobile, never the implicit flow.
4. **Secrets**: never in code, logs, URLs, images or the app bundle. Use a secret manager. Rotate on exposure. Scan with gitleaks or trufflehog.
5. **Data**: TLS everywhere, encrypt sensitive data at rest, minimize collection, no PII in logs.
6. **Supply chain** (OWASP A03:2025): lockfiles, audit (`pip-audit`, `npm audit`, OSV-Scanner), remove unused, review new ones, prefer provenance. Cooldown: adopt releases after about 7 days (Dependabot `cooldown`, `minimumReleaseAge`); security fixes skip it. SBOM per release.
7. **Privacy**: collect only what you need. No PII to analytics or LLM vendors without consent and an agreement. Deletion, retention and export are code, not legal's problem. CORS: no wildcard origin with credentials.
8. **Web**: CSP, SameSite and HttpOnly cookies, CSRF tokens, no untrusted HTML, SSRF allowlists. Uploads: size cap, sniffed type, random name, private bucket.
9. **Mobile**: Keychain or Keystore, no secrets in the bundle, validate deep links and intents, `exported` set deliberately, release builds not debuggable, certificate pinning only with a rotation plan.
10. **Errors** fail closed (OWASP A10:2025): generic message to the user, detail in server logs.
11. **Ask a human first** for new auth flows, sensitive data categories, external integrations, CORS, upload handlers, rate limits, elevated permissions.
12. **AI and agents** (OWASP Top 10 for LLM 2025, Agentic 2026): model, tool and retrieved content is untrusted; least agency per tool; human approval for destructive actions; vet MCP servers like dependencies; no secrets in prompts.
13. Check against OWASP Top 10:2025 (web) and MASVS (mobile).

## Red flags
| Thought | Reality |
|---|---|
| "Internal only" | Internal services are SSRF and lateral-movement targets. |
| "Frontend validates it" | Attackers skip the frontend. |
| "It's just a test key" | Test keys leak into production. |

## Verify
Scans clean or findings triaged; every new input and route has validation and authorization; no secret in the diff or history.
