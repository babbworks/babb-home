---
---
Telux supplies ZAKO's identity, authority, and exchange model. It treats each device as a network of local entities and Islands, then uses the same signed-record concepts when exchange crosses devices or carriers.
{: .plain}

### A device contains a sovereign network

The Telux Protocol describes a network of identities and relationships inside one device: a Sovereign, service daemons, Islands, and sub-entities exchange records through a shared protocol. The model is intentionally scale-independent. A daemon-to-ledger exchange and a device-to-device payment are both Telux exchanges, though their transports and authority scopes differ.

The protocol names DIDs for participants, signing keys for records, capability grants for scoped access, and Islands as security and ledger contexts. `newgroup` introduces a shared context with a lifecycle and a truth anchor. It allows participants to coordinate without requiring every participant to delegate their entire identity to a central host. The protocol includes hosted newgroups as an option, with extra authority and record responsibilities.

Carriers are treated as roads, not identity authorities. SMS, QR, BLE, and IP may carry a message, but the participants and signed records establish what the message means. This enables offline creation and delayed exchange, while leaving synchronization and conflict resolution as critical protocol obligations.

### Authorization and exchange are connected

Telux names three system daemons: `telux-ledgerd`, `telux-identd`, and `telux-sharedb`. Together they divide durable record storage, identity and capabilities, and external transmission. The SEND/RECEIVE cycle is intended to make both sides of an exchange visible. Conservation rules from BitLedger constrain quantities while identities and signatures make each side attributable.

The intended separation has a security benefit: transport providers need not become authorities over identities or content. It also creates failure modes. A sender may lose connectivity after sending but before receiving an acknowledgment; a key may be revoked while queued records remain; two offline devices may each believe they have completed a bilateral exchange. The protocol must make those states explicit and recoverable.

### Open questions

#### What does a shared truth anchor guarantee?

The protocol uses this term for newgroups, but implementations need ordering, admission, removal, and recovery semantics. A hosted ledger can assist coordination but introduces availability and operator trust considerations.

#### How do identity rotation and revocation work across offline peers?

Locally chained key-change records can preserve identity continuity, but remote peers may see records out of order or remain disconnected during revocation. The acceptable stale-authority window must be stated.

#### How is private metadata protected?

Signed records support provenance but may reveal participation and timing. The protocol should distinguish public, peer-visible, group-visible, and local-only data, and explain what remains observable to carriers.
