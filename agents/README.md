<h1 align="center">Claude Code Sub-Agents</h1>

<p align="center">Multi-agent engineering harness — agent roster, delegation rules, and enforcement</p>

<br>

## What is this directory

This directory holds the sub-agent definitions used by Claude Code for the multi-agent engineering harness: `tech-orchestrator.md` and the phase agents under `sub-agents/sdd/` (`sdd-explore`, `sdd-propose`, `sdd-spec`, `sdd-design`, `sdd-tasks`, `sdd-verify`, `sdd-archive`), plus `builder`, `quick-builder`, `git-ops`, `implementer`, `test-writer`, `explorer`, `debugger`, `code-reviewer`, `judge-a`/`judge-b`, infrastructure agents (`aws`, `codegraph-ops`, `engram-ops`, `specter-ops`).

TDD runs only when behavior value, existing coverage, duplication/overlap, and protection of current behavior justify it. Low-value, duplicate/overlapping, stale, or disproportionate tests are rejected. `test-writer` runs a mandatory Phase 0 test inventory before RED. Otherwise `builder` handles work with the smallest useful proof. Bug regressions require meaningful externally observable behavior proportionate to risk.

SDD is proposed by the orchestrator and runs only after user approval; small fixes with no background skip it. Planning keeps its human review gates. Once the user approves the plan, the approved run executes all phases and implementation without asking OK between steps, and stops only for failures, user decisions, or protected actions (see `tech-orchestrator.md`). Judgment-day runs only when the user explicitly asks.

<br>

## How SDD changes get archived

`sdd-archive` (`/home/andrex/.claude/agents/sub-agents/sdd/sdd-archive.md`) closes a change using the real `openspec` CLI instead of moving folders by hand:

```bash
openspec archive "<change>" --yes --store <store-id>
```

