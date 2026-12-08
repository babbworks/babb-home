---
---
The MobileOS repository contains a substantial ZAKO OS engineering tree: 15 component directories and 75 tracked C and header files under `zako-os-v1/system/components` at the reviewed source revision. Those files show implementation work for BitPads and BitLedger libraries, identity and signing, Telux daemons, the Exchange Engine, Outstack, and related services. Their presence is evidence of code, not by itself evidence of a reproducible mobile build, device operation, passing tests, or protocol conformance.
{: .plain}

### The repository contains several kinds of evidence

The [system engineering directory](https://github.com/babbworks/mobileos/tree/8c33c650e8090e810324d35d0ecf1c5f12319082/zako-os-v1/system) includes plans, component inventories, AOSP linkage notes, language research, Cat S22 prototyping material, and component source. The component directories include C implementations and test programs for record codecs and utilities, Telux identity/ledger/sharing services, the Exchange Engine, Outstack power control, and Oware.

The sources occupy different evidence levels:

- A specification states a required or proposed behavior.
- A plan names work, dependencies, or expected tests.
- A source file shows that code was written.
- A test program shows an intended executable check; a prebuilt test binary in a repository does not show that the current source passed it.
- A recorded test result is a report tied to its own time and environment.
- A reproducible build or device observation needs its exact source revision, commands, artifacts, hardware, and logs.

The source review counted files but did not compile or run them. The 15-directory and 75-file counts are repository inventory facts at MobileOS commit `8c33c650e8090e810324d35d0ecf1c5f12319082`; they say nothing about test success. The current tree also contains tracked executables and platform-specific build artifacts, so future status reporting should distinguish source, generated artifacts, and reproducible build outputs.

### The status documents describe different snapshots

The June 2026 [Cat S22 prototyping report](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/zako-os-v1/system/prototyping-with-cat-s22.md) says phases 1–3 are complete and reports 1,207 tests passing, with hardware integration as subsequent work. This is the report's stated status. This Design page has not rerun those tests or reproduced a device build.

The [component inventory](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/zako-os-v1/system/01-component-inventory.md) describes a 49-item engineering plan and lists zero code and zero verified components in its summary table. That conflicts with the current repository tree, which has source and test files in 15 component directories. The documents likely refer to different stages or inventories, but the site should retain that as an unresolved snapshot conflict until dated component status is reconciled.

The [protocol deviation log](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/zako-os-v1/system/protocol-deviations.md) records implementation interpretations for BitLedger decoded field widths and a replacement of an earlier BitPads header sketch. It states that the field-width change preserves the wire layout and that the BitPads header was changed to match v2. These are useful compatibility records. Each should eventually point to the exact source code, protocol revision, vector or test, and review decision that demonstrates the claimed effect.

### Architectural seams should stay visible

The material review surfaced several issues that affect how the whole system is described:

- **HOME and ZAKO:** SIMBA and service specifications use HOME terminology even though they are stored in the ZAKO tree. Their formal adoption or renaming is undecided in the sources reviewed.
- **Telux sharing priority:** Telux Protocol v1 describes `telux-sharedb` as INTERACTIVE in its daemon section, but later says its core exchange functions are CRITICAL. The intended boundary may be function-specific, but the document does not resolve it.
- **BitPads frame sizes:** ZAKO Standard v1 summarizes a 40-bit BitLedger record and a 1-to-44-byte transmission range; BitPads v2 also describes a 28-plus-byte full frame and gives a 22-byte minimum breakdown. The exact layers and optional fields need one checked table.
- **Status vocabulary:** “specified,” “code exists,” “tested,” “integrated,” “booted,” and “conformant” appear across plans and reports without a common state model. Site language should use these as separate statuses.
- **The two-engine model:** the system standard names it, while protocol files define multiple engines and services. The architecture needs one explicit diagram and definition.
- **Standards ownership:** the BitPads standards, MobileOS system standard, and implementation repositories have different scope and revision histories. The source of truth for each protocol and the update path into ZAKO need to be explicit.

These conflicts should not be repaired by editorial inference. A later decision can update the appropriate source specification and then this synthesis. Until then, the Design page treats them as open findings and links readers to the underlying material.

### A conformance record closes the evidence chain

An implementation report should connect a requirement to its code, build, and test. For each requirement, it should include the protocol version and clause; implementation component and source revision; test vector or procedure; command and environment; pass, partial, deferred, or unavailable result; logs or artifact; and known deviations. Device-level claims should additionally name hardware revision, firmware and boot state, kernel, battery and thermal conditions, carrier configuration, and field-test method.

The chain can be stated as:

$$\text{requirement} \rightarrow \text{implementation} \rightarrow \text{reproducible test} \rightarrow \text{distribution evidence}$$

Each arrow is a separate verification obligation. A code directory does not prove the implementation matches the requirement; a host test does not prove it builds for the target; a successful build does not prove it boots or enforces a security property; and a booted device does not establish conformance without a scoped test report.

### Open questions

#### Which source tree and status table are current?

The implementation inventory, prototyping report, component source, and June 2026 Oware architecture summary should be reconciled against a dated engineering status. The site should avoid repeating counts such as “12 components” or “1,207 passing tests” without stating their source and date.

#### What is implemented on a target device?

The reviewed tree contains host-oriented C projects and test programs. A current profile should identify whether any code has been cross-compiled, integrated into AOSP, booted on the Cat S22, or demonstrated on the open-hardware track, with artifacts for each claim.

#### Which deviations are accepted?

The deviation log explains two choices. A conformance process still needs an owner decision for each item, an interoperability test, and a clear statement of whether the change is an implementation detail or a protocol amendment.

#### What does a ZAKO v1 release mean?

“Standard v1.0,” “ZAKO OS v1,” and the Ya / BabbCat distribution are different objects. Their release criteria, compatibility rules, and status labels need explicit definitions so a standard version cannot be mistaken for a released or conformant operating system.
