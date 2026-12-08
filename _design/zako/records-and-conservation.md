---
---
ZAKO uses a shared record substrate for events across services and devices. BitPads frames carry context and optional record components; BitLedger v3 defines a compact double-entry flow record; ZAKO codebooks and domain declarations give those bytes their agreed meaning. The architecture treats conservation, provenance, and error detection as protocol concerns, while a service still has to choose valid semantics for each event.
{: .plain}

### The protocol family has distinct layers

The [ZAKO Codebook Standard](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/CORE/ZAKO-Codebook-Standard-v1.md) and [Wire Conventions](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/CORE/ZAKO-Wire-Conventions-v1.md) describe the ZAKO-specific vocabulary and addressing conventions. The separate [BitPads Standard repository](https://github.com/babbworks/bitpads-standard/tree/2d2357cb31ebee1622db455438a940caa28f2f5d/protocol%20docs/markdown) contains the protocol definitions those documents rely on:

- [BitPads Protocol v2](https://github.com/babbworks/bitpads-standard/blob/2d2357cb31ebee1622db455438a940caa28f2f5d/protocol%20docs/markdown/BitPads_Protocol_v2.md) is the outer transmission format. Its Meta bytes identify how a receiver should parse a frame before it processes the payload. The specification describes a spectrum from a one-byte signal to larger records with identity, value, time, task, and annotation components.
- [BitLedger Protocol v3](https://github.com/babbworks/bitpads-standard/blob/2d2357cb31ebee1622db455438a940caa28f2f5d/protocol%20docs/markdown/BitLedger_Protocol_v3.md) defines a 40-bit transaction record: five bytes for a compact value and accounting classification within a session and batch context. A five-byte record is not the size of a complete BitPads transmission; framing and optional context add bytes.
- [BitLedger Universal Domain](https://github.com/babbworks/bitpads-standard/blob/2d2357cb31ebee1622db455438a940caa28f2f5d/protocol%20docs/markdown/BitLedger_Universal_Domain.md) proposes interpreting conserved flows outside money, including physical and engineered quantities. The representation remains compact while the domain and unit definitions supply meaning.
- [BitPads Enhancement Sub-Protocol v2](https://github.com/babbworks/bitpads-standard/blob/2d2357cb31ebee1622db455438a940caa28f2f5d/protocol%20docs/markdown/BitPads_Enhancement_Subprotocol_v2.md) specifies C0 signalling and enhancement positions. The [CompoundMode design note](https://github.com/babbworks/bitpads-standard/blob/2d2357cb31ebee1622db455438a940caa28f2f5d/protocol%20docs/markdown/BitLedger_CompoundMode_DesignNote.md) explores linked records for values that do not fit one record's ordinary representation.

That repository also carries a nine-part [BitPads Design analysis](https://github.com/babbworks/bitpads-standard/tree/2d2357cb31ebee1622db455438a940caa28f2f5d/design/bitpads). It catalogues unresolved discrepancies and limits claims to what the specifications actually state. The analysis records 28 mismatches across the current BitPads source set; it is a review record, not an amendment that resolves those mismatches.

The same revision contains a [consolidated specification draft](https://github.com/babbworks/bitpads-standard/blob/2d2357cb31ebee1622db455438a940caa28f2f5d/spec/consolidated-spec-draft.md). The BitPads Design analysis describes that draft as a skeleton and leaves its version, status, supersession relationship, register location, and BitLedger scope undecided. It should not yet be read as replacing the separate BitPads v2 or BitLedger v3 specifications.

The ZAKO codebook, Wire Conventions, and [Pictography Standard](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/CORE/ZAKO-Pictography-Standard-v1.md) add system vocabulary: task and signal codes, entity and Island structure, and compact symbols resolved through a shared codebook. The codebook is part of the protocol context. A short symbol is only interpretable when sender and receiver use compatible definitions.

### Conservation is a wire-level invariant with domain assumptions

For a batch of signed flows, the Universal Domain document states the conservation rule as:

$$\sum_i q_i = 0$$

Here, $q_i$ is a signed quantity expressed in the batch's declared unit and precision. In financial records, the corresponding rule is that debits and credits balance. For other domains, the source proposes the same structure for quantities such as energy, mass, or data. The encoding can check a declared arithmetic relationship; it cannot decide whether the chosen unit, measurement, account pair, or event interpretation reflects the real world.

The protocol also describes layered detection: a CRC-15 on session context, mirrored direction or status information across layers, and conservation checks. Each catches a different class of malformed or corrupted frame. Cryptographic signatures and chain hashes are separate mechanisms: they can bind a record to a key and an order, but their value depends on key custody, canonical encoding, secure storage, and correct verification. The BitPads Design analysis reports that the current BitLedger protocol documents do not specify a hash chain or per-record sequence rule. ZAKO and Telux materials do describe chain-hashed ledger history. If the ZAKO ledger requires that property, its record and ordering extension must be explicit rather than attributed to BitLedger v3 itself.

The [BitLedger specification](https://github.com/babbworks/bitpads-standard/blob/2d2357cb31ebee1622db455438a940caa28f2f5d/protocol%20docs/markdown/BitLedger_Protocol_v3.md) also defines scaling, decimal precision, rounding metadata, compound continuation, and control records. These details matter for interoperability. Two readers must agree on domain, scale, precision, rounding direction, and how a continuation joins its preceding record; otherwise identical bits can produce different values or transaction groupings.

### Append-only history makes correction explicit

The ZAKO Standard and Telux protocol describe records as append-only. An amendment or supersession is a new record that references an earlier one, preserving the earlier event and its place in the chain. A reader derives a current view by applying valid later records; the stored history itself is not silently rewritten.

This choice supports audit and synchronization, but it makes correction semantics important. A protocol needs to identify who may amend a record, which fields are replaced or interpreted, what happens when two offline parties produce conflicting successors, and how a reader distinguishes an attempted correction from an accepted one. The source documents introduce references, chain hashes, and lifecycle records, while their cross-service fold rules remain a conformance topic.

The implementation's [protocol deviation log](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/zako-os-v1/system/protocol-deviations.md) records two interpretations: widening decoded value fields in C while preserving the stated wire layout, and replacing an earlier ZAKO-centric header sketch with the BitPads v2 Meta Byte. These entries show why compatibility must be judged against the named protocol version and actual bytes, not only against C structure names.

### The specifications still need a shared size and conformance account

The source documents use more than one size description. ZAKO Standard v1 describes frame types from one-byte signals through full records and refers to a 40-bit BitLedger record. The BitPads README gives a 22-to-28-plus-byte range; BitPads v2's footprint section, dispatch comments, and surrounding overviews give conflicting sizes, including 12-versus-13-byte minimum records and a 44-byte fully annotated transmission. The BitPads Design analysis records this three-way footprint disagreement, plus open issues about whether the C0 agreed set has 28 or 29 categories, whether signal slots are numbered P0–P12 or P1–P13, and whether category 1101 has one or two wire formats. The source set has not yet resolved these questions, so the page should not quote one footprint table as definitive.

The Design analysis also distinguishes error detection from correction. CRC, cross-layer checks, and batch conservation may detect malformed or corrupted records; the sources do not thereby specify forward error correction. Store-and-forward, safe reapplication of duplicate records, and cross-link hash chaining are not specified in the BitPads protocol documents. Telux and ZAKO sources describe queues, chain hashes, or offline exchange as system-level behavior, so the precise protocol boundary and versioned extension need to be stated before those guarantees are attributed to BitPads itself. The Universal Domain's use of measurement tolerance also needs a rule that distinguishes uncertain measurement from a relaxed conservation invariant.

There are also separate repositories with different purposes. `bitpads-standard` is the protocol and design-analysis collection at the pinned revision above. The sibling [`bitpads` repository](https://github.com/babbworks/bitpads/tree/dffc6d71abf06eb2422ccf8bd7ee7f59d574527c) contains a NASM encoder project and reports a functional encode-only macOS assembly CLI plus an unlinked Linux port. The newer BitPads Design analysis distinguishes that assembly encoder from a Node decoder elsewhere in the project material, while the README says “no decoder” without that distinction. The README also reports no formal byte-level test vectors. These are conflicting project status statements, not a conformance result independently reproduced for this page.

### Open questions

#### Which specification controls each byte-level claim?

The system standard summarizes lower-level protocols, and the BitPads repository contains the detailed layouts. A release should declare the canonical repository and revision for every wire format, then keep ZAKO summaries synchronized with it.

#### What is the authoritative frame-size table?

The stated 22-byte minimum, 28-plus-byte description, 40-bit record, and 44-byte upper range need a table that names the exact mandatory and optional components for every frame type. The table should be accompanied by machine-readable test vectors.

#### How are domains and units validated?

The wire can carry a domain code and a numeric flow. A profile still needs rules for unit identity, conversion, precision, rounding, timestamps, measurement uncertainty, and rejection of incompatible quantities before it treats a batch as meaningful.

#### Which readers and encoders interoperate?

The assembly CLI repository reports an encoder but no decoder; a later BitPads Design review distinguishes a Node decoder elsewhere in the project material. The exact ownership and status of that decoder need confirmation, and the sources report no formal byte vectors. Independent encoders and decoders need shared vectors for standard frames, malformed frames, rounding cases, continuation groups, CRC failures, and cross-layer mismatches.

#### Does ZAKO require detection or prevention at the encoding boundary?

ZAKO Standard v1 describes conservation as a structural property that makes an invalid batch unformable. The BitPads Design analysis distinguishes error detection from correction and notes that batch conservation is checked by verification logic. The system standard should state which layer prevents a write, which layer detects a bad batch, and what evidence supports each claim.

#### How do BitPads transports map to Telux carriers?

The BitLedger documents list CCSDS, DTN, MQTT, raw RF, and Ethernet/IP, while Telux names SMS, QR, BLE, and IP. Which are underlying protocol transports, which are access carriers, and how does each carry a framed record while preserving delivery, privacy, and duplicate handling?
