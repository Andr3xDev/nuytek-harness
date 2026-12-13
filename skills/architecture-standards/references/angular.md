# Angular

Based on the domains-and-layers model from Angular Architects (Manfred Steyer), scaled down by level.

## Shape by level

**L1** - standalone components in feature folders; each feature exposes an `index.ts`. Shared primitives in `shared/ui`.

```
src/app/
  domains/
    calendar/
      index.ts             # public API: only what other domains may use
      calendar-page.ts
      ...
    tasks/
      index.ts
    shared/
      ui/                  # design-system components used by several domains
      util/
  app.routes.ts
  app.config.ts
```

**L2/L3** - when a domain grows, split it into layers (folders, each with its own `index.ts`):

```
domains/calendar/
  feature-schedule/        # smart components for one use case: orchestrate, inject stores
  feature-editing/
  ui/                      # presentational components: inputs/outputs only, no services
  data/                    # API clients, stores, models
  util/                    # pure helpers
```

## Rules

- Domains do not import each other's internals; only another domain's `index.ts`. Cross-domain workflows (for example dragging a task onto the calendar) live in the domain that owns the workflow and consume the other's public API, or in a dedicated feature that composes both.
- Layers depend downward only: `feature` -> `ui` -> `data` -> `util`. `ui` components receive data through inputs and emit outputs; they do not inject stores or API services.
- Code stays in its feature until two features need it; then it moves to the domain's shared layer or to `shared`.
- **State, by level**: signals local to the component first; a service store per feature when two components share state; NgRx SignalStore only when that store's complexity really needs it.
- **Stores**: writable signals are private; expose `asReadonly()` or `computed` values and intent methods (`select(id)`, `save()`). Never expose a writable `signal()` publicly.
- One store per concern. A service that holds draft state, UI overlay state, API calls and notifications is several services.
- HTTP lives in `data` services; components never call `HttpClient`.
- Components stay focused on presentation: standalone logic (validation rules, data transformations) goes to plain functions or classes, and derived values in templates become `computed` signals.
- Official style-guide conventions: dependencies through `inject()`, members used only by the template are `protected`, Angular-initialized properties (inputs, queries) are `readonly`, files are named after the one concept they hold, and no vague files such as `utils.ts`, `helpers.ts` or `common.ts`.
- A component injecting more services than the threshold is a split signal: extract child feature components.

## Enforcement

- **Sheriff** (`@softarc/sheriff-core` + `@softarc/eslint-plugin-sheriff`): every folder with an `index.ts` is a module and deep imports are rejected by default; `depRules` encode domain and layer rules. Works with the plain Angular CLI.

## Common drift in this stack

- Root-level `services/`, `models/`, `components/` folders.
- Root-provided god services mixing state, UI flags and API calls.
- Public writable signals mutated from several components.
- Domains importing each other's files directly.
