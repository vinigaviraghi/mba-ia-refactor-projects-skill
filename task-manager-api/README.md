# task-manager-api

Flask API for tasks, users, categories, and reports.

## Structure

```text
config.py                     # environment-backed app settings
app.py                         # app factory, middleware, blueprint registration
database.py                    # SQLAlchemy extension
controllers/                  # HTTP request handling and response mapping
models/                        # User, Task, Category persistence objects
middlewares/auth.py             # signed-token authentication and authorization
routes/                        # URL registration only
services/                      # task statistics and report aggregation workflows
utils/                         # shared formatting and validation helpers
seed.py                         # sample data loader
```

## Requirements and launch

Requires Python 3.10+ and packages in `requirements.txt`.

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python seed.py
python app.py
```

The default port is `5000`; use `PORT=5100 python app.py` for an alternate port. `DATABASE_URL` defaults to `sqlite:///tasks.db`. `SECRET_KEY` is generated randomly at process startup if unset; set a stable secret through the environment for deployments that need persistent signed tokens. `AUTH_TOKEN_MAX_AGE` defaults to `3600` seconds. `FLASK_DEBUG` defaults to off. Email notifications are disabled unless `SMTP_USER` and `SMTP_PASSWORD` are set; optional SMTP settings are `SMTP_HOST` (default `smtp.gmail.com`) and `SMTP_PORT` (default `587`). Never commit these values.

## Access control

`POST /users` and `POST /login` are public. Every task route requires a bearer token. User detail, update, deletion, and task-list routes require the account owner or an administrator; listing users is administrator-only. Reports and category writes require `admin` or `manager`; reading categories requires authentication. The login token is signed, expires according to `AUTH_TOKEN_MAX_AGE`, and is checked against the active user record on every protected request.

## Validation

Commands run during this refactor:

- `python3 -m compileall -q task-manager-api`: passed.
- Dependency installation attempt: blocked because network access to the package index was unavailable. The runtime smoke check below used the Flask dependencies already available locally.
- Runtime validation later passed using the locally available Flask environment, `create_app()` and Flask's `test_client` (no listener or port opened), with temporary SQLite data: all 22 method/path combinations in the compatibility baseline were exercised with the appropriate bearer token. User, category, and task creation returned 201; root, health, every authorized list/detail/update/delete, login, search, statistics, user-task, summary, and per-user report path returned 200. The temporary database and records were removed afterward.
- Authentication/authorization follow-up: 27 checks passed. Missing, malformed, and expired credentials returned 401; a regular user attempting another user's update, privilege escalation, protected report access, category writes, or another user's task update returned 403; owner and administrator paths succeeded. Public registration cannot create an administrator account.

The runtime validation covers the complete baseline endpoint set. Validation/error-path permutations beyond the documented success and authorization contracts are not exhaustive; `python seed.py` reloads sample data before manual testing.
