# Architecture Audit Report

Project: `task-manager-api`  
Stack: `Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1` (requirements and imports)  
Files: `15` Python source files analyzed | `1350` LOC  
Architecture: Flask app/configuration and schema creation in `app.py`; models in `models/`; blueprints in `routes/`; one notification service and shared helpers. Route modules still contain validation, ORM operations, business calculations and response formatting.

## Phase 1 summary

- Database: SQLite (`sqlite:///tasks.db`) through Flask-SQLAlchemy.
- Domain: task management with users, categories, task assignment, reporting and notifications, evidenced by model classes and registered blueprints.
- Public surface: `22` routes: `/`, `/health`; task routes `/tasks`, `/tasks/<task_id>`, `/tasks/search`, `/tasks/stats`; user routes `/users`, `/users/<user_id>`, `/users/<user_id>/tasks`, `/login`; reports/categories routes `/reports/summary`, `/reports/user/<user_id>`, `/categories`, `/categories/<cat_id>`.

## Summary

CRITICAL: `2` | HIGH: `3` | MEDIUM: `3` | LOW: `1`

## Findings

### [CRITICAL] Hardcoded application and SMTP secrets

File: `app.py:11-13`; `services/notification_service.py:7-10`  
Description: The app uses a fixed secret key and the notification service embeds an email account password.  
Impact: Anyone with source access can impersonate/sign application sessions and use the mail account if the credential is valid.  
Recommendation: Load secrets from environment-backed configuration and rotate any real exposed credential.

### [CRITICAL] Login returns password hashes in user payload

File: `models/user.py:16-25`  
Description: `to_dict()` includes `password`; login returns `user.to_dict()` at `routes/user_routes.py:207-210`.  
Impact: Every successful login discloses the stored password hash to the client.  
Recommendation: Exclude password fields from every public serializer and add a regression check for response fields.

### [HIGH] Weak password hashing

File: `models/user.py:27-32`  
Description: Passwords are hashed using unsalted MD5.  
Impact: MD5 is unsuitable for password storage and enables fast offline guessing if the database is exposed.  
Recommendation: Use a password hashing function such as Werkzeug's supported password hash helpers or Argon2/bcrypt.

### [HIGH] Fake token provides no authentication or authorization

File: `routes/user_routes.py:185-210`  
Description: Login returns a predictable `fake-jwt-token-<user id>` string, while the administrative role has no verified authorization boundary in the route layer.  
Impact: The token cannot prove identity; sensitive operations and data are not protected by an actual authentication check.  
Recommendation: Verify credentials with a signed, expiring token/session and enforce roles on protected routes.

### [HIGH] Route modules combine HTTP, domain workflows and persistence

File: `routes/task_routes.py:85-154`; `routes/report_routes.py:12-101`  
Description: Handlers validate payloads, query and mutate ORM entities, calculate overdue/productivity reports, catch database errors, and serialize output directly.  
Impact: Business behavior is difficult to test outside Flask and duplicated across routes.  
Recommendation: Move workflows into task/report services and keep route handlers focused on HTTP parsing and response mapping.

### [MEDIUM] SQLAlchemy legacy `Query.get()` API is used throughout routes

File: `routes/task_routes.py:42,51,67,117,122,158` (also `routes/user_routes.py:29,94,136,155`; `routes/report_routes.py:105,192,213`)  
Description: Model lookups use `Model.query.get(...)`, the legacy SQLAlchemy Query API.  
Impact: The deprecated interface complicates upgrades and can emit legacy API warnings.  
Recommendation: Use `db.session.get(Model, primary_key)` with the current SQLAlchemy session API.

### [MEDIUM] Task listing issues per-row user and category queries

File: `routes/task_routes.py:14-15,41-56`  
Description: After loading all tasks, the handler separately looks up each task's user and category.  
Impact: Query count scales with task count and can make listing slow.  
Recommendation: Eager-load relationships or fetch the list with joins.

### [MEDIUM] Missing validation can cause server errors on task filters

File: `routes/task_routes.py:242-265`  
Description: `priority` and `user_id` query values are converted with `int()` without handling invalid strings or ranges.  
Impact: Malformed client input can trigger an unhandled `ValueError` and a 500 response.  
Recommendation: Parse and validate filter values at the request boundary and return a 400 for invalid input.

### [LOW] Broad exception handlers and print statements obscure failures

File: `routes/task_routes.py:62-63,236-238`; `utils/helpers.py:36-41`  
Description: Several handlers catch all exceptions (some without binding the error) and print directly to stdout.  
Impact: Operational diagnostics are inconsistent and unexpected failures are hidden behind generic responses.  
Recommendation: Use structured logging and centralized error handling; catch expected exception types where recovery is possible.

