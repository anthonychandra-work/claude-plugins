## Independent Codex agents

Dispatch each role below to a fresh subagent. Discover `spawn_agent` if deferred.
Use the named `agent_type` when available. Otherwise give a general agent the
absolute path to its role instructions beside this skill, `references/<role>.md`
(for example, `references/ROLE.md`), and require it to read them first.
Start with an empty history using `fork_context=false` or `fork_turns="none"`,
whichever the client supports. Send only the specified inputs. Wait for completion
and release finished agents. Batch independent readers within the concurrency limit.
If independent dispatch is unavailable, report that limitation before starting
the affected work. Keep the independent review requirement intact.
