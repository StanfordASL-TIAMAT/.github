#!/usr/bin/env python3
"""mirror -- copy the RSS templates from StanfordASL-TIAMAT (the source of truth) to other orgs.

For each target org and each template (rss-paper-template, rss-project-template,
rss-code-template) this:
  1. clones the source template and the target's copy (creating the target repo,
     private and marked as a template, if it doesn't exist yet),
  2. replaces the target's files with the source's, then applies the target's
     substitutions (org name, reviewers, advisor team),
  3. for rss-project-template, builds the README from this repo's org-page guide
     (quick start, flow chart, stage screenshots) followed by the project README,
  4. commits "update to template" and pushes (a normal push, never forced).
Edit the templates in StanfordASL-TIAMAT only: the next mirror overwrites edits made
in a target org. Dry run by default; --apply pushes.

Needs: gh (logged in, admin of each target org), git, python >= 3.8.
  python3 mirror.py            # dry run: what would change in each target
  python3 mirror.py --apply
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_ORG = "StanfordASL-TIAMAT"
TEMPLATES = ("rss-paper-template", "rss-project-template", "rss-code-template")

# Per-target settings. Each (file, old, new) must match in the source, so a template
# edit that breaks a substitution stops the mirror instead of leaking TIAMAT text.
SINGLE_REVIEWER = {   # orgs where Rosario reviews and there is no advisor team
    "reviewers": "Rosario",
    "subs": [
        ("rss-project-template", "tools/new-project.sh",
         "ADVISOR_TEAM=${ADVISOR_TEAM:-advising}", "ADVISOR_TEAM=${ADVISOR_TEAM:-}"),
        ("rss-project-template", "SETUP.md",
         "3. **GitHub access**: nothing to do. `new-project.sh` gave the `advising` team Maintain on\n"
         "   both repos (if it printed a warning instead, tell the advisor).",
         "3. **GitHub access**: nothing to do. Every member of the org can already open both repos."),
    ],
    "guide_subs": [
        ("Rosario's or Yousef's OK", "Rosario's OK"),
        ("Rosario and Yousef", "Rosario"),
    ],
}

# The source's own rss-project-template README gets the same guide (no substitutions).
SOURCE_CFG = {"reviewers": "Rosario & Yousef", "subs": [], "guide_subs": []}

TARGETS = {
    "ember-center-berkeley": SINGLE_REVIEWER,
    "UW-Lab": SINGLE_REVIEWER,
}

KEEP = None   # --keep DIR: save the dry-run trees for inspection
GIT_ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_COUNT": "2",
           "GIT_CONFIG_KEY_0": "credential.https://github.com.helper", "GIT_CONFIG_VALUE_0": "",
           "GIT_CONFIG_KEY_1": "credential.https://github.com.helper",
           "GIT_CONFIG_VALUE_1": "!gh auth git-credential"}


def run(cmd, cwd=None, check=True, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env or GIT_ENV)
    if check and r.returncode:
        sys.exit(f"mirror: {' '.join(map(str, cmd))}: {(r.stderr or r.stdout).strip()[-400:]}")
    return r


def text_files(root):
    for f in run(["git", "ls-files"], cwd=root).stdout.splitlines():
        p = root / f
        try:
            yield p, p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, IsADirectoryError):
            pass


def guide(target, cfg, work):
    """The org-page guide, rewritten for a template README in the target org."""
    md = (HERE / "profile" / "README.md").read_text()
    start, end = md.index("## :rotating_light: START HERE"), md.index("<!-- end of guide")
    g = md[start:end]
    for old, new in cfg["guide_subs"]:
        if old not in g:
            sys.exit(f"mirror: guide substitution no longer matches: {old!r}")
        g = g.replace(old, new)
    # in the template's own README, "the steps by hand" are further down, not another repo
    self_link = (f"Setting up without an agent? The manual steps are in the "
                 f"[rss-project-template](https://github.com/{SOURCE_ORG}/rss-project-template) README.\n"
                 "Skip them if the agent did the setup.")
    if self_link not in g:
        sys.exit("mirror: guide no longer has the 'manual steps' line")
    g = g.replace(self_link, "Setting up without an agent? See **Setup by hand** under **Extra Info** at the bottom.\n"
                             "Skip it if the agent did the setup.")
    g = g.replace(SOURCE_ORG, target)
    g = g.replace('src="flow/', 'src="docs/guide/flow/')
    g = re.sub(r'(src|href)="stages/', r'\1="docs/guide/stages/', g)
    # flow chart images for this org
    env = {**os.environ, "FLOW_ORG": target, "FLOW_REVIEWERS": cfg["reviewers"],
           "FLOW_OUT": str(work / "flow")}
    run([sys.executable, str(HERE / "make_flow.py")], env=env)
    return g


def write_readme(repo, g, work):
    """README = the guide (its START HERE heading is the title), then the Extra Info dropdown."""
    readme = (repo / "README.md").read_text()
    body = readme[readme.index("<details>\n<summary><b>Extra Info</b></summary>"):]
    (repo / "README.md").write_text(g.replace("## :rotating_light:", "# :rotating_light:", 1) + body)
    gd = repo / "docs" / "guide"
    shutil.copytree(work / "flow", gd / "flow", dirs_exist_ok=True)
    (gd / "stages").mkdir(parents=True, exist_ok=True)
    for png in (HERE / "profile" / "stages").glob("*.png"):
        shutil.copy2(png, gd / "stages" / png.name)


def source_readme(apply):
    """Give the source org's rss-project-template README the same guide as the copies."""
    work = Path(tempfile.mkdtemp(prefix="mirror-src-"))
    try:
        repo = work / "src"
        run(["git", "clone", "-q", f"https://github.com/{SOURCE_ORG}/rss-project-template.git", str(repo)])
        write_readme(repo, guide(SOURCE_ORG, SOURCE_CFG, work), work)
        run(["git", "add", "-A"], cwd=repo)
        stat = run(["git", "diff", "--cached", "--shortstat"], cwd=repo).stdout.strip()
        if not stat:
            return "README guide already current"
        if not apply:
            return f"would update README guide: {stat}"
        run(["git", "commit", "-qm", "README: the process guide (flow chart and stages, from the org page)"], cwd=repo)
        run(["git", "push", "-q", "origin", "HEAD"], cwd=repo)
        return f"updated README guide: {stat}"
    finally:
        shutil.rmtree(work, ignore_errors=True)


