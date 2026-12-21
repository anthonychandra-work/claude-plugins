## Invocation and permissions

Run only on an explicit `$mission-loop-start` request. Read the optional slug and
any direction for a blocked mission from the text after the skill name. With no
arguments, follow the selection rules below. A slug is a single kebab-case name,
never a path. Respect the user's limits and Codex permissions throughout. Treat
missing authorization or unavailable tools as operational blockers, separate from
product failures. Preserve the last committed step and explain how to resume.

Confirm that any dirty work belongs to an interrupted mission step before stashing.
Preserve unrelated edits. Remove an untracked original intent only after verifying
that its bytes still match the committed copy and the user authorized the move.
At close, check for an existing pull request from this branch into its recorded base
before creating one. A base push must stop at the recorded base commit. If publishing
is outside the authorized scope, leave the commits local and report what remains.

Before scaffolding, report readiness in place of any milestone or attempt that
does not exist yet. Apply these permission and preservation rules to every step
below, including recovery and close.
