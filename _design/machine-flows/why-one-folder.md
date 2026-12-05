---
---
Someone who works on several computers with several AI coding tools ends up with instructions, tool-server lists, machine notes, plans and prompt templates scattered across every tool and every machine, and no way to say which copy is right. machine-flows answers with one folder that holds the things that should be the same everywhere, plus a small set of rules for how it changes.
{: .plain}

### The problem

Each tool keeps its own config in its own place, each machine drifts, and nobody can say which copy is right. The things that drift are the same in every setup: the instructions each tool should follow, which servers each tool can call, notes about what is installed where, plans that span weeks, and prompt templates.

### The folder

One directory, for example `~/machine-flows`, shared between computers with a file-sync tool (Syncthing). Everything the person authors by hand, or that an agent writes for them, lives here:

| Area | Holds |
| --- | --- |
| `ai-authored/` | Instructions every tool reads, and prompt templates |
| `plans/` | Living planning documents, one topic per file, numbered |
| `inventory/<host>/` | A generated description of each machine, with a document index |
| `mcp/` | One manifest of the tool-server connections every AI tool should have |
| `subsystems/` | One manifest per company or project: units, who leads each, which repos |
| `files/` | Inbox, lessons, working files |
| `examples/` | Placeholder versions of the personal areas, so a newcomer can see the shape |

### One source of truth per fact

Instructions live in `ai-authored/`, and each tool's own config file is a two-line import of them. MCP servers are defined once and applied per machine. Credentials never enter the folder: only file names, environment-variable names and helper-script paths do. With generated views over a single source, a disagreement always has one place to be settled.
