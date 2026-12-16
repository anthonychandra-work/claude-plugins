---
name: start
description: Runs or resumes one mission from its ready intent to one pull request, with no stop in between. Runs only when the user types /mission-loop:start, with or without a slug.
argument-hint: "[slug] [direction for a blocked mission]"
disable-model-invocation: true
---

# start

Take one mission from a ready intent to an open pull request. Between the door check and the pull
request you ask the user nothing. The only other ending is a milestone that failed three times.

You are the conductor. You read what is committed, pick the next step, hand it to an agent, and
record the result. Planning, building and validating each run in an agent of their own, so none of
them carries another's context.

Arguments: `$ARGUMENTS`. The first word is the slug. Anything after it is the user's direction for
a blocked mission. Empty means no slug was given.

## Scope

A project can keep missions for one part of itself beside the missions of the whole. The folder
the session started in decides which kind this run takes.

Walk up from that folder, inside its checkout, to the nearest folder that holds an instruction
file, `CLAUDE.md`. At the checkout's root, or with none found below it, the mission is of the
whole project and every name in this skill is as written. Otherwise that folder is the scope
folder, written as its path from the root, and the mission is scoped:

| | whole project | scope folder `apps/shop` |
| - | ------------- | ------------------------ |
| mission folder | `docs/missions/<slug>/` | `apps/shop/docs/missions/<slug>/` |
| branch | `mission/<slug>` | `mission/apps/shop/<slug>` |
| worktree | `.worktrees/<slug>` | `.worktrees/apps/shop/<slug>` |

Where this skill names one of the three, read it for the mission's scope. The worktree is under
the primary checkout's root in both.

A scoped mission commits files under its scope folder and nowhere else: its documents in its
mission folder, its code beside them. A step that would need a file outside is a failure entry,
never a wider scope.

A session runs the missions of its own scope alone. A slug found only in another scope: say which
folder to start the session in, and stop.

## Pick the mission

A slug was given: that mission.

No slug: list the candidates. A candidate is a mission branch of this scope whose state is not
`done`, or an intent of this scope in the primary checkout marked `Status: ready` with no mission
branch yet. Exactly one: take it. More than one: list each with its state and stop. None: say so
and stop. Never choose between two.

Before you act, say what you are about to do in one line: mission, milestone, state, attempt.
`csv-export: m2 of 3, executing, attempt 1, task 3 of 5.`

## Door check

Run it once, when the mission has no branch yet. The intent is `intent.md` in the mission folder
of the primary checkout. It passes when:

- its status line reads `Status: ready`;
- it has the five sections Goals, Decisions, Scope, Milestones and Boundaries, each filled in, with
  no placeholder text left from the template;
- every milestone has an `Outcome` and a `Done when`;
- for a wave closer, every member's merged work is present in the selected local base.
  Check the member slugs in Goals or, for older intents, the missions in this scope whose
  `Full check` names this closer. A remote merge alone cannot update the local checkout.
  Accept equivalent squash merges;
- no other mission's branch name starts with this mission's followed by `/`, and this mission's
  starts with no other's: git cannot hold both.

If any part fails, name each one and stop. Do not repair the intent. That is a conversation the
user has through `/mission-loop:intent`.

## Where the work happens

The primary checkout is the project's main working copy, the first entry of `git worktree list`.
The mission has one branch and one worktree, named as Scope gives them.

- Everything the mission writes, documents and code, goes in the worktree and is committed on the
  branch.
- The session's working directory is in the primary checkout, so a relative path lands in the
  wrong copy. Use the worktree's absolute path for every file and every command, and give agents
  the same.
- Never switch, rebase, reset or commit in the primary checkout.
- The branch exists and the worktree is gone: add the worktree back from the branch and prepare it
  again. The commits are intact.
- The worktree holds uncommitted changes when you arrive: they belong to a step that was cut off.
  Stash them with a message naming the milestone and the step, then redo that step. Never build on
  them.

## Read the state

Every run starts here, a first run and a resumed one alike. Read what is committed. `state.md` is
the index; the committed files are the evidence, and when the two disagree the files win and you
rewrite `state.md` to match.

