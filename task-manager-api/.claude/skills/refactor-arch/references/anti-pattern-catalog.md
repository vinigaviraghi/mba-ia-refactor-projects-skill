# Anti-pattern catalog

Classify by impact and exploitability, not by keyword alone. A match is a finding only after inspecting its context.

| Severity | Anti-pattern | Detection signals | Recommendation |
|---|---|---|---|
| CRITICAL | Exposed secret | credential/API key/password literal, committed `.env`, secret returned by API | use environment-backed settings; rotate leaked values |
| CRITICAL | Arbitrary SQL/command execution | request value passed to `execute`, shell, `eval`, `exec` | remove endpoint or use strict allowlist and parameters |
| CRITICAL | God module/class | one unit owns routes, SQL, validation and multiple domain workflows | split routes/controllers/services/models |
| HIGH | Broken authentication/authorization | fake/static token, sensitive admin route without authorization, plaintext password | use verified identity/role checks and password hashing |
| HIGH | Weak/deprecated cryptography | MD5/SHA1/custom reversible hash for passwords | use bcrypt/Argon2 or framework password helper |
| HIGH | Controller/service mixing | handler performs extensive business workflow, persistence and response formatting | move workflow to a service; keep controller orchestration thin |
| HIGH | Mutable global state | module globals cache business state or request data | inject store/cache dependency with lifecycle and bounds |
| MEDIUM | N+1 query | query inside iteration over query results | join/eager-load or aggregate query |
| MEDIUM | Missing input validation | body/query values persisted or used in logic without type/range/schema validation | validate at controller boundary |
| MEDIUM | Duplicated validation/error handling | same rules or broad `except` repeated in handlers | schema/helper and central error handler |
| MEDIUM | Deprecated API | `Query.get()` (SQLAlchemy legacy), deprecated framework API or dependency warning | use documented modern equivalent, e.g. `db.session.get(Model, id)` |
| MEDIUM | Orphaned data | parent delete without transaction/cascade cleanup | transactions, FK constraints and ORM cascade |
| LOW | Magic value | unexplained literals for limits/status/ports | name settings/constants |
| LOW | Poor observability | `print` for errors/audit data | structured logger; avoid sensitive data |
| LOW | Dead/unused imports/code | unused imports, unused exported symbols, stale comments | remove after verification |
| LOW | Weak naming/readability | abbreviated/ambiguous names or deeply nested conditionals | rename/extract small functions |

Never report parameterized SQL as injection. Never label a development-only debug setting critical without an exposure path; describe the deployment assumption.
