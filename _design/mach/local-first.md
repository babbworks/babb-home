---
---
mach inspects machines but does not report on them to anyone. Scans run locally and are saved locally; only Markdown summaries a person has reviewed, in categories the workspace allows, can be shared. Device pairing and repository publishing stay with the person.
{: .plain}

### What a scan sees

`mach scan catalog` lists the categories available on the machine: system, packages, tools, apps, ai, shell, operations, workspace, connections. `mach scan machine` previews by default; `--save-local` stores the selected reports under `~/.local/state/mach/scans`, and raw details are never synced. `mach scan workspace` reports folder metadata and tracking-set counts, not file contents. `mach scan connections` reports Tailscale state and peer count only, never peer names, addresses or keys.

### What can be shared

`mach scan share` copies only selected Markdown summaries from a saved local report, and only for categories allowed by the workspace policy. It previews first, and `--apply` also requires `--reviewed`. Raw inventory files are never shared.

### What mach does not do

| Not done | Stays with |
| --- | --- |
| Configure Syncthing or Tailscale, or pair devices | The person |
| Commit or push repositories | The person |
| Transmit scan results automatically | The person, after review |

`mach doctor` is read-only: it changes nothing, prints no secrets, and every external call has a timeout.
