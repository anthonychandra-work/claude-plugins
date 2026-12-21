## Which file

Start in the session folder. Check that folder and its ancestors up to the checkout root
for `AGENTS.md`, `AGENTS.override.md`, `CLAUDE.md`, and local mission notes
(`AGENTS.local.md` and `CLAUDE.local.md`). Respect an override in place of the
same folder's AGENTS.md. Preserve every existing file by default.

- Update an `AGENTS.md` or `AGENTS.local.md` in the session folder that begins with
  `<!-- mission-loop:setup -->`. If both exist, update the private one.
- With no instructions, propose `AGENTS.md` in the session folder.
- Otherwise propose `AGENTS.local.md` in that folder and include only missing guidance.
  Mission Loop reads this file explicitly. If it exists without the marker or is tracked,
  ask where to put the notes before writing. Never replace a project's override file.
- If the user explicitly chooses to extend an existing project file, add only missing
  sections and preserve its existing lines and ownership. Never add the marker to it.

Tell the user which file you propose and why before exploring. Creating `AGENTS.md`
below the root creates a Codex mission scope. Private notes create no scope.
For private notes, verify the path is untracked. If Git already ignores the file,
leave the rules alone. Otherwise add a repository-relative rule to the Git common
directory's `info/exclude` only after draft acceptance. Preserve existing rules.
Confirm the file will be ignored before writing private content.
