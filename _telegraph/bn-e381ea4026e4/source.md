# Preview, apply, and four exit codes

Nothing in `mach` should change a machine by surprise. The rule runs through the whole command reference: administrative changes preview first and act only with `--apply`. This note collects how that rule shows up, using the reference's own wording.

## Global options and exit codes

Global options go before the command: `--json`, `--dry-run`, `--host H`, `--version`, `--help`.

| Exit code | Meaning |
| --- | --- |
| 0 | OK |
| 1 | Warnings |
| 2 | Failure |
| 3 | Waiting for approval |

The fourth code matters. A script or scheduler that calls `mach` can tell a run that paused for a person apart from one that failed, and do the right thing with each.

## Setup shows its whole plan

`mach setup` is the guided first setup for machine identity, one workspace, optional scans and sync touchpoints. It prints a complete action plan (scripts, reads, writes and network use) before asking to apply. With a terminal, it asks for an explicit yes after the plan. `--json-plan` prints the plan only and never applies it:

```sh
mach setup --mode existing --name personal --path ~/machine-flows --json-plan
```

Sync is never configured automatically, and no scan results are shared by default.

## Health checks change nothing

`mach doctor` prints one line per check, `OK`, `WARN`, `FAIL` or `INFO`, then a summary. Exit code 0 means all OK or INFO, 1 means any WARN, 2 means any FAIL. It is read-only: it changes nothing and prints no secrets. Every external call has a timeout, and the run stays under about fifteen seconds. `--quiet` prints only the warnings, failures and summary; `--json` prints a structured result.

## Workspaces: previews and local labels

`mach workspace add` previews an existing directory; `--apply` records it without copying, cloning or configuring Syncthing. `leave` removes only the local registry entry: it never deletes workspace files or changes Git, Syncthing or Tailscale. The registry itself is local and unsynced, at `~/.config/mach/workspaces.json`.

## The one exception

The command reference states one exception plainly: subsystem sends execute immediately. Routing a prompt to a subsystem unit is treated as sending a message, not as an administrative change.

## Why it is built this way

Preview-then-apply makes it safe to let agents do upkeep. An agent can run the preview, a person can read it, and only an explicit flag acts. The same idea appears in the machine-flows folder that `mach` works on: anything that changes state shows what it would do first and acts only on an explicit flag.
