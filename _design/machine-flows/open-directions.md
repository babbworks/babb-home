---
---
The design notes end with decisions that are still open. They are collected here as questions; each design note states its own suggested defaults where it has them.
{: .plain}

### Sharing tool configuration

- Which project is the memory pilot, and should clones of one repository share a memory?
- Orphaned memory: archive all, import some, or drop?
- Transcripts: inside the main folder, a separate synced folder, or not at all, and with what retention?

### Covering several tools

- Does the Cursor CLI honour a user-level rules file as well as project rules? Test with a marker word before relying on it.
- Should shared skills be links or copies for tools that do not document symlink support?
- Mirror skills into an account-side assistant automatically, or by hand?

### Memory and lessons

- Merge an existing lessons knowledge base into the layered layout, or keep it separate?
- Where does each tool's own memory fit the lessons design, and which tools need protection from outside content?

### Upkeep routine

`ARCHITECTURE.md` describes a routine that is designed but not built: frequent read-only health checks, a weekly rebuild of generated files, and never-automatic commits or publishing.
