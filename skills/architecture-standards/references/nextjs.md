# Next.js (App Router)

## Shape by level

**L1** - routes in `app/`, colocated components next to the route that uses them, `lib/` for the few shared helpers.

**L2** - routes stay thin and delegate to features.

```
src/
  app/                     # routing only: page.tsx, layout.tsx, route.ts, loading/error
    (shop)/orders/page.tsx # imports from features/orders
  features/
    orders/
      components/          # feature UI
      server/              # server actions, queries, data access (server-only)
      hooks/               # client hooks, when needed
      types.ts
      index.ts             # public API of the feature
  components/ui/           # shared, feature-agnostic UI
  lib/                     # shared clients and utilities
```

## Rules

- Code flows one way: `shared (components/ui, lib)` -> `features` -> `app`. Shared code never imports features; features never import `app`.
- Features do not import each other. Compose two features in the route (`page.tsx`) or extract the shared piece.
- `page.tsx`, `layout.tsx` and `route.ts` stay thin: fetch through the feature's server functions and render feature components.
- Server-only code (DB clients, secrets, server actions) lives under the feature's `server/` and is marked `import 'server-only'`. Client components (`'use client'`) are leaves; keep them small.
- Data access goes through feature server functions, not scattered `fetch` calls in components.
- State: server state through server components and actions first; client state local to the component; a shared store only when two distant client components need it.

## Enforcement

- `eslint-plugin-boundaries` (or `import/no-restricted-paths`) for the flow and cross-feature rule.

## Common drift in this stack

- A root `components/` folder with hundreds of unrelated files.
- Business logic and queries inside `page.tsx`.
- `'use client'` at the top of large trees.
