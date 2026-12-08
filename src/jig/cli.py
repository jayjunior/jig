import argparse
import io
import json
import os
import shutil
import sys
import tarfile
import urllib.error
import urllib.request
from importlib import resources
from pathlib import Path

from jig import __version__
from jig.adapters import HARNESSES, sync_harnesses

KERNEL_SKILLS = ("shape", "adopt", "feature", "verify", "review", "spike", "evolve")
MANIFEST_REL = Path(".agents") / "jig_manifest.json"


def load_catalog() -> dict[str, list[dict]]:
    text = resources.files("jig").joinpath("catalog.json").read_text(encoding="utf-8")
    return json.loads(text)


def _templates_root():
    return resources.files("jig").joinpath("templates")


def _copy_traversable(src, dst: Path) -> None:
    if src.is_dir():
        dst.mkdir(parents=True, exist_ok=True)
        for child in src.iterdir():
            _copy_traversable(child, dst / child.name)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(src.read_bytes())


def _write_if_missing(src, dst: Path) -> bool:
    if dst.exists():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(src.read_bytes())
    return True


def _ensure_gitignore(root: Path, entry: str = "jig_lab/") -> None:
    gitignore = root / ".gitignore"
    if gitignore.exists():
        lines = gitignore.read_text(encoding="utf-8").splitlines()
        if any(line.strip() in (entry, entry.rstrip("/")) for line in lines):
            return
        prefix = "" if not lines or lines[-1] == "" else "\n"
        with gitignore.open("a", encoding="utf-8") as fh:
            fh.write(f"{prefix}{entry}\n")
    else:
        gitignore.write_text(f"{entry}\n", encoding="utf-8")


def install_userland(root: Path) -> None:
    tpl = _templates_root()
    _write_if_missing(tpl.joinpath("AGENTS.md"), root / "AGENTS.md")
    _write_if_missing(tpl.joinpath("justfile"), root / "justfile")
    _write_if_missing(tpl.joinpath("principles.md"), root / ".agents" / "principles.md")
    _write_if_missing(tpl.joinpath("scratch.md"), root / "jig_lab" / "scratch.md")
    _write_if_missing(tpl.joinpath("plan.md"), root / "jig_lab" / "plan.md")
    _write_if_missing(tpl.joinpath("decisions.md"), root / "jig_lab" / "decisions.md")
    (root / "jig_lab" / "features").mkdir(parents=True, exist_ok=True)
    (root / "jig_lab" / "experiments").mkdir(parents=True, exist_ok=True)
    _ensure_gitignore(root, "jig_lab/")


def install_kernel(root: Path) -> None:
    tpl = _templates_root()
    skills_dst = root / ".agents" / "skills"
    for name in KERNEL_SKILLS:
        dst = skills_dst / name
        if dst.exists():
            shutil.rmtree(dst)
        _copy_traversable(tpl.joinpath("skills", name), dst)

    _copy_traversable(tpl.joinpath("agents", "reviewer.md"), root / ".agents" / "agents" / "reviewer.md")

    hooks_dst = root / ".agents" / "hooks"
    hooks_dst.mkdir(parents=True, exist_ok=True)
    for hook_name in ("post_edit.py", "session_start.py"):
        target = hooks_dst / hook_name
        _copy_traversable(tpl.joinpath("hooks", hook_name), target)
        if os.name != "nt":
            target.chmod(0o755)


