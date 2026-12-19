---
---
Everything Stream knows is written as one-line entries. This section defines exactly what counts as a valid line, why there is only one correct way to write each one, and where the first implementation is stricter than the written rules. It matters because two programs that disagree about a single line can no longer agree about the history.
{: .plain}

### The line

The grammar is part of the kernel descriptor, a page whose SHA-256 is the kernel's identity. Every log names that hash on its first line. Changing one byte of the descriptor makes a new kernel.

```
entry   = time SP type SP object SP payload
time    = 1*DIGIT [ "." 1*6DIGIT ]        ; unix seconds; fraction has no trailing zero
type    = [ profile ":" ] verb [ phase ]
profile = %x41-5A                          ; one uppercase letter
verb    = one of the 64 names below
phase   = "(" / ")" / "*"                  ; begin / end / sample; absent = instant
object  = 1*( %x21-7E / UTF-8 non-ASCII )  ; no spaces or controls
payload = canonical JSON object
```
{: #line data-kind="grammar" data-name="The entry line" data-from="relativity-of-data-append-rule"}

Lines are UTF-8 and end with a line feed. The first three spaces separate the four fields, so spaces may appear inside payload strings.

```
1752300000 R:ACT( task-42 {"actor":"agent:claude-07","ps":1,"run":"k42"}
```

An entry records one act, or one end of an act. An act that takes time has a begin and an end, and consumption is carried on the end.
{: #entry data-kind="definition" data-name="Entry" data-from="line"}

### Type: one byte

A type combines a 6-bit verb $$v$$ and a 2-bit phase $$\varphi$$:

$$
\mathrm{byte} = (\varphi \ll 6) \mathbin{\text{OR}} v, \qquad v = 8 \cdot \mathrm{block} + \mathrm{index}
$$
{: #type-byte data-kind="math" data-name="The type byte" data-from="line"}

| Phase | Bits | Mark | Meaning |
| --- | --- | --- | --- |
| instant | 00 | none | The act happened at one moment |
| begin | 01 | `(` | An act that takes time has started |
| end | 10 | `)` | That act has finished; its entry can carry `use` |
| sample | 11 | `*` | One reading in a regular series |

The earlier design inquiry had 64 verbs in eight blocks of eight <!-- retain-historical: pre-gen-spec-2 type byte -->. Gen-spec-2 current law is 128 positions: 96 initiable plus 32 secondary-reachable (M=1,D=1, paired citing a live antecedent).

Making the phase its own dimension separates two statements that paired words blur. An ATTEND end says an interval of presence ended. A FINISH instant says a work item was completed. The paired verbs START and FINISH remain instant claims about a lifecycle.

The readable line spells verbs by name and the binary form uses codes. Names cost bytes only in the readable form, which is not the compact one. Names are unique, and mapping to other systems is by code, never by name: the source Codebook used ASSIGN and DELEGATE twice each, so version 1 renames code `0x05` to `ASSIGN_CLASS` and `0x37` to `DELEGATE_EVENT`.

A profile letter marks a local dialect of a universal verb. It adds the rules that verb needs in one setting, such as how begin and end pair or which fields are required.

### Canonical payload

The payload is JSON restricted until each value has one spelling:

- object keys are sorted by byte order, with no duplicates;
- there is no whitespace anywhere;
- numbers are integers only, with no leading zeros, no `+` and no `-0`;
- strings escape only the quotation mark, the backslash and U+0000 to U+001F, using the short forms where they exist and lowercase `\u00xx` otherwise; everything else is literal UTF-8.

Quantities are strings, never JSON numbers:

```
decimal = [ "-" ] 1*DIGIT [ "." 1*DIGIT ], optionally prefixed "~" (estimate)
address = segment ":" sequence, both >= 1
hash    = "sha256:" 64 lowercase hex, or bare 64 lowercase hex where stated
```
{: #primitives data-kind="grammar" data-name="Primitive values" data-from="line"}

This avoids binary floating point in anything the Books add up, and keeps the stated precision. The cost is that a generic JSON tool sees text where it might expect a number. The 24 November Rust build computes with exact decimals of at most 18 fractional digits.

### One fact, one byte string

The descriptor's validity rule is that re-serialising an entry reproduces its bytes exactly. Write $$p$$ for parsing and $$s$$ for serialising. A line $$\ell$$ is accepted only if

$$
s(p(\ell)) = \ell
$$
{: #canonical data-kind="logic" data-name="The canonical rule" data-from="line,primitives"}

It follows that parsing is injective on accepted lines. If accepted lines $$a$$ and $$b$$ parse to the same entry, then

$$
a = s(p(a)) = s(p(b)) = b
$$
{: #one-spelling data-kind="logic" data-name="Parsing is injective on accepted lines" data-from="canonical"}

So a hash over bytes identifies an entry's content as spelled, and no second spelling of the same content can slip past deduplication. Other spellings, such as the run form, are allowed because they decode to exactly these canonical lines. The price is strictness: a writer that emits an extra space or an unsorted key is rejected, not repaired.

### Well formed is not yet valid

Parsing and the kernel's structural rules are separate stages. Every entry carries `rec`, the recorder. Eight bootstrap verbs have meaning fixed by the kernel and require further keys:

| Verb | Kernel meaning | Required keys |
| --- | --- | --- |
| CREATE | Declare the thing named by the object | `kind` |
| BIND | Attach; binding a pack to the log adopts it | `pack` or `to` |
| GRANT | Give authority | `to`, `may` |
| REVOKE | Withdraw authority | `to`, `may` |
| AMEND | Supersede an earlier entry, which remains | `ref`, `reason` |
| OPEN | Genesis or segment start | `kind`; genesis: `log`, `root`, `clock`, `tz`; segment: `prev` |
| COMMIT | Seal a segment or close a period | `kind`; seal: `n`, `sha256`, `chain`; close: `book`, `upto`, `balances` |
| ACK | Receipt; a rejection carries `refused` | `rec`, `digest` |

Beyond form, an entry is valid only if its recorder's authority traces to a root named in genesis, and it is read under the declarations in force at its position.
{: #validity data-kind="logic" data-name="Validity and reading position" data-from="canonical"}

### Where the page and the 24 November Rust build differ
{: #where-the-page-and-version-1-differ data-version="v0a"}

The descriptor is the normative text, and building a reader from it surfaced choices the page does not spell out. Those differences are findings about the design. The Rust parser was run on the lines below at repository commit `3fd0deb` on 28 November 2026, with the hash function stubbed out because hashing was not under test.

| Input | Descriptor says | The 24 November Rust build does |
| --- | --- | --- |
| Seconds with a leading zero | The grammar allows any run of digits | Rejects |
| Seconds larger than unsigned 64-bit | No bound | Rejects |
| Integer outside signed 64-bit | No bound | Rejects |
| Nested arrays in a payload | No bound | Accepts 32 levels, rejects 33 |
| U+00A0, a non-breaking space, in the object | Non-ASCII is allowed; "no spaces or controls" | Rejects |
| A line with no `rec` | Every entry carries one | Parses, then fails the structural check |

A leading zero is arguably excluded by the re-serialisation rule, but the descriptor does not define how a time is serialised. The conformance logs shipped with the repository include a non-canonical case, and are one place where a finding like this can be recorded.

### Spellings and size

The overview describes three spellings of the same entries, each decoding byte for byte to the canonical line:

```
canonical   1752300096 M measure pdu-4.out3 {"iv":8,"ps":1,"q":"38","rec":"meter:pdu-4","scope":"host:build-01","u":"J"}

run form    @1752300096 %dt=8 %op=M= %obj=pdu-4.out3 %ps=1 iv=8 rec=meter:pdu-4 scope=host:build-01
            38J
            41J
            36J

binary      context entry once, then a packed block: 23-byte header + 6 bits per reading
```

That example comes from the reference trial and uses its earlier letter-and-action type, not the version 1 verb names. The 24 November Rust build has a run form; packed binary framing is still to be built.

### Open questions

#### Where do implementation limits belong?
{: #where-do-implementation-limits-belong data-state="open" data-from="canonical,primitives" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Making the 24 November Rust build raised limits the page does not mention, such as integer size and nesting depth. A second reader built from the page alone would have to choose its own, which makes this a question about what a kernel should say.

- **State the limits in the descriptor.** Unambiguous, but it changes the kernel's identity, and existing logs stay under the old kernel.
- **Pin them with conformance cases.** No new kernel, but a rule then lives outside the page that is meant to be sufficient.
- **Declare them implementation-defined.** Keeps the page short and gives up agreement at the edges.

#### Which characters are spaces?
{: #which-characters-are-spaces data-state="open" data-from="line" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The 24 November Rust build rejects any Unicode whitespace or control character in an object. The set of such characters is defined by Unicode, not by the descriptor. Listing the excluded code points fixes behaviour across Unicode versions at the cost of length. Restricting objects to ASCII is simplest and excludes names in most writing systems.

#### How will other spellings be framed on the wire?
{: #how-will-other-spellings-be-framed-on-the-wire data-state="open" data-from="line" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Existing device specifications define the control-character grid in three different ways, and these must be reconciled before wire framing is chosen.

#### What replaces SHA-256?
{: #what-replaces-sha-256 data-state="open" data-from="primitives" data-disposition="open" data-citation="typed sha256: digest adopted Card 1; migration still open"}

The recommended default is SHA-256 with a rule in the kernel allowing a later hash to be introduced by AMEND. The descriptor writes hashes as `sha256`, so the mechanics of that transition remain to be specified.
