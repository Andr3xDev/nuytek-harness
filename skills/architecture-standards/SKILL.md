---
name: architecture-standards
description: Target architecture standard for where code lives and how it connects (features, layers, public APIs, dependency direction, directory growth) across Spring (Java/Kotlin), Python/FastAPI, Rust, Go, NestJS, Next.js, Astro, Angular and Android/KMP. Use it whenever you design, place, build or review code structure - choosing a folder or package for new code, deciding whether a layer or abstraction is needed, splitting a growing file or directory, writing the Quality contract in design.md, or checking a diff for architecture drift - even if the task does not say "architecture".
license: MIT
---

# Architecture Standards

This skill is the target standard for **where code goes and how it connects**. How code is written inside a file (naming, functions, smells) belongs to `code-standards`; numeric thresholds live in the global `CLAUDE.md`.

## How the standard applies

- It is the **target for new code**, not a gate. Where the project already defines its own architecture or conventions, those win (CLAUDE.md invariant 8); a new pattern needs the user's OK.
- New and changed code moves toward the target and never makes existing code worse. Do not restructure untouched code unless the task asks for it.
- Related existing code that drifts from the target is not fixed. Report it as an observation, as `code-standards` defines it (the user decides; never auto-applied, also inside an approved run).
- When new code misses the target, fix it or state why under `risks` (a design deviation follows `common-sdd.md` section G). An unexplained miss is the only real failure.
- If the project has ADRs (`docs/adr/`) or a `GLOSSARY.md`, read them (never create or edit them): do not re-propose what an ADR decided unless the friction is real enough to reopen it, and say so; use the glossary's names.

## Principle zero: proportional complexity

The solution is as complex as the problem, never more. Every layer, interface or folder must pay for itself today. A pass-through layer, a seam that fails the seam rule in Module depth, or a "future-proof" abstraction is a defect, not a virtue.

Use the **lowest level** that solves the problem, and move up only when a signal below appears:

