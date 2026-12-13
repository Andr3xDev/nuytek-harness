# NestJS

## Shape by level

**L1/L2** - one Nest module per feature with controller, service and data access. The module's `exports` array is its public API.

```
src/
  main.ts
  app.module.ts
  orders/
    orders.module.ts       # exports only what other modules may inject
    orders.controller.ts
    orders.service.ts
    orders.repository.ts
    dto/                   # request/response classes (when several)
    order.entity.ts
  billing/
  shared/                  # config, database module, cross-cutting providers
```

**L3** - hexagonal inside the features that need it:

```
src/orders/
  orders.module.ts
  domain/                  # entities, value objects, domain errors (no Nest imports)
  application/             # use cases, ports (abstract classes or injection tokens)
  infrastructure/          # persistence, external clients, port implementations
  presentation/            # controllers, DTOs, pipes, exception filters
```

## Rules

- Providers are private to their module unless listed in `exports`. Other modules import the module, never a file path inside it.
- Controllers stay thin: validate (pipes/DTOs), call one service or use case, return. No queries or rules in controllers.
- Ports in L3 are abstract classes or injection tokens bound in the module; the domain never imports TypeORM, Prisma or an SDK.
- Exception filters map domain errors to HTTP. Provider errors are translated in infrastructure.
- Circular module imports (`forwardRef`) are a design smell: extract the shared part or use events.

## Enforcement

- `eslint-plugin-boundaries` for feature and layer rules.
- Alternative for strict hexagonal: `eslint-plugin-hexagonal-architecture` (Codely).

## Common drift in this stack

- One `SharedModule` exporting everything.
- Services injecting other modules' repositories directly.
- `forwardRef` to paper over cycles.
