---
---
A shared record is only useful if you can tell who was allowed to write each line. In Stream, permissions are themselves lines in the record, starting from the people named when the record was created. This section explains how authority is traced, how things are declared, and how a prepared bundle of definitions sets a record up. It matters because trust in every figure depends on it.
{: .plain}

### Authority starts at genesis

Genesis names one or more root actors, and is recorded by the first of them. A core rule then makes validity depend on that start.

An entry is valid if it is well formed, canonical, and its recorder's authority traces to a root named in genesis.
{: #traced-authority data-kind="logic" data-name="Authority traces to genesis" data-from="kernel-identity-core-rules"}

Permissions change by GRANT and REVOKE entries, each naming who (`to`) and what (`may`). Because they are entries, the authority in force at any past position can be replayed, and an entry is judged under the grants in force where it sits.

### Recorder and actor

The party that did something is not always the party that wrote it down. The journal sets `rec`, the recorder, from the authenticated submitter. The `actor`, if stated, is who acted; otherwise the recorder is taken to be the actor.

$$
\mathrm{actor}(e) = \begin{cases} e.\mathrm{actor} & \text{if stated} \\ e.\mathrm{rec} & \text{otherwise} \end{cases}
$$
{: #actor data-kind="math" data-name="Who acted" data-from="traced-authority"}

A host may record on behalf of its agents under a grant. One operator may not record for another without one.

### What the 24 November Rust build enforces
{: #what-version-1-enforces data-version="v0a"}

| Submission | Requirement |
| --- | --- |
| OPEN, ACK, or a COMMIT seal | Refused: only the log writes these |
| CREATE, BIND, GRANT, REVOKE, COMMIT | A root, or an `admin` grant |
| An entry whose `actor` is someone else | A root, or a `record` grant whose `for` pattern matches the actor |
| GRANT | `may` is `admin`, or `record` together with `for` |
| REVOKE | Must match an existing grant exactly |
| AMEND | A committed target, not already superseded, not an OPEN, COMMIT or ACK, recorded by the submitter or amended by an admin |

A submission is permitted only if it passes the kernel's structural check, claims no other recorder than its submitter, and holds the authority its verb requires.
{: #submission data-kind="logic" data-name="When a submission is accepted" data-from="traced-authority,actor"}

The same checks can be run without writing, as a dry run. The state they consult is folded from committed entries by the same function whether a log is being appended to or reopened, so the two cannot disagree.

The 24 November Rust build treats every actor listed at genesis as a root.

### The Register

The Register is what the log has declared: objects, actors, units, accounts, pools, clocks, profiles, prices, grants and views. It is rebuilt from CREATE, BIND, AMEND, GRANT and REVOKE entries.

Declaring an existing `(kind, object)` again with a different payload is refused; changing it takes an AMEND, which in the 24 November Rust build carries `set`, merged into the declaration. References to objects never declared are accepted and flagged.
{: #declaration-conflict data-kind="logic" data-name="One meaning per declared name" data-from="one-log-register"}

### Packs

A pack is a UTF-8 file: a header line `PACK/1 name=<name>`, then CREATE entries in the kernel's own grammar whose recorder is the pack. Its identity is the SHA-256 of its bytes.

```
PACK/1 name=si-units@1
0 CREATE unit:J {"base":true,"conserved":true,"dimension":"energy","kind":"unit","rec":"pack:si-units@1"}
0 CREATE unit:kWh {"conserved":true,"dimension":"energy","equals":"3600000 J","kind":"unit","rec":"pack:si-units@1"}
```
{: #pack-format data-kind="grammar" data-name="A pack" data-from="one-log-pack,entry-grammar-line"}

One BIND adopts it. The bytes must already be stored under the named hash, adoption needs a root or admin grant, and any declaration that conflicts with the Register refuses the whole BIND, naming both. Declaring the same thing identically is not a conflict, so adopting a pack twice is accepted. Each declaration enters the Register at the BIND's address, so later entries are read under it.

$$
\mathrm{id}(\text{pack}) = \mathrm{SHA256}(\text{pack bytes})
$$
{: #pack-identity data-kind="math" data-name="Pack identity" data-from="pack-format"}

Today a pack holds declarations of units, profiles and views. The Loom draft would compile rules, acts and screens into packs; a log can carry such declarations but nothing enforces them yet.

### Open questions

#### Should acting as root need more than one root?
{: #should-acting-as-root-need-more-than-one-root data-state="open" data-from="traced-authority" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The recommended default is to allow several roots with a threshold to act as root, so shared undertakings need shared authority from the first entry. The 24 November Rust build lets any single listed root act. A threshold protects against one compromised key and needs a way to collect several approvals for one entry.

#### How is a recorder authenticated?
{: #how-is-a-recorder-authenticated data-state="open" data-from="actor" data-disposition="open" data-citation="Bonjour signed session prototype; provider ingress unqualified"}

The log takes its submitter as authenticated and sets `rec` from it. The design vision keeps initial trust, authentication and integrity profiles as explicit contracts still to be written.

#### Should pack conflicts always refuse?
{: #should-pack-conflicts-always-refuse data-state="open" data-from="declaration-conflict" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Refusal is recommended, because silent precedence would make meaning depend on installation order. It also means two useful packs cannot be adopted together until one explicitly supersedes the other.
