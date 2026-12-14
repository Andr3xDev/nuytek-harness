# Condition-Based Waiting

Flaky tests often guess at timing with arbitrary delays. They pass on a fast machine and fail under load or in CI. Wait for the actual condition, not for a guess. The examples are TypeScript; the pattern applies in any language. The debugger recommends this in `proposed_fix`; it does not apply it.

## When to use

- Tests contain `sleep`, `setTimeout` or fixed delays.
- Tests are flaky: they pass sometimes and fail under load.
- Tests time out when run in parallel.
- Tests wait for an async operation to finish.

Do not use it when you are testing real timing behavior (debounce, throttle, intervals). Then an arbitrary wait is correct; see the end of this file.

## Core pattern

```ts
// Before: guessing at timing
await sleep(50);
expect(getResult()).toBeDefined();

// After: waiting for the condition
await waitFor(() => getResult() !== undefined);
expect(getResult()).toBeDefined();
```

## Common patterns

| Scenario | Wait for |
|---|---|
| An event | `waitFor(() => events.find(e => e.type === 'DONE'))` |
| State | `waitFor(() => machine.state === 'ready')` |
| Count | `waitFor(() => items.length >= 5)` |
| File | `waitFor(() => fs.existsSync(path))` |
| Complex condition | `waitFor(() => obj.ready && obj.value > 10)` |

## Generic implementation

```ts
async function waitFor<T>(
  condition: () => T | undefined | null | false,
  description = 'condition',
  timeoutMs = 5000,
): Promise<T> {
  const start = Date.now();
  while (true) {
    const result = condition();
    if (result) return result;
    if (Date.now() - start > timeoutMs) {
      throw new Error(`Timeout waiting for ${description} after ${timeoutMs}ms`);
    }
    await new Promise(r => setTimeout(r, 10));
  }
}
```

## Common mistakes

- Polling too fast (a tight loop with no delay) burns CPU. Poll about every 10ms.
- No timeout: the test hangs forever if the condition never holds. Always set one, with an error that names what was awaited.
- Stale data: caching the value before the loop. Call the getter inside the loop.

## When an arbitrary timeout is correct

```ts
await waitFor(() => tool.started, 'tool started');  // first, the triggering condition
await sleep(200);  // 2 ticks of the 100ms interval: documents the timing under test
```

Requirements: first wait for the triggering condition, base the delay on known timing (not a guess), and comment why.
