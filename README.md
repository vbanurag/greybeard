# greybeard

Claude Code plugin: `/greybeard [branch [name] | pr <n> | master]` tears down your code on six axes
(clean code, design patterns, anti-patterns, best practices, libraries, CPU) and adds the result to a
per-project dashboard at `~/.greybeard/dashboard.html`, exportable to PDF.

Install:
    claude plugin marketplace add ~/Desktop/project/greybeard
    claude plugin install greybeard@greybeard

After edits, bump `version` in `.claude-plugin/plugin.json` and run `claude plugin update greybeard@greybeard`.

The band above the prompt shows greybeard's last score for the current repo, with Roast branch / Roast master / Dashboard buttons (it lists under band-dock too).
