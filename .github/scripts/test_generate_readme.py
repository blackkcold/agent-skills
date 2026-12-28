import json
from pathlib import Path
import unittest
from unittest.mock import patch
import generate_readme as index

class IndexTests(unittest.TestCase):
    def test_root_primary(self):
        self.assertEqual(index.primary_skill_paths([index.ROOT_MARKER, "dependencies/follower", "another"]), ["SKILL.md"])
        self.assertEqual(index.primary_skill_paths(["release", "dependencies/internal"]), ["release/SKILL.md"])

    def test_metadata_name_and_exact_link(self):
        with patch.object(index, "api_get_b64", return_value="---\nname: git-cleanup\n---\n# Git cleanup\n"):
            name = index.read_skill_name("blackkcold", "git-cleanup-skill", "main", "SKILL.md")
        self.assertEqual(name, "git-cleanup")
        readme = index.build_readme("blackkcold", [("git-cleanup-skill", name, "SKILL.md", "Proof-first cleanup", "main")])
        self.assertIn("[`git-cleanup`](https://github.com/blackkcold/git-cleanup-skill/blob/main/SKILL.md)", readme)
        self.assertIn("https://github.com/blackkcold/git-cleanup-skill#readme", readme)
        self.assertNotIn("cp -r", readme)
        self.assertNotIn("~/.claude", readme)

    def test_refresh_error_does_not_overwrite(self):
        with patch.object(index, "load_config", return_value=("blackkcold", ["release-skill"])), \
             patch.object(index, "api_get", side_effect=TimeoutError("temporary")), \
             patch("builtins.open") as mocked_open:
            with self.assertRaises(SystemExit):
                index.main()
            mocked_open.assert_not_called()

    def test_catalog_data_only_and_duplicate_rejection(self):
        entries = [("release-skill", "release", "release/SKILL.md", "Safe release", "feature/preview")]
        first = index.build_catalog("blackkcold", entries)
        self.assertEqual(first, index.build_catalog("blackkcold", entries))
        d = json.loads(first)
        self.assertEqual(d["kind"], "discovery-only")
        self.assertEqual(d["items"][0]["preview_url"], "https://github.com/blackkcold/release-skill/blob/feature%2Fpreview/release/SKILL.md")
        self.assertEqual(d["items"][0]["source_ref"], "feature/preview")
        with self.assertRaises(ValueError):
            index.build_catalog("blackkcold", entries + entries)

    def test_checked_in_plugin_and_catalog_contract(self):
        root = Path(__file__).resolve().parents[2]
        package = root / "plugins/project-skill-finder"
        manifest = json.loads((package / "plugin.json").read_text(encoding="utf-8"))
        marketplace = json.loads((root / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        entries = marketplace["plugins"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["name"], manifest["name"])
        self.assertEqual(entries[0]["source"], {"source": "local", "path": "./plugins/project-skill-finder"})
        self.assertEqual(entries[0]["policy"]["installation"], "AVAILABLE")
        self.assertEqual(manifest["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
        self.assertEqual(manifest["license"], "LicenseRef-MITNC-1.0")
        self.assertEqual((package / "LICENSE").read_bytes(), (root / "LICENSE").read_bytes())
        self.assertFalse((package / "mcp.json").exists())
        self.assertFalse((package / "hooks").exists())
        self.assertNotIn("onboardingSkill", manifest.get("extensions", {}).get("com.openai", {}))
        skill = package / "skills/project-skill-finder/SKILL.md"
        self.assertTrue(skill.read_text(encoding="utf-8").startswith("---\nname: project-skill-finder\n"))
        catalog = json.loads((root / index.CATALOG_PATH).read_text(encoding="utf-8"))
        owner, repos = index.load_config(root)
        self.assertEqual(set(x["repository"] for x in catalog["items"]), {f"{owner}/{repo}" for repo in repos})
        self.assertEqual(catalog["catalog_version"], 1)
        self.assertEqual(catalog["kind"], "discovery-only")
        generated = [(x["repository"].split("/", 1)[1], x["name"], x["skill_path"], x["use_cases"], x["source_ref"]) for x in catalog["items"]]
        self.assertEqual(index.build_catalog(owner, generated), (root / index.CATALOG_PATH).read_text(encoding="utf-8"))
        readme = (root / "README.md").read_text(encoding="utf-8")
        self.assertEqual(index.build_readme(owner, generated), readme)
        for item in catalog["items"]:
            self.assertIn(item["preview_url"], readme)
            self.assertIn(item["install_docs_url"], readme)

if __name__ == "__main__":
    unittest.main()
