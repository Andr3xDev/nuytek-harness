# Spring Boot (Java and Kotlin)

## Shape by level

**L1** - one package per feature, controller calls a service, service uses a Spring Data repository. No ports, no mappers beyond what the API needs.

```
com.acme.app/
  Application.java
  orders/
    OrderController.java
    OrderService.java
    OrderRepository.java
    Order.java
```

**L2/L3** - package by feature (an application module), hexagonal inside the feature where it has logic or infrastructure to isolate.

```
com.acme.app/
  orders/                      # application module; top-level types are its API
    OrdersApi.java             # optional facade other modules may call
    domain/                    # plain Java/Kotlin: entities, value objects, domain errors
    application/               # use cases and ports (interfaces the domain needs)
    adapter/
      in/rest/                 # controllers, request/response records, mappers
      out/persistence/         # Spring Data, documents/entities, port implementations
      out/<provider>/          # external API clients, port implementations
  shared/                      # only what two or more modules really share
```

## Rules

- An application module is a direct sub-package of the package that holds `@SpringBootApplication`. Its base package is its API; its sub-packages are internal, even when their types are `public`, so other modules never reference them. Cross-module calls go through the base-package types or through application events.
- To expose an extra package (for example an `spi` other modules implement), mark it with `@NamedInterface` in its `package-info.java` instead of making internals reachable. Restrict who a module may use with `@ApplicationModule(allowedDependencies = ...)` when the graph matters.
- `Type.OPEN` modules are only for migrating legacy code; in new code they mean the module cut is wrong.
- Hexagonal inside a module is this standard's choice, not something Spring Modulith prescribes. Use it at L2/L3 for modules with real logic or infrastructure; a simple module can be one flat package.
- `domain` has no Spring, persistence or provider imports. `application` may use Spring stereotypes (`@Service`) only if the project already does; ports are plain interfaces.
- A use case exists only if it orchestrates something. A controller may call a port-backed service directly when the use case would only forward the call.
- Caching (`@Cacheable` or hand-made), retries and circuit breakers wrap the adapter or port implementation in `adapter/out`. Not in `application`.
- Exceptions: domain errors in `domain` or `application`, named by meaning. One `@RestControllerAdvice` per module (or one shared) maps them to `ProblemDetail`. Provider exceptions are caught in the adapter and translated.
- Request/response records stay in `adapter/in/rest` and map to domain types there. Persistence documents/entities stay in `adapter/out/persistence`.
- Constructor injection only. A class with more injected dependencies than the threshold is a split signal.
- Kotlin: same structure; prefer `internal` visibility for module internals when the module is its own Gradle module.

## Enforcement

- **Spring Modulith**: `ApplicationModules.of(Application.class).verify()` in a test rejects cycles between modules and access to module internals.
- **ArchUnit** (Java) for the hexagonal direction inside modules.
- **Konsist** (Kotlin) for the same layer rules.

## Common drift in this stack

- Generic port with provider-specific exceptions or javadoc.
- Cache or HTTP client classes under `application`.
- One controller per module injecting many use cases that only forward calls.
- `service/`, `repository/`, `dto/` packages at the application root.
