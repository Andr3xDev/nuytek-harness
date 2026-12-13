# Go

## Shape by level

**L1** - a single `main.go` (or a few files in package `main`) is the right layout for small tools. Do not add `cmd/`, `internal/` or `pkg/` before they are needed.

**L2** - `cmd/<binary>/main.go` for wiring, `internal/` grouped by feature. Each feature package owns its handlers, service and storage.

```
cmd/api/main.go          # flags, config, construct feature packages, start server
internal/
  orders/
    handler.go
    service.go
    store.go
    order.go
  billing/
  platform/              # db, http server setup, logging: shared infrastructure
```

**L3** - inside a big feature, sub-packages by sub-concept, or a ports-and-adapters split (`orders/` core with interfaces, `orders/postgres/` implementation) when the feature must run against more than one backend or needs fakes.

## Rules

- Group by feature, not by layer: `internal/orders`, not `internal/handlers` + `internal/services` + `internal/repositories`.
- Define interfaces where they are used (consumer side), small, and only when there is a second implementation or a fake.
- `internal/` is the visibility boundary; avoid `pkg/` unless the code is meant for other modules. go.dev's module layout guide does not use `pkg/`; avoiding it is a community convention, not an official rule.
- Errors: sentinel errors or typed errors per feature, wrapped with `%w`; handlers translate them to HTTP status.
- `main` only wires. No business logic in `cmd/`.
- Merging packages back together is fine when they always change together.

## Enforcement

- The compiler forbids import cycles and outside imports of `internal/`.
- **go-arch-lint** for which feature may depend on which.

## Common drift in this stack

- `models`, `handlers`, `services`, `utils` packages under `internal/`.
- Interfaces declared next to their only implementation "for testing" with no test using them.
- A `common` package that every feature imports.
