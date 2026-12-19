---
---
If every application is a different reading of one record, there should be a way to describe an application without writing a separate program and database. Loom is a proposed small language for that: forms, screens, rules and automations that become part of the record they work on. Nothing of it is built yet. It matters because it is the route by which people other than developers could shape the tools.
{: .plain}

### One effect, pure views

Loom is meant for operators and domain people as well as developers. A program compiles to a pack, so adopting an application is one BIND entry, and the application's definition lives in the same log as the work it shows.

A Loom program changes the world in one way only: it submits an entry, which the log accepts or refuses. A button, a form, a rule's verdict and an automation's reaction are all entries.
{: #one-effect data-kind="logic" data-name="One effect" data-from="one-log-pure-view,authority-and-packs-pack-format"}

The other principles follow from the kernel: views are pure and read up to an address; the phase decides the control; units are types; values carry how they are known; an act is shown only to viewers the log would accept it from; any screen can be shown as of any position; labels are local while codes are universal; and a rule refuses or flags an entry but never rewrites history.

### Six constructs

| Construct | What it does | Compiles to |
| --- | --- | --- |
| `kind`, `unit`, `profile` | Declares vocabulary | CREATE entries |
| `view` | Computes something from the log | A view declaration with inputs and method hash |
| `rule` | Judges an entry at submission | A rule: refuse or flag |
| `act` | Defines a form for one verb | A form bound to a verb and phase |
| `screen` | Arranges views and acts | A screen declaration |
| `when` | Reacts by proposing or submitting an act | An automation and its actor |

```
view scrap_rate(m: machine) : ratio reads FINISH, INSPECT =
  count(INSPECT where object.machine = m and result = "scrap")
    / count(FINISH where machine = m)

rule spend_needs_approval on PAY
  when total(legs, USD) > 500 USD
  require basis is an AGREE by role "approver"
  else refuse "spend over 500 USD needs an approval"
```
{: #constructs data-kind="grammar" data-name="A view and a rule" data-from="one-effect"}

### Types are the record's own ideas

Units of the same dimension convert exactly. Units of different dimensions never mix:

```
use.J + use.xs              -- error: energy + cpu-time
use.J + 2 kWh               -- ok: 7,200,000 J added exactly
use.J * price(t1, J, USD)   -- ok: money, and the result names tariff t1
```
{: #unit-types data-kind="grammar" data-name="Units as types" data-from="the-books-conversion-price"}

Every value is measured, estimated or derived, and combining values gives the weakest. In the draft's table the order from strongest to weakest is measured, estimated, derived, and a derived value cites its view:

$$
\mathrm{known}(a \circ b) = \min(\mathrm{known}(a),\ \mathrm{known}(b))
$$
{: #weakest data-kind="math" data-name="Combining how values are known" data-from="unit-types"}

Only conserved units sum across acts, so summing children's wall time is an error; envelope and parallelism are offered instead. A view may be read as of an address. Occurrence times may be compared but not treated as an order, since order is the address. A screen that shows an act to viewers who could never submit it draws a compile warning.

### From program to running screen

A program's units, authority and view inputs are checked, it compiles to a pack, and a preview precedes the BIND. A shell then runs views over the log and draws screens. A viewer's act becomes one entry, which the log checks against the kernel and the pack's rules, and every answer, accepted, refused or flagged, is journaled.

The shell holds no state, and the same shell serves every pack. Where the language cannot express a view, a view names a WebAssembly module by hash, run with no imports. Elapsed time shown on screen is the only clock. It is a display function and not a view, so views stay pure.

A rule judges only entries submitted after it is adopted. Earlier entries may be flagged by a view and are never made invalid after the fact.
{: #no-retroactive data-kind="logic" data-name="No rule reaches backwards" data-from="one-effect,kernel-identity-core-rules"}

The draft shows a working screen from the repository, about 600 lines of JavaScript, expressed in about 30 lines, because forms, dry-run checks, receipts, retries and sequence numbers come from the kernel. That is a design estimate: the compiler does not exist.

### Where this stands against the 24 November Rust build
{: #where-this-stands-against-version-1 data-version="v0a"}

A pack today holds declarations of units, profiles and views. Rules, acts and screens could be carried as declarations, but nothing enforces them, because the log does not yet act on those kinds or run rules at submission.

### Open questions

#### Where do rules run?
{: #where-do-rules-run data-state="open" data-from="one-effect" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The recommendation is in the log at submission, using the same check as the dry run, because a rule enforced only by a screen can be bypassed by any other writer. It makes pack rules part of what every implementation must execute identically.

#### How much general programming?
{: #how-much-general-programming data-state="open" data-from="constructs" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The recommendation is none at first: expressions, filters, sums, counts and pairing, with a WebAssembly view as the escape. A small language can be checked completely before adoption and written safely by agents, and will meet cases it cannot say.

#### Who may adopt an application?
{: #who-may-adopt-an-application data-state="open" data-from="one-effect" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Anyone with an admin grant, with a preview showing every rule, automation and new act. Adopting software changes what the log accepts, so it should be seen first; how a reviewer judges the effect of a rule is the harder part.
