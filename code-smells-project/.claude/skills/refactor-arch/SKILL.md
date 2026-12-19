---
name: refactor-arch
description: Analyze backend codebases, audit security and architectural code smells, and safely refactor them to MVC. Use for Flask, Express, and similar APIs when a project needs stack discovery, a severity-ranked audit with exact locations, or an MVC migration that preserves public endpoints.
---

# Refactor Architecture

Run the phases in order. Do not modify application files before the user explicitly confirms Phase 3.

## Scope

When the user names a target project, work exclusively inside that target and its assigned report. Do not inspect, refactor, install dependencies for, or update documentation in another challenge project unless the user explicitly names it in the same request. If no target is named, ask which one of the three projects is in scope before starting.

## Phase 1 — Analyze

1. Read `references/project-analysis.md` and inspect manifests, entry points, source files, migrations and API documentation.
2. Detect language, framework and database from evidence; do not infer a framework solely from a folder name.
3. Map the present layers, public routes/endpoints, configuration sources, persistence objects and business domains.
4. Print a concise, evidence-based summary: project, language, framework/version if known, dependencies, database, domain, architecture, files and line count.
5. Create an inventory of endpoint method/path/handler and its expected status codes before changing code.

## Phase 2 — Audit

1. Read `references/anti-pattern-catalog.md` and `references/audit-report-template.md`.
2. Inspect every application source file. Cite one exact line or an inclusive, defensible line range for each finding.
3. Report only observed problems; distinguish security exposure from maintainability opportunities. Rank `CRITICAL`, `HIGH`, `MEDIUM`, then `LOW`.
4. Include at least five independent findings when the code supports them, including a deprecated API finding when applicable.
5. Resolve the report directory before writing: use `reports/` when the Codex workspace is the repository root; otherwise use `../reports/` only when the parent is writable. If a parent write is blocked, do not request escalation or fail the audit—save under the current writable workspace as `reports/` and state the exact path. For this challenge use exactly `audit-project-1.md`, `audit-project-2.md`, and `audit-project-3.md` for `code-smells-project`, `ecommerce-api-legacy`, and `task-manager-api`, respectively. Then stop and ask exactly: `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`.

## Phase 3 — Refactor (only after “y”)

1. Read `references/mvc-guidelines.md` and `references/refactoring-playbook.md`.
2. Preserve public routes, request/response fields, success status codes, and database data unless the user authorizes a breaking change.
3. First extract settings and secrets to configuration/environment variables. Add a safe development fallback only where needed to keep the sample runnable; never commit a production credential.
4. Move HTTP parsing/serialization to controllers, persistence to models/repositories, and domain workflows to services. Extract route registration into routes/views when it is currently in the entry point. Keep routes/views thin, ensure a service contains real domain orchestration rather than a forwarding wrapper, and add centralized error handling.
5. Use parameterized queries and modern framework APIs. Avoid broad rewrites where the existing layer is already sound.
6. When Phase 2 identifies broken authentication or authorization, implement the whole boundary: issue a signed, expiring credential, verify it at every protected route, load the active identity, and enforce role and ownership checks before controller work. Issuing a token alone does not resolve the finding.
7. Only after confirmation, install missing runtime dependencies from the existing manifest when needed for validation. Prefer a local virtual environment for Python and the package manager's local install for Node. Do not change dependency manifests merely to run the application.
8. Validate with a real runtime check: syntax/import check, application boot, and every method/path in the Phase 1 compatibility baseline. Exercise each route's normal success path and each security boundary introduced by the refactor. For authentication findings, prove missing/invalid credential is `401`, insufficient role or ownership is `403`, and the authorized path succeeds. Prefer a framework test client with temporary test data when it exercises the real application boundary. If a temporary HTTP process cannot bind a local socket, do not stop there: use the framework test client, record that the listening-server check was blocked by the environment, and record the endpoint status results. If neither approach can run, report it as failed/not-run—never call Phase 3 complete based only on static checks.
9. Update the target project's README with its post-refactoring structure, prerequisites, environment variables (without secrets), launch commands including an alternate-port example, and the actual validation commands/results. Append Phase 3 structure and validation evidence to the saved audit report.

## Output requirements

Use the report template exactly. Summarize the new MVC tree and validation evidence. For another stack, follow the responsibilities and evidence rules rather than copying framework-specific code.

## References

- `references/project-analysis.md` — stack and architecture heuristics.
- `references/anti-pattern-catalog.md` — findings, signals and severities.
- `references/audit-report-template.md` — Phase 2 output contract.
- `references/mvc-guidelines.md` — target boundaries.
- `references/refactoring-playbook.md` — transformations with before/after examples and runtime validation rules.