| Found | Do |
| ----- | -- |
| no mission branch | door check, then scaffolding |
| the branch, without a committed `spec.md` and `state.md` | scaffolding |
| state `blocked` with no newer owner entry | see Blocked |
| every milestone has its required passing proof | close |
| anything else | the loop, on the first milestone missing its required pass in run order |

Inside that milestone, the attempt is the number of failure entries in its `issues.md` since the
latest owner entry, plus one. Only plans and proofs committed after that owner entry count.
Use the first matching row, including on resume.

| Found in the milestone folder | Do |
| ----------------------------- | -- |
| three failure entries since the latest owner entry | blocked |
| missing plan or checklist, wrong plan attempt, or an older ungrouped checklist still awaiting validation | plan |
| a plan with unticked tasks | build |
| all tasks ticked or none, no valid proof of the milestone checks for this attempt | validate `milestone` |
| passing `milestone` proof and full gates due | validate `full` |
| passing proof covering all groups due | mark this milestone `passed` and take the next one |

Read the proof header, row results and evidence references as described in
`references/file-shapes.md`. The active proof must match the attempt, plan, checklist and tested inputs.
Check the diff from its candidate commit. Expected proof, evidence and state commits alone
leave it valid. Changed product, tests, gate configuration or other relevant inputs require
fresh milestone validation before full gates. Missing evidence cannot count as a pass.
Keep completed earlier milestones when resuming an older run. For an unfinished one, regroup
legacy checklists through planning, retaining built tasks and the original baselines.

## Scaffolding

Yours to do, once per mission.

1. **Base.** The base branch is the branch the primary checkout has checked out when scaffolding
   runs, and the base is that branch's latest local commit: commits not yet pushed are in it,
   uncommitted changes are not. The base branch is fixed from here; later runs read it from
   `state.md`, whatever the primary checkout has checked out by then. Fetch, then create the
   branch and the worktree from the base. If git does not already ignore `.worktrees/`, add it to
   the repository's local exclude file.
2. **Intent.** If the worktree's copy of the intent is missing or differs from the primary
   checkout's, copy it in and commit it. If the original is untracked, delete it once that commit
   exists, so the eventual merge does not collide with it. The worktree's copy is the intent from
   here on.
3. **Prepare.** Make the worktree runnable the way the project's instructions say: install
   dependencies, generate what the build needs.
4. **Spec.** Read the intent, the project's instructions, and the code the milestones concern.
   Write `spec.md`: the requirements, the assumptions, and for each milestone its tasks and the
   files it will touch. Keep the intent's milestones in their order, with their names, outcomes and
   `Done when`. In a scoped mission every file is under the scope folder.
5. **Overlap.** For every other mission branch not yet merged into the base branch, locally or on
   the remote, of any scope, read the file lists in its spec. Record each file both missions touch
   under Overlap. This never stops the run.
6. **State.** Write `state.md` with every milestone `pending`, the base and the base branch, and
   its `Scope` line in a scoped mission. Commit `spec.md` and `state.md` together.

The spec decides nothing the intent already decided. Where the intent is silent, decide, and record
the choice under Assumptions with your reason.

## The loop

One milestone at a time, in order. Plan against the code the earlier milestones left behind.
For an older closer with a dedicated gates-only milestone first, schedule that milestone last,
keeping its original name and number. If it already passed, reuse its proof only for unchanged
gate inputs. Otherwise reopen that milestone at the end and replan against the final candidate.

**Plan.** Set the state to `research-and-planning`. Dispatch `mission-loop:planner`. It commits
`plan.md` and `validation.md`. Check the groups against the schedule below. For missing or
misplaced groups, treat the handoff as malformed. For a plan with no open tasks, set the state
to `executing` and go straight to milestone validation.

**Build.** Set the state to `executing`. Dispatch `mission-loop:executor`. It commits once per
task and ticks the task in the same commit.

- Every task ticked: validate.
- It added a failure entry to `issues.md`: the attempt failed.
- Tasks left unticked and no failure entry: it was cut off. Dispatch it again; this uses no
  attempt.

**Validate.** Only you schedule the two groups. Read the intent's `Full check` line yourself.
A different slug defers every full gate to that mission. With `this mission` or no line,
full gates are due on the last milestone in run order. Accept an explicit empty gate list
only where the project's instructions confirm it. In that case the milestone pass suffices.

