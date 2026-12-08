---
name: feature
description: End-to-end feature workflow: short brief, quick review, minimal implementation, /verify, /review, and updating plan.md and decisions.md. Use for real features (not throwaway experiments).
---

# Feature Workflow

1. **Brief (`jig_lab/features/<slug>.md`):**
   Write a half-page brief (under ~30 lines) covering:
   - **Outcome:** what changes for the user/system
   - **Approach:** key files and design choices
   - **Open Questions:** anything needing clarification before coding
   - **Done-When:** concrete, verifiable acceptance checks
2. **Quick check:** Confirm open questions and approach with the user against `.agents/principles.md`. Keep it brief.
3. **Implement:** Check installed skills in `.agents/skills/` for any coding, debugging, or domain skills relevant to this change, then build the smallest, cleanest change that satisfies the brief. Prefer idiomatic, minimal code and add tests matching the repo's existing test setup. propose checking out into a branch `feat/<branch_name>`to implement the feature . if the repo is not version controlled yet . propose doing that . 
4. **Verify (`/verify`):** Run `just build`,`just check`, `just test`, and/or `just start` if needed to check anything visually . You can run any runtime verification needed to prove Done-When passes. Fix failures before continuing.
5. **Review (`/review`):** Invoke the fresh-context `reviewer` subagent against the brief, `.agents/principles.md`, and the diff. Address blocking issues.
6. **Close out:**
   - Update `jig_lab/plan.md` (mark done, note follow-ups).
   - Append any durable architectural/product decision to `jig_lab/decisions.md` (`YYYY-MM-DD — Decision (why)`).
