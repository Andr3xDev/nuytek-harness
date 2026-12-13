---
name: code-standards
description: Target standard for how code is written inside a file - functions, parameters, types, mutability, errors, duplication, tests - with a named code-smell catalog (Fowler) and idioms for Java, Kotlin and TypeScript. Use it whenever you write, modify, refactor or review code, run a self-check before reporting a build, or name smells in a review, even if the task only says "implement", "fix" or "clean up".
license: MIT
---

# Code Standards

Baseline: CLAUDE.md section 4 (English and descriptive names, no magic numbers, no logic in handlers, type annotations, project toolchain). This skill only adds what that section does not say. Where code lives and how it connects belongs to `architecture-standards`; how you behave while coding (surgical changes, no speculative features) belongs to `karpathy-guidelines`; numeric signals live in CLAUDE.md section 3.

## How the standard applies

- It is the **target for new code**, not a gate. Where the project has its own conventions, linters or formatter, those win (CLAUDE.md invariant 8).
- New and changed code meets the target and never makes existing code worse. Related existing code that drifts from the target is not fixed: report it as an **observation** (where, smell or rule, proposal, effort; builders put it under `risks`, the reviewer as a SUGGESTION marked `observation`) and the user decides. It is never auto-applied, also inside an approved run. `architecture-standards` follows this same rule.
- When new code misses the target, fix it or state why under `risks`.

## Principle zero: readable and proportional

Code is read far more often than it is written, so optimize for the next reader. The simplest code that solves the problem wins. An abstraction, pattern or generic helper must pay for itself today; a clever one-liner that needs a comment to be understood is worse than three plain lines.

## Core rules

1. **Names reveal intent.** Avoid vague words (`Manager`, `Helper`, `Util`, `Data`, `Info`, `handle`, `process`) and say whether a function mutates or returns a new value (`sort` vs `sorted`). If you cannot find a good name, the design is usually unclear: fix that first.
2. **Functions do one thing at one level of abstraction.** Extract a block when you can name what it does; the name replaces the comment.
3. **Few parameters, no flag parameters.** Group values that travel together into a type. A boolean that switches behavior is two functions (or a named argument where the language has them).
4. **Immutable by default.** Prefer values that never change; keep the scope of anything mutable as small as possible; no mutable global or static state. Expose read-only views of internal collections and state.
5. **Types carry meaning.** Use domain types instead of raw strings and numbers for things with rules (ids, money, status, email). Use enums or sealed types for closed sets and make branching over them exhaustive, so the compiler catches a missing case.
6. **Errors are explicit.**
   - Validate input once, at the boundary, and fail fast with a clear message.
   - Use exceptions (or error values, per language) for exceptional situations, not for normal control flow.
   - Never swallow an error. A `catch` either handles it, translates it to the caller's abstraction, or rethrows with context.
   - Do not return `null` for "no items": return an empty collection. Represent "maybe absent" with the language's optional or nullable type, not a magic value.
7. **Duplicate knowledge is the problem, not similar-looking lines.** When the same rule or decision appears twice, extract it so it lives in one place. Code that only looks alike but would change for different reasons can stay separate. Without a shared rule, wait for the third occurrence before abstracting.
8. **Comments follow invariant 10.** If a comment explains what the code does, rename or extract until it does not need it. No commented-out code.
9. **Composition over inheritance.** Inherit only for a true "is-a" relationship designed for it; otherwise delegate.
10. **Inject what is not deterministic, in code with logic or tests.** Time (clock, time source, ticker), randomness, dispatchers or schedulers, and I/O reach that code as dependencies, not as direct calls (`now()`, `Dispatchers.IO`, `Math.random()`), so the behavior can be tested. Scripts and L1 code (see `architecture-standards`) may call them directly.
11. **No dead code from your own diff.** Remove the unused functions, parameters, branches and imports your change created. Existing unused code is flagged, not removed (invariant 3).
12. **Tests describe behavior.**
    - Test through the public API, one behavior per test, named after that behavior.
    - Arrange, act, assert; no logic (loops, conditionals) inside tests.
    - Deterministic: use the injected clock, randomness and I/O (rule 10) with fakes.
    - Prefer real objects and fakes to mocks; mock only what you do not own or cannot run.

## Smell catalog

`references/smells.md` holds the catalog: each smell with how to detect it and the refactoring that removes it, grouped by family (bloaters, change preventers, dispensables, couplers, misused object orientation). Read it when reviewing code or when a self-check finds something off.

Report a smell by its **name**, with `file:line` and the refactoring you propose. A named smell is easier to verify and to discuss than "this looks messy".

## How each role uses this skill

- **Build (`builder`, `implementer`):** write to the core rules and the language reference. Before reporting, re-read your diff once against the core rules and fix what you find in scope; report what you chose not to fix, and related drift, under `risks`.
- **Review (`code-reviewer`):** check the diff against the core rules and the catalog. Each finding names the smell or rule, cites `file:line` and proposes the refactoring. Only the diff and what it touches is in scope, unless asked otherwise.

## Language references

Read only the reference for the language you are touching.

| Language | Read |
|---|---|
| Java (including Spring code) | `references/java.md` |
| Kotlin (Spring, Android, KMP) | `references/kotlin.md` |
| TypeScript (Angular, NestJS, Next.js) | `references/typescript.md` |

For another language, apply the core rules with that language's established idioms and official style guide, and say so in your report.
