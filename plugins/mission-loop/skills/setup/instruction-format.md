<!-- mission-loop:setup -->
# <the file's own name>

<In a CLAUDE.local.md, this line first: The project's own instruction files win wherever this file
and they differ.>

## Project context

<What this repository is, how it is laid out, and where its knowledge is kept. One paragraph.>

## Working conventions

- <How work enters: as a mission, as a ticket, as a small change built directly.>
- <Where work happens: which branch it is cut from, how branches are named.>
- <How work lands: who reviews, who merges, how commits and pull requests are written.>
- <What is recorded after a change, and where.>

## Skills

| Session purpose | Load | Produces |
| --------------- | ---- | -------- |
| <what the session is for> | <the skill or agent> | <what it leaves behind> |

## Knowledge map

| Question | Where | Notes |
| -------- | ----- | ----- |
| <a question someone working here asks> | <the folder or file that answers it> | <what to know before trusting it> |

## Commands

<The one command that makes a fresh checkout or worktree runnable.>

| Task | Command |
| ---- | ------- |
| Tests | `<command>` |
| Type check | `<command>` |
| Lint | `<command>` |
| Build | `<command>` |

## Gates

Every milestone: <the static checks quick enough to run each time, such as the type check and the
lint.>

Full check (standalone mission or wave closer): <each required suite, build and other gate,
its command and the output or report that confirms it completed.>

How a full-gate failure is judged:

- <Which failures count against a mission: what the baseline is and how it is measured.>
- <What to do with a test that fails only some of the time.>

## Things Claude gets wrong

- (add entries here as they happen: when the same mistake lands twice, it goes in this file)
