---
---
Telux proposes a group model for people and non-human participants that need to act together across a system. A `newgroup` names that coalition; an Island provides the proposed security boundary around its members. The model matters because membership, authority, and resource access are meant to be visible parts of the system rather than conventions scattered across accounts and services.
{: .plain}

### A group is a changing set of participants

The research uses `newgroup` for a proposed expansion of the ordinary Linux group idea. Its members may be human users, local system services, commercial APIs, AI models, or connected physical systems. A group may be temporary or persistent, and its members may be local or remote. In this vocabulary, a group is a coalition with a shared purpose and processing priorities, rather than only a list of user IDs attached to filesystem permissions.

That definition raises a boundary question before it answers an implementation question: what does membership authorize? The research mentions communication, resource access, processing priority, exchange obligations, and power budgets. It does not define a single membership record or say that every newgroup must grant all of those rights. A conforming model would need to distinguish the fact that an entity belongs to a group from the capabilities that membership supplies.

The difference matters for automation. A service account may identify a process, but it does not by itself express which human or organization authorized the service, which other participants it may contact, what resources it may use, or how long that authority lasts. Telux is trying to make those relationships explicit. The research does not yet specify the identity proof or wire protocol that would make a remote API or AI process a trustworthy member.

### An Island gives the group a place and an authority

The proposal places every group within an Island, also called an Isle in some research notes. An Island is described as the primary security boundary. It must identify a Sovereign: the person, group, or other authority that controls the Island's lifecycle and can delegate some powers.

This adds an authority relation to the membership relation. A member may participate in a group; a Sovereign governs the Island that contains it. The distinction is useful only if the system can say which actions belong to each role. The documents name group creation and removal, membership, power-budget delegation, and exchange authorization as possible sovereign powers. They do not define whether those powers are independent capabilities, whether they can be delegated more than once, or how a member challenges an invalid action.

“Death” in the source is the end of a member's persistent presence on an Island, not a claim about biological death. The wording suggests that membership lifecycle should be recorded and that an identity can remain meaningful outside one Island. A removal therefore needs a clear scope: revoke one membership, all capabilities granted through it, or the entity's identity itself. Those are different operations, and the present research does not collapse them into one.

### What the model does not settle

The design is not yet a kernel interface, an identity specification, or a protocol for joining remote entities. The comparison with Linux groups motivates the direction, but the source does not define the exact object model or establish that existing systems cannot express every use case. It is safer to read `newgroup`, Island, and Sovereign as vocabulary for a proposed authority model.

For an implementation to test the proposal, it would need at least: a stable identifier for each Island and group; a member identity and proof method; an explicit mapping from membership to capabilities; rules for delegation, expiry, and revocation; and a record of lifecycle changes. It would also need to define what happens when an entity participates in several Islands whose authorities disagree.

### Open questions

#### What identifies a non-human member?

The research names certificates, tokens, and a new identity primitive as alternatives. Existing certificates can reuse infrastructure but may bind identity to an issuer. Tokens can be scoped and short-lived but require a trusted issuer and rotation path. A new primitive could fit the authority model more closely, at the cost of defining and maintaining another identity system. The documents do not select one.

#### What authority does group membership grant?

One route is to make membership itself a broad capability. That is simple to explain, but makes accidental overreach likely. Another is to keep membership as a relationship and grant separate capabilities for communication, resources, budgets, and exchange actions. The second route is more precise but needs a defined capability vocabulary and usable delegation rules.

#### How are Island boundaries crossed?

The research leaves cross-Island communication open. A shared broker could mediate exchange and provide one audit point, but would create a central dependency. Direct capability exchange could avoid that broker but needs mutual identity, clock, replay, and revocation rules. No cross-Island protocol is documented yet.
