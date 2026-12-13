# TypeScript

Based on the Google TypeScript Style Guide and the TypeScript handbook, plus Angular and RxJS practice.

## Types

- `strict` mode on. `unknown` instead of `any` for values you do not know yet; narrow before use.
- Avoid type assertions (`as`) and non-null assertions (`!`): they bypass the compiler with no runtime check. Prefer a runtime check or a type guard; if an assertion is needed, comment why it is safe.
- Annotate object literals (`const user: User = {...}`) instead of asserting them (`as User`), so extra or renamed fields are caught.
- Interfaces for object shapes; type aliases for unions and functions.
- Discriminated unions for states (`{ status: 'loading' } | { status: 'ready'; data: T }`), with an exhaustive `switch` that ends in a `never` check.
- `readonly` properties and `ReadonlyArray`/`readonly T[]` for data that should not change.
- Do not put `| null` or `| undefined` inside a type alias; add it where the alias is used.

## Modules and variables

- `const` by default, `let` only when reassigned, never `var`.
- Named exports only, no default exports. No `export let` (mutable exports); expose getters.
- No `namespace`; use ES modules.
- No `const enum`; compare enum values explicitly instead of coercing them to booleans.

## Errors and equality

- Throw only `Error` (or subclasses) with `new`. No empty `catch` without a comment explaining why.
- `===` and `!==`; `== null` is the one accepted shortcut to cover `null` and `undefined`.
- Handle promise rejections: no floating promises (`await` them or handle `.catch`).

## Iteration

- `for...of` for arrays; array methods (`map`, `filter`, `reduce`) when they read better. `for...in` only on dictionary objects with an own-property check.

## Angular and RxJS

- Signals for component and store state; `computed` for derived values; `effect` only for side effects that leave Angular (storage, logging), not for deriving state.
- No nested `subscribe`. Compose with operators (`switchMap`, `combineLatest`), or convert with `toSignal`.
- Every manual subscription has an owner: `takeUntilDestroyed()` or the `async` pipe.
- `inject()` for dependencies; no logic in constructors beyond wiring.
