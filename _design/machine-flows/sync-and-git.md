---
---
Two transports, two jobs. File sync moves working files between the person's own machines all day with no review, so the folder is the same everywhere. Git records and publishes changes that someone has looked at, so a change can be explained and shared. Keeping each to its job avoids both stale copies and unreviewed publishing.
{: .plain}

### Rules that follow

- `.git` is excluded from sync, so each machine has its own clone and history. Commit on the machine where you edited.
- Git repositories (project code), logins, tokens and secrets never travel by sync.
- No symlinks inside the synced folder: sync copies them as links, which differ per machine.
- **One writer per file.** A file is written by one machine or one agent at a time. Run records and notes are per machine, so the sync tool never sees two writers on one file and never makes a conflict copy.

### A whitelist for git

`.gitignore` starts with `/*` and un-ignores generic paths one by one. A new file stays untracked until someone adds a line for it, so nothing is committed by accident. Personal areas such as inventories, plans and settings are never in the repository; `examples/` shows their shape.

### How instructions reach every tool

```
tool config (~/.tool/...)  ->  imports  ->  ai-authored/AGENTS.md  ->  per-machine include
```

A per-machine file holds facts that are true on only one computer and is imported last, so it can refine the shared file but not contradict it. Edit the real files in `ai-authored/`, never the loader files in a tool's home directory. Settings that mix portable and machine-specific keys are generated from a shared fragment, a per-machine fragment and local keys rather than synced whole.

### Open questions

- Transcripts: inside the main folder, a separate synced folder, or not at all, and for how long?
- Should a desktop surface that refuses symlinks get a copy instead of a link?
