---
name: bootstrap
description: Initialize or refresh root AGENTS.md and shared scaffold files from the matching starter template in templates/agents/.
---

# bootstrap

1. Inspect the workspace (`README.md`, `pyproject.toml`, `requirements*.txt`, `package.json`, `docker-compose.yml`, entry points, source layout, existing docs) to determine the stack.
2. Pick the closest starter template from `templates/agents/`:
   - `AGENTS.fullstack-docker.md` (FastAPI + React + Docker Compose)
   - `AGENTS.python.md`
   - `AGENTS.typescript-web.md`
   - `AGENTS.data-scripts.md`
   - `AGENTS.generic.md`
3. Prepare root `AGENTS.md` from that template with concrete stack details and canonical build/test/deploy commands.
4. Prepare `SCAFFOLD-VERSION` (`upstream=f43d/antigravity-scaffold`, `version`/`ref` from the scaffold marker, chosen `template`, and today's date) plus `scripts/sync_scaffold.py`, `scripts/end-of-day.py`, `scripts/check_rules_sync.py`, and `.agents/`.
5. Show the proposed `AGENTS.md` diff and wait for user approval before overwriting an existing `AGENTS.md`.
