# Project analysis heuristics

## Evidence order

Use manifests/lockfiles first, imports second, runtime configuration third, and folder names last. Record uncertainty rather than guessing.

| Concern | Evidence |
|---|---|
| Python | `pyproject.toml`, `requirements*.txt`, `*.py`, `Flask(`, `FastAPI(`, `Django` imports |
| Node.js | `package.json`, `*.js`/`*.ts`, `express()`, Nest/Fastify imports |
| Framework | exact dependency plus application/bootstrap import |
| Database | ORM initialization, connection string, driver dependency, migrations or SQL queries |
| Endpoints | decorators, router registration, `app.METHOD`, OpenAPI/API HTTP files |
| Domain | route nouns, table/model names, README and seed data |

## Architecture map

For every entry point, list configuration, route registration, controllers/handlers, services, persistence, middleware and external integrations. Mark each file as mixed when it combines two or more of routing, HTTP, domain logic, SQL/ORM, configuration or side effects. Count only source files; exclude dependencies, generated assets and virtual environments.

## Compatibility baseline

Before refactoring, capture every public method/path, request fields, response fields and important status codes. Prefer a framework test client or `curl` against a temporary local process. Do not treat a successful import as endpoint validation.