## Compatibility baseline

| Method | Path | Expected outcome |
|---|---|---|
| GET | `/` | `200` JSON API name/version |
| GET | `/health` | `200` JSON status/timestamp |
| GET, POST | `/tasks` | `200` list; `201` created; `400` invalid body/fields; `404` unknown user/category; `500` persistence failure |
| GET, PUT, DELETE | `/tasks/<task_id>` | `200` existing task/update/delete; `404` unknown task; `400` invalid update; `500` persistence failure |
| GET | `/tasks/search` | `200` JSON task list; malformed integer filters currently may produce `500` |
| GET | `/tasks/stats` | `200` JSON task statistics |
| GET, POST | `/users` | `200` list; `201` created; `400` invalid input; `409` duplicate email; `500` persistence failure |
| GET, PUT, DELETE | `/users/<user_id>` | `200` existing user/update/delete; `404` unknown user; `400` invalid update; `409` duplicate email; `500` persistence failure |
| GET | `/users/<user_id>/tasks` | `200` task list; `404` unknown user |
| POST | `/login` | `200` user and token; `400` missing credentials; `401` invalid credentials; `403` inactive user |
| GET | `/reports/summary` | `200` summary JSON |
| GET | `/reports/user/<user_id>` | `200` report; `404` unknown user |
| GET, POST | `/categories` | `200` list; `201` created; `400` invalid body; `500` persistence failure |
| PUT, DELETE | `/categories/<cat_id>` | `200` updated/deleted; `404` unknown category; `500` persistence failure |

## Refactoring plan (pending confirmation)

1. Move all secrets and deployment settings to environment-backed configuration.
2. Remove password hashes from serializers, replace MD5, and add real authentication/authorization.
3. Extract task and report workflows from route modules into services while preserving endpoint contracts.
4. Replace legacy `Query.get()` calls, eager-load task relationships, and validate query parameters.
5. Consolidate error handling/logging and review related-record deletion behavior.

---
Total: `9` findings

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## Phase 3 implementation and validation

Implemented after confirmation:

- Added `create_app()` and environment-backed settings in `config.py`; app creation, blueprint registration, database wiring, health/root handlers and generic error handling now live in the composition root.
- Split URL registration into thin `routes/` modules and HTTP handling into `controllers/`; extracted task statistics and report aggregation into `services/`.
- Replaced legacy `Query.get()` calls with `db.session.get()`, eager-loaded task list relationships, and consolidated category counts and user productivity queries.
- Replaced MD5 for new passwords with Werkzeug adaptive hashes, upgrades legacy MD5 hashes after a successful login, removed password hashes from `User.to_dict()`, and replaced the predictable login token with a signed token.
- Moved SMTP credentials to environment settings, disabled email when credentials are unset, and replaced direct prints in request paths with logging.

Validation evidence:

- `python3 -m compileall -q task-manager-api`: passed.
- `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`: dependency installation failed because the environment could not resolve the package index (`nodename nor servname provided`). The temporary virtual environment was removed afterward.
- Runtime checks using the locally available Flask environment, `create_app()` and Flask's `test_client` (no listener or port opened), with a temporary SQLite database and temporary user/task records: `GET /` 200, `GET /health` 200, `POST /users` 201, `POST /tasks` 201, `GET /tasks` 200, `GET /tasks/search?q=Runtime` 200, `GET /tasks/stats` 200, `GET /reports/summary` 200, `GET /reports/user/1` 200, and `GET /users/1` 200. The temporary directory (including the SQLite database) was removed after the checks.
- Acceptance follow-up: all 22 method/path combinations in the compatibility baseline were exercised through `test_client()` against a fresh temporary SQLite database and passed: root and health; every task, user, login, category, and report route. Creation routes returned `201`; all other successful paths returned `200`. The created task, category, and user, plus the temporary database directory, were removed after the run.
- Authentication/authorization follow-up: the signed login token is now verified with a configured maximum age on every protected route; active identity, role, and resource ownership are enforced before controller work. Twenty-seven runtime checks passed using a temporary SQLite database: absent, malformed, and expired credentials returned `401`; insufficient ownership or role returned `403`; owners and administrators completed their permitted requests successfully. Public registration is restricted to the `user` role, preventing role escalation at account creation.
- New structure includes `config.py`, `controllers/`, `models/`, `routes/`, `services/`, `utils/`, `database.py`, and `app.py` as composition root.
