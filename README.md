<p align="center"><img src=".claude-plugin/icon.png" width="96" alt="Greybeard"></p>
<h1 align="center">Greybeard</h1>
<p align="center"><b>A principal engineer with 25 years of production scars roasts your code — so you learn something.</b></p>

Claude Code plugin. `/greybeard` tears down a branch, a PR or the whole master branch on six axes, explains every jab, and tracks it all on a per-project dashboard you can export to PDF.

![Dashboard, dark](docs/screenshots/dashboard-dark.png)

## What it roasts

| Axis | Looks for |
|---|---|
| Clean code | naming, long functions, magic numbers, dead code, nesting |
| Design patterns | missing Strategy / Factory / Adapter / DI, or pattern overkill |
| Anti-patterns | God classes, swallowed exceptions, mutable defaults, N+1, copy-paste |
| Best practices | error handling, typing, security, async misuse, missing tests |
| Libraries | hand-rolled code a library does better, dated libs with modern alternatives |
| CPU / perf | O(n²) loops, per-call regex compiles, blocking I/O on the event loop |

Every finding has a severity, `file:line`, a one-line roast, **why it matters**, a **fix**, and what to **go read**.

## Usage

```
/greybeard                  # current branch vs master/main
/greybeard pr 482           # a pull request (gh, or git fetch of pull/<n>/head)
/greybeard master           # whole repo, hottest files first
/greybeard dashboard        # open the dashboard
/greybeard pdf <project>    # PDF report for one project
```

The band above the prompt shows the current repo's last score with **Roast branch**, **Roast master** and **Dashboard** buttons (it also lists under band-dock).

## Dashboard

- Score ring with grade, Greybeard's verdict, six-axis radar and scorecard
- Damage report, score trend across roasts, history picker
- **Hall of shame**: worst files with the kinds of issues in each — click one to see only its findings
- Findings filterable by axis, severity, file and text; one-click copy of every fix
- Light and dark theme; **Export PDF** prints a clean light report for the selected project

| Light theme | Hall of shame → file filter |
|---|---|
| ![Light](docs/screenshots/dashboard-light.png) | ![Hall of shame filter](docs/screenshots/hall-of-shame-filter.png) |

PDF export:

![PDF](docs/screenshots/pdf-export.png)

Screenshots use the fictional demo data in `docs/demo/`.

## Install

```
claude plugin marketplace add ~/Desktop/project/greybeard
claude plugin install greybeard@greybeard
```

Data lives in `~/.greybeard/` (`data/<project>/*.json`, `dashboard.html`, `pdf/`). PDF export uses headless Chrome; without it, use the dashboard's Export PDF button.

After edits, bump `version` in `.claude-plugin/plugin.json` and run `claude plugin update greybeard@greybeard`.
