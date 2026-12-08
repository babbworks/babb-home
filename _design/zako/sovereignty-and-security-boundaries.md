---
---
ZAKO defines sovereignty as control over identity, records, permissions, and device behavior. The design combines local custody, signed records, capability grants, offline operation, and platform protections. These properties span software and hardware: the protocol can state who should authorize an action, while the distribution must protect the keys and enforce that decision against processes, firmware, and physical interfaces.
{: .plain}

### Sovereignty is a boundary claim that needs an enforcement map

The ZAKO Standard describes the device user as Sovereign, with local records and identity that do not depend on an external issuer. Telux gives that claim a structure: a DID identifies an actor, a key signs records, an Island organizes context, and a capability grant scopes access. This is a meaningful authority model, but each element relies on an enforcement chain. The signing key must be protected; the process requesting a signature must be authorized; the ledger must validate and persist the result; and the sharing path must obey the record's forwarding policy.

The source documents describe layered controls. `telux-identd` is the intended key custodian. The package notes prefer hardware-backed Keymaster where available. SIMBA uses capabilities and service manifests for external services. SELinux is named as an independent restriction for the Journal sub-entity. The Cat S22 security profile discusses Android verified boot, file-based encryption, and device-specific key and boot configuration. A custom Telux-SEC Linux Security Module and Outstack execution hook appear in engineering plans as concepts or future work, not as a demonstrated security boundary on a released device.

Each control should be described at the level supported by evidence. A capability checked only by a service can be bypassed if that service is compromised. SELinux can restrict process access if the policy is complete and correctly loaded. Verified boot can establish the integrity of booted images under its key model, but does not remove vendor code or vulnerabilities. Hardware-backed key storage can reduce key extraction risk, but does not prove that a signing request is authorized or that all copies and backups are protected.

### Offline operation changes the security model

The standards place local record creation and reading before network availability. This reduces dependence on a continuously reachable service, but it shifts more responsibility to each device: secure storage, local authorization, queue handling, replay protection, and reconciliation after disconnection. A peer may not know that a capability was revoked or a key rotated while it was offline. A hosted node may improve coordination while introducing operator trust and availability risk.

Carriers can also observe metadata even when a payload is signed or encrypted. SMS, BLE, QR, and IP differ in range, discoverability, radio power, latency, and physical exposure. The current sources discuss carrier selection and forwarding restrictions but do not yet provide one complete privacy classification for record fields, group membership, exchange timing, and carrier-visible metadata.

### Platform research shows the limits of a software-only claim

The TeluxOS Bedrock Purity Assessment examines Cat S22 constraints in key storage, boot chain, ledger storage, kernel security, and the power co-processor. Its purity percentages are research estimates from that document, not independently measured security scores. The AOSP and open-hardware prototype reports describe two possible paths: adapt a commercially available Cat S22 with its vendor dependencies, or design a device around a more auditable hardware stack. They imply different costs, supply chains, modem choices, and maintainability constraints.

Outstack's research proposes that controllable power domains can reduce the attack surface of selected components. That proposition depends on the board's physical power controls and the quality of the measurement and control path. A software mode change is not equivalent to removing power from a component. The site should state which actuator a profile actually has and treat any security benefit as a hypothesis until measured against an explicit threat model.

### Build a threat model per distribution

A useful security profile should identify the actors and failures it covers. The source material supports examining at least these cases:

- A third-party service requests more Island access than it needs or violates its manifest.
- A carrier or relay delays, duplicates, observes, or alters a transmitted frame.
- A device is lost, stolen, unlocked by an attacker, or restored from an old backup.
- A key is revoked while one or more peers remain offline.
- A hosted ledger or content node becomes unavailable, compromised, or operator-controlled.
- A distribution update, boot image, kernel, vendor blob, or radio component contains vulnerable or opaque code.
- A power-mode transition prevents a required record, key operation, or communication from completing.

For each case, the profile should name prevention, detection, recovery, and residual risk. The current BASE distribution includes security and de-Googling notes, while the Cat S22 profile names boot, encryption, carrier, and key choices. These are inputs to a profile; they are not a completed independent security review.

### Open questions

#### What does “data does not leave without explicit action” mean for services?

Health, Academy, PADS, SIMBA, and infrastructure documents describe service and network behavior. The system needs a precise definition of explicit action, background synchronization, delegated authority, consent withdrawal, and what is logged when a service transmits data.

#### Which security properties are normative and testable?

The source set uses terms such as sovereignty, secure Island, protected journal, and hardware-backed keys. Each needs a requirement, threat model, enforcement point, and test or inspection method before a distribution can claim it.

#### What does the Cat S22 allow, and what remains vendor-controlled?

The purity assessment and AOSP prototype are useful evidence about constraints. A dated profile should tie each conclusion to a hardware revision, boot state, kernel and vendor source, key backend, and reproducible test.

#### Which alternative is the current hardware direction?

The AOSP adaptation and open-hardware track optimize different goals. The documents should identify which is exploratory, which has an owner decision, and how both remain compatible with the hardware-independent system standard.
