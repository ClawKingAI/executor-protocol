"""Generate an auditable index and run the real example program for every surface."""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
GROUPS={
    "A": "openai-responses openai-chat-completions openai-assistants custom-gpt chatgpt-custom-instructions anthropic-messages claude-projects claude-md gemini gems grok mistral llama qwen deepseek hermes open-models ollama lm-studio llama-cpp vllm openrouter",
    "B": "codex claude-code claude-hooks cursor windsurf cline roo aider github-copilot continue zed",
    "C": "langchain langgraph llamaindex crewai autogen semantic_kernel openai_agents vercel-ai-sdk haystack dspy smolagents",
    "D": "mcp",
    "E": "claude-skills openai-gpt-actions chatgpt-apps gemini-extensions chrome firefox safari",
    "F": "node-proxy python-proxy cloudflare-worker vercel-edge",
    "G": "js-sdk react swift kotlin electron tauri voice slack discord telegram whatsapp sms",
}
TITLES=["Model instructions","Coding tools","Frameworks","Model Context Protocol",
        "Skills and extensions","Gateways","Products and delivery"]


def row(area,slug):
    directory=ROOT/"adapters"/slug
    path,=directory.glob("example.*")
    test="tests/test_surfaces_ab.py"
    if area=="C":
        test="tests/frameworks.test.mjs" if path.suffix==".mjs" else "tests/test_frameworks.py"
    if area in ("D","E") and slug!="claude-skills":
        test="tests/extensions.test.mjs"
    if area=="F":
        test="tests/test_proxy.py" if slug=="python-proxy" else "tests/proxy.test.mjs"
    if area=="G":
        test=f"packages/{slug}/test.sh" if slug in ("swift","kotlin") else "tests/products.test.mjs"
    title=(ROOT/"docs"/(slug+".md")).read_text().splitlines()[0].lstrip("# ")
    command="python3 "+str(path.relative_to(ROOT)) if path.suffix==".py" else "node "+str(path.relative_to(ROOT))
    if slug in ("swift","kotlin"):
        command="sh adapters/"+slug+"/run.sh"
    return dict(area=area,slug=slug,title=title,test=test,example=str(path.relative_to(ROOT)),command=command)


def index(rows):
    lines=["# Adapter directory","","Run from the repository root with Python 3.10+ and Node 22+. "
           "Set PYTHONPATH to packages/pypi and the repository root. The native examples require their own compilers. "
           "These examples run locally. Passing one verifies only the boundary described in its guide.",
           "","Run every example with the test command in [Contributing](../CONTRIBUTING.md)."]
    for title,area in zip(TITLES,GROUPS):
        lines.extend(["",f"## {area}. {title}","","| Guide | Run | Test |","|---|---|---|"])
        for r in rows:
            if r["area"]==area:
                tick=chr(96)
                lines.append(f"| [{r['title']}]({r['slug']}.md) | {tick}{r['command']}{tick} | [Test](../{r['test']}) |")
    return "\n".join(lines)+"\n"


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--run",choices=["all","portable","native"])
    opts=parser.parse_args()
    rows=[row(a,s) for a,slugs in GROUPS.items() for s in slugs.split()]
    for dest,content in [("surfaces.json",json.dumps(rows,indent=2,ensure_ascii=False)+"\n"),
                         ("adapters.md",index(rows))]:
        file=ROOT/"docs"/dest
        if opts.write:
            file.write_text(content,encoding="utf-8")
        elif file.read_text(encoding="utf-8")!=content:
            raise SystemExit("Adapter index drift. Run python3 scripts/surfaces.py --write")
    count=0
    for r in rows:
        native=r["slug"] in ("swift","kotlin")
        if opts.run not in ("all","native" if native else "portable"):
            continue
        run=subprocess.run(r["command"].split(),cwd=ROOT,timeout=180,stdin=subprocess.DEVNULL,
            capture_output=True,env={**os.environ,"PYTHONPATH":os.pathsep.join(["packages/pypi","."])})
        if run.returncode or not run.stdout.strip():
            raise SystemExit("Failed "+r["slug"]+" "+run.stderr.decode(errors="replace")[:300])
        count+=1
        print("PASS",r["command"],len(run.stdout),"output bytes",flush=True)
    print(len(rows),"indexed,",count,"executed")


if __name__=="__main__":
    main()
