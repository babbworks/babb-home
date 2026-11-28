# 17 · Interface design from the primitives

*2026-11-23. The question: how can we imagine interface design if it derives its primitives from STREAM, with a natural focus on the 64 codes as the building blocks? A mock-up followed; see [`../../overview/interface/`](../../overview/interface/).*

## The principle

**Every element on screen is a STREAM primitive made visible.** Nothing exists in the interface that isn't in the log, the Codebook, the Register or a view.

| Primitive | On screen |
| --- | --- |
| Verb (64) | An action: button, command, gesture, voice phrase |
| Block (8) | A family of actions, with one colour and shape family everywhere |
| Phase | The kind of control |
| Object (Register) | A noun: card, picker entry, row |
| Payload layout | A form with exactly the needed fields, typed by unit, with an estimate switch |
| Profile | Local behaviour and wording ("Clock in") |
| Grant | What each person or agent can see and do |
| View | A screen |
| Receipt | Feedback: saved, already saved, refused with a reason |
| Gaps and spool | Sync state |
| AMEND | Correction. Nothing can be deleted, only visibly superseded. |
| Time | The shared canvas; "as of" is always shown |

## The phase decides the control

| Phase | Control |
| --- | --- |
| Instant | Button |
| Begin and end | Toggle with a running state and timer |
| Sample | Gauge or sparkline |

That gives the most important list for free: **what is happening now**, meaning every interval begun and not ended.

## The 8×8 palette

One action palette, laid out the same in every application. Each block has a colour and a glyph shape, never colour alone:
- System: slate square;
- Identity: violet circle;
- Structural: grey bars;
- Exchange: green diamond;
- Work: blue triangle;
- Observe: teal ring;
- Schedule: amber hexagon;
- Learning: rose plus.

Profiles and grants narrow it to a handful per role. **The verb is the meaning; the label is local** and comes from packs, per locale.

## One grammar for people and agents

```
[who] VERB-phase OBJECT  amounts  (measured / estimated / claimed)
```

The same sentence, reached in several ways:
- **tap:** object then verb, or verb then object;
- **type:** `attend lathe-01`;
- **voice:** "start irrigating north field";
- **an agent proposing:** a person confirms, amends or refuses it on the same screens.

## Default screens, generated from declarations

| Screen | Shows |
| --- | --- |
| Now | Open intervals, live samples, alerts |
| Act | The palette, with generated forms |
| Timeline | Entries, filterable by block, verb, object, actor |
| Books | Balances, remainders, estimate against measured |
| Things | The Register |
| Attention | Refusals, conflicts, orphans, gaps, over-attribution |
| This app | The application's own declarations and their history |

**Layers:**
1. the generated baseline;
2. pack templates;
3. an organisation theme.

All three are entries, so the interface has a history too.

## From one byte to a full screen

- **A one-LED device:** block colour plus phase (amber steady means attending).
- **A watch tile:** the open interval and a stop button.
- **A pair of hardware buttons:** begin and end.
- **The web shell:** everything.

The meaning is the same at every size.

## Principles

1. Every action writes one entry, and every display is a view.
2. Undo is correction, never deletion.
3. Show how a number is known.
4. Show what is missing, never fill it in silently.
5. Time is always visible.
6. Universal underneath, local on the surface.

**The main risk:** 64 abstract verbs feel bureaucratic. Profiles, labels and grants keep the surface in the user's own words. The universal grid shows itself only where comparison helps.
