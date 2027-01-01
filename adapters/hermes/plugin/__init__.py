"""Optional Hermes plugin. Installed by scripts/agent-ready/install.sh."""
import json
from pathlib import Path

SKILLS = json.loads('{"executor-protocol": {"path": "adapters/claude-skills/SKILL.md", "description": "Execute authorized tasks and return a four-line, evidence-backed report. Use for verifiable command results or mechanical blockers."}, "repo-guide": {"path": "skills/repo-guide/SKILL.md", "description": "Set up Executor Protocol, run its local checks, find the matching adapter, and change protocol files without dropping existing surfaces."}}')

def register(ctx):
    here = Path(__file__).resolve().parent
    installed = here / "skills"
    candidates = [installed] if installed.is_dir() else []
    for name, info in SKILLS.items():
        path = installed / name / "SKILL.md" if candidates else here.parents[2] / info["path"]
        if not path.is_file():
            raise FileNotFoundError(f"Hermes skill missing: {path}")
        ctx.register_skill(name, path, description=info["description"])
