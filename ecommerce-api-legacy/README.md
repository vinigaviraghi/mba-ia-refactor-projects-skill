# ecommerce-api-legacy

LMS API with course checkout and financial reporting.

## Structure

```text
src/
├── app.js                    # composition root and app startup
├── config/settings.js        # PORT and ADMIN_API_TOKEN
├── controllers/               # HTTP parsing and response mapping
├── middleware/admin_auth.js   # admin report token check
├── models/password.js         # scrypt password hashing
├── repositories/               # SQLite access and transactions
├── routes/api_routes.js        # public route registration
└── services/                   # checkout and financial report workflows
```

## Requirements and launch

Requires Node.js and the dependencies in `package-lock.json`.

```bash
npm ci
npm start
```

The service listens on port `3000` by default. Set `PORT` to choose another port, for example `PORT=3100 npm start`. Set `ADMIN_API_TOKEN` to a long random bearer token to enable `GET /api/admin/financial-report`; send it as `Authorization: Bearer <token>`. When the token is unset, the report is disabled and returns `503`. The SQLite database remains in memory and is initialized with sample data at startup.

## Validation

Commands run during this refactor:

- `node --check src/app.js` and `node --check` for each JavaScript module: passed.
- Dependency installation attempt: blocked by `ENOTFOUND registry.npmjs.org`; the initial default-cache attempt also could not build `sqlite3` with Python 3.13 because `distutils` was unavailable. The runtime smoke check below used dependencies already available locally.
- Runtime checks passed using the local Express/SQLite modules and in-process HTTP execution (no listener or port opened): admin financial report with auth disabled returned `503` and with a configured bearer token returned `200`; checkout with the sample course and temporary user data returned `200`; deletion of that temporary user returned `200`. The app factory initialized its in-memory SQLite database successfully.

The checks cover all three original routes and both security configurations of the financial report.
