# Architecture Audit Report

Project: `code-smells-project`  
Stack: `Python + Flask 3.1.1`  
Files: `4` analyzed | `780` LOC  
Architecture: `app.py` creates/configures Flask and registers routes (plus inline admin handlers); `controllers.py` combines HTTP parsing, validation, business orchestration and response serialization; `models.py` contains SQLite persistence and some domain workflows; `database.py` owns schema creation, seed data and a process-global connection. No separate service or repository layers.

## Phase 1 summary

- Database: SQLite via Python `sqlite3`; schema and seed data initialized in `database.py`. No ORM or migrations observed.
- Domain: E-commerce API, evidenced by products, users, orders, order items and sales report tables/handlers.
- Public surface: 19 routes registered in `app.py`; 17 controller handlers and 2 inline admin handlers. No OpenAPI/API specification found.
- Dependencies: `Flask==3.1.1`, `Flask-Cors==5.0.1` (`requirements.txt`).
- Configuration: secret key, debug setting, host, port and SQLite path are hard-coded in `app.py`/`database.py`.
- Source inventory: `app.py` (88 lines), `controllers.py` (292), `database.py` (86), `models.py` (314); 780 lines total. README and requirements were reviewed as project documentation/configuration, not counted as source.

## Summary

CRITICAL: `3` | HIGH: `4` | MEDIUM: `4` | LOW: `2`

## Findings

### [CRITICAL] Arbitrary SQL execution exposed through an HTTP endpoint

File: `code-smells-project/app.py:59-78`  
Description: `POST /admin/query` accepts the request's `sql` value and passes it directly to `cursor.execute`; non-SELECT statements are committed.  
Impact: A caller able to reach this endpoint can read or modify database contents and may destroy data. No authorization check is present in the handler.  
Recommendation: Remove the arbitrary-query endpoint or replace it with narrowly scoped, authorized operations using parameterized statements.

### [CRITICAL] Hard-coded secret is returned by the health endpoint

File: `code-smells-project/app.py:7`, `code-smells-project/app.py:264-290`  
Description: A literal Flask secret key is configured and the same value is returned as `secret_key` by `GET /health`.  
Impact: Any caller can retrieve the application signing secret, which can undermine features that rely on Flask's secret key; the endpoint also exposes deployment details.  
Recommendation: Load the key from environment-backed configuration, rotate it, and return only non-sensitive health information.

### [CRITICAL] User passwords are stored and exposed in plaintext

File: `code-smells-project/database.py:27-34`, `code-smells-project/database.py:75-82`, `code-smells-project/models.py:72-103`, `code-smells-project/models.py:122-130`  
Description: The schema stores passwords as `senha`, seed accounts use literal passwords, user creation inserts the supplied password unchanged, and user list/detail model results include the password field.  
Impact: Database disclosure reveals immediately usable credentials, and user-list/detail responses can disclose them to API callers.  
Recommendation: Store only modern password hashes and never include password material in returned user representations; replace seed credentials with safe development-only setup.

### [HIGH] Administrative and sensitive routes have no authorization checks

File: `code-smells-project/app.py:47-60`, `code-smells-project/app.py:18-26`  
Description: Database reset/query, listing all users and orders, and changing order status are registered without authentication or role checks. The login handler only verifies credentials and does not establish an authenticated session/token.  
Impact: If reachable in deployment, unauthenticated callers can reset data, inspect records, or modify order status.  
Recommendation: Add verified identity and role authorization at the route boundary; keep destructive/admin operations unavailable unless explicitly authorized.

### [HIGH] SQL statements are assembled with interpolated values

File: `code-smells-project/models.py:28`, `code-smells-project/models.py:47-50`, `code-smells-project/models.py:109-111`, `code-smells-project/models.py:126-129`, `code-smells-project/models.py:289-299`  
Description: Several persistence operations concatenate values into SQL, including product search text/category and login email/password. Integer route parameters are converted to strings, but other interpolated fields are caller-controlled.  
Impact: Crafted values can alter SQL structure, bypass login checks, or modify/read unintended records.  
Recommendation: Use SQLite placeholders for every value and pass values separately; build optional search predicates with a parameter list.

### [HIGH] HTTP handlers combine validation, workflow, notifications and serialization

