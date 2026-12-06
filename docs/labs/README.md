# Global Labs resource

Babb Home owns the global Lab directory, shared site presentation, and the review gate for browser executable artifacts. Each product or standard repository remains the authoritative home for its Lab records. `scripts/labs/record.py` is the common Babb Home entry point for creating and running Labs against any source registered in `_data/sources.json`.

## How Stream and Babb Home fit together

Stream remains the source for its own Lab records and keeps its Stream-specific tools for design elements, sections, readers, and proposals. Babb Home carries the reusable record lifecycle from Stream—pinned bases, isolated worktrees, recorded evidence, append-only status, validation, and freezing—so other products and standards can use the same safeguards without adopting Stream's design indexes. Babb Home adds the cross-project layer: collection setup, the global `/labs/` directory, full rendered records, source links, and review before executable artifacts reach the site. The portable record contract is documented in [record-format.md](record-format.md).

## Add a Lab collection

From the Babb Home checkout, register a clone that is already listed in the product or standard catalogue:

```sh
python3 scripts/labs/record.py project add \
  --id <catalog-id> \
  --repo <local-checkout> \
  --repository <github-owner/repository> \
  --branch <default-branch> \
  --checkout-env <PROJECT_REPO_ENV> \
  --checkout <configured-checkout-path> \
  --kind product \
  --summary "Experiments and investigations for this project." \
  --design-url /products/example/design/
```

Use `--kind standard` for a standard. The command checks the Babb Home catalogue entry, verifies the checkout's Git origin and registered remote branch, adds or extends its `_data/sources.json` entry, installs the generic page builder, adds the Labs subsection link to the catalogue page, and generates the empty collection page. It reuses a source entry already registered for the same GitHub repository. View registered collections with `python3 scripts/labs/record.py project list`. A new project must first have a Babb Home catalogue entry and an available clone of its source repository.

The collection ID must match the catalogue ID. The source registry records the GitHub repository, default branch, checkout environment variable and path, plus `lab_root: "labs"` and `lab_collection` metadata. Babb Home owns that collection metadata and the publishing selection; the product or standard repository owns the Lab records.

## Create and run a Lab

From Babb Home, create a Lab for any registered collection:

```sh
python3 scripts/labs/record.py --project workwarrior lab new \
  "Rich Textual and Gum dashboards" \
  --question "Which dashboard approach best fits everyday WorkWarrior use?" \
  --author codex
```

The command creates `labs/<date>-<slug>-<author>/` in the source repo and a detached worktree under `~/work/`. Read the generated `AGENTS.md` and use the worktree path printed by the command. Use `--repo <checkout>` when the registered checkout is not at its configured path; the tool verifies that its Git origin matches the registered repository. Authors are listed in `_data/lab_authors.csv`.

The record includes `lab.json`, a written account, agent guidance, files or in-place paths, artifacts, evidence, notes, and append-only status; the complete portable contract is in [record-format.md](record-format.md). The base commit is pinned to the registered default branch. The shared engine captures worktree changes and test output, redacts machine paths, checks for secrets and links, and freezes a record on publish. It does not decide whether an experiment is accepted or rejected.

```sh
python3 scripts/labs/record.py --project workwarrior lab open <id>
python3 scripts/labs/record.py --project workwarrior lab save <id>
python3 scripts/labs/record.py --project workwarrior lab test <id> --by codex -- <command>
python3 scripts/labs/record.py --project workwarrior lab note <id> "What the run showed" --by codex
python3 scripts/labs/record.py --project workwarrior lab engage <id> file:src/path.py --how changes
python3 scripts/labs/record.py --project workwarrior lab check <id>
python3 scripts/labs/record.py --project workwarrior lab publish <id>
python3 scripts/labs/record.py --project workwarrior lab register <id>
scripts/babb-home sync workwarrior-app
```

`lab check` is read-only. `lab publish` validates and freezes the Lab in the source repository. `lab register` then selects only that frozen record for Babb Home; run the source sync to render it.

## Publish a Lab on Babb Home

Use `lab register <id>` after freezing a record, then run `scripts/babb-home sync <source>`. Registration refuses an open Lab. Sync builds the collection page and complete Lab pages under `/labs/<collection>/<lab-id>/`. The global `/labs/` directory is generated from registered collections and selected records. Generated pages must not be edited by hand.

Before sync, make sure the source checkout is clean and on its registered default branch. The page builder verifies the frozen file hashes again. For executable files in `artifacts/`, inspect the exact file and record its hash with `scripts/babb-home review <source> --approve <path>`; any changed artifact requires another review. Never approve an artifact based only on its generated summary. Inspect the generated pages and changes in both repositories before committing.

## Ownership

Product and standard repos own Lab records and their history. Babb Home owns the collection registration, global directory, rendered copies, and website review decisions. Research and artifacts that are not ready for the public site stay out of the selected collection.
