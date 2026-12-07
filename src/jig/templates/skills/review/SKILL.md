---
name: review
description: Run a rigorous fresh-context review of a plan or implementation using the reviewer subagent against the feature brief and .agents/principles.md. Use after /verify or after planning.
---

# Review Changes

1. **Gather context to hand to the reviewer:**
   - Active brief in `jig_lab/features/` (or `jig_lab/plan.md` for plan review)
   - `.agents/principles.md`
   - Scope of changes (`git status`, `git diff` or branch diff)
2. **Delegate to the `reviewer` subagent:**
   - Invoke the `reviewer` subagent (`.agents/agents/reviewer.md`) in a **fresh context** with the paths and scope above, and apply any installed review or security skills in `.agents/skills/` relevant to the change.
   - If the current harness does not support subagents, perform the review strictly following `.agents/agents/reviewer.md` and note that a fresh session review is recommended for high-risk changes.
3. **Act on findings:**
   - Present the reviewer's verdict and findings directly to the user without softening them.
   - Fix blocking bugs or principle violations, re-run `/verify`, and note any intentional deferrals.
