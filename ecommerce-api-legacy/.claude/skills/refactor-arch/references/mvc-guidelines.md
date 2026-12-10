# MVC target guidelines

## Responsibilities

| Layer | Owns | Must not own |
|---|---|---|
| App/composition root | settings, dependency wiring, route registration, middleware | domain workflow or SQL |
| Routes/views | method/path binding, serialization boundary | persistence or business decisions |
| Controllers | request parsing, schema invocation, service call, HTTP response | SQL and multi-step business workflow |
| Services | domain rules, transactions, integration orchestration | framework request/response objects |
| Models/repositories | entities and persistence queries | HTTP concerns |
| Middleware/error handler | cross-cutting errors, logging, auth | domain-specific branching |

Use a feature-oriented structure when it reduces coupling: `controllers/`, `services/`, `models/`, `routes/`, `config/`, and `middlewares/`. If the entry point manually registers many public routes, extract that registration to a routes/views module and leave the entry point responsible only for app creation and dependency wiring. A service must own a domain workflow, transaction or integration—not only call a model and return its value. Keep route paths and response contracts stable.

## Security baseline

Load secrets from the environment; hash passwords with a maintained adaptive algorithm; parameterize queries; authenticate and authorize administrative operations; return generic server errors while logging context safely. Production debug must be disabled.
