---
name: systematic-debugging
description: 'Find the root cause before proposing any fix. Use it for any bug, failing test, build failure, flaky test, or unexpected behavior; the debugger role loads it before proposing a fix, also under time pressure and when the cause looks obvious. Adapted for a read-only investigator: it reproduces and reads, it never edits.'
license: MIT
---

# Systematic Debugging

Adapted from obra/superpowers (MIT). Guessing wastes time and creates new bugs. Find the cause first; propose the fix second.

The debugger never edits files. Every step below uses reading, running the failing command, and read-only git.

## The Iron Law

```
NO FIX PROPOSAL WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

Until Phase 1 is complete, you cannot propose fixes. Use it most when time is short, when "one quick fix" is tempting, after a fix already failed, and when you do not fully understand the issue. Simple bugs have root causes too.

## Phase 1: Root cause investigation

1. **Read the error fully.** Whole stack trace, line numbers, error codes. Do not skim past warnings.
2. **Reproduce consistently.** Exact steps; does it fail every time? If not, gather more data (inputs, timing, environment). Do not guess.
3. **Check what changed.** Read-only git (`git diff`, `git log`, `git show` on suspect commits), new dependencies, config, environment differences. Do not use `git bisect`: it moves HEAD.
4. **Gather evidence at component boundaries** when the system has several components (CI to build to signing, API to service to DB). For each boundary, find what enters and what exits, whether env/config propagates, and the state at each layer. Run once to see WHERE it breaks, then investigate that component. You cannot add logs: use existing logs, verbose flags and debug modes. If you need instrumentation, put the exact log lines (file, position, what to print) in the report as a next step.
5. **Trace the data flow.** Where does the bad value originate? What called this with it? Keep going up to the source. See `references/root-cause-tracing.md`.

## Phase 2: Pattern analysis

1. Find similar working code in the same codebase.
2. Read the reference implementation completely, not a skim.
3. List every difference between working and broken, however small. Do not assume "that can't matter".
4. Understand the dependencies, config and assumptions the code relies on.

## Phase 3: Hypothesis and read-only testing

1. State one hypothesis: "I think X is the root cause because Y". Write it down.
2. Test it with the smallest read-only experiment, one variable at a time: run the failing test or command, narrow the input, change an env var for one run, `git log`/`git show` on the suspect commit, read the code path. No code edits to test a hypothesis.
3. Confirmed: go to Phase 4. Refuted: form a NEW hypothesis; do not stack guesses.
4. When you do not know, say "I don't understand X". Do not pretend.

For flaky or timing-dependent failures, see `references/condition-based-waiting.md`.

## Phase 4: Proposed fix (no edits)

1. **One fix at the root cause**, not the symptom. No "while I'm here" changes, no bundled refactors.
2. **Regression test** only when it meets the test rule in `CLAUDE.md` section 3 (externally observable behavior, risk justifies it). Otherwise name the smallest proof (existing test, typecheck, command).
3. **Validation plan**: the smallest check that proves the fix works and nothing else broke.
4. **3+ failed fixes.** When the delegation says earlier fixes failed (count given by the orchestrator), or each fix surfaced a new problem elsewhere, do not propose fix #N as another patch. Set `architecture-suspect` in `risks` with the coupling evidence (shared state, hidden dependencies, each fix breaking a different place) and recommend the user decide on a structural change. Name the matching smells from `architecture-standards` (shared mutable state, cross-feature internals, god unit).

## Red flags: stop, return to Phase 1

- "Quick fix now, investigate later"
- "Just try changing X and see"
- "It's probably X" with no evidence
- "I don't fully understand but this might work"
- Listing fixes before tracing the data flow
- "One more fix attempt" after two or more
- Each fix reveals a new problem elsewhere

## Common rationalizations

| Excuse | Reality |
|---|---|
| Issue is simple | Simple bugs have root causes too. The process is fast on simple bugs. |
| Emergency, no time | Systematic is faster than guess-and-check thrashing. |
| Just try this first | The first fix sets the pattern. Do it right from the start. |
| I see the problem | Seeing a symptom is not knowing the root cause. |
| Reference is too long | Partial understanding guarantees bugs. |
| One more attempt (after 2+) | Three failures signal an architecture problem. |

## Quick reference

| Phase | Key activities | Success criteria |
|---|---|---|
| 1. Root cause | Read errors, reproduce, check changes, gather evidence, trace | Know WHAT breaks and WHY |
| 2. Pattern | Find working examples, list differences | Differences identified |
| 3. Hypothesis | One theory, one read-only experiment | Confirmed, or a new theory |
| 4. Proposed fix | One root-cause fix, validation plan | Exact files and changes reported |

## When no root cause is found

If the investigation shows the cause is environmental, timing-dependent or external, report `status: partial`: what you investigated, what you ruled out, and the proposed handling for the writer lane (retry, timeout, clear error message, logging). Most "no root cause" cases are incomplete investigation, so re-check Phase 1 before concluding.

## Supporting techniques

- `references/root-cause-tracing.md`: trace a deep-stack bug backward to its original trigger.
- `references/condition-based-waiting.md`: replace arbitrary sleeps with condition waits in flaky tests.
