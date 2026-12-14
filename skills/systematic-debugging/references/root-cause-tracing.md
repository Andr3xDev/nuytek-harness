# Root Cause Tracing

Bugs often show up deep in the call stack (a command run in the wrong directory, a file created in the wrong place). The instinct is to fix where the error appears. That treats a symptom. Trace backward to the original trigger and fix at the source.

## When to use

- The error happens deep in execution, not at the entry point.
- The stack trace shows a long call chain.
- It is unclear where the invalid data originated.
- You need to know which test or caller triggers the problem.

## The process

1. **Observe the symptom.** Example: `git init failed in /home/user/project/packages/core`.
2. **Find the immediate cause.** The code that does it directly: an exec call with `cwd: projectDir`.
3. **Ask what called this.** Follow the chain of callers up to the entry point or the test.
4. **Keep tracing up: what value was passed?** Example: `projectDir = ''`; an empty `cwd` resolves to the process working directory.
5. **Find the original trigger.** Example: the test read `context.tempDir` before the setup hook had run, so the value was still empty.

Fix at the original trigger (step 5), not at the symptom (step 1). Validation at the layer that first received the bad value is not part of `proposed_fix` (single fix); note it under `risks` as an optional hardening for the user.

## Tracing without editing

- Read the stack trace and follow each frame with the code reader or CodeGraph; list the caller chain with `file:line`.
- Use existing logs and verbose flags first.
- If you need more data, you cannot add it: propose the exact instrumentation in the report. Log before the dangerous operation, not after it fails. Include the directory, the working directory, relevant env vars, and a stack (`new Error().stack` in JS, `traceback.format_stack()` in Python, `runtime/debug.Stack()` in Go). In tests, write to stderr; loggers may be suppressed.

## Finding which test pollutes state

When a test leaves an artifact behind (a file, directory or record) and you do not know which test creates it: run only the failing test command you were given and report any artifact it leaves by path; do not clean it up. The one-by-one bisection (run each candidate test alone with the targeted-test command, check for the artifact after each; the first that leaves it is the polluter) creates files in the user tree, so propose it in the report as a procedure for a writer lane.
