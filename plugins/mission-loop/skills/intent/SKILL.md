---
name: intent
description: Use when the user wants to capture a feature, change, fix or any other piece of work as a mission intent, asks to write or revise an intent, or types /mission-loop:intent. Produces docs/missions/<slug>/intent.md, under the scope folder when the session started in one; it is the only input a mission run reads.
argument-hint: "[slug]"
---

# intent

Turn a conversation into `docs/missions/<slug>/intent.md`. A mission run builds from this file
alone and never stops to ask a question, so every decision the build needs has to be in it before
it is marked ready.

## Scope

A project can keep missions for one part of itself beside the missions of the whole. The folder
the session started in decides which kind this intent is.

Walk up from that folder, inside its checkout, to the nearest folder that holds an instruction
file, `CLAUDE.md`. At the checkout's root, or with none found below it, the intent is for a
mission of the whole project and every name in this skill is as written. Otherwise that folder is
the scope folder, written as its path from the root, and the mission is scoped. For the scope
folder `apps/shop` its folder is `apps/shop/docs/missions/<slug>/`, its branch
`mission/apps/shop/<slug>` and its worktree `.worktrees/apps/shop/<slug>`.

A scoped mission changes files under its scope folder and nowhere else. Say so in the intent's
Scope and Boundaries sections. When what the user wants needs a change outside the scope folder,
tell them it is a mission of the whole project, written in a session started at the root, and
write no intent here.

## Before the conversation

Read the project's own instructions, and as much of the project as your questions need. Ask the
user only what the project cannot tell you.

Look for the mission first: its folder, its branch, its worktree. If one exists, show the user
what it already holds before asking anything new.

Agree a slug: short, kebab-case, named after the outcome.

## The conversation

Let the user describe what they want in their own words. Then work out what is missing and ask for
all of it in one batch, each question with the answer you recommend, worded so that "yes" accepts
it. One question per message makes them hold the whole mission in their head for a dozen replies.

Test every milestone with one question: could an agent build this without asking anything? Each
question it would have to ask is a decision the intent is missing. Ask it now, because nobody
answers it later.

Ask the user about what the product does, shows and stores. Decide the technical points yourself,
write them under Decisions, and tell the user what you decided. When the user leaves any other
choice to you, do the same.

Write what is wanted and what constrains it. Leave the task list, the files and the choice of
tests to the run, which works them out against the code.

## More than one mission

Offer to split the work into several missions when the user says it is too big for one, or when
its milestones fall into parts that could be built at the same time. A user who arrives with a
split already agreed keeps it; write its intents as it stands, with the closing missions below.

Propose the split before writing anything: each mission's name, what it delivers, and its wave.
The missions of one wave run at the same time, each in its own session. A wave starts once every
mission of the waves before it is merged.

- Two missions expected to change the same files go in different waves.
- A slug carries its place: `<wave>-<number>-<name>`. Two waves of an export feature are
  `1-1-export-job`, `1-2-export-audit` and `1-3-export-check`, then `2-1-download-link` and
  `2-2-download-check`.
- A mission added later takes the next free number in its wave, or goes in a later wave. A slug
  whose mission has a branch is never renamed.

When the user agrees to the split, write one intent per mission, each `Status: draft`. Every
intent stands alone: a run reads one intent and nothing else, so each carries all five sections
and every decision its own build needs, and its Scope names the mission that takes the work it
leaves out. The user reads each one and marks it ready on its own.

### The closing mission

Every wave ends with one mission that confirms the wave's work against its goals. A split that
has none gets one: add it, and tell the user you did. Its name ends in `-check`, and it takes the
highest number in its wave.

- It starts once every other mission of its wave is merged, and builds on that merged code.
- Its Goals name each member slug and include every use case of the wave. Carry over the
  decisions and restrictions that determine whether those use cases work.
- Its milestones exercise those use cases from start to finish on the merged code. Put journeys
  that cross mission boundaries first. The full gates run after all journeys pass, as the final
  part of validation on the last milestone. Give them no separate milestone or build task.
