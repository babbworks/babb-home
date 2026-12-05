# Sheet sets: CSVs as the source of truth

Tracking tables in machine-flows are sheet sets, and `mach sheets` keeps them honest. The idea is simple: edit plain CSV files, and generate the spreadsheet from them. There is never a second copy to reconcile.

## What a sheet set is

A sheet set is a folder with an `index.csv`, the CSV files it lists, and a workbook generated from them. The index has these columns: id, file, sheet_name, title, description, owner, source, generated_by, updated, rows. The workbook has the index sheet first, then one sheet per CSV, with a frozen bold header and autofilter.

The CSVs are the source of truth. Edit them, never the workbook.

## The commands

```sh
mach sheets new ~/making/project/tracking --apply
mach sheets lint <dir>
mach sheets build <dir>
```

| Command | What it does |
| --- | --- |
| `new` | Previews, then with `--apply` scaffolds an empty set: an `index.csv` with the header row, plus a README |
| `lint` | Checks the set: every CSV indexed, every listed file present, rows and updated dates right, sheet names unique and at most 31 characters, cells safe for Excel, workbook current. Exit 0 OK, 1 warnings, 2 failures |
| `build` | The explicit action, so it writes: it fixes rows and updated dates in the index, then writes the workbook, with backups first. `--dry-run` only reports |

## A reproducible workbook

The workbook is reproducible: the same input gives the same bytes. It needs no extra install, because `mach` writes it with the Python standard library.

## Why CSV first

A spreadsheet is a good place to read and sort, and a bad place to keep the record: it hides changes, invites hand edits in two places, and does not diff. CSV files diff cleanly in git and sync cleanly between machines, and a generated workbook gives everyone the spreadsheet view without making it the thing anyone edits. One source of truth per fact, with generated views over it, means a disagreement always has a single place to be settled.
