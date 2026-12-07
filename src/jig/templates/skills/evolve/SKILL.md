---
name: evolve
description: Periodically refine the repo's agent setup—propose new repo-local skills, deterministic tool upgrades, or AGENTS.md trims, and prune stale rules. Run every few features.
---

# Evolve Repo Setup

1. **Audit current setup:**
    - Read `AGENTS.md`, `.agents/principles.md`, `.agents/jig_manifest.json`, `justfile`, and recent notes in `jig_lab/decisions.md` and `jig_lab/experiments/`.
    - Check context budget: `AGENTS.md` should stay under 150 lines; remove redundant or contradictory instructions.
2. **Identify patterns (rule of two: only add after seeing the same friction twice):**
    - Repeated manual instructions → propose a focused repo-local skill in `.agents/skills/<name>/SKILL.md` (untracked by `jig_manifest.json`, so `jig update` preserves it).
    - Repeated agent mistakes that a tool can catch → propose wiring a lightweight deterministic check into `justfile` (linter, typecheck, property/e2e test, secret scanner).
    - Briefly mention lightweight deterministic tools worth wiring into `justfile` for the chosen stack (linter, typechecker, test runner,end to end testing , building , sanitizing , etc.. ) install tools accepted by the user and extend the just file ,register new tools to the already present categories (`check`, `test`, `fmt`, `dev`, `setup`). avoid installing heavy tools unprompted.
    - New project needs (e.g., added a web UI or auth layer) → suggest subscribing to a `jig` pack via `jig update --pack ...`.
3. **Prune as often as you add:**
    - Propose deleting unused skills, dead `justfile` recipes, or obsolete rules.
4. **Confirm before editing:**
    - Present a concise diff/proposal of additions and removals; apply only what the user approves.
