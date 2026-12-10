# Architecture Audit Report

Project: `ecommerce-api-legacy`  
Stack: `JavaScript + Express 4.18.2` (package manifest and `src/app.js`)  
Files: `3` source files analyzed | `180` LOC  
Architecture: Express bootstrap in `src/app.js`; `AppManager` combines SQLite schema/seeding, route registration, business workflows, SQL and response formatting; `utils.js` combines configuration, cache, logging and password hashing.

## Phase 1 summary

- Database: SQLite in-memory via `sqlite3`.
- Domain: LMS course enrollment and checkout; evidence includes `courses`, `enrollments`, `payments`, financial report and `api.http` checkout examples.
- Public surface: `3` routes registered in `src/AppManager.js`.

## Summary

CRITICAL: `1` | HIGH: `3` | MEDIUM: `2` | LOW: `1`

## Findings

### [CRITICAL] Hardcoded production credentials and gateway key

File: `src/utils.js:1-7`  
Description: Database credentials, a live-looking payment gateway key, SMTP account and port are embedded in source. `src/AppManager.js:45` logs the payment key while handling checkout.  
Impact: A repository disclosure can expose service credentials, and logging the gateway key expands exposure to logs.  
Recommendation: Load secrets from environment-backed configuration, rotate any real exposed values, and never log credentials or card data.

### [HIGH] Password stored with a reversible, unsalted encoding

File: `src/utils.js:17-23`  
Description: `badCrypto` repeatedly base64-encodes the input and truncates the result; base64 is encoding, not password hashing.  
Impact: Stored passwords are readily recoverable and collision-prone.  
Recommendation: Use a password hashing function designed for passwords, such as Argon2 or bcrypt, with per-password salts.

### [HIGH] Checkout route owns the full business and persistence workflow

File: `src/AppManager.js:28-77`  
Description: The route parses input, looks up courses/users, creates accounts, decides payment status, inserts enrollments/payments/audit records, updates cache, and formats HTTP responses.  
Impact: The checkout flow is difficult to test independently and failures across sequential writes can leave inconsistent state.  
Recommendation: Keep HTTP handling in a controller and move checkout orchestration and persistence into service/repository boundaries with a transaction.

### [HIGH] Financial report route is unauthenticated

File: `src/AppManager.js:80-129`  
Description: The administrative revenue and student report is registered without authentication or authorization checks.  
Impact: Any caller reaching the API can read financial and student information.  
Recommendation: Require verified identity and an explicit administrative role before returning the report.

### [MEDIUM] Financial report performs nested N+1 queries

File: `src/AppManager.js:89-124`  
Description: For each course, it queries enrollments; for each enrollment, it separately queries user and payment.  
Impact: Query count grows with courses and enrollments, increasing latency and database load.  
Recommendation: Fetch report rows with joins/aggregation and map them in the service layer.

### [MEDIUM] Delete handler ignores database errors and leaves related records

File: `src/AppManager.js:131-136`  
Description: The delete callback always sends a success message without checking `err`; its own response says enrollments/payments remain orphaned.  
Impact: Clients receive false success results and deleted users can leave inconsistent enrollment data.  
Recommendation: Check and report failures, then delete or preserve related records under an explicit transaction/foreign-key policy.

### [LOW] Mutable module-global cache and unused revenue value

File: `src/utils.js:9-10`  
Description: Cache and revenue state are mutable module globals; `totalRevenue` is exported but not used by the application.  
Impact: State lifetime and ownership are implicit, and unused state makes behavior harder to reason about.  
Recommendation: Remove unused state and inject a bounded cache only if a real use case requires it.

## Compatibility baseline

| Method | Path | Expected outcome |
|---|---|---|
| POST | `/api/checkout` | `200` JSON `{msg, enrollment_id}` on accepted card and valid course; `400` missing fields/payment denied; `404` unknown/inactive course; `500` database failure |
| GET | `/api/admin/financial-report` | `200` JSON array; `500` database failure |
| DELETE | `/api/users/:id` | Currently always returns `200` text after callback, including DB errors; intended result is delete confirmation |

## Refactoring plan (pending confirmation)

1. Extract environment-backed settings and remove sensitive logging.
2. Separate route/controller registration, checkout/report services and SQLite repositories.
3. Replace password encoding with a password-hashing algorithm and define an authorization boundary for the admin report.
4. Make checkout and user deletion transactional, check errors, and consolidate report queries.
5. Preserve the listed public paths and successful response contracts while validating the behavior after approval.

---
Total: `7` findings

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## Phase 3 implementation and validation

Implemented after confirmation:

- Replaced the mixed `AppManager` with `config/`, `models/`, `repositories/`, `services/`, `controllers/`, `routes/`, and `middleware/` modules; removed the obsolete monolithic source.
- Moved settings to `PORT` and `ADMIN_API_TOKEN`; sensitive values and card data are no longer logged.
- Added salted `scrypt` password hashes, a transaction around checkout, a joined financial report query, checked delete results, and dependent-record cleanup.
- The financial report now requires a bearer token. If `ADMIN_API_TOKEN` is unset, the route returns `503`.

Validation evidence:

- `node --check src/app.js` and `node --check` over all `src/{config,models,repositories,services,controllers,routes,middleware}/*.js`: passed.
- `npm ci --cache=/tmp/codex-npm-cache --python=/usr/bin/python3`: failed with `ENOTFOUND registry.npmjs.org` while fetching a locked dependency. The initial default-cache attempt also could not build `sqlite3` under Python 3.13 (`distutils` unavailable).
- Runtime checks using the locally available Express/SQLite modules, by calling `app.handle` with in-process HTTP request/response mocks (no listener or port opened): `GET /api/admin/financial-report` returned `503` with admin auth disabled; `POST /api/checkout` using sample course `1` and temporary user data returned `200`; `DELETE /api/users/2` removed that temporary user and returned `200`. The app factory initialized its in-memory SQLite database successfully.
- Acceptance follow-up: with `ADMIN_API_TOKEN` configured, the in-process `GET /api/admin/financial-report` route stack (authorization middleware, controller, service, and SQLite repository) returned `200` with an array response. This completes the successful path for every original Express route.
- New structure: `src/{config,models,repositories,services,controllers,routes,middleware}/` with `src/app.js` as composition root.
