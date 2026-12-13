# Rust

## Shape by level

**L1** - one crate, modules by feature. Private by default.

```
src/
  main.rs          # args, wiring, error reporting
  config.rs
  cleanup/         # feature module
    mod.rs         # public surface of the feature
    cache.rs
    orphans.rs
  report.rs
```

**L2** - same single crate, with a trait boundary where a feature talks to the outside world (filesystem, network, system commands) so the core logic can be tested with a fake.

```
src/
  main.rs
  cleanup/
    mod.rs
    plan.rs        # pure logic: decide what to remove
    executor.rs    # trait Executor + real implementation
```

**L3** - a Cargo workspace only when there is a real boundary: a library used by several binaries, a different release cadence, or compile time that hurts.

```
Cargo.toml         # [workspace]
crates/
  core/            # domain + traits (ports), no I/O dependencies
  cli/             # binary: wiring, adapters
  adapters-x/      # optional: heavy adapter with its own dependencies
```

## Rules

- Visibility is the architecture: private by default, `pub(crate)` for crate-internal APIs, `pub` only for the real public surface. Re-export the feature's surface from its `mod.rs`.
- A trait is a port only when there is a second implementation today (real + test fake counts). Otherwise call the concrete type.
- Prefer generics for code that processes things and `dyn Trait` for things that are held or constructed at runtime.
- Errors: one error enum per feature or crate (`thiserror` for libraries), converted at the edge; `anyhow` only in binaries.
- Do not split into crates for tidiness; a workspace is not by itself better architecture.

## Enforcement

The compiler: visibility and crate dependencies (`Cargo.toml`) are the checks. No extra tool. Review `pub` additions in the diff: each widens the boundary.

## Common drift in this stack

- Everything `pub` "to make it compile".
- A trait per struct with one implementation.
- `utils.rs` or `helpers.rs` growing without an owner.
