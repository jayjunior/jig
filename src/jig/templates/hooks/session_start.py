#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path

MAX_CHARS = 4000


def _read_payload() -> dict:
    try:
        raw = sys.stdin.read()
        return json.loads(raw) if raw.strip() else {}
    except Exception:
        return {}


def _read_trimmed(path: Path) -> str:
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="ignore").strip()
    return text


def _build_context(root: Path) -> str:
    sections: list[str] = []
    plan = _read_trimmed(root / "jig_lab" / "plan.md")
    if plan:
        sections.append(f"## Active Plan (jig_lab/plan.md)\n{plan}")

    features_dir = root / "jig_lab" / "features"
    if features_dir.is_dir():
        briefs = sorted(
            features_dir.glob("*.md"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if briefs:
            latest = briefs[0]
            content = _read_trimmed(latest)
            if content:
                sections.append(f"## Active Brief (jig_lab/features/{latest.name})\n{content}")

    if not sections:
        return ""
    combined = "\n\n".join(sections)
    if len(combined) > MAX_CHARS:
        return combined[:MAX_CHARS] + "\n... (truncated)"
    return combined


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--harness", default="generic")
    args = parser.parse_args()

    payload = _read_payload()
    root = Path(payload.get("cwd") or Path.cwd()).resolve()
    context = _build_context(root)

    if args.harness == "antigravity":
        if context:
            print(json.dumps({
                "injectSteps": [{
                    "systemMessage": {"systemMessage": context}
                }]
            }))
        else:
            print("{}")
    elif context:
        print(context)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
