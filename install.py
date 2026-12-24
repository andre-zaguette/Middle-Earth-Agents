#!/usr/bin/env python3
"""Install Middle-Earth agents for Claude Code, Codex and Gemini/Antigravity.

Builds self-contained skills and subagents into ./build and symlinks them into
the user's home. Never overwrites a file that this installer did not create.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
AGENTS = ("gandalf", "bilbo", "galadriel", "radagast", "elrond", "celebrimbor",
          "beorn", "boromir", "narvi", "cirdan", "palantir")
TOOLS = ("claude", "codex", "gemini")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def split_frontmatter(text: str) -> tuple[str, str, str]:
    """Return (name, description, body) of a SKILL.md."""
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        raise ValueError("SKILL.md without frontmatter")
    fields = dict(line.split(": ", 1) for line in match[1].splitlines() if ": " in line)
    return fields["name"], fields["description"], match[2].strip()


def frontmatter(name: str, description: str) -> str:
    # JSON strings are valid YAML strings, so ": " in a description is safe
    return f"---\nname: {name}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---"


def runtime_rules(agent: str, skill_dir: Path) -> str:
    rules = [
        "- Non-trivial session: add an entry to `QUEST_PROGRESS.md` in the root of the project "
        "being worked on (create it if missing), never in Middle-Earth-Agents.",
        f"- Relative paths in this text are inside `{skill_dir}`.",
        f"- Quality gate: `{ROOT / 'agents/boromir/scripts/horn-of-gondor.sh'} \"<change>\"` "
        "from the project or package folder. Exit 0 passed, 1 failed, 2 nothing verified.",
    ]
    if (skill_dir / "scripts/mithril-armor.py").is_file():
        rules.append(f"- Security scan: `python3 {skill_dir}/scripts/mithril-armor.py` (run from the project root)")
    if agent == "gandalf":
        rules.append(f"- Lessons across projects: read and add to `{ROOT / 'COUNCIL.md'}` (local file, never committed; no project secrets)")
    return "\n".join(rules)


def skill_name(agent: str) -> str:
    return "gandalf-the-grey" if agent == "gandalf" else agent


def copy(source: Path, target: Path) -> None:
    if source.is_dir():
        shutil.copytree(source, target, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))


def build(agent: str, out: Path) -> None:
    """One source per agent: fellowship/<agent>.md plus the shared rules."""
    source = ROOT / "agents" / agent
    name, description, body = split_frontmatter(read(ROOT / "fellowship" / f"{agent}.md"))
    skill_dir = out / "skills" / name
    copy(source / "scripts", skill_dir / "scripts")
    if agent == "narvi":
        copy(source / "templates", skill_dir / "templates")
    if agent == "bilbo":
        copy(source / "packages/bilbo/targets/claude/bilbo/assets", skill_dir / "assets")

    common = read(ROOT / "fellowship/_common.md")
    full = f"{body}\n\n{common}\n{runtime_rules(agent, skill_dir)}"
    write(skill_dir / "SKILL.md", f"{frontmatter(name, description)}\n\n{full}")

    markdown = f"{frontmatter(name, description)}\n\n{full}"
    write(out / "claude" / f"{name}.md", markdown)
    write(out / "gemini" / f"{name}.md", markdown)
    write(out / "codex" / f"{name}.toml", "\n".join(
        f"{key} = {json.dumps(value, ensure_ascii=False)}"  # JSON string = TOML basic string
        for key, value in (("name", name), ("description", description),
                           ("developer_instructions", full))))


def links(home: Path, tools: list[str], out: Path) -> list[tuple[Path, Path]]:
    """(link, target) pairs. Codex and Antigravity share ~/.agents/skills."""
    skill_roots = {"claude": home / ".claude/skills",
                   "codex": home / ".agents/skills",
                   "gemini": home / ".agents/skills"}
    agent_files = {"claude": (home / ".claude/agents", "md"),
                   "codex": (home / ".codex/agents", "toml"),
                   "gemini": (home / ".gemini/config/agents", "md")}
    result: dict[Path, Path] = {}
    for tool in tools:
        for agent in AGENTS:
            result[skill_roots[tool] / skill_name(agent)] = out / "skills" / skill_name(agent)
            folder, extension = agent_files[tool]
            file = f"{skill_name(agent)}.{extension}"
            result[folder / file] = out / tool / file
    return list(result.items())


def ours(link: Path, target: Path) -> bool:
    return link.is_symlink() and link.readlink() == target


def remove_stale(pairs: list[tuple[Path, Path]], out: Path) -> None:
    """Drop links we created in earlier versions that are no longer part of the set."""
    wanted = {link for link, _ in pairs}
    for folder in {link.parent for link, _ in pairs}:
        for link in folder.iterdir() if folder.is_dir() else ():
            if link not in wanted and link.is_symlink() and link.readlink().is_relative_to(out):
                link.unlink()
                print(f"removed  {link} (obsolete)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool", action="append", choices=TOOLS, help="default: all")
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--build", type=Path, default=BUILD, help="where generated files go")
    parser.add_argument("--uninstall", action="store_true")
    args = parser.parse_args(argv)
    out = args.build.resolve()
    pairs = links(args.home, args.tool or list(TOOLS), out)

    if args.uninstall:
        for link, target in pairs:
            if ours(link, target):
                link.unlink()
                print(f"removed  {link}")
        return 0

    shutil.rmtree(out, ignore_errors=True)
    for agent in AGENTS:
        build(agent, out)
    council = ROOT / "COUNCIL.md"
    if not council.exists():
        shutil.copyfile(ROOT / "docs/COUNCIL.template.md", council)
    if not args.tool:
        remove_stale(pairs, out)
    skipped = 0
    for link, target in pairs:
        if ours(link, target):
            print(f"ok       {link}")
        elif link.exists() or link.is_symlink():
            print(f"SKIPPED  {link} (already exists, not ours)")
            skipped += 1
        else:
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(target)
            print(f"linked   {link}")
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main())
