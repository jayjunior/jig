import io
import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jig import cli


def _fake_fetcher(repo: str, sub_path: str, ref: str, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    (dst / "SKILL.md").write_text(f"---\nname: {dst.name}\n---\nfrom {repo}@{ref}:{sub_path}\n", encoding="utf-8")


def _run_cmd(argv: list[str], fetcher=_fake_fetcher) -> int:
    parser = cli.build_parser()
    args = parser.parse_args(argv)
    return args.func(args, fetcher=fetcher)


class TestJig(unittest.TestCase):
    def test_init_all_harnesses_and_update_reconciliation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc = _run_cmd(["init", "--harness", "all", "--pack", "web", "--path", str(root)])
            self.assertEqual(rc, 0)

            self.assertEqual((root / "CLAUDE.md").read_text(encoding="utf-8"), "@AGENTS.md\n")
            self.assertIn("jig_lab/", (root / ".gitignore").read_text(encoding="utf-8"))
            self.assertTrue((root / ".agents" / "agents" / "reviewer.md").exists())
            self.assertTrue((root / ".agents" / "hooks" / "post_edit.py").exists())
            self.assertTrue((root / ".agents" / "hooks" / "session_start.py").exists())
            self.assertTrue((root / ".agents" / "hooks.json").exists())
            self.assertTrue((root / ".claude" / "settings.json").exists())
            self.assertTrue((root / ".claude" / "agents" / "reviewer.md").exists())
            self.assertTrue((root / ".codex" / "agents" / "reviewer.toml").exists())
            self.assertTrue((root / ".codex" / "hooks.json").exists())

            for skill in cli.KERNEL_SKILLS:
                self.assertTrue((root / ".agents" / "skills" / skill / "SKILL.md").exists())
                self.assertTrue((root / ".claude" / "skills" / skill / "SKILL.md").exists())

            self.assertTrue((root / ".agents" / "skills" / "ponytail" / "SKILL.md").exists())
            self.assertTrue((root / ".agents" / "skills" / "modern-web-guidance" / "SKILL.md").exists())

            # Customize userland, a custom skill, and tamper with a kernel file.
            (root / "AGENTS.md").write_text("# Custom agents\n", encoding="utf-8")
            (root / "jig_lab" / "plan.md").write_text("# My real plan\n", encoding="utf-8")
            custom_skill = root / ".agents" / "skills" / "repo-local"
            custom_skill.mkdir()
            (custom_skill / "SKILL.md").write_text("---\nname: repo-local\n---\ncustom\n", encoding="utf-8")
            (root / ".agents" / "agents" / "reviewer.md").write_text("tampered\n", encoding="utf-8")

            # Adding a pack via update appends it without touching existing packs, userland, or custom skills.
            rc = _run_cmd(["update", "--pack", "security", "--path", str(root)])
            self.assertEqual(rc, 0)

            self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8"), "# Custom agents\n")
            self.assertEqual((root / "jig_lab" / "plan.md").read_text(encoding="utf-8"), "# My real plan\n")
            self.assertTrue((custom_skill / "SKILL.md").exists())
            self.assertNotEqual((root / ".agents" / "agents" / "reviewer.md").read_text(encoding="utf-8"), "tampered\n")

            self.assertTrue((root / ".agents" / "skills" / "modern-web-guidance" / "SKILL.md").exists())
            self.assertTrue((root / ".agents" / "skills" / "differential-review" / "SKILL.md").exists())
            self.assertTrue((root / ".agents" / "skills" / "ponytail" / "SKILL.md").exists())
            manifest = json.loads((root / ".agents" / "jig_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["installed_packs"], ["core", "web", "security"])
            self.assertEqual(manifest["available_packs"], list(cli.load_catalog()))

            # Removing a pack from jig_manifest.json reconciles stale skills out of .agents and .claude,
            # and available_packs refreshes when the catalog gains a new pack.
            manifest["installed_packs"] = ["core", "security"]
            (root / ".agents" / "jig_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            extended_catalog = {**cli.load_catalog(), "data": []}
            with mock.patch("jig.cli.load_catalog", return_value=extended_catalog):
                _run_cmd(["update", "--path", str(root)])
            self.assertFalse((root / ".agents" / "skills" / "modern-web-guidance").exists())
            self.assertFalse((root / ".claude" / "skills" / "modern-web-guidance").exists())
            self.assertTrue((root / ".agents" / "skills" / "differential-review" / "SKILL.md").exists())
            updated_manifest = json.loads((root / ".agents" / "jig_manifest.json").read_text(encoding="utf-8"))
            self.assertIn("data", updated_manifest["available_packs"])

            # Hook registration must be idempotent across repeated updates.
            claude_settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
            self.assertEqual(len(claude_settings["hooks"]["SessionStart"]), 1)
            self.assertEqual(len(claude_settings["hooks"]["PostToolUse"]), 1)
            codex_hooks = json.loads((root / ".codex" / "hooks.json").read_text(encoding="utf-8"))
            self.assertEqual(len(codex_hooks["hooks"]["SessionStart"]), 1)

    def test_adopt_preserves_existing_files_and_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("# Existing AGENTS\n", encoding="utf-8")
            (root / "CLAUDE.md").write_text("# Existing CLAUDE\n", encoding="utf-8")
            (root / ".claude").mkdir()
            (root / ".claude" / "settings.json").write_text(
                json.dumps({"permissions": {"allow": ["Read"]}, "hooks": {"Stop": [{"hooks": [{"command": "echo hi"}]}]}}),
                encoding="utf-8",
            )

            rc = _run_cmd(["init", "--harness", "claude", "--offline", "--path", str(root)])
            self.assertEqual(rc, 0)

            self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8"), "# Existing AGENTS\n")
            self.assertEqual((root / "CLAUDE.md").read_text(encoding="utf-8"), "# Existing CLAUDE\n")
            settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
            self.assertEqual(settings["permissions"], {"allow": ["Read"]})
            self.assertEqual(len(settings["hooks"]["Stop"]), 1)

            # Adding another harness later appends to jig_manifest.json.
            _run_cmd(["init", "--harness", "codex", "--offline", "--path", str(root)])
            manifest = json.loads((root / ".agents" / "jig_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["harnesses"], ["claude", "codex"])

    def test_fetch_github_skill_blocks_path_traversal(self) -> None:
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tf:
            for name, body in [
                ("repo-main/skills/demo/SKILL.md", b"# demo\n"),
                ("repo-main/skills/demo/../../escape.txt", b"bad\n"),
            ]:
                info = tarfile.TarInfo(name=name)
                info.size = len(body)
                tf.addfile(info, io.BytesIO(body))
        archive_bytes = buf.getvalue()

        class _Resp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return archive_bytes

        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "skills" / "demo"
            with mock.patch("urllib.request.urlopen", return_value=_Resp()):
                cli.fetch_github_skill("owner/repo", "skills/demo", "abc123", dst)
            self.assertEqual((dst / "SKILL.md").read_text(encoding="utf-8"), "# demo\n")
            self.assertFalse((Path(tmp) / "escape.txt").exists())

            nested_dst = Path(tmp) / "skills" / "wrong"
            with mock.patch("urllib.request.urlopen", return_value=_Resp()):
                with self.assertRaises(FileNotFoundError):
                    cli.fetch_github_skill("owner/repo", "skills", "abc123", nested_dst)
            self.assertFalse(nested_dst.exists())

    def test_hooks_execution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _run_cmd(["init", "--harness", "all", "--offline", "--path", str(root)])
            (root / "jig_lab" / "plan.md").write_text("Ship v0\n", encoding="utf-8")
            (root / "jig_lab" / "features" / "auth.md").write_text("Add login\n", encoding="utf-8")

            payload = json.dumps({"cwd": str(root)})
            res_agy = subprocess.run(
                [sys.executable, str(root / ".agents" / "hooks" / "session_start.py"), "--harness", "antigravity"],
                input=payload,
                text=True,
                capture_output=True,
                check=True,
            )
            out_agy = json.loads(res_agy.stdout)
            msg = out_agy["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("Ship v0", msg)
            self.assertIn("Add login", msg)

            res_claude = subprocess.run(
                [sys.executable, str(root / ".agents" / "hooks" / "session_start.py"), "--harness", "claude"],
                input=payload,
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("Ship v0", res_claude.stdout)

            res_post = subprocess.run(
                [sys.executable, str(root / ".agents" / "hooks" / "post_edit.py"), "--harness", "antigravity"],
                input=json.dumps({"cwd": str(root), "toolCall": {"args": {"Path": str(root / "foo.py")}}}),
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertEqual(json.loads(res_post.stdout), {})


if __name__ == "__main__":
    unittest.main()
