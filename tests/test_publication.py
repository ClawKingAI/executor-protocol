"""Release artifacts must be navigable and identify the same public packages."""
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


class Publications(unittest.TestCase):
    def test_entry_points(self):
        readme = (ROOT / "README.md").read_text()
        for target in ("docs/adapters.md", "docs/validation.md", "docs/releasing.md",
                       "docs/token-counts.md", "evals/leaderboard.md", "SPEC.md", "MANIFESTO.md"):
            self.assertIn(f"({target})", readme)
            self.assertTrue((ROOT / target).is_file())
        self.assertIn((ROOT / "examples/valid.report.txt").read_text(), readme)
        guide = (ROOT / "docs/releasing.md").read_text()
        for command in ("git push -u origin main", "npm publish", "twine upload",
                        "mcp-publisher login github", "mcp-publisher publish"):
            self.assertIn(command, guide)

    def test_local_links(self):
        for path in ROOT.rglob("*.md"):
            if set(path.relative_to(ROOT).parts) & {".venv", "dist", ".git", "build", ".build", "node_modules"}:
                continue
            for link in re.findall(r'\]\(([^ )]+)\)', path.read_text(encoding="utf-8")):
                if link.startswith(("https://", "http://", "mailto:", "#")):
                    continue
                with self.subTest(file=path.name, link=link):
                    relative = unquote(link.split("#")[0])
                    bases = [path.parent]
                    parts = path.relative_to(ROOT).parts
                    if parts[:1] == ("adapters",) and path.name == "AGENTS.md" and parts[1] in {"codex", "openclaw", "zed"}:
                        bases.append(ROOT)
                    elif parts[:1] == ("adapters",) and len(parts) > 2:
                        bases.append(ROOT.joinpath(*parts[2:]).parent)
                    resolved = [(base / relative).resolve() for base in bases]
                    self.assertTrue(
                        any(file.is_relative_to(ROOT) and file.exists() for file in resolved),
                        str(resolved[0]),
                    )

    def test_registry_metadata(self):
        npm, mcp, registry = [json.loads((ROOT / path).read_text()) for path in
                              ("packages/npm/package.json","mcp-server/package.json","mcp-server/server.json")]
        python = (ROOT / "packages/pypi/pyproject.toml").read_text()
        self.assertIn(f'version = "{npm["version"]}"', python)
        self.assertEqual(mcp["dependencies"][npm["name"]], npm["version"])
        self.assertEqual(mcp["mcpName"], registry["name"])
        self.assertEqual(registry["version"], mcp["version"])
        package, = registry["packages"]
        self.assertEqual(package["version"], mcp["version"])
        self.assertEqual(package["identifier"], mcp["name"])
        self.assertEqual(package["transport"], {"type":"stdio"})