File: `code-smells-project/controllers.py:24-62`, `code-smells-project/controllers.py:188-220`, `code-smells-project/controllers.py:237-255`  
Description: Controller functions perform request validation, invoke persistence workflows, print notification side effects, handle domain errors and construct HTTP responses in the same functions.  
Impact: Business behavior is coupled to Flask and is difficult to test or reuse; error handling and behavior changes can diverge across endpoints.  
Recommendation: Keep controllers responsible for HTTP translation, move domain workflows to services, and isolate notification integrations behind explicit interfaces.

### [HIGH] Process-global SQLite connection is shared across requests

File: `code-smells-project/database.py:4-11`  
Description: A module-level `db_connection` is lazily initialized and returned to all callers; it disables SQLite's same-thread check and has no request-scoped lifecycle or synchronization.  
Impact: Concurrent requests may interleave operations on one connection, causing transaction contention or inconsistent behavior, and connection cleanup is unmanaged.  
Recommendation: Use a request-scoped connection with teardown/close handling, or a database layer designed for the application's concurrency model.

### [MEDIUM] Product and order inputs lack complete type/range validation

File: `code-smells-project/controllers.py:37-55`, `code-smells-project/controllers.py:81-91`, `code-smells-project/controllers.py:113-121`, `code-smells-project/controllers.py:188-203`, `code-smells-project/controllers.py:237-245`  
Description: Product fields are checked for presence and some numeric comparisons, but not consistently for types; search numeric query parameters are converted directly with `float`; order item structure/quantity types and status request shape are not validated before use.  
Impact: Malformed input can trigger server errors, allow nonsensical values (such as zero quantities), or produce inconsistent data.  
Recommendation: Validate request bodies and query parameters with explicit schemas, types, bounds and required-field rules at the HTTP boundary.

### [MEDIUM] Order retrieval performs repeated queries inside loops

File: `code-smells-project/models.py:171-200`, `code-smells-project/models.py:203-233`  
Description: For each order, the code queries its items, then queries each item's product name individually.  
Impact: Query count grows with the number of orders and items, increasing response latency and database load.  
Recommendation: Fetch orders, items and product names with joins or a bounded set of aggregate queries.

### [MEDIUM] Broad exception handling returns internal exception text to clients

File: `code-smells-project/controllers.py:5-12`, `code-smells-project/controllers.py:60-62`, `code-smells-project/app.py:68-78`  
Description: Handlers catch generic exceptions and include `str(e)` directly in JSON responses; the arbitrary SQL handler does the same.  
Impact: Database and implementation details may be disclosed, while duplicated per-handler logic makes error behavior inconsistent.  
Recommendation: Add centralized error handling, log diagnostic details server-side, and return stable client-safe error messages.

### [MEDIUM] Order status update reports success without checking whether an order exists

File: `code-smells-project/models.py:275-283`, `code-smells-project/controllers.py:237-252`  
Description: The update function commits an `UPDATE` and returns `True` regardless of affected row count; the controller returns 200 even when the ID matches no order.  
Impact: Clients receive false success responses and cannot distinguish a missing order from a successful update.  
Recommendation: Check affected row count and return a consistent not-found response when no order was updated.

### [LOW] Debug mode and bind address are hard-coded for startup

File: `code-smells-project/app.py:8`, `code-smells-project/app.py:80-88`  
Description: The app enables debug mode in configuration and again in `app.run`, and binds to `0.0.0.0` with a fixed port.  
Impact: The development server can expose debug behavior and deployment settings cannot be adjusted without editing source.  
Recommendation: Move environment-specific settings to configuration and disable debug mode by default outside local development.

### [LOW] Operational and request events use `print`

File: `code-smells-project/app.py:56`, `code-smells-project/controllers.py:8`, `code-smells-project/controllers.py:57`, `code-smells-project/controllers.py:179-183`, `code-smells-project/controllers.py:208-210`  
Description: Runtime errors, logins, data changes and simulated notifications are written using `print`.  
Impact: Output lacks levels and structured context, is difficult to route or filter, and login logs include email addresses.  
Recommendation: Use structured application logging and avoid recording unnecessary personal data.

## Compatibility baseline

Expected outcomes below are inferred from route registrations and handler branches; no runtime request was made during this static audit.