| Level | When | Shape |
|---|---|---|
| **L1 Simple** | Script, CLI, small CRUD, content site, prototype | Few files or flat feature folders. No layers. |
| **L2 Feature** | Real business rules, several features, external systems | Feature folders, each with a small public API. Layers inside a feature only where that feature has logic or infrastructure to isolate. |
| **L3 Domain** | Large or long-lived system, several bounded areas, complex rules | Domains with explicit layers (hexagonal or the stack's equivalent) and enforced boundaries. |

Signals to move up: business rules mixed with I/O, the same rule needed in two places, an external system that must be swappable or faked in tests, a feature that outgrew the directory threshold, two features reaching into each other.

Levels apply **per feature**: a small feature stays L1 inside an L3 system.

## The five core rules

1. **Organize by feature or domain, not by technical type.** `orders/`, `billing/`, not `controllers/`, `services/`, `models/` at the top. Type folders at the root make every change touch many folders and invite imports in both directions.
2. **Each feature exposes a small public API; everything else is internal.** Other features use only that API (barrel/`index.ts`, exported package, module exports, `internal/`, `pub(crate)`...).
3. **Dependencies point one way.** Inward toward the domain in layered code; downward in UI layers (feature, ui, data, util); never in cycles. Domain code knows no framework, database or provider.
4. **No feature reaches into another feature's internals.** Shared code that two or more features need moves to a shared place; code used by one feature stays in that feature.
5. **Every boundary that matters has a check.** A rule that only lives in prose drifts. Use the stack's tool (see the reference) when the project has one, and propose adding it when it does not.

## Module depth

Prefer deep modules: a small public API hiding a lot of implementation. A shallow module has an API nearly as complex as what it hides, and understanding one concept means bouncing through many tiny modules.

- **Deletion test**: if deleting or inlining the module would concentrate complexity in one place, it earns its keep. If the complexity only moves to its callers unchanged, it is shallow: merge or inline it.
- **The public API is the test surface.** Test through it. This is about module placement, not function extraction: a private helper inside the module is fine (`code-standards` rule 2). Do not promote it to a separate public module or export it just for tests, while the bugs live in how callers wire it: that loses locality.
- **Seam rule**: a port to a real external system the domain needs (DB, queue, third-party API) is a legitimate boundary even with one adapter and no fake. Any other seam (an internal abstraction with no real boundary behind it) pays off only with two real implementations: a production one plus a second one, or a test fake the tests actually use. One real implementation plus a hypothetical second is a Speculative layer.

## Directory growth

Directories grow; the question is how to split them well.

- Split a directory when its files clearly form groups that change together, not only when it passes a number; the source-file threshold in `CLAUDE.md` is just a signal to look. Split it by **cohesive sub-concept**: sub-feature, aggregate, use-case group, entity family (`orders/checkout/`, `orders/returns/`; `catalog/pricing/`, `catalog/inventory/`). The test: someone can guess what is inside from the folder name.
- Do **not** split by technical type again (`models/`, `dtos/`, `helpers/` inside a feature), unless the stack's convention requires it (for example `domain/` and `adapter/` in hexagonal).
- A sub-folder needs a few files (about 3 or more) and one clear purpose. No empty folders, no one-file folders "for later".
- Keep nesting shallow: feature root plus at most two levels. If you need a third level, the feature is probably two features.
- Merging is as valid as splitting. Two folders that rely on each other's internals belong together; parts of one folder that rarely interact belong apart.

## Where does X go?

| Situation | Place it |
|---|---|
| Business rule or invariant | Domain model of its feature. Not in a controller, handler, component or repository. |
| Orchestration of one use case | Application/service layer of the feature (L2+). At L1, the handler can call the logic directly. |
| A use case that only forwards one call | Do not create it. The entry point calls the port or service directly. |
| Talking to a DB, API, queue, file system | Adapter/infrastructure (or `data` layer in UI stacks), behind a port only if the domain needs it. |
| Cache, retry, rate limit around an external system | Decorator or wrapper of that adapter/port, in infrastructure. Not in domain or application. |
| Errors | Named by what they mean in the domain (`TaskSourceUnavailable`), never by the provider (`LinearUnavailable`). Adapters translate provider errors; entry points map domain errors to transport (HTTP status, UI message). |
| A port/interface | Named by role in the domain. Its contract (names, errors, docs) mentions no provider. Skip the port unless it passes the seam rule in Module depth. |
| Config, wiring, DI | The composition root (`main`, app config, module definitions). Not in domain code. |
| Shared UI component | Shared `ui` only when two or more features use it; otherwise inside the feature. |
| Shared state | Owned by one store/service of the feature. Writable state stays private; expose read-only views and intent methods. |
| DTOs / request-response types | At the edge (transport adapter), mapped to domain types. Not leaked into the domain. |
| Helpers | Next to their only user. Promote to `util`/`shared` when a second feature needs them. |

## Architecture smells

Report these by name with `file:line` and the rule they break.

- **Speculative layer**: a layer, interface or wrapper that adds nothing (pass-through use case, seam failing the seam rule in Module depth).
- **Shallow module**: a module whose own public API is nearly as complex as what it hides; fails the deletion test, so it only adds a hop. When both seem to apply, report the one closer to the root: Speculative layer when the thing should not exist, Shallow module when the module should exist but absorb more.
- **Leaky abstraction**: generic port with provider-named errors, types or docs.
- **Misplaced infrastructure**: caching, HTTP, persistence or framework annotations inside domain code.
- **Cross-feature internals**: importing another feature's non-public files.
- **God unit**: one class, service, component or module owning several responsibilities (often visible as more injected dependencies than the threshold allows).
- **Shared mutable state**: writable state exposed publicly and mutated from many places.
- **Type-folder sprawl**: `services/`, `models/`, `utils/` at the root, or a crowded directory with no sub-concepts.
- **Catch-all file**: `utils`, `helpers`, `common` files that every feature imports; their pieces belong to their real owners.
- **Second convention**: a new way of doing something the codebase already does one way.

## How each role uses this skill

- **Design and grill (`sdd-design`, orchestrator):** choose the level per feature, name the placement of new code, the nearest existing example to imitate and the boundaries to respect, and write them in the Quality contract. Ask the user when the level or a boundary is a real choice; recommend the simpler option.
- **Build (`builder`, `implementer`):** read the stack reference, find the nearest existing example (CodeGraph when the repo has it, otherwise search) and copy its shape. Report architecture deviations under `risks`.
- **Review (`code-reviewer`):** check the diff against the Quality contract, the five rules and the smells. Every finding cites the rule or contract line it breaks.

## Stack references

Read only the reference for the stack you are touching; the repo tells you which (build files, framework config).

| Stack | Read |
|---|---|
| Spring Boot, Java or Kotlin | `references/spring.md` |
| Python, FastAPI, scripts and CLIs | `references/python.md` |
| Rust | `references/rust.md` |
| Go | `references/go.md` |
| NestJS | `references/nestjs.md` |
| Next.js | `references/nextjs.md` |
| Astro | `references/astro.md` |
| Angular | `references/angular.md` |
| Android (Jetpack Compose), Kotlin Multiplatform | `references/android-kmp.md` |

For a stack without a reference, apply the five rules and the levels with the stack's own idioms, and say so in your report.

## Enforcement

Each reference names the stack's boundary checker and what it should check. Adding one to a project adds a dependency, so it is a user decision: propose it in design or review, and after approval write its configuration from the tool's current documentation through `find-docs` (these tools change their config syntax between versions).
