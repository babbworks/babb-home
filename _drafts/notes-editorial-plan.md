# Babb Notes: first editorial slate

Working proposals for the first Notes publications under the shared product, protocol, and standard structure. These are pitches, not claims of customer research or conformance. The early publishing channel is Telegraph; Babb Notes should point to each published Telegraph page and associate it with its subject and note type. Keep the Telepat.ch credit as a future label until that service is operating.

## First slate by note type

### Field

1. **A record has to travel from the place it was made** — Follow one Workpads record from creation on a constrained device through sharing and local reading. Build from the Workpads Standard, `workpads/how-it-works.html`, and the published [Built for Feature Phones](https://workpads.org/updates/2026/04/27/built-for-feature-phones/) and [A Record That Travels](https://workpads.org/updates/2026/04/27/a-record-that-travels/) pieces. Keep the practical constraints central: D-pad navigation, offline use, and short URL encoding.
2. **What an industrial map can and cannot tell you** — Use HeavyMap's Industrial Atlas lineage to distinguish a mapped observation from a conclusion about ownership, vacancy, or opportunity. Source: `products/heavymap/index.html` and its Industrial Atlas links. Preserve the page's explicit caveats about source coverage and confidence.

### Product

1. **One profile, five tools, no context leakage** — A focused Workwarrior product story about how profile isolation coordinates existing tools without replacing them. Adapt the archived Workwarrior field note `workwarrior/field-notes/five-tools-one-profile.html`.
2. **A transaction that balances before transmission** — Explain BitLedger's double-entry invariant and its relationship to the BitPads frame. Start from `products/bitledger/index.html`, `bitpads/bitledger.html`, and `_posts/2026-06-12-what-is-bitledger.md`; verify the current wire-size and version claims against the current specification before publication.

### Market

1. **The industrial economy is local before it is legible** — Show why regional discovery needs connected place, company, infrastructure, and public-record context. Use HeavyMap's Hamilton and Niagara–Brant launch framing in `products/heavymap/index.html`; frame this as Babb's product thesis, not a measured market-size claim.
2. **Business tools have to work where connectivity does not** — Bring together Workpads and BASICS around offline operation, constrained devices, and durable records. Source: `products/workpads/index.html`, `products/basics/index.html`, and Workpads' feature-phone material. Do not generalize market demand without customer or adoption evidence.

### Customer

1. **The truck dashboard was the office** — Re-present the firsthand account in “Living the Problems” as a customer-understanding note, with its archival status and first-person scope explicit. Do not imply it represents all tradespeople. Source: `notes/living-the-problems.html` and the original archive reference in that page.
2. **What must pass between a worker and a customer?** — A question-led exploration of which service details, status, price, and signoff need to survive a handoff. Use Workpads' service-record model as the starting point; publish as a hypothesis until supported by direct conversations or field evidence.

### Making

1. **From Industrial Atlas to HeavyMap: a prototype that changed the question** — Document what the Atlas experiment tested, what it exposed about public data, and which lessons carried into HeavyMap. Source: the prototype lineage section in `products/heavymap/index.html`.
2. **Why we wrapped instead of rebuilt** — Explain Workwarrior's choice to coordinate Taskwarrior, Timewarrior, jrnl, and hledger, including the trade-offs and profile boundary. Source: `workwarrior/field-notes/why-we-wrapped.md` and `workwarrior/field-notes/the-stack.html`.

### Company

1. **Living the Problems** — Keep the existing illustrated archival essay as the first premium company note. The current local page is at `/notes/living-the-problems.html`; its existing scope note should travel with any Telegraph edition.
2. **How Babb carries a question into reviewed work** — A transparent account of Assemble's research, experiment, build, review, and documentation path, with a concrete example and clear distinction between current practice and planned capabilities. Source: `products/assemble/index.html` and `products/assemble/technical.html`.

## Coverage queue for the wider catalogue

These subjects have public overview material but are better treated as later, clearly scoped notes than forced into the first six category blocks:

- **Clarkware:** a job's event trail, notes, artifacts, and handoff on a manufacturing floor (`products/clarkware/index.html`, `_posts/2026-06-12-what-is-clarkware.md`).
- **heybabb:** a portable product knowledge base that can answer routine questions offline (`products/heybabb/index.html`, `_posts/2026-06-12-what-is-heybabb.md`).
- **Works:** the governed path from intake through storage and transformation to an authorized dispatch (`standards/works/index.html`, `products/works/index.html`). Keep draft status and implementation gaps visible.
- **.tel:** identity, routing, and channels as separate protocol concerns (`products/tel/index.html`, `_posts/2026-06-12-what-is-tel.md`). A local specification-status page now explains that the normative document itself is not in this checkout; connect the canonical specification before claiming it is available here.
- **Telux and Outstack:** group identity, bounded authority, and power-aware isolation (`products/telux/index.html`, `products/outstack/index.html`). Label these as research/design proposals, not implemented properties.
- **SIMBA and ZAKO:** long-lived system commitments and the proposed sovereign mobile system (`products/simba/index.html`, `products/zako/index.html`). Reconcile maturity, version, and scope claims before publication.
- **Workpads Standard and BASICS:** interoperability and testable commitments (`workpads/standard.html`, `products/basics/index.html`, `docs/basics-concept-v1.html`). Verify current versions and conformance language against the maintained specifications.
- **BitPads:** compact framing, enhancement grammar, and the protocol's relation to BitLedger (`products/bitpads/index.html`, `bitpads/`, `bitpadsdotorg/`). Treat the existing detail pages as source material; check versions against the current standard first.

## Telegraph publication record

For each published note, keep a small catalogue record with: stable note ID, title, category, associated catalogue IDs, publication date, Telegraph canonical URL, excerpt, presentation type (`telegraph` or `editorial`), and source references. The Babb page should resolve the Telegraph URL from this record when rendering. Do not claim a page is live-loaded until the site actually retrieves current Telegraph content at visit time; the current static Notes implementation only links to the URL in its data record.

The [official Telegraph API](https://telegra.ph/api) documents `getPage` with `return_content=true`, and supports structured page content including images, figures, and captions. A later live Babb rendering can use that read API, with a same-origin service endpoint if browser cross-origin access is unavailable. Keep rich company stories as Babb editorial pages where that gives better image control and reading experience.
