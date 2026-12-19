---
---
Before a record can be read, something has to say how to read it. Stream puts that in one short page, the kernel, and identifies it by a fingerprint of its exact text. This section says what the page fixes, what it leaves to later entries, and how a log is bound to it. It matters because every later guarantee rests on two readers agreeing which rules apply.
{: .plain}

### One page, named by its hash

The kernel is the smallest fixed set of rules that lets anyone read a log from its first entry. It cannot itself be an entry, because it is needed to read entries. It becomes three things: a descriptor file, a first line naming that file's hash, and a genesis entry written under it.

$$
\mathrm{kernel} = \mathrm{SHA256}(\text{descriptor bytes})
$$
{: #identity data-kind="math" data-name="Kernel identity"}

For version 1 the value is `sha256:fed5b36e80bad10c0545aa82ad5996175cebeb56e0af166162ddb5ff0c09202b`. Changing one byte of the descriptor makes a new kernel.

```
STREAM/1 kernel=sha256:<64 lowercase hex>
```
{: #preamble data-kind="grammar" data-name="The preamble" data-from="identity"}

This first line never changes form under any kernel version. Genesis follows it and fixes the log's identity, its root authority, its first clock and its timezone:

```
1752300000 OPEN log:c1 {"clock":"ntp","kind":"genesis","log":"c1","rec":"actor:root","root":["actor:root"],"tz":"UTC"}
```

### What the page fixes

| Part | What it settles |
| --- | --- |
| Entry grammar | One spelling of time, type, object and payload |
| Canonical JSON | One exact byte form for a payload |
| Primitive values | Decimals, addresses and hashes |
| Type byte | Verb and phase in one byte |
| Verb names | The 64 names in eight blocks |
| Bootstrap verbs | Eight verbs whose meaning is fixed, with required keys |
| Seals | How a segment's bytes are hashed and chained |
| Core rules | What makes a log and an entry acceptable |

Three core rules close the descriptor:

1. Append only. Nothing written is ever changed or removed.
2. An entry is valid if it is well formed, canonical, and its recorder's authority traces to a root named in genesis.
3. An entry is read under the declarations in force at its position.
{: #core-rules data-kind="logic" data-name="The three core rules" data-from="identity"}

The third rule is what lets a vocabulary grow without disturbing history. A later declaration changes how later entries read, never how earlier ones did.

### What it leaves out

Only eight verbs have kernel meaning. The other 56 have names and codes in the descriptor, and their behaviour comes from declarations. Units, accounts, pools, profiles, prices and views are entries or packs. Large evidence is held by hash, and caches and software sit outside the log.

The design set a size test for this page: it should fit on one page, and a competent programmer should be able to write a validating reader from it in an afternoon.

### Binding a reader to a log
{: data-version="v0a"}

The 24 November Rust build has no operating-system dependencies, so the same kernel code runs on servers, in a browser through WebAssembly and on small devices. It includes the descriptor byte for byte and derives the identity from it.

Every implementation is meant to judge the conformance logs the same way:

| Case | Expected outcome |
| --- | --- |
| Minimal log | Accepted |
| Sealed log | Accepted |
| Altered bytes | Verification reports a body hash mismatch |
| A line not in canonical form | Refused on opening |
| A kernel the reader does not hold | Refused on opening |
| A broken chain between segments | Verification reports the segment does not continue the chain |

Two implementations that pass the same cases agree on what a valid log is. The cases are regenerated only with a new kernel.

### Open questions

#### How does a running log move to a new kernel?
{: #how-does-a-running-log-move-to-a-new-kernel data-state="open" data-from="identity" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The overview proposes that the kernel changes by an AMEND from root authority taking effect at the next segment, with old segments always read under the kernel they name. The descriptor says that a different byte is a different kernel, and the conformance logs refuse an unknown one. How a reader holding several kernels recognises an authorised succession is not written down in the descriptor.

#### Is the page sufficient on its own?
{: #is-the-page-sufficient-on-its-own data-state="open" data-from="core-rules" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The size test asks for a reader written from the page alone. A second implementation run against the conformance logs is listed as future work for version 1. Writing one is the way to find what the page assumes, as the parser differences in [the grammar section](#entry-grammar-where-the-page-and-version-1-differ) suggest.
