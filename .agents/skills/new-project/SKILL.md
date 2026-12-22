---
name: new-project
description: Orchestrate a new project setup and Proxmox VE (PVE) LXC/VM deployment from Antigravity.
---

# new-project

Read and follow **`NEW-PROJECT-PROMPT.md`** in this repository (next to `AGENTS.md`). If it is not in the current workspace, fetch it from `f43d/antigravity-scaffold` first:

```bash
git clone --depth 1 git@github-antigravity-scaffold:f43d/antigravity-scaffold.git /tmp/antigravity-scaffold
```

(or `curl -fsSL https://raw.githubusercontent.com/f43d/antigravity-scaffold/main/NEW-PROJECT-PROMPT.md` if public).

Follow every stage in `NEW-PROJECT-PROMPT.md` in order (gather requirements with full MCQ options + recommended reason → assess PVE target → research skills/MCPs → generate per-repo SSH deploy key → present full plan → **stop and wait for human approval** before writing project code).
When scaffolding the target workspace, instantiate `AGENTS.md` from `templates/agents/`, not the scaffold's self-maintenance `AGENTS.md`.
