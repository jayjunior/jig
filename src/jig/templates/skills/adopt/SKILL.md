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
   - Map `check`, `build`, `test`, `fmt`, `start`, and `setup` to the repo's **existing** native commands. Do not introduce new tools or dependencies.
4. **Initialize `jig_lab/plan.md`:**
   - Capture current state and immediate next priorities from the user.
5. **Suggest packs & deterministic upgrades (opt-in only):**
   - Suggest applicable `jig` packs (e.g., `jig update --pack web,security`) based on the detected stack.
   - Briefly suggest missing lightweight deterministic tools worth wiring into `justfile` for the detected stack (linter, formatter, typechecker, test/e2e runner, secret/security scanner, etc.). For any tools the user accepts, install them and register them under the existing `justfile` recipes (`check`, `build`, `test`, `fmt`, `start`, `setup`). Avoid installing heavy tools unprompted.
