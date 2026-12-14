import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/engineering/skills/github-pr-evidence/scripts/evidence.py"
)
spec = importlib.util.spec_from_file_location("evidence", SCRIPT)
evidence = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evidence)


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "local-name.png"
        self.source.write_bytes(b"synthetic fixture")
        self.capture = evidence.snapshot(
            f"before={self.source}", self.root, "pr-42-abc"
        )
        self.assets = []
        self.uploads = 0
        self.release = {
            "id": 7,
            "tag_name": "proof",
            "draft": False,
            "prerelease": True,
        }
        self.head = "a" * 40
        self.visibility = "private"
        self.argv = [
            "evidence.py",
            "--head",
            self.head,
            "--tag",
            "proof",
            "https://github.com/example/widgets/pull/42",
            f"before={self.source}",
        ]
        fake = patch.object(evidence, "gh", self.github)
        fake.start()
        self.addCleanup(fake.stop)

    def github(self, *args):
        if args[:2] == ("release", "upload"):
            self.assertEqual(args[-2:], ("--repo", "github.com/example/widgets"))
            self.uploads += 1
            for filename in args[3:-2]:
                path = Path(filename)
                self.assertNotIn("local-name", path.name)
                self.assets.append(
                    {
                        "name": path.name,
                        "state": "uploaded",
                        "digest": "sha256:"
                        + hashlib.sha256(path.read_bytes()).hexdigest(),
                        "browser_download_url": f"https://example.org/{path.name}",
                    }
                )
            return b""
        route = args[-1]
        if route.endswith("/tags/proof"):
            return json.dumps(self.release)
        if route.endswith("/assets?per_page=100"):
            return json.dumps([[], self.assets])
        if route.endswith("/pulls/42"):
            return json.dumps({"state": "open", "head": {"sha": self.head}})
        if route == "repos/example/widgets":
            return json.dumps({"visibility": self.visibility})
        self.fail(args)

    def test_dry_run_stale_head_and_public_guard(self):
        with patch("sys.argv", self.argv), patch("builtins.print"):
            evidence.main()
            self.argv.append("--upload")
            self.visibility = "public"
            with self.assertRaises(SystemExit), patch("sys.stderr"):
                evidence.main()
            self.head = "b" * 40
            with self.assertRaisesRegex(ValueError, "head changed"):
                evidence.main()
        self.assertEqual(self.uploads, 0)

    def test_recovery_and_mismatch(self):
        def publish(*captures):
            return evidence.publish("example/widgets", "proof", captures)

        publish(self.capture)
        second = evidence.snapshot(f"after={self.source}", self.root, "pr-42-abc")
        links = publish(self.capture, second)
        self.assertEqual(links, publish(self.capture, second))
        self.assertEqual(len(self.assets), 2)
        self.assets[0]["digest"] = "wrong"
        with self.assertRaisesRegex(ValueError, "verify"):
            publish(self.capture)
        self.assertEqual(self.uploads, 2)

    def test_refuses_product_release_and_symlinks(self):
        self.release["prerelease"] = False
        with self.assertRaisesRegex(ValueError, "prerelease"):
            evidence.publish("example/widgets", "proof", [self.capture])
        symlink = self.root / "link.png"
        symlink.symlink_to(self.source)
        with self.assertRaisesRegex(ValueError, "regular file"):
            evidence.snapshot(f"before={symlink}", self.root, "pr-42-abc")
        self.assertEqual(self.uploads, 0)
