---
---
The same entry can be written as a readable line, as a compact block that says shared facts only once, or as tightly packed characters and bytes for machines and small devices. This section sets out those spellings, the rule that keeps them equivalent, and a new compact header that has been adopted as a working draft. It matters because size and speed decide whether detailed recording is affordable.
{: .plain}

### One record, several spellings

For any valid sequence of canonical lines $$L$$, an encoding $$E$$ with its decoder $$D$$ must satisfy

$$
D(E(L)) = L \quad \text{byte for byte}
$$
{: #round-trip data-kind="math" data-name="The round-trip rule" data-from="entry-grammar-one-spelling"}

Decoding is fixed. Encoding is not: any encoder whose output decodes to the original lines is valid, and size is counted over the whole batch.

### Text and binary are different layers

ASCII has 33 control codes and 95 printable characters. Each costs a full byte, so printable text carries at most about 6.5 bits per character:

$$
\log_2 95 \approx 6.57
$$
{: #text-capacity data-kind="math" data-name="Capacity of a printable character" data-from="round-trip"}

Text saves space by leaving things out, through layered context. Binary fields take only the bits they need and can share a byte, as the type byte does with a 2-bit phase and a 6-bit verb. One printable character can hold a verb but not a verb and a phase together, so the readable form spells what binary packs into one byte.

### The run form
{: data-version="v0a"}

A run states shared context in a header, the first form below, then each row, the second, carries only what changes.

```
@<seconds>[ %ps=<n>][ <key>=<value>]…
<+|-><seconds>[.<fraction>] <type> <object>[ <json object>]
```
{: #run-form data-kind="grammar" data-name="Run header and row" data-from="round-trip,entry-grammar-line"}

```
@1752300096 %ps=1 iv=8 rec=meter:pdu-4 scope=host:build-01 u=J
+0 MEASURE* pdu-4.out3 {"q":"38"}
+8 MEASURE* pdu-4.out3 {"q":"41"}
```

Each row's time is the change in seconds from the previous row and may be negative, since entries are not always in time order. A row's payload is the shared items plus its own object, its keys overriding. On a thousand meter samples the bundled encoder is about 3.2 times smaller than canonical lines. The trial reached about 28 times using positional payloads and template rows, which the format does not yet have.

### Control characters

The printable characters are the alphabet of what the log says; the control characters are the grammar of how entries are sent, received and confirmed.

A control character never adds a second meaning. It is a structural boundary, or a one-byte spelling of an existing verb, and it keeps its ASCII meaning.
{: #control-rule data-kind="logic" data-name="The rule for control characters" data-from="text-capacity"}

| Group | Characters | Job |
| --- | --- | --- |
| Framing | FS, GS, RS, US, SOH, STX/ETX, ETB, EOT | Segment, run, entry and field boundaries; headers; enclosed text; seals; end of session |
| Conversation | ACK, NAK, ENQ, SYN, DC1/DC3 | Receipts, rejection, status, clock sync, resume and pause |
| Meaning shifts | SO/SI, ESC, DLE | Profiles and local dictionaries; extended codes; literals |
| Corrections | SUB, CAN | Supersede an entry; cancel before commit |
| Left as text | HT, LF, CR | Keep their text meaning |
| Reserved | DEL | An append-only log never erases |

A control byte with flag bits set can equal a printable character or a UTF-8 continuation byte, so flagged bytes belong only in binary frames at declared positions. Controls pay off in device and wire frames, help somewhat between machines, and are wrong for the readable log, where they are invisible and break everyday tools.

### The compact header, draft v0.1 <!-- retain-historical: header draft, not gen-spec-2 wire freeze -->
{: data-version="adopted" data-state="open"}

A fixed-width header sits in front of a payload so a reader can decide from the header bits whether a line can match a query, and skip the payload unread. It is a working draft adopted on 27 November 2026 and not frozen. It is not the version 1 kernel and not a wire-format freeze. <!-- retain-historical -->

The alphabet is `A-Z a-z 0-9 - _`, six bits per character, most significant bit first.

$$
\underbrace{7}_{\text{position}} + \underbrace{2}_{\text{phase}} + \underbrace{1}_{\text{modality}} + \underbrace{1}_{\text{direction}} + \underbrace{4}_{\text{roles}} + \underbrace{1}_{\text{estimate}} + \underbrace{1}_{\text{change}} + \underbrace{12}_{\Delta t} + \underbrace{1}_{\text{extended}} = 30 = 5 \times 6
$$
{: #short-header data-kind="math" data-name="Short header, 30 bits" data-from="text-capacity"}

When the short header's last bit is set, five more characters follow, carrying the kind of absence for each of four roles, a dictionary index and check bits:

$$
\underbrace{4 \times 3}_{\text{absence kinds}} + \underbrace{12}_{\text{dictionary index}} + \underbrace{6}_{\text{check}} = 30
$$
{: #extension data-kind="math" data-name="Extension, 30 more bits" data-from="short-header"}

Absence is typed per role, among subject, object, kind and measure: present, not yet, unknown, withheld, not applicable, refused, ambiguous, with one code reserved.

Kinds of absence are not interchangeable. A balance with an unknown leg cannot close as if the leg were zero; a withheld actor is not an invitation to search harder; a role that does not apply is not a gap. A gap is closed later by appending an entry that refers to the first, so the log keeps both.
{: #absence data-kind="logic" data-name="Absence has kinds" data-from="extension"}

One fact has exactly one header. A different packing of the same fact would hash differently and look like a second entry.
{: #header-canonical data-kind="logic" data-name="One fact, one header" data-from="short-header,entry-grammar-one-spelling"}

The check bits are an XOR fold, which catches single-character errors and can miss compensating ones. Short headers carry no check and rest on the segment seal. The three reference encodings are `QToB4`, `UpgALACAHT` and `I5wlhYAADe`.

The header's first field is a 7-bit position in a 128-position map, with modality, direction and role presence beside the phase. The version 1 kernel instead named one of 64 verbs with a phase. <!-- retain-historical: gen-spec-2 is 128 positions --> The header draft carries the vocabulary of the newer design inquiry, and how the two correspond is a live part of the design.

It freezes only after an independent Rust decoder agrees on every vector, the full vector set including invalid headers is published, a filter test runs on a real log, versioning is answered in writing, and the time unit and overflow rule are fixed.
{: #freeze-gates data-kind="logic" data-name="Gates before freezing" data-from="header-canonical,absence"}

### Two directions for a successor
{: data-version="none" data-state="proposed"}

Both are laboratory prototypes, and no version 0.2 direction has been chosen. A **paired alphabet** rebuilds the 64 symbols as upper and lower case pairs so case becomes a deliberate bit, keeping fixed width and spending the digits. A **parsed grammar** begins with `#`, keeps three packed characters, and writes the time difference as a variable run in decimal, base 36 or day, hour, minute and second units, removing the 4,095 ceiling and giving up fixed width.

Either must remain canonical, filterable without decoding the payload, typed in its absences, versioned and able to detect corruption.
{: #successor-rules data-kind="logic" data-name="What any successor must keep" data-from="freeze-gates"}

### Open questions

#### What happens when the time difference overflows?
{: #what-happens-when-the-time-difference-overflows data-state="open" data-from="short-header" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Twelve bits cover about 68 minutes at one second per unit. Rejecting, saturating, wrapping, extending the header, writing an absolute time in the payload or opening a new segment each trade width against simplicity.

#### How does a header announce its version?
{: #how-does-a-header-announce-its-version data-state="open" data-from="short-header" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

There is no version field. Reserving bits costs capacity in every header; relying on log-level declaration saves the bits and makes a header meaningless out of context.

#### Which control-character grid is right?
{: #which-control-character-grid-is-right data-state="open" data-from="control-rule" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Three existing definitions disagree about positions, slot counts and the room left for a control's identity. They must be reconciled, with ASCII meanings restored, before wire framing is built.
