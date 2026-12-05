---
---
mach is one command-line tool for the upkeep around several computers and several AI tools: inventories, shared instructions, workspace folders and reviewed work runs. It is installed once and kept outside the folders it works on, so updating the tool never changes a synced workspace, and one install can serve several workspaces.
{: .plain}

### Five jobs

The README groups the tool into five jobs:

| Job | What it covers |
| --- | --- |
| Setup and workspaces | Register personal or group folders, select the active workspace, choose optional scans, initialize blank tracking templates |
| Machine upkeep | Inspect system tools, applications, services, AI tools and workspace metadata; preview inventory changes before saving them |
| AI workflow wiring | Shared instruction links, MCP definitions, tool names, service records and lessons |
| Work gateway | Capture notes, prepare prompts, run reusable flows and route tasks to supported agents |
| Tracking sheets | CSV-first sheet sets, with the Excel workbook rebuilt when needed |

### Outside the folder

The checkout and the installed command should remain outside any synced machine-flows workspace. A workspace is a folder the tool is pointed at, not where the tool lives. `mach workspace` keeps a local, unsynced registry of those folders (`~/.config/mach/workspaces.json`): `add` and `join` record an existing folder without copying, cloning or configuring sync, and `leave` removes only the registry entry.

The companion workspace patterns are published separately as [machine-flows](/products/machine-flows/).

### Runtime

Bash 3.2 or newer, Python 3.9 or newer, and Git. The runtime uses the Python standard library only.
