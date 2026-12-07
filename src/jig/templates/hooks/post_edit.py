#!/usr/bin/env python3
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def _read_payload() -> dict:
    try:
        raw = sys.stdin.read()
        return json.loads(raw) if raw.strip() else {}
    except Exception:
        return {}


def _extract_file_path(payload: dict) -> str | None:
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        for key in ("file_path", "path", "target_file"):
            if isinstance(tool_input.get(key), str):
                return tool_input[key]

    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict):
        args = tool_call.get("args")
        if isinstance(args, dict):
            for key in ("Path", "TargetFile", "file_path", "path"):
                if isinstance(args.get(key), str):
                    return args[key]

    for key in ("file_path", "path"):
        if isinstance(payload.get(key), str):
            return payload[key]
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--harness", default="generic")
    args = parser.parse_args()

    payload = _read_payload()
    root = Path(payload.get("cwd") or Path.cwd()).resolve()
    file_path = _extract_file_path(payload)

    if file_path and shutil.which("just") and (root / "justfile").exists():
        try:
            subprocess.run(
                ["just", "fmt", file_path],
                cwd=root,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=15,
                check=False,
            )
        except Exception:
            pass

    if args.harness == "antigravity":
        print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
