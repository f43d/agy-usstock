---
name: call-it-a-day
description: End-of-day routine — snapshot changes, draft session/DECISIONS/CHANGELOG updates for approval, then commit and push.
---

# call-it-a-day

Inherited from `f43d/antigravity-scaffold`. Run the end-of-day routine when the user says "call it a day", "wrap up", or invokes `/call-it-a-day`:

1. Run `python3 scripts/end-of-day.py --markdown` to snapshot what changed since the last session file.
2. Draft **three** updates (based on the actual diff, not boilerplate):
   - `docs/sessions/<today>.md` — what was done, why, open questions (append if same day).
   - `docs/DECISIONS.md` — append **only** if a real design/strategic decision was made.
   - `CHANGELOG.md` — append **only** if something user-visible changed.
   - *(Also refresh `docs/HANDOFF.md` if current project state or open items changed.)*
3. **Show all drafts to the user as a preview. Do not write anything to disk yet.**
4. Wait for explicit approval / edits / drops.
5. On approval: write the files, then `git add` them, commit as
   `docs(session): end-of-day YYYY-MM-DD — <summary>`, and push to the remote repository (via feature branch + PR or configured remote).
