# Python (FastAPI and general Python)

## Shape by level

**L1** - scripts, CLIs and small services: one package, modules by responsibility, no layers. A single module is fine while it stays under the file threshold.

```
tool/
  __main__.py      # CLI entry point (argparse/typer), wiring only
  config.py
  scanner.py       # the actual logic
  report.py
```

**L2** - FastAPI with one package per domain; each domain holds its router, schemas, service and data access. The per-domain layout comes from community practice; the official FastAPI tutorial uses an `app/routers/` folder instead.

```
src/app/
  main.py                 # app factory, router registration, wiring
  config.py               # pydantic-settings
  orders/
    router.py             # HTTP only: parse, call service, map errors
    schemas.py            # pydantic request/response models
    service.py            # use-case logic
    repository.py         # DB/external access
    models.py             # ORM models or domain models
    exceptions.py         # domain errors
    dependencies.py       # FastAPI Depends providers for this domain
  billing/
  shared/                 # db session, base classes, cross-domain utils
```

**L3** - same domains, with explicit `domain/`, `application/`, `adapters/` inside the domains that need hexagonal isolation (for example a Lambda handler and an HTTP router sharing the same use cases).

## Rules

- Routers and Lambda handlers are thin: validate input, call one service function, map domain errors to HTTP or event responses. No business rules or queries in them.
- Domains do not import each other's internals. When `orders` needs `billing`, it calls a function exposed in `billing/__init__.py` (the domain's public API) or a service passed in through `Depends`.
- Pydantic schemas are the transport contract. Keep them at the edge; domain logic works with domain models or plain dataclasses when they differ.
- External clients (boto3, HTTP SDKs) live in the repository/adapter module of the domain that owns them. Wrap provider errors into domain exceptions there.
- Dependency injection goes through FastAPI `Depends` or explicit constructor arguments. No module-level global clients created at import time, except settings, and except the Lambda handler module.
- Serverless: one handler module per function, sharing domain code. Handler = adapter. In AWS Lambda the handler module is the composition root: it creates SDK clients and database connections outside the handler function so they are reused across invocations (AWS best practice: "Initialize SDK clients and database connections outside of the function handler"), then passes them to services. Domain and service modules still create no clients.
- Use type hints everywhere and keep `__init__.py` exports small and deliberate.

## Enforcement

- **import-linter**: `independence` contract between domains and a `layers` contract inside each domain (`containers`).

## Common drift in this stack

- Root-level `routers/`, `models/`, `schemas/`, `crud/` folders once there are several domains.
- Business logic inside the route function.
- `utils.py` growing into a catch-all imported by every domain.