def fetch_github_skill(repo: str, sub_path: str, ref: str, dst: Path) -> None:
    url = f"https://codeload.github.com/{repo}/tar.gz/{ref}"
    req = urllib.request.Request(url, headers={"User-Agent": f"jig/{__version__}"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        archive_bytes = resp.read()

    prefix = sub_path.strip("/")
    tmp_dst = dst.parent / f".{dst.name}.tmp"
    if tmp_dst.exists():
        shutil.rmtree(tmp_dst)
    tmp_dst.mkdir(parents=True, exist_ok=True)

    extracted = 0
    try:
        with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:gz") as tf:
            for member in tf.getmembers():
                if not member.isfile():
                    continue
                parts = Path(member.name).parts
                if len(parts) < 2:
                    continue
                rel = Path(*parts[1:]).as_posix()
                if prefix:
                    if rel == prefix:
                        inner = Path(parts[-1])
                    elif rel.startswith(prefix + "/"):
                        inner = Path(rel[len(prefix) + 1 :])
                    else:
                        continue
                else:
                    inner = Path(rel)

                if inner.is_absolute() or ".." in inner.parts:
                    continue
                out_path = (tmp_dst / inner).resolve()
                if tmp_dst.resolve() not in out_path.parents:
                    continue
                out_path.parent.mkdir(parents=True, exist_ok=True)
                src_fh = tf.extractfile(member)
                if src_fh is not None:
                    out_path.write_bytes(src_fh.read())
                    extracted += 1

        if extracted == 0:
            raise FileNotFoundError(f"No files found at '{sub_path}' in {repo}@{ref}")
        if not (tmp_dst / "SKILL.md").exists():
            raise FileNotFoundError(f"No SKILL.md at root of '{sub_path}' in {repo}@{ref}")

        if dst.exists():
            shutil.rmtree(dst)
        tmp_dst.rename(dst)
    except Exception:
        if tmp_dst.exists():
            shutil.rmtree(tmp_dst)
        raise


def reconcile_packs(
    root: Path,
    packs: list[str],
    prev_managed: dict[str, dict],
    catalog: dict[str, list[dict]],
    *,
    offline: bool = False,
    fetcher=fetch_github_skill,
) -> tuple[dict[str, dict], set[str], list[str]]:
    desired: dict[str, dict] = {}
    warnings: list[str] = []

    for pack in packs:
        if pack not in catalog:
            warnings.append(f"Unknown pack '{pack}' (skipping).")
            continue
        for entry in catalog[pack]:
            name = entry["name"]
            if name in KERNEL_SKILLS:
                warnings.append(f"Catalog skill '{name}' conflicts with kernel skill (skipping).")
                continue
            desired[name] = {
                "repo": entry["repo"],
                "path": entry["path"],
                "ref": entry["ref"],
            }

    skills_dir = root / ".agents" / "skills"
    skills_dir.mkdir(parents=True, exist_ok=True)

    removed: set[str] = set()
    for old_name in set(prev_managed) - set(desired):
        old_dir = skills_dir / old_name
        if old_dir.exists():
            shutil.rmtree(old_dir)
        removed.add(old_name)

    managed: dict[str, dict] = {}
    for name, spec in desired.items():
        dst = skills_dir / name
        if offline:
            if name in prev_managed and dst.exists():
                managed[name] = prev_managed[name]
            continue

        try:
            fetcher(spec["repo"], spec["path"], spec["ref"], dst)
            managed[name] = spec
        except (urllib.error.URLError, OSError, tarfile.TarError, FileNotFoundError) as exc:
            warnings.append(f"Failed to fetch '{name}' ({spec['repo']}@{spec['ref']}): {exc}")
            if name in prev_managed and dst.exists():
                managed[name] = prev_managed[name]

    return managed, removed, warnings


def _load_manifest(root: Path) -> dict | None:
    path = root / MANIFEST_REL
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _save_manifest(root: Path, manifest: dict) -> None:
    path = root / MANIFEST_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def _parse_csv(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [item.strip().lower() for item in raw.split(",") if item.strip()]


def _resolve_harnesses(raw: str | None, interactive: bool) -> list[str]:
    if raw is None and interactive:
        answer = input(f"Harnesses ({', '.join(HARNESSES)}, all, none) [none]: ").strip()
        raw = answer or "none"
    items = _parse_csv(raw)
    if not items or "none" in items:
        return []
    if "all" in items:
        return list(HARNESSES)
    invalid = [h for h in items if h not in HARNESSES]
    if invalid:
        raise SystemExit(f"Unknown harness(es): {', '.join(invalid)}. Valid: {', '.join(HARNESSES)}, all, none")
    return list(dict.fromkeys(items))


def _resolve_packs(raw: str | None, catalog: dict[str, list[dict]], interactive: bool) -> list[str]:
    optional = [p for p in catalog if p != "core"]
    if raw is None and interactive and optional:
        answer = input(f"Optional skill packs ({', '.join(optional)}, none) [none]: ").strip()
        raw = answer or "none"
    items = [p for p in _parse_csv(raw) if p != "none"]
    invalid = [p for p in items if p not in catalog]
    if invalid:
        raise SystemExit(f"Unknown pack(s): {', '.join(invalid)}. Valid: {', '.join(catalog)}")
    return list(dict.fromkeys(["core", *items]))


def cmd_init(args: argparse.Namespace, fetcher=fetch_github_skill) -> int:
    root = Path(args.path).resolve()
    root.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog()
    existing = _load_manifest(root)
    interactive = (
        sys.stdin.isatty()
        and existing is None
        and args.harness is None
        and args.pack is None
    )

    if existing is not None:
        harnesses = list(existing.get("harnesses", []))
        if args.harness is not None:
            for h in _resolve_harnesses(args.harness, False):
                if h not in harnesses:
                    harnesses.append(h)
        packs = list(existing.get("installed_packs", existing.get("packs", ["core"])))
        if args.pack is not None:
            for p in _resolve_packs(args.pack, catalog, False):
                if p not in packs:
                    packs.append(p)
        prev_managed = existing.get("managed_skills", {})
    else:
        harnesses = _resolve_harnesses(args.harness, interactive)
        packs = _resolve_packs(args.pack, catalog, interactive and not args.offline)
        prev_managed = {}

    install_userland(root)
    install_kernel(root)
    managed, removed, warnings = reconcile_packs(
        root, packs, prev_managed, catalog, offline=args.offline, fetcher=fetcher
    )
    notes = sync_harnesses(root, harnesses, removed)
    _save_manifest(root, {
        "version": __version__,
        "harnesses": harnesses,
        "installed_packs": packs,
        "available_packs": list(catalog),
        "managed_skills": managed,
    })

    for msg in warnings + notes:
        print(f"warning: {msg}", file=sys.stderr)
    if shutil.which("just") is None:
        print("Note: 'just' not found. Install via 'uv tool install rust-just' or your package manager.")

    print(f"jig initialized in {root}")
    print("Next: open your coding agent and run /shape (new project) or /adopt (existing repo).")
    return 0


def cmd_update(args: argparse.Namespace, fetcher=fetch_github_skill) -> int:
    root = Path(args.path).resolve()
    manifest = _load_manifest(root)
    if manifest is None:
        print(f"Error: {MANIFEST_REL} not found in {root}. Run 'jig init' first.", file=sys.stderr)
        return 1

    catalog = load_catalog()
    harnesses = list(manifest.get("harnesses", []))
    packs = list(dict.fromkeys(["core", *manifest.get("installed_packs", manifest.get("packs", ["core"]))]))
    if args.pack is not None:
        for p in _resolve_packs(args.pack, catalog, False):
            if p not in packs:
                packs.append(p)
    prev_managed = manifest.get("managed_skills", {})

    install_kernel(root)
    managed, removed, warnings = reconcile_packs(
        root, packs, prev_managed, catalog, offline=args.offline, fetcher=fetcher
    )
    prev_available = manifest.get("available_packs")
    available_packs = list(catalog)
    notes = sync_harnesses(root, harnesses, removed)
    _save_manifest(root, {
        "version": __version__,
        "harnesses": harnesses,
        "installed_packs": packs,
        "available_packs": available_packs,
        "managed_skills": managed,
    })

    for msg in warnings + notes:
        print(f"warning: {msg}", file=sys.stderr)

    print(f"jig updated to v{__version__} (packs: {', '.join(packs)}; harnesses: {', '.join(harnesses) or 'none'})")
    if prev_available is not None:
        new_packs = [p for p in available_packs if p not in prev_available and p not in packs]
        if new_packs:
            print(f"New packs available: {', '.join(new_packs)} (add with 'jig update --pack ...')")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jig", description="Lightweight agent-first project scaffolding")
    parser.add_argument("--version", action="version", version=f"jig {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Bootstrap jig in a new or existing repository")
    p_init.add_argument("--harness", help="Comma-separated harnesses: claude,antigravity,codex,all,none")
    p_init.add_argument("--pack", help="Comma-separated optional skill packs (core is always included)")
    p_init.add_argument("--offline", action="store_true", help="Skip downloading external catalog skills")
    p_init.add_argument("--path", default=".", help="Target project directory (default: .)")
    p_init.set_defaults(func=cmd_init)

    p_upd = sub.add_parser("update", help="Refresh kernel files, subscribed packs, and harness wiring")
    p_upd.add_argument("--pack", help="Add optional skill packs to existing subscriptions")
    p_upd.add_argument("--offline", action="store_true", help="Skip downloading external catalog skills")
    p_upd.add_argument("--path", default=".", help="Target project directory (default: .)")
    p_upd.set_defaults(func=cmd_update)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
