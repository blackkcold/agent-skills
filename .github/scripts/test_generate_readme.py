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

if __name__ == "__main__":
    unittest.main()
