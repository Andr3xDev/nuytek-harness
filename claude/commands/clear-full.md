---
description: Run clear-comments, clear-tests, clear-dead and clear-structure for one scope; one combined report, apply only after OK
---

Activate CLEAR-FULL MODE for: $ARGUMENTS

1. Read these commands from `~/.claude/commands/<name>.md`: `clear-comments`, `clear-tests`, `clear-dead`, `clear-structure`.
2. Resolve ONE scope up front: `$ARGUMENTS`, else the default-scope rules shared by the clear-* commands. If still unclear, ask the user once before running anything.
3. Run each command's report step with that same explicit scope, so none re-asks or diverges (read-only, may run in parallel). Do not apply anything yet.
4. Present ONE combined report grouped by command.
5. Apply nothing until the user gives OK. The OK may be partial: apply only the approved items, per each command's own apply rules. A general OK covers clear-comments items and confirmed clear-dead items. Test removals always need explicit approval per removal, even under a general OK.