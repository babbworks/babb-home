---
---
A ZAKO distribution binds system requirements to named hardware, operating-system sources, available protections, and tested behavior. The standard remains the intended contract; the distribution profile records where a particular device meets it or falls short.
{: .plain}

### The profile makes hardware assumptions visible

The Ya-CatS22 profile names an Android 11 AOSP base, a Qualcomm QM215 platform, the Cat S22 Flip form factor, a Zambia carrier context, service choices, and a five-mode Outstack table. It includes operating targets for standby, active use, and power draw. Those targets are useful engineering constraints, but remain goals unless a dated test report identifies the hardware, software revision, method, and result.

TeluxOS research offers two different platform tracks. The AOSP track studies adapting existing Cat S22 hardware and vendor support. The open-hardware track explores a more auditable Linux-based device with different SoCs and a separate modem. The Bedrock Purity Assessment details compromises in the Cat S22's key storage, boot chain, ledger storage, kernel, and power co-processor. These documents make clear that sovereignty claims are constrained by the hardware stack, not only by software architecture.

### Implementation status needs traceable evidence

The ZAKO OS v1 tree contains C libraries and daemons, test programs, project plans, and a report describing 12 components and 1,207 passing host tests. This is meaningful implementation evidence. It should be distinguished from a successful mobile build, a booted device, sustained operation under field conditions, or protocol conformance. A report's test count is a source claim until its commands, logs, and commit can be reproduced.

A useful profile should enumerate requirements as supported, partial, deferred, or unavailable; point to source and tests for each; and state the exact build or image tested. It should separately record operational risks such as bootloader state, proprietary blobs, telephony and VoLTE, recovery, battery measurements, and data migration.

### Open questions

#### What minimum evidence permits a v1 conformance claim?

The project needs a profile template tied to a requirement matrix, reproducible build, protocol test outputs, security and power evidence, and an explicit list of deviations. Without that, "standard v1.0" names the document but not a tested system.

#### How are changes from the research corpus promoted?

The protocol documents, service specifications, profile tables, and earlier exploratory research sometimes disagree. A change process should identify the source of truth, keep superseded alternatives visible, and name which profiles adopt each version.
