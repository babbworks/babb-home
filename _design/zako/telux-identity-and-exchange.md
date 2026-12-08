---
---
Telux supplies ZAKO's identity, authority, and exchange model. It treats a device as a local network of identities, services, and Islands, then uses signed records when an exchange crosses devices or carriers. The protocol's central design criterion is trustworthy exchange; the same rules are intended to work when participants are offline and when transport choices are constrained.
{: .plain}

### Identity and Islands describe who may act where

The [Telux Protocol v1](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/PROTOCOLS/Telux-Protocol-v1.md) describes a Sovereign identity, local service identities, decentralized identifiers, signing keys, and capability grants. A capability is a scoped authorization recorded for an entity; it gives a service or participant specified access rather than treating possession of the device as unrestricted authority. The protocol also describes delegation and revocation, which means the grant chain and the authority to change it must remain inspectable.

An Island is a ledger and security context for a group of records and participants. The protocol assigns standard sub-entities for system, identity, exchange, journal, health, academy, and other functions, with additional ranges for work contexts. An Island is therefore both a semantic partition and an access-control boundary. Its practical strength depends on enforcement: naming a context in a record is not the same as preventing an unauthorized process from reading or changing it.

The identity daemon is described as the custodian of private keys and the issuer of capability records. The package configuration discusses hardware-backed Keymaster storage where available, a software fallback, identity lock behavior, and key rotation. These are profile choices. The protocol's security claims depend on the chosen key backend, its boot and unlock path, backup and recovery behavior, and correct implementation of signing and verification.

### Exchange is a recorded state transition

The Exchange Engine models a send and receive as linked evidence rather than treating a transport's delivery receipt as the transaction itself. The source protocol assigns separate SEND and RECEIVE events, describes pending exchanges and acknowledgements, and requires the exchange layer to check quantity conservation for full BitLedger records. This can make each party's local history explicit even when a network is unavailable.

The design has useful failure boundaries. A message can be composed locally and placed in an outbound queue; a carrier can become unavailable; a remote party can receive a record while the sender misses the acknowledgement; an identity can rotate while old messages remain queued. The source describes records, queues, and acknowledgement signals, but implementations still need clear rules for idempotency, replay, timeouts, duplicate delivery, expiry, refund or cancellation, and the point at which each party considers an exchange settled.

The design aims to preserve per-party sovereignty. A device writes its own signed records; it need not rely on a central server to create a local record. Shared coordination can be provided by a newgroup or an optional hosted node, but the hosted role adds trust and availability questions. The [Infrastructure Extension Profile](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/CORE/ZAKO-Infrastructure-Extension-Profile-v1.md) specifies hosted ledger roles, record intake, countersigning, ordering, enrollment, content delivery, and endpoint publication as extensions to the personal-device model.

### Newgroups extend local authority to shared contexts

A newgroup is a shared Island context with a lifecycle, participants, and a shared truth anchor. The Telux protocol describes creation, admission, operation, closure, and an optional hosted form. The per-party copy remains the default sovereignty model; hosting may assist coordination but must not silently replace each participant's local records or become the sole source of identity.

This gives Telux a scale range: a daemon can exchange records with a local ledger, services can coordinate within one device, two devices can exchange directly, and a group can coordinate among several parties. The protocol presents these as instances of one exchange model, while transport and authority scopes differ. That scale independence is an architectural intent; each transition between scopes still needs explicit authorization and synchronization rules.

### Carriers move records; they do not define their authority

The protocol treats SMS, QR, Bluetooth LE, and IP as carriers. A carrier can affect latency, availability, privacy, cost, energy use, and payload size. It should not become the source of record identity or authorization. Telux's carrier selection is expected to consider what the receiver can accept, what channels are available, and what Outstack currently permits.

The Cat S22 working notes make this concrete: they map carrier configuration for Zambia and describe identity setup, exchange flows, and transport selection. Those are distribution-specific engineering inputs, not global rules for every ZAKO profile. Carrier metadata may also reveal timing or participation even when payloads are signed; the sources do not yet provide a complete metadata privacy model.

### The daemon triad separates record, identity, and transport duties

The `zako-telux` package configuration assigns three core roles:

- `telux-ledgerd` validates and durably stores records, checks chain continuity and applicable invariants, then acknowledges or rejects intake.
- `telux-identd` holds or mediates access to identity keys, signs records, and manages DIDs, capability grants, and identity state.
- `telux-sharedb` mediates outbound sharing, applies forwarding rules, selects carriers, queues records, and routes inbound frames to the ledger.

This division limits which components handle key material and which component can transmit records. Telux Protocol v1 has a process-class inconsistency: its `telux-sharedb` daemon description calls the service INTERACTIVE, while the conformance section says the core exchange functions of `telux-sharedb` are CRITICAL. `telux-ledgerd` and `telux-identd` are assigned CRITICAL. Whether these priorities, access controls, or durability properties are enforced depends on the process manager, kernel and SELinux policy, storage stack, and distribution profile.

### Open questions

#### What does a shared truth anchor guarantee?

The protocol uses the anchor to coordinate group records. It needs precise rules for ordering, countersigning, membership changes, conflicting local histories, node failure, and recovery when a device has been offline for a long time.

#### How do revocation and key rotation work for offline peers?

A local key-change record can preserve continuity in one ledger. A peer may not see that record before receiving a message signed by the old key. The allowed stale-authority window, handling of queued messages, and recovery from lost keys need explicit rules and tests.

#### Which fields are visible to carriers and group members?

Signatures provide attribution and integrity under cryptographic assumptions, not confidentiality. Telux needs a data classification for public, peer-visible, group-visible, and local-only fields, plus a threat model for traffic analysis and carrier metadata.

#### What makes an exchange settled?

The SEND/RECEIVE cycle and ledger records describe the intended evidence. A normative state machine should define atomicity, duplicate messages, partial receipt, timeouts, cancellations, and each party's finality rule.