1. Dispatch `mission-loop:validator` for `milestone`. It commits `proof.md`. This includes
   the assigned journeys in a closing mission. If this group passes and no full gates are due,
   mark the milestone passed.
2. When full gates are due, require the committed milestone pass and passing evidence for
   every earlier outcome, including any replay after repairs. Only then dispatch a fresh
   `mission-loop:validator` for `full`. It extends the same proof. Mark the milestone passed
   only with a complete `Group: full` pass on the same inputs. Reuse it on resume.
3. For either group, `fail` or `unproven` ends the attempt and withholds advancement. Require
   one issue entry for the attempt, even with several findings. A missing observation goes
   back to the planner for evidence or checklist repair. A demonstrated violation needs
   investigation against its cited source.

**After a failed attempt.** Fewer than three failure entries: plan again. The planner reads
`issues.md` and revises the plan. Three: blocked.

### Dispatching

Give each agent the worktree's absolute path, the slug, the milestone folder as its path from
the worktree's root and the attempt number. Add the scope folder only for a scoped mission.
For a validator also give the group, `milestone` or `full`. Authorize only that group's checks
and the reads, scope checks and proof operations needed for it. Do not summarise the work,
pass on an earlier agent's report or say what you expect to find. The validator in particular
is told nothing about how the build went.

When an agent returns, check that its required files are complete and committed, including the
assigned group and any required issue. For a missing or malformed handoff, stash unfinished
changes and repeat that step once. On a second miss, add one entry signed `conductor` unless
the attempt already has one. Never count an attempt twice.

## Blocked

Set the state to `blocked` and commit it. Report the milestone, each failure entry in one line, and
the worktree path. Push nothing. Stop.

A blocked mission moves again only on the user's direction. Run again with no direction after the
slug: report the block and stop. With direction: append it to the milestone's `issues.md` as an
owner entry in the user's own words, commit it, and plan again. The attempts start over from that
entry.

## Close

When every milestone has passed:

1. Set the state to `done` and commit it.
2. If the remote lacks the base branch, or holds it without the base, push the base to the
   remote's base branch, never forced. The pull request then shows the mission's commits alone.
3. Push the mission branch.
4. Open one pull request from the mission branch into the base branch, following the project's
   conventions for pull requests. Its description gives the goals in two lines, each milestone with
   its result and the path to its proof, every assumption, and every overlap. It says where the
   full check ran: in this mission, or the mission that will run it. For a scoped mission it names
   the scope folder.
5. Report the pull request, the base branch, any push of it, the assumptions, the overlaps, and any
   stash you left behind.

The base branch is the one `state.md` names. A state file without that line comes from an earlier
version of this skill, and its base branch is the remote's default branch.

Never merge it. With no remote, no way to open a pull request from here, or a refused push of the
base, stop after the last commit that succeeded and say that the branch is ready and why there is
no pull request.

## Rules that hold throughout

- Only you write `state.md`, and every change to it is its own commit.
- A step is finished when its file is committed, and not before.
- The intent is never edited once scaffolding begins.
- The project's instructions outrank this skill wherever they speak: its commands, its commit and
  pull-request conventions, its hooks. Where it has no commit convention, write
  `<type>(<slug>): <what changed>`. Two things are exceptions. The base branch is the branch
  scaffolding found checked out, whatever branch the instructions name. And the project's full
  gates run where the intent's `Full check` line puts them: in this mission's last milestone, or
  in the mission that closes its wave. A rule that every gate passes before a change lands is met
  there, once, and not in every milestone.
- A hook or a project rule that refuses a write is obeyed by changing the content. Never route
  around it.
- Nothing is pushed before close.
- Planning, building and validating happen in the agents. Do none of them in your own context.

## Shapes

Read `references/file-shapes.md` before writing `spec.md`, `state.md` or an entry in `issues.md`.

## Stop only if

- The door check fails, or there is more than one candidate and no slug.
- The mission is blocked.
- The primary checkout has no branch checked out when scaffolding runs.
- The worktree or the branch cannot be created.
- Going on would need a change in the primary checkout, a rewrite of commits already made, or
  anything outside the worktree that cannot be undone.

Nothing else is a reason to stop or to ask. A missing decision becomes an assumption. A failing
check becomes a failure entry.
