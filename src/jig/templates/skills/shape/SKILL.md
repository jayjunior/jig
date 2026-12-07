---
name: shape
description: Turn a raw idea in jig_lab/scratch.md into a lightweight project setup (principles.md, plan.md, justfile commands, and recommended skill packs). Use when starting a new project.
---

# Shape a New Project

1. **Read context:** Check `jig_lab/scratch.md` and `.agents/principles.md`.
2. **Clarify the essentials (3–5 short questions max):**
   - Problem & target outcome
   - Non-goals and key constraints (stack, deployment, security/perf needs)
   - First milestone or riskiest unknown (candidate for a `/spike`)
3. **Write starter artifacts (ask user to confirm before finalizing `.agents/principles.md`):**
   - Fill `.agents/principles.md` (Purpose, Principles, Non-Goals, Constraints & Taste).
   - Write a lean initial `jig_lab/plan.md` (Now / Next / Later).
   - Fill `justfile` (`check`, `test`, `fmt`, `dev`, `setup`) for the chosen stack, keeping unused recipes as safe stubs.
4. **Plan review:** Delegate a quick sanity check of `jig_lab/plan.md` against `.agents/principles.md` to the `reviewer` subagent.
5. **Suggest packs & deterministic upgrades (opt-in only):**
   - Recommend relevant `jig` packs (`jig update --pack web,security`) if appropriate.
   - Briefly mention lightweight deterministic tools worth wiring into `justfile` for the chosen stack (linter, typechecker, test runner) without installing heavy tools unprompted.
