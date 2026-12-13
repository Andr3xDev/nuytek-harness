# Java

Based on *Effective Java* (Bloch, 3rd edition) and current Java (17/21) idioms.

## Types and immutability

- Minimize mutability: `final` fields, no setters, defensive copies of mutable inputs; prefer `record` for values and DTOs.
- Minimize accessibility: package-private by default, `public` only for the real API.
- Value types instead of primitives for domain concepts (`OrderId`, `Money`); validate in the record's compact constructor.
- `BigDecimal` (or a money type) for money, never `double`.
- Closed sets: `enum`, or a `sealed interface` with records, and a `switch` expression with pattern matching so a missing case fails to compile.
- Composition over inheritance; design classes for inheritance or make them `final`.
- Prefer interfaces to abstract classes; no raw generic types.

## Construction

- Static factories (`of`, `from`) when a name helps; a builder when there are many optional parameters, instead of telescoping constructors.
- Constructors create fully initialized, valid objects.
- Dependency injection through the constructor into `final` fields. No field injection (`@Autowired` on fields).

## Null and Optional

- Never return `null` for a collection: return `List.of()`.
- `Optional` only as a return type for "maybe absent". Not for fields, parameters or collections.
- Do not call `Optional.get()` without a check; use `orElseThrow`, `map`, `orElse`.
- Validate required arguments at the boundary (`Objects.requireNonNull` or the project's validation).

## Exceptions

- Exceptions only for exceptional conditions, never for control flow.
- Unchecked exceptions for programming errors; checked exceptions only when the caller can really recover.
- Prefer standard exceptions (`IllegalArgumentException`, `IllegalStateException`) when they fit.
- Throw exceptions appropriate to the abstraction: translate low-level exceptions at the layer boundary, keeping the cause.
- Never ignore an exception; an empty `catch` needs a comment saying why it is safe.
- `try`-with-resources for anything closeable.

## Methods and style

- Minimize the scope of local variables; declare them where first used. `var` only when the type is obvious from the right-hand side.
- Streams when they read better than the loop; a plain loop for side effects or complex control flow. No side effects inside stream lambdas.
- Prefer `for`-each to indexed loops.
- Override `equals` and `hashCode` together (records do it for you).

## Spring code

- `@Transactional` on application services at the use-case boundary, not on controllers or repositories.
- Controllers stay thin: validate (`@Valid`), call one service, map the result.
- Configuration through typed `@ConfigurationProperties` records, not scattered `@Value`.
- Do not catch and log exceptions in every layer; let them reach one handler (`@RestControllerAdvice`).
