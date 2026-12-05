# One folder, many computers: why sync and git each get one job

Anyone who works across a laptop, a desktop and a server, with several AI tools on each, meets the same problem within weeks. The instructions each tool follows, the servers each tool can reach, the notes about what is installed where, the plans that run for a month: all of it drifts. Each tool keeps its own configuration in its own place. Each machine changes a little at a time. Soon nobody can say which copy is right.

machine-flows answers with one folder that holds the things that should be the same everywhere, and a small set of rules for how it changes. The most important of those rules is a division of labour between two transports.

## Sync is for sameness

File sync moves working files between your own machines all day, with no ceremony and no review. Save on one machine and the file appears on the others. That is exactly what you want for instructions, templates and plans: the same text, everywhere, now.

## Git is for review

Git records and publishes changes that someone has looked at. It answers different questions: what changed, when, why, and is it ready to share? That is exactly what you want before anything leaves your own machines.

## Why not one tool for both?

Using sync for publishing means unreviewed changes go out the moment they are saved. Using git for sameness means every small edit needs a commit, a push and a pull on each machine, and copies fall behind. Each tool is good at one job and poor at the other. So machine-flows gives each one job and keeps them apart.

## The rules that follow

- `.git` is never synced. Each machine keeps its own clone and history, and you commit on the machine where you edited.
- Project code, logins, tokens and secrets never travel by sync. Only file names, environment-variable names and helper-script paths appear in the folder.
- No symlinks inside the synced folder, because sync copies them as links and links differ per machine.
- One writer per file. A file is written by one machine or one agent at a time, so sync never sees two writers and never makes a conflict copy.
- The git side is a whitelist: everything is ignored first and generic paths are added one by one, so nothing is committed by accident.

## What it buys

Sync gives sameness without ceremony; git gives review and sharing. Using each for what it is good at avoids both stale copies and unreviewed publishing. Add one source of truth per fact, preview before every change, and an approval gate before anything outward, and it becomes safe to let agents do the upkeep, because a person still decides what changes and what leaves.
