---
---
Nothing in mach changes state by surprise. Administrative commands print what they would do and act only with `--apply`; work runs stop at approval gates; and anything outward, such as a pull request or a post, is never executed by mach at all: it becomes a ready-to-run handoff for a person.
{: .plain}

### Preview, then apply

Global options go before the command: `--json`, `--dry-run`, `--host H`, `--version`, `--help`. Administrative changes preview first and act with `--apply`. Setup goes further: it prints a complete action plan (scripts, reads, writes and network use) before asking to apply, and `mach setup --json-plan` prints the plan only.

### Exit codes carry the state

| Code | Meaning |
| --- | --- |
| 0 | OK |
| 1 | Warnings |
| 2 | Failure |
| 3 | Waiting for approval |

Exit code 3 lets scripts and schedulers tell a paused run from a failed one.

### Gates in runs and flows

`mach run <file.md>` validates a prompt document's frontmatter, plans the run, records it and executes it. With `approval: before-run` the run waits at a gate first; with `before-apply` the tool runs read-only and waits before writing its output. `mach flow <name>` runs a multi-step recipe in which `gate:` marks an approval stop. A paused run is continued with `mach approve <id>` or stopped with `mach reject <id> "why"`.

Outward steps are never executed by mach: once approved, they only write a ready-to-run command or draft file into the run folder, and the step is marked "handoff".

### Open questions

- The command reference also records that subsystem sends execute immediately, outside the preview rule. Should that exception stay?
