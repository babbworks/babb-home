# Local-first scanning: what stays on the machine

`mach` inspects machines, but it does not report on them to anyone. Scans run locally and save locally. Only summaries a person has reviewed, in categories the workspace allows, can be shared. This note sets out what each scan sees and what can leave the machine.

## What there is to scan

`mach scan catalog` lists the scan categories available on the machine: system, packages, tools, apps, ai, shell, operations, workspace and connections.

```sh
mach scan catalog
mach scan machine --save-local
```

## What each scan sees

| Scan | What it reports |
| --- | --- |
| `machine` | Delegates to the redacting inventory generator and previews by default. `--save-local` stores the selected reports under `~/.local/state/mach/scans`; raw details are never synced. |
| `workspace` | Folder metadata and tracking-set counts only, not file contents. |
| `connections` | Runs `mach doctor` and reports Tailscale state and peer count only. It never prints peer names, addresses, keys or raw command output. |

Inventory is never applied by `mach scan`.

## What can be shared

`mach scan share` copies only selected Markdown summaries from a saved local report, and only for categories the workspace policy allows. It previews first. `--apply` also requires `--reviewed`. Raw inventory files are never shared.

## What setup will not do

Setup can scan machine resources, initialize blank tracking templates and show Syncthing or Tailscale guidance, but it never pairs devices or shares scan results. More broadly, `mach` does not configure Syncthing or Tailscale, commit or push repositories, or transmit scan results automatically.

## The health check is read-only too

`mach doctor` changes nothing and prints no secrets. It uses the Syncthing API key from memory only, and puts a timeout on every external call.

## Why local-first

A tool that describes your machines in detail is only safe if those descriptions stay where you are. Keeping scans local by default means the person decides, case by case, what is worth sharing, and shares a reviewed summary rather than raw data.
