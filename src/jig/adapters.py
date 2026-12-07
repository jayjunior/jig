import json
import shutil
from pathlib import Path

HARNESSES = ("claude", "antigravity", "codex")
_JIG_HOOK_MARKERS = ("hooks/post_edit.py", "hooks/session_start.py")


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _is_jig_hook(entry: dict) -> bool:
    cmd = entry.get("command", "")
    if any(m in cmd for m in _JIG_HOOK_MARKERS):
        return True
    return any(
        any(m in h.get("command", "") for m in _JIG_HOOK_MARKERS)
        for h in entry.get("hooks", [])
        if isinstance(h, dict)
    )


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        return {}, text.strip()
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        return {}, text.strip()
    meta: dict[str, str] = {}
    for line in parts[0].splitlines()[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip("\"'")
    return meta, parts[1].strip()


def sync_claude(root: Path, removed_skills: set[str] | None = None) -> list[str]:
    notes: list[str] = []
    claude_md = root / "CLAUDE.md"
    if not claude_md.exists():
        claude_md.write_text("@AGENTS.md\n", encoding="utf-8")
    elif "AGENTS.md" not in claude_md.read_text(encoding="utf-8"):
        notes.append("CLAUDE.md already exists without @AGENTS.md; add '@AGENTS.md' manually.")

    reviewer_src = root / ".agents" / "agents" / "reviewer.md"
    if reviewer_src.exists():
        dst = root / ".claude" / "agents" / "reviewer.md"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(reviewer_src, dst)

    skills_src = root / ".agents" / "skills"
    claude_skills = root / ".claude" / "skills"
    for name in removed_skills or ():
        stale = claude_skills / name
        if stale.exists():
            shutil.rmtree(stale)
    if skills_src.exists():
        claude_skills.mkdir(parents=True, exist_ok=True)
        for skill_dir in sorted(skills_src.iterdir()):
            if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
                dst = claude_skills / skill_dir.name
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(skill_dir, dst)

    settings_path = root / ".claude" / "settings.json"
    settings = _load_json(settings_path)
    hooks = settings.setdefault("hooks", {})

    session_entries = [e for e in hooks.get("SessionStart", []) if not _is_jig_hook(e)]
    session_entries.append({
        "hooks": [{
            "type": "command",
            "command": "python3 .agents/hooks/session_start.py --harness claude",
        }]
    })
    hooks["SessionStart"] = session_entries

    post_entries = [e for e in hooks.get("PostToolUse", []) if not _is_jig_hook(e)]
    post_entries.append({
        "matcher": "Write|Edit|MultiEdit",
        "hooks": [{
            "type": "command",
            "command": "python3 .agents/hooks/post_edit.py --harness claude",
        }],
    })
    hooks["PostToolUse"] = post_entries
    _write_json(settings_path, settings)
    return notes


def sync_antigravity(root: Path, removed_skills: set[str] | None = None) -> list[str]:
    hooks_path = root / ".agents" / "hooks.json"
    hooks_cfg = _load_json(hooks_path)
    # Antigravity runs hook commands with CWD set to the directory containing hooks.json (.agents/).
    hooks_cfg["jig"] = {
        "SessionStart": [{
            "type": "command",
            "command": "python3 hooks/session_start.py --harness antigravity",
        }],
        "PostToolUse": [{
            "matcher": "write_file|edit_file|replace_file_content|multi_replace_file_content",
            "hooks": [{
                "type": "command",
                "command": "python3 hooks/post_edit.py --harness antigravity",
            }],
        }],
    }
    _write_json(hooks_path, hooks_cfg)
    return []


def sync_codex(root: Path, removed_skills: set[str] | None = None) -> list[str]:
    reviewer_src = root / ".agents" / "agents" / "reviewer.md"
    if reviewer_src.exists():
        meta, body = _parse_frontmatter(reviewer_src.read_text(encoding="utf-8"))
        desc = meta.get("description", "Reviews changes against the feature brief and principles.")
        escaped_desc = desc.replace("\\", "\\\\").replace('"', '\\"')
        escaped_body = body.replace('"""', '\\"\\"\\"')
        toml = (
            'name = "reviewer"\n'
            f'description = "{escaped_desc}"\n\n'
            "[sandbox]\n"
            "network_enabled = false\n"
            "filesystem_readonly = true\n\n"
            "[instructions]\n"
            f'prompt = """\n{escaped_body}\n"""\n'
        )
        dst = root / ".codex" / "agents" / "reviewer.toml"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(toml, encoding="utf-8")

    hooks_path = root / ".codex" / "hooks.json"
    cfg = _load_json(hooks_path)
    hooks = cfg.setdefault("hooks", {})

    session_entries = [e for e in hooks.get("SessionStart", []) if not _is_jig_hook(e)]
    session_entries.append({
        "command": "python3 .agents/hooks/session_start.py --harness codex",
    })
    hooks["SessionStart"] = session_entries

    post_entries = [e for e in hooks.get("PostToolUse", []) if not _is_jig_hook(e)]
    post_entries.append({
        "command": "python3 .agents/hooks/post_edit.py --harness codex",
    })
    hooks["PostToolUse"] = post_entries
    _write_json(hooks_path, cfg)
    return []


_SYNCERS = {
    "claude": sync_claude,
    "antigravity": sync_antigravity,
    "codex": sync_codex,
}


def sync_harnesses(
    root: Path,
    harnesses: list[str],
    removed_skills: set[str] | None = None,
) -> list[str]:
    notes: list[str] = []
    for name in harnesses:
        syncer = _SYNCERS.get(name)
        if syncer:
            notes.extend(syncer(root, removed_skills))
    return notes
