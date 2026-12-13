# Astro

Astro sites are usually L1, and that is correct. Keep them that way unless the site grows real application features.

## Shape

```
src/
  pages/                   # routes only
  layouts/
  components/              # .astro components, grouped by section when many
    blog/
    home/
    ui/                    # shared primitives
  islands/                 # interactive framework components (React/Svelte/...), when several
  content/                 # content collections (markdown/MDX)
  content.config.ts        # collection schemas
  lib/                     # data loading and helpers
  styles/
```

## Rules

- Server-render by default. A component becomes an island (`client:*`) only when it needs interactivity, and the island stays small.
- Content lives in content collections with a schema, not in hand-parsed markdown or hard-coded arrays.
- Pages compose layouts and components; data loading goes through `lib/` or `getCollection`, not inline in many pages.
- Group `components/` by page section or content type once it passes the directory threshold.
- If the site grows application features (auth, dashboards, forms with logic), treat those parts with the five core rules as features, or move them to a separate app.

## Enforcement

Usually none needed. Review island usage and component placement in the diff.

## Common drift in this stack

- `client:load` on components that do not need JavaScript.
- Large framework components for static content.
