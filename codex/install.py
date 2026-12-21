#!/usr/bin/env python3
"""Render Mission Loop from the shared plugin and install it for the current user."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent / "plugins" / "mission-loop"
ROLES = {"intent": ("reader",), "start": ("planner", "executor", "validator")}
DESCRIPTIONS = {
    "intent": "Draft or revise a Mission Loop intent, review gaps with independent readers and record approval.",
    "setup": "Set up Mission Loop project instructions, commands and validation gates in Codex.",
    "start": "Explicitly start or resume one ready Mission Loop mission through validation and pull request.",
    "status": "Report Mission Loop progress, drafts, blocked attempts and pending reviews without changing files.",
}


def read(path):
    return path.read_text(encoding="utf-8")


def split_prompt(path):
    header, body = read(path).removeprefix("---\n").split("\n---\n", 1)
    return header, body.strip()


def replace_section(body, heading, following, replacement):
    """Fail during rendering if the shared section boundaries have changed."""
    before, section = body.split("## " + heading + "\n")
    _, after = section.split("## " + following + "\n")
    return before + replacement.strip() + "\n\n## " + following + "\n" + after


def adapt(text):
    text = re.sub(r"/mission-loop:(intent|setup|start|status)\b", r"$mission-loop-\1", text)
    text = re.sub(r"`mission-loop:(reader|planner|executor|validator)`", r"`mission-loop-\1`", text)
    return text.replace("Things Claude gets wrong", "Things Codex gets wrong")


def skill_body(command, body):
    if command == "setup":
        # Private notes are loaded explicitly. Git handling is in the Codex file selection rules.
        body = body.replace("both files load into the same session", "read both files together")
        body = body.replace("`CLAUDE.local.md`", "`AGENTS.local.md`").replace("`CLAUDE.md`", "`AGENTS.md`")
        body = body.replace(" a `AGENTS", " an `AGENTS")
        body = replace_section(body, "Which file", "Explore", read(HERE / "setup.md"))
        before, rest = body.split("- If git does not already ignore ")
        _, after = rest.split("## Ready for a mission")
        body = before.rstrip() + "\n\n## Ready for a mission" + after
    else:
        body = body.replace("`CLAUDE.md`", "`AGENTS.md`, `AGENTS.override.md` or `CLAUDE.md`")

    if command == "start":
        body, args = body.split("Arguments: `$ARGUMENTS`")
        _, scope = args.split("## Scope\n")
        body += read(HERE / "start.md") + "\n## Scope\n" + scope
    if command == "status":
        before, after = body.split("Nothing else. No specs")
        body = before + read(HERE / "status.md") + "\nNo specs" + after
    if command in ROLES:
        intro, rest = body.split("\n## ", 1)
        dispatch = read(HERE / "dispatch.md").replace("ROLE", ROLES[command][0])
        body = "\n\n".join([intro.strip(), read(HERE / "context.md").strip(), dispatch.strip(), "## " + rest])
    return adapt(body) + "\n"


def render():
    """Return relative paths and bytes. No dependency on the checkout after installation."""
    files = {}
    for command, description in DESCRIPTIONS.items():
        name = "mission-loop-" + command
        source = PLUGIN / "skills" / command
        target = Path("skills") / name
        _, body = split_prompt(source / "SKILL.md")
        header = f"---\nname: {name}\ndescription: {description}\n---\n\n"
        files[target / "SKILL.md"] = header + skill_body(command, body)
        if command == "start":
            files[target / "agents/openai.yaml"] = "policy:\n  allow_implicit_invocation: false\n"
        for file in source.rglob("*.md"):
            if file.name != "SKILL.md":
                files[target / file.relative_to(source)] = adapt(read(file)).replace(
                    "In a CLAUDE.local.md", "In an AGENTS.local.md")
        for role in ROLES.get(command, ()):
            header, prompt = split_prompt(PLUGIN / "agents" / (role + ".md"))
            summary = re.search(r"^description: (.+)$", header, re.M).group(1)
            prompt = adapt(prompt) + "\n\n" + read(HERE / "context.md")
            files[target / "references" / (role + ".md")] = prompt
            # JSON basic strings with literal Unicode are valid TOML basic strings.
            fields = {"name": "mission-loop-" + role, "description": summary,
                      "developer_instructions": prompt}
            files[Path("agents") / f"mission-loop-{role}.toml"] = "".join(
                f"{key} = {json.dumps(value, ensure_ascii=False)}\n" for key, value in fields.items())
    return {path: value.encode("utf-8") for path, value in files.items()}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with temp:
            temp.write(data)
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def install(action):
    home = Path.home()
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex").expanduser()
    roots = {"skills": home / ".agents/skills", "agents": codex / "agents"}
    receipt = codex / "mission-loop.json"
    version = json.loads(read(PLUGIN / ".claude-plugin/plugin.json"))["version"]
    files = render()
    paths = {key: roots[key.parts[0]].joinpath(*key.parts[1:]) for key in files}
    hashes = {str(path): hashlib.sha256(files[key]).hexdigest() for key, path in paths.items()}
    record = {"version": version, "files": hashes}
    previous = json.loads(read(receipt)) if receipt.exists() else {}
    old = previous.get("files", {})
    if receipt.is_symlink() or (receipt.exists() and set(previous) != set(record)) or set(old) - hashes.keys():
        sys.exit(f"Unexpected installation layout. Review {receipt} before continuing.")
    if action == "uninstall" and not receipt.exists():
        sys.exit("No Mission Loop installation receipt found.")
    if action == "check":
        if previous != record or any(not p.is_file() or p.read_bytes() != files[k] for k, p in paths.items()):
            sys.exit("Installed Mission Loop differs from this checkout or is missing.")
        print(f"Mission Loop {version} matches all {len(files)} installed files.")
        return

    # Preflight every target before changing any file. Only manage known outputs.
    for key, path in paths.items():
        relative = path.relative_to(roots[key.parts[0]])
        if any((roots[key.parts[0]] / part).is_symlink() for part in relative.parents):
            sys.exit(f"Refusing to write through a symlink under {path.parent}")
        if not path.exists() and not path.is_symlink():
            continue
        owned = path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == old.get(str(path))
        if path.is_symlink() or not owned:
            sys.exit(f"Preserving existing or locally edited file: {path}")
    if action == "uninstall":
        for path in paths.values():
            if str(path) in old:
                path.unlink(missing_ok=True)
        for directory in sorted({p.parent for p in paths.values()} - set(roots.values()), reverse=True):
            if directory.is_dir() and not any(directory.iterdir()):
                directory.rmdir()
        receipt.unlink(missing_ok=True)
        print("Removed Mission Loop from Codex.")
        return
    for key, path in paths.items():
        write(path, files[key])
    write(receipt, (json.dumps(record, indent=2) + "\n").encode())
    print(f"Installed Mission Loop {version} in {roots['skills']} and {roots['agents']}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "check", "uninstall"))
    install(parser.parse_args().action)
