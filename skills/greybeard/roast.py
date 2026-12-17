#!/usr/bin/env python3
"""greybeard: store roast JSON per project, render the dashboard, export PDF. Stdlib only.

Usage: roast.py add <file.json> | render | open | pdf <project> | selftest
"""
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
from datetime import datetime
from pathlib import Path

HOME = Path.home() / ".greybeard"
DATA = HOME / "data"
DASH = HOME / "dashboard.html"
TEMPLATE = Path(__file__).with_name("dashboard.html")
PROJECT_NAME = re.compile(r"^[A-Za-z0-9._-]{1,100}$")  # it becomes a folder name: no slashes, no ".."
CATEGORIES = ("clean_code", "design_patterns", "anti_patterns", "best_practices", "libraries", "cpu")
SEVERITIES = ("critical", "major", "minor")
CHROME = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "chromium", "chromium-browser",
)


def validate(r: dict) -> None:
    for key in ("project", "scope", "verdict", "scores", "findings"):
        assert key in r, f"missing '{key}'"
    assert PROJECT_NAME.match(r["project"]) and r["project"] not in (".", ".."), "project must be a plain folder name (letters, digits, . _ -)"
    assert r["scope"].get("mode") in ("branch", "pr", "master"), "scope.mode must be branch|pr|master"
    for c in CATEGORIES:
        s = r["scores"].get(c)
        assert isinstance(s, (int, float)) and 0 <= s <= 10, f"scores.{c} must be 0-10"
    for i, f in enumerate(r["findings"]):
        assert f.get("category") in CATEGORIES, f"findings[{i}].category invalid: {f.get('category')}"
        assert f.get("severity") in SEVERITIES, f"findings[{i}].severity invalid: {f.get('severity')}"
        for k in ("file", "title", "roast", "lesson", "fix"):
            assert f.get(k), f"findings[{i}].{k} missing"
    for i, p in enumerate(r.get("patterns", [])):
        assert p.get("severity") in SEVERITIES, f"patterns[{i}].severity invalid: {p.get('severity')}"
        assert isinstance(p.get("files"), list) and p["files"], f"patterns[{i}].files must be a non-empty list"
        for k in ("name", "seen", "why", "fix"):
            assert p.get(k), f"patterns[{i}].{k} missing"


def add(path: str) -> Path:
    r = json.loads(Path(path).read_text())
    validate(r)
    r.setdefault("date", datetime.now().isoformat(timespec="seconds"))
    r["overall"] = round(sum(r["scores"][c] for c in CATEGORIES) / len(CATEGORIES), 1)
    out = DATA / r["project"] / f"{r['date'].replace(':', '-')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)  # so a stale PDF from earlier today cannot pass the check below
    out.write_text(json.dumps(r, indent=2))
    render()
    print(f"stored {out}\noverall {r['overall']}/10 · {len(r['findings'])} findings\ndashboard {DASH}")
    return out


def load_all() -> dict:
    projects = {}
    for d in sorted(DATA.glob("*")) if DATA.exists() else []:
        roasts = [json.loads(p.read_text()) for p in sorted(d.glob("*.json"))]
        if roasts:
            projects[d.name] = roasts
    return projects


def render() -> Path:
    HOME.mkdir(parents=True, exist_ok=True)
    data = json.dumps(load_all()).replace("</", "<\\/")  # keep </script> in roast text from closing the tag
    DASH.write_text(TEMPLATE.read_text().replace("/*__DATA__*/{}", data))
    return DASH


def open_dash() -> None:
    render()
    subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(DASH)], check=False)


def pdf(project: str) -> Path:
    assert project in load_all(), f"no roasts for project '{project}' (have: {', '.join(load_all()) or 'none'})"
    chrome = next((c for c in CHROME if Path(c).exists() or shutil.which(c)), None)
    assert chrome, "Chrome/Chromium not found — use the dashboard's Export PDF button instead"
    render()
    out = HOME / "pdf" / f"{project}-{datetime.now():%Y-%m-%d}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)  # so a stale PDF from earlier today cannot pass the check below
    query = urllib.parse.urlencode({"project": project, "print": 1})
    argv = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=3000",
            "--print-to-pdf=" + str(out), DASH.as_uri() + "?" + query]
    # argv list with shell=False: nothing is parsed by a shell. Chrome can exit non-zero on teardown after writing the PDF.
    subprocess.run(argv, shell=False, capture_output=True, check=False)
    assert out.exists() and out.stat().st_size > 0, "Chrome did not write the PDF — use the dashboard's Export PDF button"
    print(out)
    return out


def selftest() -> None:
    sample = {"project": "x", "scope": {"mode": "branch"}, "verdict": "v",
              "scores": dict.fromkeys(CATEGORIES, 5), "findings": [
                  {"category": "cpu", "severity": "major", "file": "a.py", "title": "t",
                   "roast": "r", "lesson": "l", "fix": "f"}]}
    validate(sample)
    for bad in ("../etc", "a/b", ".."):
        try:
            validate({**sample, "project": bad})
        except AssertionError:
            continue
        raise SystemExit(f"selftest failed: project name {bad!r} accepted")
    pattern = {"name": "n", "severity": "major", "files": ["a.py", "b.py"], "seen": "s", "why": "w", "fix": "f"}
    validate({**sample, "patterns": [pattern]})
    try:
        validate({**sample, "patterns": [{**pattern, "files": []}]})
        raise SystemExit("selftest failed: pattern without files accepted")
    except AssertionError:
        pass
    sample["findings"][0]["category"] = "vibes"
    try:
        validate(sample)
    except AssertionError:
        print("selftest ok")
        return
    raise SystemExit("selftest failed: bad category accepted")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["open"]
    try:
        {"add": lambda: add(args[0]), "render": lambda: print(render()), "open": open_dash,
         "pdf": lambda: pdf(args[0]), "selftest": selftest}[cmd]()
    except AssertionError as e:
        sys.exit(f"roast.py: {e}")
