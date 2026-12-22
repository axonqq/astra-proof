"""Keep the counts and file references in the published guides honest."""
from collections import Counter
import json
from pathlib import Path
import re
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PackageTest(unittest.TestCase):
    def test_prompts_match_skills(self):
        names = set()
        for skill in ROOT.glob("skills/*/SKILL.md"):
            _, config, body = skill.read_text(encoding="utf-8").split("---", 2)
            name = skill.parent.name
            self.assertIn(f"name: {name}\n", config)
            self.assertIn('description: "', config)
            self.assertTrue(body.strip())
            names.add(name)
        self.assertEqual(len(names), 16)
        prompts = (ROOT / "PROMPTS.md").read_text(encoding="utf-8")
        numbers = re.findall(r"^### (\d+)$", prompts, re.M)
        self.assertEqual(numbers, [f"{i:02}" for i in range(1, 49)])
        self.assertEqual(Counter(re.findall(r"\$(proof-[a-z-]+)", prompts)), {n: 3 for n in names})

    def test_guides_resolve_locally(self):
        for guide in ROOT.glob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", guide.read_text(encoding="utf-8")):
                if target.startswith("https://"):
                    continue
                path = (guide.parent / target).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.exists(), str(path))

    def test_plugins_point_to_the_pack(self):
        source = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        plugin = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(source["plugins"][0]["name"], plugin["name"])
        self.assertEqual((ROOT / source["plugins"][0]["source"]["path"]).resolve(), ROOT)
        self.assertEqual((ROOT / plugin["skills"]).resolve(), ROOT / "skills")

    def test_agent_and_profile_configuration(self):
        agents = list(ROOT.glob("agents/*.toml"))
        self.assertEqual(len(agents), 5)
        for path in agents:
            role = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(role["name"], path.stem)
            self.assertTrue(role["description"] and role["developer_instructions"])
        profiles = list(ROOT.glob("profiles/*.config.toml"))
        self.assertEqual(len(profiles), 3)
        for path in profiles:
            profile = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(profile["model"], "gpt-6.3-astra")
            if "review" in path.name:
                self.assertEqual(profile["sandbox_mode"], "read-only")


if __name__ == "__main__":
    unittest.main()
