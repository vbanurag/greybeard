# code-roast

Claude Code plugin: `/code-roast [branch [name] | pr <n> | master]` tears down your code on six axes
(clean code, design patterns, anti-patterns, best practices, libraries, CPU) and adds the result to a
per-project dashboard at `~/.code-roast/dashboard.html`, exportable to PDF.

Install:
    claude plugin marketplace add ~/Desktop/project/code-roast
    claude plugin install code-roast@code-roast

After edits, bump `version` in `.claude-plugin/plugin.json` and run `claude plugin update code-roast@code-roast`.