- Its checks come from the use cases. It does not run each mission's own checks a second time.
- A fault it finds is fixed inside it, with the smallest change that brings the part back to its
  own intent, and each fix is listed in the pull request with the decision it restores. It adds
  no feature and sends nothing back to an earlier mission.

The other missions of the wave carry `Full check: <the closing mission's slug>`, and their runs
leave the project's full gates to it. The closing mission carries `Full check: this mission`.

## The file

Use `intent-template.md` beside this file. All five sections are required.

- **Full check** — the line under Status. `this mission` for a mission that stands alone and for a
  closing mission; the closing mission's slug for the others of a wave.
- **Goals** — who is better off and how, and what is true when the mission is done. Then its use
  cases: each thing a person can do once it is merged, one per line, written so someone could try
  it.
- **Decisions** — every choice already made, written as a fact, numbered.
- **Scope** — what the mission changes, and what it leaves alone.
- **Milestones** — in build order. Each has an outcome and a `Done when`. A milestone that cannot
  be checked until a later one is built is not a milestone; merge it or cut it differently.
- **Boundaries** — what the run must not touch or change.

`Done when` states what is true in the product once the milestone is built, in words someone
could see or measure. It names no test. "An export of a range holding three invoices downloads a
file with a header and three rows" is an outcome; "the export tests pass" names a test and tells
the run how to prove it. The run chooses the tests.

Where it matters, state the starting condition, action, observable result and any effect that
must persist or must never happen. Make sure each observable decision belongs to a milestone.
Keep implementation choices and test fixtures out of acceptance criteria unless explicitly
required.

A limit on how the work may be proved is a boundary: "nothing runs against customers' data". A
rule of proof that holds for every mission belongs in the project's instructions, where
`/mission-loop:setup` writes it, and not in an intent.

Write the file in the mission folder of the project's main working copy. Leave it uncommitted
unless the project's instructions say otherwise; the run carries it onto the mission branch.

## The gap pass

Run it once, after the last draft of the conversation is written and before you read anything
back. A draft changed afterwards is not read a second time.

1. **Readers.** Dispatch `mission-loop:reader` once for each draft, all in one message. Give each
   the project's root as an absolute path and its intent's path, and nothing else: no summary of
   the conversation, and no word on what you expect it to find. You wrote the draft with the
   conversation in your head, so you cannot see what the file leaves out. The reader has only the
   file, as the run will.
2. **Across the drafts.** With more than one draft, read them together yourself for what no single
   reader sees: two intents that decide the same thing differently, a decision one intent cites
   from another that is not there, a name or a file two missions of one wave both change, a use
   case no mission delivers, a closing mission whose list misses one.
3. **Sort.** Merge what came back and drop the repeats. Decide every `technical` gap yourself,
   and take the recommended answer for every `minor` one. The rest go to the user.
4. **Interview.** Ask the critical gaps first, one question each, with the answer you recommend,
   worded so that "yes" accepts it. A question that depends on one still open waits for the next
   round. Then show the normal gaps as one numbered list with their recommended answers: one
   "yes" accepts the list, and the user overrules any line by its number. Last, list what you
   decided for the technical and the minor gaps, so the user can overrule those too.
5. **Write.** Every answer becomes a decision in the intent it belongs to. An answer that changes
   a milestone or the scope changes them too.

## Status

Write `Status: draft`. After the gap pass, read the intent back to the user and correct what you
misread.

Change it to `Status: ready` only when the user says it is ready. That word is the only approval a
mission gets.

Once a run has started on an intent, the intent is closed. A change of mind after that is a new
intent.

## Stop and ask if

- You are about to mark an intent ready without the user saying so.
- You are about to write a milestone with no `Done when`, or one nobody could see or measure.
- You are about to leave a section empty because the user did not mention it.
- You are about to write a decision the user never made and did not leave to you.
- You are about to write a scoped intent with a milestone that needs a file outside the scope
  folder.
- You are about to write the intents of a split the user has not agreed to.
- You are about to read an intent back before its gap pass has run.