def mirror_one(target, cfg, name, work, apply):
    src, dst = work / f"src-{name}", work / f"dst-{name}"
    run(["git", "clone", "-q", "--depth", "1", f"https://github.com/{SOURCE_ORG}/{name}.git", str(src)])
    sha = run(["git", "rev-parse", "--short", "HEAD"], cwd=src).stdout.strip()
    full = f"{target}/{name}"
    exists = run(["gh", "repo", "view", full], check=False).returncode == 0
    if exists:
        run(["git", "clone", "-q", f"https://github.com/{full}.git", str(dst)])
    else:   # built locally first; the GitHub repo is created only with --apply
        dst.mkdir()
        run(["git", "init", "-q", "-b", "main"], cwd=dst)
        run(["git", "remote", "add", "origin", f"https://github.com/{full}.git"], cwd=dst)

    # replace the target's files with the source's
    if run(["git", "ls-files"], cwd=dst).stdout.strip():
        run(["git", "rm", "-rq", "."], cwd=dst)
    files = run(["git", "ls-files"], cwd=src).stdout.splitlines()
    for f in files:
        (dst / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / f, dst / f)
    for file_repo, f, old, new in cfg["subs"]:
        if file_repo != name:
            continue
        p = dst / f
        s = p.read_text()
        if old not in s:
            sys.exit(f"mirror: substitution in {name}/{f} no longer matches: {old[:60]!r}")
        p.write_text(s.replace(old, new))
    for p, s in text_files(src):
        q = dst / p.relative_to(src)
        t = q.read_text(encoding="utf-8")
        if SOURCE_ORG in t:
            q.write_text(t.replace(SOURCE_ORG, target))
    if name == "rss-project-template":
        g = guide(target, cfg, work)
        readme = (dst / "README.md").read_text()
        write_readme(dst, g, work)
    run(["git", "add", "-A"], cwd=dst)
    leaks = [l for l in run(["git", "grep", "-n", "-I", "--cached", "-E", "TIAMAT|Stanford|Yousef|advising"],
                            cwd=dst, check=False).stdout.splitlines()]
    if leaks:
        sys.exit(f"mirror: {full} would still mention the source org or its people:\n  " + "\n  ".join(leaks[:10]))
    stat = run(["git", "diff", "--cached", "--shortstat"], cwd=dst).stdout.strip()
    if exists and not stat:
        return f"already current with {SOURCE_ORG}/{name}@{sha}"
    if not apply:
        if KEEP:
            shutil.copytree(dst, KEEP / f"{target}-{name}", ignore=shutil.ignore_patterns(".git"))
        return f"would {'update' if exists else 'create (private template)'}: {stat}"
    if not exists:
        run(["gh", "repo", "create", full, "--private",
             "--description", f"RSS 2027 {name.split('-')[1]} template"])
        run(["gh", "repo", "edit", full, "--template"])
    # The target's history doesn't name the source org: one plain message per update.
    run(["git", "commit", "-qm", "update to template"], cwd=dst)
    run(["git", "push", "-q", "-u", "origin", "HEAD:main"], cwd=dst)
    return f"{'created' if not exists else 'updated'}: {stat}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="create/push (default: dry run)")
    ap.add_argument("--only", choices=sorted(TARGETS), help="one target org")
    ap.add_argument("--keep", type=Path, help="dry run: save the would-be repo trees here")
    a = ap.parse_args()
    global KEEP
    KEEP = a.keep
    # first the source README, so the copies are built from the current source
    print(f"{SOURCE_ORG}/rss-project-template: {source_readme(a.apply)}", flush=True)
    for target, cfg in TARGETS.items():
        if a.only and target != a.only:
            continue
        work = Path(tempfile.mkdtemp(prefix="mirror-"))
        try:
            for name in TEMPLATES:
                print(f"{target}/{name}: {mirror_one(target, cfg, name, work, a.apply)}", flush=True)
        finally:
            shutil.rmtree(work, ignore_errors=True)
    if not a.apply:
        print("\nDry run: nothing was pushed. Re-run with --apply.")


if __name__ == "__main__":
    main()
