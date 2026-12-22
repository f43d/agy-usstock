---
name: resume
description: Start or resume a session on this project — read project context files in order and summarize in 10 lines or fewer.
---

# resume

Read these files in this exact order, then reply with a **10-line-or-fewer** summary of current project state before making any edits:

1. `AGENTS.md`
2. `docs/HANDOFF.md`
3. `docs/DECISIONS.md`
4. `docs/OPERATIONS.md`
5. `git log --oneline -20`
6. `docs/sessions/` (the most recent file)

End the summary with the single most important open item from `docs/HANDOFF.md`.
Do not run mutating scripts or modify files yet — report state and wait for direction.