| Method | Path | Expected outcome |
|---|---|---|
| GET | `/` | 200 JSON welcome document |
| GET | `/produtos` | 200 JSON list; 500 on handler exception |
| GET | `/produtos/busca` | 200 JSON results; 500 on conversion/query exception |
| GET | `/produtos/<int:id>` | 200 if found; 404 if missing; 500 on exception |
| POST | `/produtos` | 201 if created; 400 for invalid/missing fields or negative values; 500 on exception |
| PUT | `/produtos/<int:id>` | 200 if updated; 404 if missing; 400 for invalid/missing fields or negative values; 500 on exception |
| DELETE | `/produtos/<int:id>` | 200 if deleted; 404 if missing; 500 on exception |
| GET | `/usuarios` | 200 JSON list; 500 on exception |
| GET | `/usuarios/<int:id>` | 200 if found; 404 if missing; 500 on exception |
| POST | `/usuarios` | 201 if created; 400 if body/required fields missing; 500 on exception |
| POST | `/login` | 200 on success; 401 on invalid credentials; 400 if credentials missing; 500 on exception |
| POST | `/pedidos` | 201 if created; 400 for missing/invalid data or model-reported business error; 500 on exception |
| GET | `/pedidos` | 200 JSON list; 500 on exception |
| GET | `/pedidos/usuario/<int:usuario_id>` | 200 JSON list; 500 on exception |
| PUT | `/pedidos/<int:pedido_id>/status` | 200 for accepted status (even if ID absent); 400 for invalid status; 500 on exception |
| GET | `/relatorios/vendas` | 200 JSON report; 500 on exception |
| GET | `/health` | 200 when database queries succeed; 500 on exception |
| POST | `/admin/reset-db` | 200 after deleting records; no explicit error handling |
| POST | `/admin/query` | 200 for successful SQL; 400 if SQL omitted; 500 on SQL exception |

## Refactoring plan (pending confirmation)

1. Move secret and runtime settings to environment-backed configuration; remove secret material and operational internals from health responses.
2. Remove or replace the arbitrary SQL endpoint and protect administrative/data access routes with verified authorization.
3. Parameterize SQLite statements, hash passwords and remove password fields from user responses.
4. Introduce request validation and centralized safe error handling; preserve the documented endpoint paths and expected success statuses.
5. Separate route registration, controllers, domain services and persistence; scope database connections to requests and optimize order retrieval queries.
6. Validate the refactor with runtime checks and representative endpoint requests after confirmation.

---
Total: `13` findings

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## Phase 3 implementation and validation

Refactoring was authorized by the user's `y` response. The original 19 method/path registrations remain in `routes.py`; administrative actions now require an `X-Admin-Token`, and `POST /admin/query` remains registered but returns 410 without executing supplied SQL. Health responses no longer expose secret/configuration values. The compatibility table above records the pre-refactor behavior; status behavior for protected operations now includes 401 without the configured token.

Post-refactor structure:

```text
code-smells-project/
├── app.py          # composition root, environment configuration and app factory
├── routes.py       # complete URL-to-controller registration
├── controllers.py  # HTTP input/output, authorization and centralized error handlers
├── services.py     # domain validation and product/order workflows
├── models.py       # parameterized SQLite repository operations
├── database.py     # request-scoped connection, schema, seed and reset operations
├── requirements.txt
└── README.md
```

Security and architecture changes include request-scoped SQLite connections; parameterized SQL; hashed demo/new passwords and password-free user representations; transactional order creation; batched order/item/product retrieval; explicit input validation; safe generic server errors; and configuration through environment variables. Existing plaintext demo passwords are upgraded to hashes during database initialization. Administrative order/user listing, status changes, reports and reset require the configured token.

Successful login also establishes a signed Flask session; per-user order reads require the matching signed-in user or an admin token. Session cookies are HTTP-only, SameSite=Lax, and marked secure in production.

Validation evidence:

- `python3 -m compileall -q code-smells-project` — passed on Python 3.13.3; generated `__pycache__` directories were removed.
- Runtime check executed through Flask `app.test_client()` using the workspace's existing `../.venv/bin/python` and a temporary SQLite database in `tempfile.TemporaryDirectory`; no server or network port was opened. The temporary directory (including the database) was removed automatically after the run.
- Result: **23 checks passed, 0 failed**. Observed statuses: root, health, product list/search/detail/create/update, user create/detail, login, order create and authenticated per-user order list returned 200/201 as expected; admin user/order lists, order status update, sales report and database reset returned 401 without a token and 200 with a valid token; `POST /admin/query` returned 410 even with a valid admin token.
- Admin reset was exercised only against the temporary validation database. No dependency manifest or application source was changed during validation.

README updated with the runtime command, test-client scope, temporary database cleanup, and observed results.
