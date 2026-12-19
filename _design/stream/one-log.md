---
---
Most systems keep several databases and try to keep them in agreement. Stream keeps one list of what happened and works everything else out from it. This section explains the four parts of that arrangement and what each may be trusted for. It matters because it decides what must be protected, what can be thrown away, and how an old answer can be checked.
{: .plain}

### Kernel, log, views and caches

| Part | Role | If it is lost |
| --- | --- | --- |
| Kernel | How to read the first entry and everything after | Held as a small file whose hash the log names |
| Log | What is true | Everything is lost: protect and replicate it |
| Views | How to read it | Rewrite them; the log records which version produced a result |
| Caches | How to read it fast | Rebuild them |

The log is the only authoritative store. It is append-only, sealed in a hash chain, and addressed by segment and sequence.
{: #log data-kind="definition" data-name="Log" data-from="relativity-of-data-append-rule"}

A view is a pure function of the log. It reads only entries up to a position, plus declared parameters. It never reads the clock, random numbers or the network; anything needing the outside world is an estimate.
{: #pure-view data-kind="logic" data-name="Purity of views" data-from="log,relativity-of-data-fold"}

### Everything is an entry

The question that produced this architecture was whether registers and price tables could be logs too. Almost everything can be, and each declaration then has a time, an author and a history.

| Usually a separate file | As entries | What is gained |
| --- | --- | --- |
| Register | CREATE, BIND, AMEND | What a thing was called, and what it belonged to, at the time of any act |
| Price tables and tariffs | Price declarations with an effective time | The price that applied then; repricing without overwriting |
| Grants | GRANT, REVOKE, DELEGATE | Authority becomes replayable |
| Clocks and sessions | Session-open entries | Clock provenance inside the record it qualifies |
| Budgets and commitments | Allotment postings, schedule and agreement entries | Plan against actual from one history |
| View rules | A declaration naming method version and code hash | Exact reproduction |

Everything is an entry except the kernel, content stored by hash, and disposable caches. Nothing outside the log is both changeable and authoritative.
{: #authority-rule data-kind="logic" data-name="What may be authoritative" data-from="log"}

The Register is the set of things a log has declared: objects, actors, units, accounts, pools, clocks, profiles, prices, grants and views. It is a fold of the declaring entries, so it can answer what was true of a machine or account at any past position.
{: #register data-kind="definition" data-name="Register" data-from="log"}

### The identity of a result

Purity gives every result an exact identity, which is also its cache key:

$$
\mathrm{result} = \mathrm{view}_{h}(\theta,\ L_{\le A})
$$
{: #result-identity data-kind="math" data-name="Identity of a view result" data-from="pure-view"}

where $$h$$ is the hash of the view's method, $$\theta$$ its parameters and $$A$$ the address the log was read up to.

Results are computed, not recorded, with one exception. When someone publishes a figure others will rely on, it enters the log as an attributed estimate naming the view, parameters, address and a hash of the result. Anyone can rerun the view and compare. Entries arriving after that address never silently change the published figure; a later revision supersedes it. A decision that used the figure cites it, so the log holds what happened, what was known when the decision was made, how that was computed, and who acted.

### Speed comes from the fold

A cache is a saved view result. It is never authoritative, is keyed by its result identity, is checked against period seals, and is rebuilt on demand.
{: #cache data-kind="definition" data-name="Cache" data-from="result-identity"}

Running totals update only the accounts an entry touches. A checkpoint plus the entries since it gives the current state, so replay covers the open period. Sums can be split by account, segment or period and merged, and a correction applies the old value negated plus the new one. A full replay follows a rule change, an audit or a suspect cache. Medians and distinct counts do not merge like sums and need period summaries of their own.

### Packs set a log up

A pack is a bundle of declarations stored by its hash, adopted with one BIND entry. From that position the log reads as though every declaration in the pack had been entered there. Adoption is atomic, compact, shareable and traceable.
{: #pack data-kind="definition" data-name="Pack" data-from="register"}

Packs stack from a standard pack to domain packs to an organisation's own. Where two packs define a code differently, adoption is refused until one explicitly supersedes the other. An upgrade is a new version, and earlier entries are still read under the old one.

### What the 24 November Rust build holds
{: #what-version-1-holds data-version="v0a"}

The 24 November Rust build has the log with append-only segments, receipts, the Register, pack adoption, seals and verification, built-in views in the Books, and a command line and browser engine around them. The full Register and index are held in memory, there is one writer per log directory, and Closes are verified by recomputing from the start.

### Software as declared data
{: data-version="none" data-state="proposed"}

The overview goes further. When packs declare views as well as definitions, a generic shell can render entry forms from payload layouts, pickers from Register items, screens from views, and permissions from grants. Each view declares its inputs, and one whose inputs are missing shows as unavailable instead of showing a wrong number. A small declarative view language is intended for the common cases. A WebAssembly view host with no imports is listed as the next step for the Rust code.

### Open questions

#### How is a view declared so that it can be checked?
{: #how-is-a-view-declared-so-that-it-can-be-checked data-state="open" data-from="pure-view" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Most views sum, pair begins with ends, or group and count. A declarative language can be checked and ported but will not cover every case; code covers everything and is harder to verify.

#### How does state beyond one log work?
{: #how-does-state-beyond-one-log-work data-state="open" data-from="log" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Independent organisations may govern separate logs. Causality between logs, partial views, receipts, reservations and conflicting claims need explicit contracts. The design vision calls the single-log fold a foundation within a scope and not a finished federation design.
