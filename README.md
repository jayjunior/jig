# Jig

[place holder for logo]: #

> Lightweight, language and harness agnostic scaffolding for agent-first development.

## Description

**Jig** turns any new or existing repository into a structured workspace for coding agents—without the upfront bureaucracy of spec-driven frameworks.

- **Why:** Most agent frameworks either leave you with an empty folder or force a heavy specify → analyze → plan → task pipeline before you even know what you are building. Jig starts with a scratchpad and grows only as your project does.
- **Source of truth:** **the tests, and a short `.agents/principles.md`**. Everything in `jig_lab/` (scratchpad, plan, feature briefs, spike notes) is a lightweight working note you can rewrite or discard freely.
- **Verification over prose:** Deterministic checks (tests, linters, typecheckers, builds, scanners wired into `justfile`) are emphasized and preferred over skill instructions whenever possible—reserving skills for workflow and judgment calls.
- **Portable by design:** Language-agnostic via a stubbed `justfile` (`check`, `build`, `test`, `fmt`, `start`, `setup`), and harness-agnostic via `AGENTS.md` + `SKILL.md` with thin wiring for **Claude Code**, **Antigravity**, and **Codex** for now (and graceful degradation everywhere else).

## Capabilities, Features & Workflow

### Core Workflow Skills

| Stage         | Skill      | What it does                                                                                      |
| ------------- | ---------- | ------------------------------------------------------------------------------------------------- |
| Idea          | —          | Dump raw thoughts in `jig_lab/scratch.md`                                                         |
| New project   | `/shape`   | Turns your idea into `.agents/principles.md`, `jig_lab/plan.md`, and `justfile` commands          |
| Existing repo | `/adopt`   | Detects your stack and conventions, wires `justfile`, and drafts `principles.md`                  |
| Experiment    | `/spike`   | Time-boxed branch experiment; throwaway code, keep the note in `jig_lab/experiments/`             |
| Feature       | `/feature` | Short brief → quick check → implement → `/verify` → `/review` → update `plan.md` & `decisions.md` |
| Verification  | `/verify`  | Runs deterministic `just` commands (`build`, `check`, `test`, `start`) or a lightweight fallback  |
| Validation    | `/review`  | Delegates review to a fresh-context `reviewer` subagent against the brief and `principles.md`     |
| Maintenance   | `/evolve`  | Periodically adds/prunes repo-local skills, rules, and deterministic tooling                      |

### Curated Skill Packs

Jig pairs its core workflow skills with curated external skills organized into declarative packs:

- **`core` (always installed):** universal discipline skills (`ponytail`, `ponytail-review`, `systematic-debugging`, `verification-before-completion`, `skill-creator`).
- **Project packs (opt-in):** stack and domain packs such as `web` (`modern-web-guidance`, `frontend-design`, `webapp-testing`) and `security` (`differential-review`).
- **Repo-local skills:** any custom skill you add under `.agents/skills/` is untracked by `.agents/jig_manifest.json` and never touched by updates.

### Hooks, Subagent & Tool suggestion

- **Hooks (cross-platform Python):**
    - `post_edit.py` — runs `just fmt` on edited files (no-op if stubbed or `just` is absent).
    - `session_start.py` — injects `jig_lab/plan.md` and the active feature brief into new sessions.
- **Fresh-context reviewer:** ships a single `reviewer` subagent (`.agents/agents/reviewer.md`) instead of rebuilding native harness planning/exploration tools.
- **Deterministic when you want it:** Jig never auto-installs heavy scanners or linters. Skills suggest stack-appropriate deterministic tools during `/shape`, `/adopt`, or `/evolve` and wire accepted tools into `justfile`.

### What `jig init` Creates

```text
AGENTS.md                  # Short guide (<150 lines)
CLAUDE.md                  # 1-line @AGENTS.md import (when claude harness enabled)
justfile                   # check / build / test / fmt / start / setup stubs
.agents/
  jig_manifest.json        # Version, enabled harnesses, subscribed packs, managed skills
  principles.md            # Project constitution (user-owned)
  skills/                  # Core workflow skills + pack skills + custom repo skills
  agents/reviewer.md       # Fresh-context reviewer subagent
  hooks/                   # post_edit.py, session_start.py
jig_lab/                   # Gitignored working space (scratch, plan, features, experiments, decisions)
```

## Getting Started

### Prerequisites

- [`uv`](https://docs.astral.sh/uv/) (handles Python automatically, zero project dependencies).
- [`just`](https://github.com/casey/just) _(optional)_ — install with `uv tool install rust-just` or your package manager. Everything still works without it.

### 1. Install or Run Directly

Run once via `uvx` (no global install):

```bash
uvx --from git+https://github.com/jayjunior/jig jig init
```

Or install permanently on your `PATH`:

```bash
uv tool install git+https://github.com/jayjunior/jig
jig init
```

### 2. Initialize a New or Existing Repo

Run `jig init` inside your project folder. Running it bare prompts interactively for harnesses and optional packs, or you can pass flags directly:

```bash
jig init --harness claude,antigravity --pack web,security
```

- `--harness`: `claude`, `antigravity`, `codex`, `all`, or `none`
- `--pack`: optional packs to install alongside `core` (right now just `web`, `security`)
- `--offline`: skip fetching external catalog skills

On existing repositories, `jig init` never overwrites existing `AGENTS.md`, `CLAUDE.md`, `justfile`, or user-defined harness hooks.

### 3. Configure With Your Agent

Open your coding agent in the repo and run:

- **`/shape`** if starting from scratch (write rough thoughts in `jig_lab/scratch.md` first).
- **`/adopt`** if onboarding an existing codebase.

### 4. Update Kernel & Skill Packs

`jig update` refreshes kernel skills, hooks, `reviewer.md`, harness wiring, and subscribed skill packs while leaving user-owned files (`AGENTS.md`, `justfile`, `principles.md`, `jig_lab/`, custom skills) untouched:

```bash
# Refresh installed kernel + subscribed packs
jig update

# Add optional skill packs (keeps existing subscribed packs untouched)
jig update --pack web,security

# Or pull the latest Jig release and update in one command via uvx
uvx --refresh --from git+https://github.com/jayjunior/jig jig update [--pack web,security]
```

## Disclaimer

**What Jig is not:**

- Not an autopilot for hands-off "vibe coding"—you are expected to steer principles, review decisions, and verify outcomes.
- Not a heavy spec-driven framework—if you already know every requirement upfront and want strict spec-to-task traceability, tools like Spec Kit may fit better.

**Who Jig is for:**
Developers building hobby projects or real products with coding agents who want fast experimentation, low friction, and just enough structure to stay disciplined as a codebase evolves.
