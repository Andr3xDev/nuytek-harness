# Kotlin

Based on the official Kotlin coding conventions, plus Android and coroutines guidance.

## Idioms

- `val` over `var` whenever the value is not reassigned.
- Declare collections with read-only interfaces (`List`, `Set`, `Map`) and build them with `listOf()`; keep mutable collections private.
- Expression bodies for single-expression functions; expression form of `if`, `when` and `try`.
- `if` for two branches, `when` for three or more; `when` over a sealed type without `else` so new cases fail to compile.
- Default parameter values instead of overloads.
- Named arguments for several parameters of the same primitive type and for `Boolean` parameters.
- Collection operations (`filter`, `map`, ...) over loops; a plain `for` instead of `forEach` unless it ends a call chain.
- A property instead of a function only when it is cheap, does not throw and returns the same value while state is unchanged.
- Extension functions are fine; keep their visibility as narrow as it makes sense.
- Factory functions instead of overloaded constructors, not named like the class.
- Backing property pattern: `private val _items = mutableListOf()` and `val items: List<T> get() = _items`.
- Avoid `Manager`, `Wrapper` and similar meaningless words in names.

## Types and null safety

- `data class` for values; `value class` for single-field domain types (`@JvmInline value class TaskId(val raw: String)`).
- `sealed interface` / `sealed class` for closed states and results.
- No `!!`. Use `?.`, `?:`, `requireNotNull` with a message, or restructure so the value cannot be null.
- Platform types from Java must get an explicit Kotlin type at the boundary.
- Scope functions (`let`, `apply`, `also`, `run`, `with`) only when they make the code clearer; never nest them.

## Errors

- Exceptions for exceptional conditions; `require`/`check` for preconditions.
- Expected failures can be a sealed result type; do not use `Result` to hide exceptions you should handle.
- Never catch `CancellationException` without rethrowing it in coroutine code.

## Coroutines

- Structured concurrency: launch in a scope that owns the work (`viewModelScope`, `lifecycleScope`, a scope injected in services). No `GlobalScope`.
- `suspend` functions are main-safe: they switch dispatcher internally with `withContext`.
- Inject dispatchers instead of hard-coding `Dispatchers.IO`, so tests can replace them.
- Expose `StateFlow` / `Flow`, keep `MutableStateFlow` private.

## Jetpack Compose

- Composables are stateless where possible: state goes in as parameters, events go out as lambdas (state hoisting).
- A `modifier: Modifier = Modifier` parameter on every reusable composable, applied to its root.
- `remember` / `rememberSaveable` for UI-only state; business state lives in the ViewModel.
- No business logic or repository calls inside composables.
