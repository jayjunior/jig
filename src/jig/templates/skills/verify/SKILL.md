---
name: verify
description: Verify that code actually works using deterministic checks (just check, just test, runtime checks) with a graceful fallback if tools aren't wired yet. Use before claiming a feature or fix is complete.
---

# Verify Changes

1. **Check companion skills & run wired deterministic checks first:**
    - Apply any installed verification, testing, or accessibility skills in `.agents/skills/` relevant to the change.
    - Run `just check` and `just test` (or the repo's native equivalent if `just` is not installed).
    - Capture real command output; never claim checks passed without running them after the final edit.
2. **Runtime / behavioral verification:**
    - Prove the changed behavior works end-to-end (CLI invocation, API request, UI check, or reproduction test) matching the brief's Done-When criteria.
3. **Graceful fallback (when checks are still stubbed):**
    - Run `git diff --check` for whitespace/conflict issues.
    - Perform a targeted pass for syntax errors, broken imports, unhandled error paths, and leaked secrets in the diff.
4. **Progressive determinism (only mention during `/shape`, `/adopt`, or `/evolve`—do not nag on routine feature runs):**
    - Unit/property testing: `pytest` + `hypothesis` (Python), `vitest` + `fast-check` (TS/JS), `cargo test` + `proptest` (Rust) , etc...
    - Linting/types: `ruff` + `mypy`/`pyright`, `eslint` + `tsc --noEmit`, `cargo clippy`,etc...
    - E2E / UI & a11y: `playwright` + `axe-core` , etc...
    - Security / scanning: `gitleaks`, `npm audit` / `pip-audit`, `semgrep`
    - And more
