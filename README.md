# claude-plugins

Mission Loop for [Claude Code](https://claude.com/claude-code) and Codex. Both clients use the same
intents, branches, worktrees and committed evidence. Run only one session per mission.

## Install for Codex

From the repository root, run the installer with Python 3.9 or later.

```sh
python3 codex/install.py install
python3 codex/install.py check
```

Start a fresh Codex session in a Git project and try `$mission-loop-status`. The installer
copies four skills into `~/.agents/skills` and four custom agents into `$CODEX_HOME/agents`
(default `~/.codex/agents`). It records installed file hashes in `$CODEX_HOME/mission-loop.json`.
You can switch branches or move the checkout after installation. Run the installer again to
update, or run `python3 codex/install.py uninstall` to remove the installed files. Local edits
and conflicting files stop the installer before it writes.

## Install for Claude Code

```shell
/plugin marketplace add anthonychandra-work/claude-plugins
/plugin install mission-loop@ac
```

## mission-loop

Takes a piece of work from a written intent to one pull request without stopping to ask. You
decide everything in a conversation that ends in an intent; the run then writes a spec, and plans,
builds and validates each milestone in turn.

It works in any git project. It reads the project's own instructions for how to test, lint, build
and commit, and carries no knowledge of any stack.

### Commands

| Action | Codex | Claude Code |
| --- | --- | --- |
| Prepare project instructions | `$mission-loop-setup` | `/mission-loop:setup` |
| Draft or revise an intent | `$mission-loop-intent [slug]` | `/mission-loop:intent [slug]` |
| Start or resume | `$mission-loop-start [slug] [direction]` | `/mission-loop:start [slug] [direction]` |
| Check progress | `$mission-loop-status` | `/mission-loop:status` |

For example, use `$mission-loop-intent csv-export`, review the draft and explicitly mark it
ready. Then use `$mission-loop-start csv-export`. Start requires explicit invocation.
On a blocked mission, add your direction after the slug. Both clients follow the workflow below.

`/mission-loop:intent` turns a conversation into an intent with five sections: goals, decisions,
scope, milestones and boundaries. Once the drafts are written, a reader that knows nothing of the
conversation goes through each one as a run would, and you are asked about every gap it finds,
the critical ones first. An intent starts as a draft, and you mark it ready. That is the only
approval a mission gets.

`/mission-loop:start [slug]` runs a mission, or resumes one. With no slug it takes the single
mission that is ready or unfinished; with more than one it lists them and stops. It refuses an
intent that is not ready or is missing a section.

`/mission-loop:status` reports every mission's state, milestone and attempt, and what is waiting on
you. It changes nothing.

`/mission-loop:setup` writes the project's instruction file in seven sections: project context,
working conventions, skills, knowledge map, commands, gates, and recurring mistakes. It
reads the project, drafts what it finds, asks for the rest, and shows the draft before writing.

### Setting a project up

A run reads the project's instruction file for how to prepare a checkout, which gates to run and
how to write commits and pull requests. `/mission-loop:setup` records the fast checks for each
milestone, the full gates for a standalone mission or wave, and how to judge failures. It also
records how to confirm that each required suite and build actually completed.

**Codex** proposes `AGENTS.md` in a project with no instructions. With existing guidance,
it proposes private `AGENTS.local.md` notes and excludes them locally after you accept the draft.
Mission Loop reads private notes explicitly from the primary checkout, even when the worktree
omits them. It also checks for existing `CLAUDE.md` and `CLAUDE.local.md` guidance.

**Claude Code** uses the following files.

- In a project with no instruction file, it writes `CLAUDE.md`.
- In a project that has a `CLAUDE.md` or an `AGENTS.md`, it leaves that file alone and writes
  `CLAUDE.local.md` beside it, holding only what the project's file does not say. Claude Code
  loads it in every session started in its folder or below, the agents of a run included. It is
  listed in the repository's local exclude file, so git never commits it and the project's
  `.gitignore` is untouched.

Where the two files differ, the project's file wins, and setup shows you each difference. Run it
again after the project's file changes.

### Several missions for one piece of work

When the work is too big for one mission, `/mission-loop:intent` offers to split it. Each mission
gets a wave: the missions of one wave run at the same time, each in its own session, and a wave
starts once the waves before it are merged. Missions expected to change the same files go in
different waves.

The slug carries the order, `<wave>-<number>-<name>`, so it shows in the mission folder, the
branch and every status line: `1-1-export-job`, `1-2-export-audit` and `1-3-export-check` first,
then `2-1-download-link` and `2-2-download-check`. Each intent is complete on its own, and you
mark each one ready yourself.

Every wave ends with a closing mission, the one whose name ends in `-check`. It starts once the
rest of its wave is merged and exercises every use case on that code, starting with those that
cross mission boundaries. Once they pass, it runs the project's full gates. The closing mission
fixes any faults it finds and repeats affected journeys. The other missions leave the full gates
to it, which keeps their own validation short.

### A mission for one part of a project

A nested `CLAUDE.md` defines a scope for both clients. Codex also recognizes `AGENTS.md` and
`AGENTS.override.md`. Private notes never create a scope. In a mixed project, use `CLAUDE.md`
at the same boundary for both clients to find the same missions. A session started in
`apps/shop/` or below it works on that scope. At the root, intent and start work on the
whole project, while status reports every scope.

| | whole project | scope folder `apps/shop` |
|---|---|---|
| mission folder | `docs/missions/<slug>/` | `apps/shop/docs/missions/<slug>/` |
| branch | `mission/<slug>` | `mission/apps/shop/<slug>` |
| worktree | `.worktrees/<slug>` | `.worktrees/apps/shop/<slug>` |

A scoped mission commits files under its scope folder and nowhere else. The validator checks that
on every milestone, and a file outside fails the milestone. Work that needs a change outside is a
mission of the whole project, started at the root.

### A run

1. **Scaffolding.** The mission gets one branch and one worktree, started from the latest local
   commit of the branch you have checked out: commits you have not pushed are in it, uncommitted
   changes are not. That branch is the mission's base branch, and stays so if you switch branches
   later. The spec lists the requirements, the tasks and the files for each milestone, every
   assumption made where the intent was silent, and every file shared with another unfinished
   mission.
2. **Research-and-planning.** One milestone at a time, a planner researches the code as it stands
   and writes the plan and the validation list. A milestone is planned only after the one before
   it has passed.
3. **Executing.** An executor builds the plan one task and one commit at a time. A separate
   validator, told nothing about the build, runs the validation list and writes the proof with the
   output of every check.

### How validation works

**Every milestone** gets an independent check after execution. The validator reads the approved
intent and checks the actual product against its outcomes, decisions and restrictions. It runs
changed tests and fast static checks and verifies boundaries. A planner's assumption cannot
add a reason to reject working code.

**The full check** runs at the end of the closing mission, or the last milestone of a standalone
mission. Only `/mission-loop:start` dispatches it, after the required outcomes pass. A fresh
validator runs each gate once on that candidate, verifies which suites completed and records
the results in the same proof. Changed inputs require fresh evidence.

| Verdict | Example for a purchase that must appear in history | Next step |
| --- | --- | --- |
| `pass` | The new order ID and item appear in history. | Advance when all required checks pass. |
| `fail` | History loads and the paid order is missing. | Cite the violated requirement and plan the fix. |
| `unproven` | History cannot be read. | Recover the missing evidence or correct the check. |

Both `fail` and `unproven` withhold approval and send the attempt back to planning. Each
counts once toward the three-attempt limit. After the third, the mission is blocked. Running
`/mission-loop:start <slug>` followed by your direction unblocks it.

When every milestone has passed, the branch is pushed once and one pull request is opened into the
base branch, listing the assumptions and the overlaps. You merge it. If the remote lacks the base
branch, or lacks the commit the mission started from, the run first pushes the base branch up to
that commit, never forced.

### What a mission leaves on disk

```
docs/missions/<slug>/
  intent.md          what is wanted; closed once the run starts
  spec.md            requirements, assumptions, tasks and files per milestone
  state.md           where the run is
  m1-<name>/
    plan.md          findings and the task checklist
    validation.md    the checks, written before the code
    proof.md         checked revision, group, verdict and evidence for each check
    issues.md        one entry per failed or unproven attempt, plus owner direction
```

All of it is committed on the mission's branch and arrives with the pull request. A scoped
mission's folder is under its scope folder.

### Resuming

A run keeps nothing in the session. A step counts as done when its file is committed, so a session
that crashes, stops or is lost resumes with the same command: it reads the committed files and
continues from the first step that is not done. Work left uncommitted by the lost session is
stashed and that step is redone.

### Running unattended

Both clients respect session permissions. A run needs access to its worktree and Git metadata.
Publishing needs permission to push and open a pull request. In Codex, enable subagents for
independent reviews. If a client cannot select named agents, the skills supply the same
role instructions to fresh general agents.

A scoped mission's worktree is outside the folder its session started in. A mode that accepts
edits in the session's working folders still asks there, so add `.worktrees/` as a working folder
of that session.

Run one session per mission. Two missions can run at once in two sessions; two sessions on the same
mission write over each other.

### Maintaining both clients

Edit the shared workflow, templates and role prompts under [plugins/mission-loop](plugins/mission-loop).
The [Codex installer](codex/install.py) adapts command names, project guidance and dispatch
using the Markdown files in [codex](codex). Keep the release version in
`plugins/mission-loop/.claude-plugin/plugin.json`. The installer reads it directly.

Run `python3 codex/test_install.py` with Python 3.11 or newer to test in a temporary home.
After changing shared instructions, review the generated skills and run `install` and `check`
again. If you change section headings used by the installer, update the corresponding
section boundaries in `codex/install.py` too.
