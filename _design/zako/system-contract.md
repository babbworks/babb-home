---
---
ZAKO is a system standard for a sovereign mobile environment. It coordinates a record format, identity and exchange rules, power governance, service contracts, and device-specific distributions. The standard is the system contract; ZAKO OS is an implementation effort, and a distribution profile says how that implementation is adapted to particular hardware.
{: .plain}

### The standard coordinates several contracts

The [ZAKO Standard v1.0](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/CORE/ZAKO-Standard-v1.md) defines canonical records, service relationships, sovereignty, power governance, codebooks, and the behaviors expected of distributions. It names BitPads and BitLedger as the record foundation, Telux as the identity and exchange architecture, and Outstack as the power-governance model. The service specifications and SIMBA define how native and external functions use these shared rules.

These pieces are related, but they are not interchangeable. A wire format defines how records are represented. A protocol defines how identities, records, and services interact. An implementation supplies programs that attempt to realize those rules. A distribution selects a device, operating-system base, hardware features, carrier configuration, and set of enabled services. Evidence that one layer exists does not establish that the next layer conforms.

The standard uses the phrase “two-engine model,” while its companion files separately describe an Exchange Engine and other service engines. The current source set does not give this phrase a single, explicit cross-document definition. This Design page therefore describes the components that are named and treats their overall engine hierarchy as an open definition rather than inferring one.

### ZAKO is not one executable

The system standard is intended to remain stable as hardware changes. A distribution applies that standard to a target device and records the profile-dependent choices: which platform capabilities exist, which services are included, what power thresholds apply, which carrier transports are available, and which features are deferred. The Ya / BabbCat profile is one example, targeting the Cat S22 Flip and a Zambia deployment context. Its thresholds and targets are not universal ZAKO constants.

The engineering tree named `zako-os-v1` is a separate body of work. It contains implementation planning and C components for records, identity, exchange, power control, and related functions. The tree is evidence that implementation work exists. It does not alone show that a device image builds, boots, operates reliably, or conforms to every requirement. Those conclusions require revision-specific builds, test results, hardware observations, and a conformance record.

The TeluxOS studies also describe more than one realization path. One studies adapting AOSP to Cat S22 hardware and its vendor dependencies; another considers a purpose-built open-hardware device. They are research tracks with different trust assumptions and trade-offs, not interchangeable proof that the standard has a conforming release.

The Babb Vault's ZAKO Include / Adapt / Defer planning matrix adds cross-project inputs that are not part of the ZAKO v1 normative set. It considers Workpads as a portable [record substrate](#records-and-conservation), Workwarrior as a profile and [control plane](#distribution-and-conformance), and Stream as an append-only event log with deterministic replay, multi-source normalization, lightweight projections, and optional observer hooks relevant to [implementation evidence](#implementation-evidence-and-open-questions). It treats UDA privacy metadata and Questions-style capture as patterns that could inform [service boundaries](#services-and-infrastructure). The matrix defers Workpads v0.2 chain, financial, and participant layers, plus Stream Dey, Cooper, and SMM layers, until the base is tested under real use. These are architectural candidates and planning judgments, not adopted ZAKO requirements.

### Records connect the layers

The architecture treats an event as a signed record associated with an Island context. A work assignment, exchange, health measurement, capability grant, or power-mode change can therefore use the same record substrate while retaining its own domain semantics and access rules. Records are intended to be appended and corrected by later records, preserving prior history rather than silently rewriting it.

This model creates a chain of obligations. The service must describe the event correctly; the identity layer must authorize and sign it; the wire and ledger layers must encode and preserve it; the distribution must protect keys and storage; and the reader must interpret the record under the correct codebook and domain. If any of these assumptions fail, the presence of a BitPads frame or a hash chain is not by itself evidence that the event is true, authorized, private, or durable on a particular device.

The architecture aims to work offline. Local creation and reading should not depend on a network. Telux names SMS, QR, Bluetooth LE, and IP as carriers when the Sovereign chooses and the distribution permits them. The BitLedger Universal Domain lists CCSDS, DTN, MQTT, raw RF, and Ethernet/IP as transport protocols. These lists describe different layers and may be composable, but the source set does not yet map each Telux carrier to a BitPads frame and delivery contract. The design question is not only how a message travels, but how delayed delivery, duplicate messages, changed keys, and different local histories are reconciled while preserving each party's records.

### Reading claims by their evidence

This Design page separates four kinds of statement:

- **Specified:** a requirement or behavior written in a named standard or protocol. This records what the document says, not whether a product implements it.
- **Proposed or researched:** an architecture, option, or feasibility assessment. It may inform the design without being a normative requirement.
- **Implemented or reported:** code, a test program, a build note, or a status report exists. A report's own claims remain attributed to that report until independently reproduced.
- **Demonstrated:** a particular behavior has been observed on an identified build and device under a described method. The sources reviewed so far do not provide a complete, revision-pinned device conformance case.

This distinction matters because the source set contains multiple generations and scopes. Some service files describe HOME, while the system standard and section name use ZAKO. Older research contains alternatives that later protocol documents formalize differently. The implementation inventory and current source tree also describe different stages. These differences are part of the design record and remain visible below.

The detailed chapters follow the system from its record foundation through identity, services, power, security, distribution, and implementation evidence. The source footers pin the MobileOS materials to commit `8c33c650e8090e810324d35d0ecf1c5f12319082`. The separate BitPads standards repository is linked directly where its wire specifications are discussed.

The source set spans repositories with distinct roles. `babbworks/mobileos` contains the ZAKO system, service, protocol, distribution, research, and ZAKO OS engineering materials. [`babbworks/bitpads-standard`](https://github.com/babbworks/bitpads-standard/tree/2d2357cb31ebee1622db455438a940caa28f2f5d) holds the BitPads v2 and BitLedger v3 protocol documents plus a new nine-part Design analysis that catalogs unresolved source mismatches. [`babbworks/bitpads`](https://github.com/babbworks/bitpads/tree/dffc6d71abf06eb2422ccf8bd7ee7f59d574527c) holds the encoder implementation project. [`babbworks/workpads-standard`](https://github.com/babbworks/workpads-standard/tree/d07140f06e0149bdef95f10a1cae4c062b42192b) is relevant to PADS compatibility. The separate `telux`, `outstack`, and `bitledger-standard` repositories currently contain short overview README files rather than separate full protocol corpora; the detailed v1 Telux and Outstack specifications are in the MobileOS ZAKO tree, and BitLedger's detailed wire specification is in `bitpads-standard`.

### Open questions

#### What is the normative hierarchy?

The corpus contains a system standard, companion protocol standards, codebooks, service specifications, profiles, research, and older design notes. A release needs a precedence rule for conflicts: which document is normative, how amendments are approved, and how a distribution reports that it follows or deviates from the hierarchy.

#### What exactly is the “two-engine model”?

The system standard names the model, while the source set contains an Exchange Engine and service-specific engines. A concise definition should identify the engines, their boundary, and the record or capability contracts between them.

#### Which HOME-era documents are part of ZAKO?

SIMBA and service specifications are stored in the ZAKO corpus but retain HOME terminology and scope. The project needs to state whether these documents were adopted as ZAKO specifications, are predecessors to be revised, or remain a related HOME system.
