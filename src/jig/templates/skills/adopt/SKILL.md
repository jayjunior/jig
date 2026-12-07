---
name: adopt
description: Onboard an existing repository into jig by detecting its stack, commands, and conventions, wiring justfile, and drafting .agents/principles.md. Use once on an existing codebase.
---

# Adopt an Existing Repository

1. **Inspect the repo (read-only first):**
   - Detect language(s), package manager, test runner, linter, formatter, CI workflows, and existing docs (`README.md`, `CONTRIBUTING.md`, existing `AGENTS.md`/`CLAUDE.md`).
2. **Draft `.agents/principles.md`:**
   - Infer purpose, coding conventions, architectural boundaries, and constraints from the codebase.
   - Present the draft to the user for confirmation before finalizing.
3. **Wire `justfile`:**
   - Map `check`, `test`, `fmt`, `dev`, and `setup` to the repo's **existing** native commands. Do not introduce new tools or dependencies.
4. **Initialize `jig_lab/plan.md`:**
   - Capture current state and immediate next priorities from the user.
5. **Suggest packs & deterministic upgrades (opt-in only):**
   - Suggest applicable `jig` packs (e.g., `jig update --pack web,security`) based on the detected stack.
   - Note any missing lightweight deterministic checks (e.g., formatter, typecheck, secret scan) the user may want to add later—never install heavy tools automatically.
   - Briefly mention lightweight deterministic tools worth wiring into `justfile` for the chosen stack (linter, typechecker, test runner,end to end testing , building , sanitizing , etc.. ) install tools accepted by the user and extend the just file ,register new tools to the already present categories (`check`, `test`, `fmt`, `dev`, `setup`). avoid installing heavy tools unprompted.
