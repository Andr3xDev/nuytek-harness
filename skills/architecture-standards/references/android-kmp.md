# Android (Jetpack Compose) and Kotlin Multiplatform

Based on the official Android architecture guide and the JetBrains KMP default structure.

## Android shape by level

**L1** - one app module, packages by feature, each with a UI layer and a data layer.

```
app/src/main/kotlin/com/acme/app/
  tasks/
    ui/            # composables, TasksViewModel, TasksUiState
    data/          # TasksRepository, data sources (Room DAO, API)
  settings/
  core/            # design system, DI setup, shared utilities
```

**L2** - add a `domain/` package (use cases) to a feature only when the same logic is reused across several ViewModels or the ViewModel grows too complex.

**L3** - Gradle modules by role:
- **Feature modules** (`:feature:tasks`): one screen or flow, its UI and ViewModel. They depend on data modules, not on other features.
- **Data modules** (`:data:tasks`): repository, data sources and models of one domain. Only the repository is public; data sources are `internal`.
- **Core modules** (`:core:designsystem`, `:core:network`): shared code that is not a layer.
- **App module**: entry point, root navigation and DI wiring. It mediates between features: features navigate by passing IDs, and each loads what it needs from a data module.
- Split a module into `api` + `impl` only when there are several implementations, several apps or teams, or build times require it. Prefer plain Kotlin modules over Android modules when no Android resources are needed.

## KMP shape

- `shared/` - the KMP library with the shared code (`commonMain`, platform source sets). App modules per platform (`androidApp`, `iosApp`, `desktopApp`, `webApp`) depend on it.
- With native UI on some platform: `sharedLogic` (no Compose) used by all apps, plus `sharedUI` (Compose Multiplatform) for the Compose apps.
- When `shared` grows, split it into feature modules with an umbrella module for iOS.
- Inside shared modules, the same feature packages and UI/data(/domain) layers as Android.

## Rules

- UI layer: ViewModels only at screen level, each exposing a single `uiState: StateFlow<...UiState>` (a data class, or a sealed class for exclusive states). The UI sends actions through ViewModel methods (unidirectional data flow) and collects with `collectAsStateWithLifecycle`. Reusable components use plain state holder classes, not ViewModels.
- The ViewModel does not send one-off events to the UI: it handles the event and updates `uiState`.
- Composables receive state and lambdas; they never reach repositories or data sources.
- Data layer: repositories are the only entry point to data, even with one source. Data sources (Room, Ktor, DataStore) are internal to the data layer.
- Coroutines and Flow between layers; `suspend` functions for actions. ViewModels never receive `Activity`, `Context` or `Resources`, and do not extend `AndroidViewModel`.
- Constructor injection; Hilt for non-trivial apps. In tests, prefer fakes to mocks.
- `commonMain` uses no `android.*` or `java.*` APIs; use KMP equivalents (kotlinx-datetime, Okio, Ktor) or `expect`/`actual`.
- DI (Hilt on Android, Koin in KMP) wiring stays in the app or a `di` package.

## Enforcement

- **Konsist** (unit tests over Kotlin sources; works for Android, Spring and KMP): layer dependencies and the `commonMain` platform-import rule.
- Gradle module dependencies enforce L3 boundaries at build time.

## Common drift in this stack

- Composables calling repositories or holding business logic.
- Several `StateFlow`s per screen that drift out of sync instead of one `uiState`.
- A domain layer of use cases that only forward to a repository.
- Android imports creeping into `commonMain`.
