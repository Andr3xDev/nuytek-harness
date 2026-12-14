---
description: Audit structure (oversized files, crowded directories, architecture smells, duplicated knowledge); report first, apply only after OK
---

Activate CLEAR-STRUCTURE MODE for: $ARGUMENTS

Default scope when empty, limited to the code touching it:
- Git repo: uncommitted changes plus branch changes vs the repo's default branch. If the base is unclear, ask the user; never assume `main`.
- No git: files touched in this session plus files related to the current task.
- Still undeterminable: ask the user for the scope.
- `full` as argument: audit the whole repo.
- `hotspots` as argument: the files most changed in recent history. Delegate to `explorer`: one bounded `git log --no-merges --pretty=format: --name-only -n 100` (the last 100 commits, no pipes), tally the paths by hand, drop lockfiles, generated files (CLAUDE.md section 3 Signals), non-source files and paths that no longer exist, and return the top ~15 source files with approximate counts; that file list is the scope step 1 measures. Without git, use the default scope and say so. Deepening pays off where code changes.

Structure only; dead code, comments and tests are out of scope (see `/clear-dead`, `/clear-comments`, `/clear-tests`).

Flag:
- Files over the CLAUDE.md section 3 Signals.
- Crowded directories, and directories whose files form groups that change together.
- Architecture smells from the architecture-standards skill: type-folder sprawl, catch-all files, cross-feature internals, god units, misplaced infrastructure, speculative layers, shallow modules (deletion test).
- Duplicated knowledge, by review judgment.

1. Delegate metrics to `explorer`: line count per source file and source files per directory in the scope. Use only commands its bash guard allows, no `find`: `rg --files` for file lists, `wc -l` for line counts, `ls` per directory. If the metrics are incomplete, report a partial scope instead of guessing.
2. Delegate to `code-reviewer` in focused mode with `~/.claude/skills/architecture-standards/SKILL.md` and `~/.claude/skills/code-standards/SKILL.md`; pass the metrics and the Flag list, plus the paths of `docs/adr/` and `GLOSSARY.md` if present (the skill's ADR rule applies); mark candidates that reopen an ADR. For each flagged item it names the smell and proposes the split or move by cohesive sub-concept, respecting project conventions.
3. REPORT FIRST, in chat only (no files, no HTML), worst first: item, metric, smell, proposed target shape, effort (small, medium, large), risk, strength (Strong: clear violation, clear gain; Worth exploring: likely gain, needs a closer look; Tentative: weak signal, judgment call). End with one top recommendation: the item and a one-line why.
4. Apply nothing until the user gives OK. A partial OK approves only the named items. After the OK, small items go to `builder`; medium and large items are proposed as a planned refactor (with a grilling round) or an SDD change.
5. Existing code that drifts is reported for the user to decide; nothing is changed automatically.
