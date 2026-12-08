# Project Agent Guide

Source of truth: **the code, the tests, and `.agents/principles.md`**. Files in `jig_lab/` are working notes—keep them light and update freely.

## Key Files

- `.agents/principles.md` — purpose, non-goals, constraints, and taste. Read before planning or reviewing.
- `justfile` — canonical project commands (`check`, `build`, `test`, `fmt`, `start`, `setup`). Run these instead of raw language commands.
- `jig_lab/scratch.md` — raw ideas and notes.
- `jig_lab/plan.md` — living roadmap, rewritten freely.
- `jig_lab/features/<slug>.md` — short feature briefs.
- `jig_lab/experiments/<slug>.md` — time-boxed spike notes.
- `jig_lab/decisions.md` — one line per decision, append-only.

## Workflows (Skills)

Use the skill in `.agents/skills/` matching the task:

- `/shape` — start a new project from an idea (`scratch.md` → `principles.md`, `plan.md`, `justfile`).
- `/adopt` — onboard an existing repo (detect stack, fill `justfile`, draft `principles.md`).
- `/spike` — time-boxed experiment on a branch; keep the note, discard throwaway code.
- `/feature` — brief → quick review → implement → `/verify` → `/review` → update `plan.md` & `decisions.md`.
- `/verify` — run deterministic checks (`just build`, `just check`, `just test`, `just start`) and verify behavior works.
- `/review` — delegate validation to the fresh-context `reviewer` subagent (`.agents/agents/reviewer.md`).
- `/evolve` — periodically add/prune skills, rules, and deterministic tooling.

## Rules

- Do not edit `.agents/principles.md` without explicit user approval.
- Before starting, verifying, or reviewing work, check installed skills in `.agents/skills/` and apply any relevant to the task.
- Keep diffs minimal and verify with real command output before claiming work is done.
- Prefer deterministic tools in `justfile` over prose rules whenever the project outgrows a prototype.
