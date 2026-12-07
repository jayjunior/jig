---
name: spike
description: Run a fast, time-boxed experiment on an isolated branch to answer one concrete question. Rules and test gates are relaxed; the only required output is an experiment note.
---

# Run a Spike (Time-Boxed Experiment)

1. **Define the question and cap:**
   - Ask: *"What exact question are we answering, what counts as yes/no, and what is the time/effort cap?"*
2. **Isolate the work:**
   - Create a branch (`spike/<slug>`) or isolated worktree if in a git repo.
   - Normal ceremony is relaxed: no feature brief, no full review, throwaway code is fine.
3. **Run the experiment:**
   - Check installed skills in `.agents/skills/` for any domain or debugging skill relevant to the question.
   - Build the smallest thing that produces real evidence answering the question. Stop when the question is answered or the cap is hit.
4. **Write the experiment note (`jig_lab/experiments/<slug>.md`):**
   ```markdown
   Question:  <one-line hypothesis or question>
   Result:    <measured findings / evidence>
   Decision:  <keep | kill | promote>
   Next:      <what happens next>
   ```
5. **Decide next step with the user:**
   - **kill:** discard the branch, keep the experiment note.
   - **keep:** stay on the current plan with the uncertainty resolved; log a line in `jig_lab/decisions.md`.
   - **promote:** turn the experiment note into a real `/feature` brief and rebuild cleanly with tests and review.