Before archiving, the agent requires `{change-folder}/verify-report.md` with `status: done` (no CRITICAL; WARNINGs allowed) and every task in `tasks.md` complete, and refuses to proceed if the report is missing or not `done`, has CRITICAL findings, or tasks are open (`--yes` would bypass the CLI's own check).

With `MODE: superseded` (user decision) it archives with `--skip-specs` (`openspec archive "<change>" --yes --skip-specs --store <store-id>`), accepts a `partial` report with no CRITICAL, writes the "Archived as SUPERSEDED: deltas not applied" marker in `archive-report.md`, and skips the conflict check.

If the CLI archive command is unavailable or fails, archive blocks. `sdd-archive` reports the command and failure to the orchestrator; it never creates directories or moves change folders manually.

Change-name convention (kebab-case, hyphens only; no project prefix, the store is the product) is defined once in the specter root's `README.md` and validated by `sdd-propose` before a change is created — this README does not duplicate that rule.

Specter root placeholder: agent and doc sources never hardcode the root. They write `{{SPECTER_ROOT}}`, and install renders it to the configured root (`specter_root` in `~/.local/state/nuytek-harness/state.toml`, default `~/dev/specter`); pull reverses it. The files that carry the placeholder are listed in `targets/rendered-files.txt`; a new file that names the root must be added to that list.

SDD commands use a registered store from any working directory: `openspec <subcommand> ... --store <store-id>`. The orchestrator resolves the id from a local `openspec/config.yaml` `store:` pointer or specter's `repos.yaml` (no default; an unmapped repo stops for store proposal) and passes `STORE: <store-id>` in every delegation. Check registration with `openspec store list`; global structural validation is `openspec validate --all --strict --store <store-id>`. Creating or registering stores is never an SDD agent task: the orchestrator asks the user and delegates to `specter-ops`. SDD agents and `specter-ops` never commit the specs repo; `git-ops` commits it only on explicit user request.

<br>

## How skills get injected

The authoritative role policy lives in `skills/skill-registry/SKILL.md`. Its mandatory assignments are:

| Agent | Mandatory skill |
|---|---|
| builder | ponytail, architecture-standards, code-standards |
| quick-builder | none |
| git-ops | caveman-commit |
| implementer | ponytail, architecture-standards, code-standards |
| test-writer | ponytail, code-standards |
| orchestrator | caveman, karpathy-guidelines |
| sdd-propose, sdd-spec, sdd-tasks, sdd-archive | karpathy-guidelines, SDD protocol, md-style-guide |
| sdd-design | karpathy-guidelines, SDD protocol, md-style-guide, architecture-standards |
| sdd-explore, sdd-verify | karpathy-guidelines, SDD protocol (md-style-guide conditional) |
| debugger | karpathy-guidelines, systematic-debugging |
| explorer | karpathy-guidelines |
| code-reviewer, judge-a, judge-b | karpathy-guidelines, architecture-standards, code-standards |
| aws, codegraph-ops, engram-ops, specter-ops | none — infrastructure |

`caveman` is only injected into the user-facing primary (`orchestrator`).
`ponytail` is mandatory only for code writers (`builder`, `implementer`, `test-writer`). `quick-builder` is a code writer that receives no skills.
It is never injected into SDD, review, debugger, explorer, or infrastructure executors. `karpathy-guidelines`
is mandatory for orchestration, strategy, SDD, review, exploration, and debugging; `systematic-debugging` is the debugger's method. `architecture-standards` and `code-standards` are the quality standards for writers and reviewers; `grilling` is conditional for the orchestrator.

Never delegate to external plugin agents (`cavecrew-builder`, `cavecrew-investigator`,
`cavecrew-reviewer`, or any agent from the Caveman or Ponytail plugins); route only to named
harness agents. Caveman and Ponytail are used only as skills, never as agents.

Conditional skills: `find-docs`, `context-compact`, `skill-registry`, `grilling`, the tracker skills (`github-issue`, `github-pr`, `linear-issue`, `release-notes`), and `architecture-standards` (for `sdd-propose`, `sdd-explore` and orchestrator architecture grilling rounds)
are injected only for the roles and tasks listed in the registry. Judgment-day belongs only
to the orchestrator, only on explicit user request, never the judges. Runtime plugin activation is separate from this
delegation policy.

<br>

## Explorer

`explorer` (`sub-agents/general/explorer.md`) is a read-only agent (haiku, effort max; tools Read/Glob/Grep/Bash, codegraph, engram-read; Bash limited by the guard to read-only fs and git read commands). The orchestrator delegates reading to it when a task needs 4+ files or one very large file. It returns only what is needed, with `path:line` evidence. It is distinct from `sdd-explore`, which belongs to the SDD flow and writes `explore.md`.

<br>

## Enforcement of permissions (AUTH gates)

Claude Code has no per-agent command allow-list built into agent frontmatter beyond `tools`/`disallowedTools`. The gap is closed with `PreToolUse` hooks registered in `settings.json`.

`/home/andrex/.claude/hooks/infra-agent-bash-guard.py` is the reference implementation of this pattern. It intercepts `Bash` calls, keyed on `agent_type`. SDD agents are limited to documented `openspec` and read-only Git commands; prompt scope limits each artifact writer to its own file. Reviewers and judges can run tests, linters, read-only Git, and read-only fs commands without gaining open shell access.

Each agent's allow-list is composed from named roles (plain lists in the guard): `ROLE_READ_FS` (`ls`, `tree`, `wc`, `du`, `cat`, `head`, `tail`, `grep`, `rg`), `ROLE_GIT_READ`, `ROLE_GH_READ`, `ROLE_VALIDATE`, `ROLE_LOGS`, and the `ROLE_OPENSPEC_*` groups. `explorer` = fs + git read + openspec read; `sdd-explore` = openspec read + git read + fs read; `debugger` = validate + git/gh read + fs read + logs; `code-reviewer` = validate + git/gh read + fs read; `judge-a`, `judge-b`, `sdd-verify` = validate + git read + fs read (+ openspec verify for `sdd-verify`). `sdd-explore`, `sdd-spec` and `specter-ops` may also run recursive `grep` confined to paths under the specter root (`~/dev/specter` unless `specter_root` is saved in the TUI state). `rg --pre`/`--pre-glob` (arbitrary program execution) is denied for every guarded agent, as are `tree` write options (`--output`, `-o`, `-R`) and git `--output`, `--ext-diff`, `--textconv`, plus secret files (`.env*` except `.env.example`/`.sample`/`.template`, `*.pem`, `*.key`, `.ssh/`, `.aws/`, ...), recursive `grep`, and `rg` with `--hidden`/`--no-ignore*`/`-u`/`-.`.

Commit-creating and staging git is denied for every agent except git-ops; push is denied for all but git-ops, and only when the user asked; force push, remote branch delete, `reset --hard` and `clean -f` prompt through native `permissions.ask`. Worktree mutations (`add`, `remove`, `prune`, `move`, `lock`, `unlock`, `repair`) are denied for all but git-ops; worktree remove/prune and local branch delete (`git branch -d|-D`) are free for git-ops only (denied to other named agents), and `git restore` / `git checkout -- <path>` (also `git checkout .`, tree-ish plus path, and forced `git checkout|switch -f`, `--ours|--theirs`) ask for writer agents outside the RULES allow-list; RULES (read-only) agents are denied (the main thread has no Bash), so run them only when the user gave specific authorization for them in the current session; the hook denies `git restore` and `git checkout -- <path>` to git-ops; `git worktree list` stays read-only. The hook returns `ask` for file deletion (`rm`, `rmdir`, `unlink`, `shred`, `find -delete`, `find -exec rm`) for every agent, except plain `rm`, `rmdir` or `unlink` inside the safe set (Claude scratchpad, cache directories, untracked top-level build directories), which run free; it also returns `ask` for `git stash` (except `list` and `show`) and `git clean` without dry-run, and for risky git in `git -C <absolute path>` form (force/delete/mirror/prune push including abbreviated flags such as `--forc`, `reset --hard`, non-dry-run `git clean`, `stash` other than `list` and `show`) that native rules cannot match; deny still wins. Any agent may use `git -C <absolute path>` for the git its role allows; a relative `-C` path is denied. For git-ops, chained or `env git` forms of local branch delete and worktree remove/prune ask; other odd forms are denied. Named non-git-ops agents are denied branch delete in any form, and a chained command gets its strictest verdict. Read-only agents may not discard at all. The Ask column lists commands for which the hook itself returns ask (the user is prompted; settings `permissions.ask` prompts the same way).

| Agent | Allow | Ask | Deny |
|---|---|---|---|
| explorer | `ls`, `tree`, `wc`, `du`, `cat`, `head`, `tail`, `grep`, `rg` (ROLE_READ_FS); read-only git (ROLE_GIT_READ); ROLE_OPENSPEC_READ | none | `rg --pre`/`--pre-glob`, `tree` write options, secret-file reads, recursive `grep`, `rg` with `--hidden`/`--no-ignore*`/`-u`/`-.`, other shell commands |
| aws | `aws logs describe-*`, `aws dynamodb` `describe-*`/`list-*`/`get-item`/`query`/`scan`, `aws lambda get-*`/`list-*`, `aws ecs describe-*`/`list-*`, `aws ec2 describe-*`, read-only git (ROLE_GIT_READ) | none | other shell commands (allow-list fallthrough) |
| specter-ops | ROLE_OPENSPEC_READ plus `openspec store setup`/`register`/`unregister` (paths confined to the specter root, `--path` included), read-only Git, read-only fs commands (ROLE_READ_FS), recursive `grep` confined to the specter root (`~/dev/specter` unless `specter_root` is saved in the TUI state); native `Read`/`Edit`/`Write` for `repos.yaml`, store `references:`, READMEs, local pointers and `.engram/config.json` | none | all other shell commands (no commits; `openspec new`/`archive` denied) |
| codegraph-ops | `codegraph status/query/explore/files/node/callers/callees/impact/affected`, `codegraph unlock/init/sync/index`, `codegraph-health*`, read-only git (ROLE_GIT_READ) | `codegraph uninit*` | other shell commands (allow-list fallthrough) |
| debugger | Same test/lint/build commands as code-reviewer; read-only Git; read-only `gh` (`run view`/`list`, `pr view`/`diff`/`checks`/`list`, `issue view`, `workflow view`); ROLE_READ_FS (`ls`, `tree`, `wc`, `du`, `cat`, `head`, `tail`, `grep`, `rg`), `zcat`, `gzip -cd`, `journalctl`, `docker logs`, `kubectl logs` | none | package install/update/sync/add/remove/publish, running arbitrary scripts directly (project code runs only through test/lint/build targets), shell chaining, other shell commands |
| engram-ops | `engram --help`, `engram help`, `engram context/search/stats/projects list/projects alias resolve/doctor/timeline/export`, `engram save ... --project <name>` (cross-project move, or creating a user-named new project on orchestrator delegation), soft `engram delete`; native `Read` | `engram projects prune*`, `engram delete *--hard*` (only on an explicit user request for that hard delete) | all unrelated shell commands |
| code-reviewer | Scoped Node (incl. Vitest/Jest/`node --test`), QML (`qmllint` and the `qml6`/`qmlscene`/`qmltestrunner` runners), Python, Java/Kotlin, Go, Rust, .NET, Ruby, PHP, Terraform/Terragrunt (`fmt -check`/`validate`/`tflint`/`hcl validate`), and `make` test/lint/check/format-check/typecheck/compile/build commands; read-only Git; read-only `gh` (`pr view`/`diff`/`checks`/`list`, `run view`/`list`, `issue view`, `workflow view`); ROLE_READ_FS | none | package install/update/sync/add/remove/publish, running arbitrary scripts directly (project code runs only through test/lint/build targets), shell chaining, `git grep`, secret-file reads, recursive `grep`, other shell commands |
| judge-a, judge-b | Same test/lint, read-only Git and ROLE_READ_FS commands as `code-reviewer` (no `gh`) | none | other shell commands (allow-list fallthrough) |
| sdd-explore | ROLE_OPENSPEC_READ (`openspec list`/`show`/`status`/`validate`/`instructions`/`context`/`doctor`/`store list`) with `--store <store-id>`, read-only Git, read-only fs commands (ROLE_READ_FS), recursive `grep` confined to the specter root; native `Write`/`Edit` for prompt-scoped `explore.md` | none | all other shell commands, including `openspec store setup|register|unregister|remove`, `init`, `update`, `workset` |
| sdd-propose, sdd-design, sdd-tasks | ROLE_OPENSPEC_READ plus `openspec new` with `--store <store-id>`, read-only Git | none | all other shell commands |
| sdd-spec | ROLE_OPENSPEC_READ plus `openspec new` with `--store <store-id>`, read-only Git, `grep *` (recursive grep confined to the specter root) | none | all other shell commands |
| sdd-verify | ROLE_OPENSPEC_READ with `--store <store-id>`, reviewer test/lint, read-only Git, ROLE_READ_FS; native `Write`/`Edit` for prompt-scoped `verify-report.md` | none | all other shell commands |
| sdd-archive | ROLE_OPENSPEC_READ plus `openspec archive` with `--store <store-id>`, read-only Git, read-only fs commands (ROLE_READ_FS); native `Write`/`Edit` for `archive-report.md` | none | all other shell commands |

Runner globs execute project code (same trust as `npm test`); terragrunt `hcl validate` also evaluates `run_cmd()` in configs.
`git -C <abs>` reads in another repo run that repo's config (`core.fsmonitor`, `core.pager`), so only point agents at trusted repos.

Any command not matched by `allow` or `ask` falls through to `deny`. Any `agent_type` not in the `RULES` dict (the main thread and git-ops included) skips the allow-list, but still gets the git rules: staging and worktree mutations denied except for git-ops, push denied except for git-ops in plain or absolute `-C` form (force push goes to native ask or the hook's ask), plain `reset --hard` and `clean -f` go to native `permissions.ask`, while `stash` (except `list` and `show`) and non-dry-run `clean` are asked by the hook in plain and absolute `-C` form (denied in odd forms), worktree remove/prune and local branch delete are free for git-ops as the whole plain command and denied to other named agents, `git restore` and `git checkout -- <path>` ask for writer agents outside `RULES` and are denied to git-ops and read-only roles (all only with specific user authorization), and git-ops may not run `rebase -i`.

This is the pattern to reuse if another agent needs a Bash restriction in the future — for example, `test-writer` arguably should not touch production code paths. Today that boundary is prompt discipline only (documented in `test-writer`'s own instructions); no hook enforces it. This is a known gap, not yet addressed.

### `debugger` investigate-only policy

`debugger` reads logs, investigates, and reports root cause, evidence, proposed fix, validation plan, and residual risk. It never edits; the fix goes to `quick-builder` (low complexity), `builder`, or the TDD lane, and proceeds without asking only if the proposed fix is an exact change per invariant 1 of `CLAUDE.md` (no open choices); otherwise the user decides first. It also covers large log reading. Existing destructive-command confirmation and the git staging and push denial still apply.

<br>

## Circuit breaker

`tech-orchestrator.md`, "Validation and close" section: if `code-reviewer` reports the same BLOCKER on the same finding/file 3 times in a row, the orchestrator stops the reviewer-implementer cycle and escalates to the human. Total cap: 3 fix rounds per phase/batch, then escalate if BLOCKERs remain. A round is one reviewer pass plus one fix delegation; needed WARNING rounds count toward the same cap of 3; a final verification reviewer pass after the last fix does not count. At the cap, unfixed needed WARNINGs of kind failing build/test, security, data loss, or spec-scenario violation stop and escalate; other unfixed WARNINGs go to the final report with reasons and the run continues.
