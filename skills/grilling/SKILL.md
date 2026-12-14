---
name: grilling
description: 'Interview the user in rounds to settle the decisions of a plan or design before anything is built - scope, behavior, architecture, code placement, implementation plan. Use it in the tech-orchestrator when planning (the user asks for a plan, or at the SDD gates: intent, design, plan), before delegating a change that creates a new module or feature, or whenever the user says "grill me", "pregúntame", or asks to stress-test a plan. Never for fixes, small adjustments, or exact changes.'
license: MIT
---

# Grilling

Grilling turns hidden assumptions into explicit decisions the user makes. The user directs and validates; you find the decisions, bring the facts and a recommendation for each, and record the answers where the next agents will read them.

Only the agent that talks to the user runs a grilling session (the `tech-orchestrator`). Subagents never stop for questions (invariant 9): they apply their recommendation as an assumption, finish the artifact, and list the open decisions in the optional envelope field `questions` (`common-sdd.md` section E), each with a recommended answer. The orchestrator grills with those.

## When to grill

- **Automatic**: in planning (the user asks for a plan, or the SDD gates), and before delegating a change that creates a new module or feature (not every new file) when placement and reuse are not already fixed by an approved design or an approved plan (SDD or chat). This round runs before the run starts, as part of getting the plan approved, never inside a running approved run (SDD settles them at gate 2/3, Quality contract).
- **On demand**: the user says "grill me" or "pregúntame".
- **Never**: fixes, small adjustments, or exact changes (invariant 1).

## The model: tree, frontier, rounds

- **Design tree**: every decision branches into the decisions that depend on it ("which feature owns this?" comes before "which folder inside it?").
- **Frontier**: the decisions whose prerequisites are all settled. Only these can be asked now.
- **Round**: ask the whole frontier at once, wait for all the answers, then move the frontier outward. Never put a question in a round together with a question it depends on. One round per gate; an empty gate is skipped in one line.

If the user has asked for one question at a time, ask the frontier one question per turn instead.

## Facts versus decisions

- **Facts** are things the codebase or the docs can answer: where something lives, which pattern exists, what a library supports. Look them up yourself (read, CodeGraph, `explorer`, `find-docs`). Asking the user a fact wastes their time.
- **Decisions** are choices with a real trade-off: scope, behavior, an architecture level, a boundary, a naming convention, an accepted risk. Never answer a decision for the user silently; your confidence goes into the recommendation.

Architecture or technology choices not already decided in an approved design, scope changes, and decisions `sdd-design` marks as needing human approval always reach the user (invariant 1(b)). Of the remaining decisions, ask only those that (a) change behavior, (b) are costly to revert, and (c) the codebase cannot answer. Accept every other decision as an assumption, with its recommendation, and list it in the final report under "decided by assumption".

## Question format

Number each question, give it a short title, the context that makes it a real choice (the facts you found, the options), and end with your recommendation:

```
**3. Where does the focus timer state live?** [architecture]
The calendar keeps editing state in EventEditor (root service, already large).
Options: a new store in a focus/ feature, or a field in EventEditor.
**Recommendation:** new FocusSessionStore in focus/: one concern per store, EventEditor stays as is.
```

A question whose best answer depends on another question in the same round belongs to the next round. Leave it out now, even if the dependency is partial.

- Tag each question with its impact: `[scope]`, `[behavior]`, `[architecture]` or `[quality]`, so the user sees which ones matter most.
- The user can answer by number, or "ok to all recommendations except 2".
- If an answer contradicts your recommendation, take the answer; do not argue it twice. If it creates a real risk, say so once, in one line.

## What to cover

Walk these branches, in this order, skipping what does not apply:

1. **Intent and scope**: the problem, who it is for, what is out of scope, what "done" means.
2. **Behavior**: the main flows, edge cases, errors, empty states, limits.
3. **Architecture** (use `architecture-standards`): the level per feature, which feature or module owns the change, its public API, boundaries with other features, the nearest existing example to imitate.
4. **Simplicity check**: for each non-trivial design choice, ask whether a simpler option meets the need, and recommend the simplest one that does.
5. **Plan**: per task, the files created or changed and where, what is reused, how it is verified, and any expected threshold exception with its reason.
6. **Pre-mortem**: "if this goes wrong in production, what is the likely cause?" One or two questions, only for non-trivial changes.

## Depth by size

| Work | Grill |
|---|---|
| Fix or small adjustment | None |
| Extending something existing | None, unless it is a new module or feature (see When to grill): then one short round on placement and reuse |
| Refactor | One round on the target state, what moves and what stays untouched |
| Normal SDD change | Rounds at the design and plan gates |

Ask only what changes the outcome. Ten good questions beat thirty shallow ones; there is no fixed cap, and the user ends the session early by saying so.

## Gates in the SDD flow

Gates replace the existing user stops; they add none.

- **Gate 1, intent**: the review after `sdd-explore`, with the open decisions of `sdd-propose`. Branches 1 and 2.
- **Gate 2, design**: the decisions `sdd-design` surfaces. Branches 3 and 4. Its answers fill the Quality contract in `design.md`.
- **Gate 3, plan**: the plan approval after `sdd-tasks`. Branches 5 and 6.

The `questions` of each phase become the round, filtered as above; add any decision it missed. If the user changes an answer, at gate 2 relaunch `sdd-design` in its small-update mode with the answers; at gates 1 and 3 re-delegate the phase (`sdd-propose`/`sdd-explore` or `sdd-tasks`) with the changed answers in CONTEXT.

## Recording answers

Decisions said only in the conversation are lost at the next delegation. After each round, write them where the next agent reads them:

- SDD: the decisions section of the phase artifact, and the Quality contract in `design.md` for architecture and quality decisions.
- Outside SDD: the CONSTRAINTS and CONTEXT of the delegation prompt.

Write the decision and its reason in one or two lines each. If the user wrapped up with decisions still open, record them as explicit assumptions marked as such.

## Ending the session

The session ends when the frontier is empty. Do not add a "confirm shared understanding" stop: the decision summary (short list) travels with the next gate or the plan approval.
