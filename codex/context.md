## Project guidance in Codex

Read applicable project instructions from the checkout root down to the scope and
respect more specific instructions for affected paths. Use `AGENTS.override.md`
in place of `AGENTS.md` in the same folder. Use compatible guidance from
`CLAUDE.md` for existing projects. Explicitly read `AGENTS.local.md` and
`CLAUDE.local.md` along that path in the primary checkout, the first entry of
`git worktree list --porcelain`. Also consult uncommitted setup guidance there.
Shared instructions take precedence over private notes. Keep private notes out of
commits and use the mission worktree for all implementation and test inputs.
