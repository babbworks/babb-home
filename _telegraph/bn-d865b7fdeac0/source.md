# Why the tool lives outside the folder

`mach` is the command-line tool that works on machine-flows folders. A natural first guess is that it should live inside the folder it manages: one place, synced everywhere, always up to date. The design says the opposite. The checkout and the installed command should stay outside any synced machine-flows workspace. This note explains why.

## Sync would update the live tool

A synced folder changes whenever any machine saves into it. If the tool's code lived there, an edit made on one machine would silently change the running command on every other machine, with no review and no record of which version is active where. A tool that performs upkeep has to be the one thing that does not drift under you.

## Code travels by git, not by sync

machine-flows has a rule that predates the tool: project code never travels by sync. Code moves through git, where a change is recorded and reviewed. `mach` is code, so it follows the same rule. It is a separate repository, installed from a checkout, and updated deliberately.

## Install once, use with many folders

Kept outside, one install can serve several workspaces. `mach workspace` keeps a local, unsynced registry of folders: a personal workspace, a group workspace, an existing folder you already use. `use` picks the default, and a workspace that contains the current directory takes precedence. The tool and the folders it works on can change on their own schedules.

## The install itself previews

```sh
git clone https://github.com/babbworks/mach ~/github/babbworks/mach
bash ~/github/babbworks/mach/install.sh       # preview installation
bash ~/github/babbworks/mach/install.sh --apply
mach --version
```

The installer links `mach` into `~/.local/bin` by default, and `MACH_BIN_DIR` chooses another command directory. Like everything else in the tool, it shows what it would do before it does it.

## Everything else works without it

The folder does not depend on the tool. Its conventions are plain files: instructions, plans, sheet sets, manifests. `mach` makes the upkeep faster and safer, but the machine-flows setup guide is explicit that everything else in the folder works without it. Keeping the tool outside is what makes that true.
