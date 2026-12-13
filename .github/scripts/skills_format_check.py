#!/usr/bin/env python3
"""Agent Skills format check for CI. Read-only. Needs PyYAML.

Rules come from the open Agent Skills spec (https://agentskills.io/specification):
  every skill is a folder holding SKILL.md with YAML frontmatter;
  `name` = 1-64 chars of a-z, 0-9 and single hyphens, equal to the folder name;
  `description` = 1-1024 chars; optional: license, compatibility (<=500), metadata, allowed-tools.
Fails (exit 1) on any hard error. Soft warnings (extra top-level fields, >500 lines) print but pass,
unless --strict is given.

  python3 .github/scripts/skills_format_check.py [--root .] [--strict]
"""
import argparse, os, re, sys
import yaml

SKIP = {".git", "node_modules", "dist", "build", ".next", "vendor", "__pycache__", "runs"}
SPEC = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NOT_SKILLS = {"README.MD", "AGENTS.MD", "CLAUDE.MD", "INDEX.MD"}


def frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        return None, "missing or unterminated frontmatter"
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return None, "frontmatter YAML does not parse (quote the value if it holds a colon)"
    if not isinstance(fm, dict):
        return None, "frontmatter is not a key: value mapping"
    return fm, None


def check_file(path, folder):
    hard, soft = [], []
    text = open(path, encoding="utf-8", errors="replace").read()
    fm, err = frontmatter(text)
    if err:
        return [err], soft
    name, desc = fm.get("name"), fm.get("description")
    if not name:
        hard.append("missing name")
    else:
        name = str(name)
        if len(name) > 64 or not NAME.match(name):
            hard.append(f"name '{name}' must be lowercase letters, digits and single hyphens (max 64)")
        if name != folder:
            hard.append(f"name '{name}' must equal folder '{folder}'")
    if not desc or not str(desc).strip():
        hard.append("missing description")
    elif len(str(desc)) > 1024:
        hard.append(f"description is {len(str(desc))} chars (max 1024)")
    if "compatibility" in fm and len(str(fm["compatibility"])) > 500:
        hard.append("compatibility over 500 chars")
    body = text[re.match(r"^---\s*\n.*?\n---[ \t]*(\n|$)", text, re.S).end():]
    if re.match(r"\s*name:\s*\S+\s*\n\s*description:", body):
        hard.append("stray second frontmatter block at the top of the body (delete it; keep one block)")
    if isinstance(fm.get("metadata"), dict):
        bad = [k for k, v in fm["metadata"].items() if not isinstance(v, str)]
        if bad:
            soft.append("metadata values should be strings: " + ", ".join(map(str, bad)))
    extra = sorted(set(fm) - SPEC)
    if extra:
        soft.append("extra top-level fields (move under metadata:): " + ", ".join(extra))
    if "metadata" in fm and not isinstance(fm["metadata"], dict):
        soft.append("metadata should be a mapping")
    if text.count("\n") > 500:
        soft.append(f"{text.count(chr(10))} lines (spec recommends under 500; split into references/)")
    return hard, soft


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    n = bad = warn = 0
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP]
        rel = os.path.relpath(dp, root)
        if "SKILL.md" in fns:
            n += 1
            hard, soft = check_file(os.path.join(dp, "SKILL.md"), os.path.basename(dp))
            for h in hard:
                print(f"FAIL {rel}/SKILL.md: {h}")
            for s in soft:
                print(f"warn {rel}/SKILL.md: {s}")
            bad += bool(hard or (a.strict and soft)); warn += bool(soft)
        elif os.path.basename(dp) == "skills" and os.path.exists(os.path.join(root, "plugin.json")) and dp == os.path.join(root, "skills"):
            # Agent Plugins: skills/<name> may be a symlink; it must stay inside the repo and hold a SKILL.md
            for d in sorted(os.listdir(dp)):
                full = os.path.join(dp, d)
                if os.path.islink(full):
                    target = os.path.realpath(full)
                    inside = target.startswith(root + os.sep)
                    if not (inside and os.path.isfile(os.path.join(target, "SKILL.md"))):
                        bad += 1; print(f"FAIL skills/{d}: symlink must point inside the repo to a folder holding SKILL.md")
            for f in fns:
                if f.endswith(".md") and f.upper() not in NOT_SKILLS:
                    n += 1; bad += 1
                    print(f"FAIL {rel}/{f}: loose file; a skill is a folder: {rel}/{f[:-3]}/SKILL.md")
        elif os.path.basename(dp) == "skills":
            for f in fns:
                if f.endswith(".md") and f.upper() not in NOT_SKILLS:
                    n += 1; bad += 1
                    print(f"FAIL {rel}/{f}: loose file; a skill is a folder: {rel}/{f[:-3]}/SKILL.md")
    print(f"skills checked: {n}  failing: {bad}  with warnings: {warn}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
