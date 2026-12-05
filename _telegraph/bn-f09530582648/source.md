# How a run waits at a gate

`mach` routes work to AI tools through prompt documents and multi-step recipes. Both can stop at approval gates, and neither ever performs an outward action itself. This note follows a run from start to gate to handoff, using the command reference.

## A prompt document becomes a run

`mach run <file.md>` validates a prompt document (a task, research or flow brief), plans the run, records it and executes it. Unknown frontmatter keys or values are an error with the line number. The input file is never modified; its state lives in the run record.

```sh
mach run brief.md --dry-run
```

`--dry-run` shows the plan and the exact tool command, with the prompt truncated, and creates no record. `--queue` creates a queued run and returns its id at once.

## Where a run can wait

The prompt document chooses its approval point:

- `approval: before-run` waits at a gate first.
- `approval: before-apply` runs the tool read-only and waits before writing the output.

A task or research document that grants writes forces a before-run gate.

## Recipes with numbered steps

`mach flow <name>` runs a multi-step recipe with approval gates. Recipes are Markdown files with numbered steps. A step can name a tool, a machine, a prompt, a `mach` command, a handoff and an output, and `gate:` marks an approval stop after that step. `mach flow list` shows what is available; the built-in flows are `morning`, `research-to-plan` and `issue-to-pr`.

## Approving or rejecting

A gate pauses the run with status `waiting-approval` and exit code 3.

```sh
mach approve <id>
mach reject <id> "why"
```

`<id>` may be a unique prefix. Flows continue from the gate step. Agent output is saved in the run folder as `transcript.txt`, and approval prints a short status and the transcript path.

## Outward steps become handoffs

Pull requests, ticket comments and posts are never executed by `mach`. An outward step always stops at a gate; once approved, it only writes a ready-to-run command or draft into the run folder, and the step is marked "handoff". The person runs it.

## What the record keeps

Run records include pickup, approval and agent timings, the actual tool, quota errors, Git sandbox warnings and the transcript. `mach runs reindex` backfills an index of run records; it appends under a file lock and never rewrites or deletes existing rows.
