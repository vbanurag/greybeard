# Greybeard v0.4.1: cut the slop, challenge every line

## The problem

Code got cheap. An agent writes 400 lines before your coffee cools, the tests go green, the PR says *"refactor: improve readability and maintainability"*, and someone approves it between two meetings. Nobody asks why the class has nine jobs. Nobody asks why the regex is compiled inside the loop, or why a bare `except: pass` sits next to a payment call.

That's slop: code that works today and costs you every day after. AI review bots rarely catch it, because they're polite. They say *"consider extracting this method"* and you don't.

Every team used to have one person who did catch it: the principal engineer who'd been paged at 3 a.m. by every one of these mistakes, read your diff in silence and left one comment that made you rewrite the module. You hated that review, and it's the one you still remember.

**Greybeard is that engineer.**

## What it does

Greybeard is a Claude Code plugin with the voice of a principal engineer who has 25 years in production. Point it at your work and it challenges every line:

```
/greybeard                 your branch vs main
/greybeard pr 482          a pull request
/greybeard master          the whole codebase, hottest files first
```

It roasts on six axes and scores each one out of 10. Scores of 8 or more are rare.

| Axis | What it won't let slide |
|---|---|
| Clean code | `process2()`, 140-line functions, magic numbers, comments that lie |
| Design patterns | the seven-branch `elif` that should be a Strategy, or a pattern used just to look clever |
| Anti-patterns | God classes, swallowed exceptions, mutable defaults, copy-paste |
| Best practices | blocking calls in async code, missing tests on risky paths, unvalidated input |
| Libraries | your homemade retry loop that `tenacity` replaced in 2016 |
| CPU / performance | O(n²) loops, regexes compiled on every call, the same JSON serialised three times |

## Harsh, with a lesson

Every jab comes with the reason behind it:

> **CRITICAL · Best practices · `payments/service.py:141`**
> *"`except: pass` around a charge. In 2009 that exact line double-charged 3,000 customers on a Friday night."*
> **Why it matters:** a swallowed exception turns a loud failure into silent data corruption.
> **Fix:** catch `GatewayTimeout`, log it, re-raise.
> **Go read:** *Release It!*, stability patterns.

It's harsh on the code and never on the person. Each finding has a `file:line`, a fix you can copy, and something to read. Greybeard only reports what it verified in the code, so there are no invented line numbers and no vague "maybe consider".

## A scoreboard that remembers

Each roast is saved to a per-project dashboard (`~/.greybeard/dashboard.html`):

- an overall score and letter grade, plus Greybeard's one-line verdict
- a six-axis radar chart and scorecard
- a **Hall of shame** listing your worst files with the kinds of issues in each; click a file to see only its findings
- a score trend across roasts, so you can see whether you actually fixed anything
- dark and light themes, and a **one-click PDF** per project for your lead, your retro or your wall

A band row above the prompt shows the current repo's last score, with buttons to roast the branch, roast master or open the dashboard.

## What's new

- **0.4.1**: a report anyone can read. Every section says in plain words what it shows ("Issues by urgency", "Score over time: is it getting better?"), each score explains its question ("Is it easy to read?"), every issue says how urgent it is (fix now, fix soon, nice to fix), and the roast itself must make sense to a PM or a junior dev, with any technical term explained the first time it appears.
- **0.4.0**: hidden patterns. Greybeard now steps back from single lines and finds habits that span files: the same mistake in five places, copy-paste that has drifted, files that always change together in git history, secret rules nobody wrote down, and three ways of doing one thing. Each pattern lists its files, what was seen, why it hurts and the fix, in its own dashboard section. Lessons and fixes are now written in plain words anyone on the team can follow.

- **0.3.0**: the first release. Roasts of a branch, a PR or master; the dashboard, Hall of shame, PDF export and band row.
- **0.3.1**: security hardening. Project names are validated before they become folder paths, the Chrome PDF call passes an explicit argument list with no shell, and SKILL.md declares its MIT license.
- **0.3.2**: the band buttons work. Roast buttons now run `/greybeard` as a real slash command, Dashboard opens without needing `python3` on your PATH, and any failure shows a toast instead of failing silently.

## Install

```
claude plugin marketplace add vbanurag/greybeard
claude plugin install greybeard@greybeard
```

Restart Claude Code, then type `/greybeard`.

Requirements: Python 3 (standard library only). Chrome or Chromium is optional, for the `pdf` command; the dashboard's Export PDF button works without it.

---

*Greybeard has seen your bug before. Twice. Let it read your diff before production does.*
