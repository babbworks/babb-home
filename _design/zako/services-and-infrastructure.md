---
---
ZAKO services are intended to use shared identity, record, capability, and power rules rather than inventing separate authority systems. Native services define domain-specific Islands and record types. SIMBA describes how an external service can be admitted as a named participant. Infrastructure profiles extend the model to synchronization, hosted group coordination, content delivery, and published endpoints.
{: .plain}

### SIMBA makes service admission explicit

The [SIMBA Standard v1](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/PROTOCOLS/SIMBA-Standard-v1.md) defines an external service as a SIMBA Node when it seeks to run inside the system, access an Island, produce ledger records, or mediate an exchange. A node declares a service identity, process class, capability requirements, record model, and lifecycle in a signed Service Manifest. Admission, installation, suspension, resumption, and revocation are described as governed transitions.

This model makes “installed” different from “trusted with every record.” A node receives scoped capability grants and must declare the records it writes. SIMBA also requires process-class compliance under Outstack, applies forwarding restrictions, and states that services should not make silent network calls. The intended result is a system where an external provider contributes a function while the device retains authority over execution, data access, and recording.

Those are specification claims. The reviewed sources do not yet establish a complete reference implementation of manifest verification, capability enforcement, process isolation, lifecycle revocation, or network-call control. The implementation tree and distribution profile should eventually show where each control is enforced and how a test detects a bypass.

### Service specifications give records their domain meaning

The service files define separate record contexts rather than one undifferentiated application database:

- **PADS** models work records and Work Islands, including assignment, progress, completion, travel, period tallies, counterparty access, and exchange with payment. Its package configuration describes dependencies on Telux identity and ledger services and a `pads-v1` URL compatibility path.
- **Health** defines a Health Island, measurement records, sensor inputs, privacy defaults, and restricted forwarding for sensitive categories. Its specification distinguishes an external party's read grant from authority to write directly into the Sovereign's health history.
- **Academy** records learning consumption, progress, assessment, mastery, and credentials. It distinguishes the Academy service from the learning functions that derive recommendations or summaries.
- **Agreements** describes bilateral and multi-party commitments through proposal, counter, acceptance, active, breach, amendment, suspension, completion, and expiry records. Each party retains a sovereign copy and signs the records it creates.

These services share the record substrate but assign different access, signing, lifecycle, and privacy rules. A uniform frame format does not make their meanings interchangeable. Each service needs its own validation rules, capability scopes, correction behavior, and interoperability examples.

The [PADS specification](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/SERVICES/PADS-Service-Specification-v1.md) and package notes also refer to Workpads compatibility. The separate [Workpads Standard repository](https://github.com/babbworks/workpads-standard/tree/d07140f06e0149bdef95f10a1cae4c062b42192b) contains additional format and record documents. That relationship should be described as a compatibility boundary with named versions, not as proof that the two systems already interoperate.

### Infrastructure adds shared services without replacing local authority

The [Infrastructure Extension Profile](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/CORE/ZAKO-Infrastructure-Extension-Profile-v1.md) describes roles for multi-device synchronization, hosted newgroup ledger nodes, content nodes, endpoint publication, and revenue-sharing records. Its architecture allows infrastructure to assist discovery, availability, and shared ordering while each personal device retains an identity and a local record history.

Every role adds a trust question. A hosted ledger may countersign intake or establish an order, but the protocol must say whether that order is authoritative, how local copies are reconciled, and what participants can verify if the host disappears. A content node may reduce bandwidth and improve availability, but content identity, freshness, and access policy still need signatures or hashes. An endpoint registry can assist discovery but must not become an undisclosed identity issuer or mandatory network dependency.

The extension profile is therefore an optional architecture layer, not a requirement that every distribution run a server. It needs explicit failure behavior: local operation without infrastructure, offline synchronization, duplicate and conflicting events, node enrollment and removal, stale service endpoints, and recovery after a hosted role is compromised.

### The source set has a naming and scope seam

SIMBA and the four service specifications sit under `ZAKO/`, but their own text describes the HOME standard and its HOME device model. The ZAKO Standard describes a related system with many of the same concepts. The repository placement suggests a relationship, but does not establish whether the documents were formally adopted, renamed, or remain earlier specifications.

For this Design draft, their contents are treated as relevant source material and their original HOME terminology is retained when describing their claims. Before they are presented as normative ZAKO requirements, the owner should decide whether to issue ZAKO versions, define a compatibility mapping, or keep a clear distinction between HOME and ZAKO.

### Open questions

#### What is the trust boundary for an external service?

SIMBA names manifests, DIDs, capabilities, process classes, and record models. A complete profile must specify signature roots, manifest revocation, package integrity, filesystem and IPC access, network policy, data retention, and what happens when a service violates its declaration.

#### How do service records compose across Islands?

The specifications describe domain records and some exchange flows. Cross-service operations need explicit linking and rollback rules so a PADS invoice, Agreement, Exchange record, and ledger event can be reconciled without treating a partial workflow as complete.

#### How are hosted roles verified and replaced?

The infrastructure profile should define ordering and countersignature guarantees, enrollment and removal, audit access, conflict resolution, migration between hosts, and continued local operation during a network partition.

#### Are HOME documents adopted into ZAKO?

This is an editorial and normative decision. The site should not silently convert the documents' names or claims. Their status needs to be settled before they are cited as binding ZAKO requirements.
