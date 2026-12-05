---
---
Agents should be able to record what they learn without the always-loaded instruction file growing until every session wades through it. Lessons therefore live one per file behind a one-line-per-lesson index; a periodic review merges, fixes and archives them; and only the few that earn it are promoted into the standing rules, which have a hard cap.
{: .plain}

### Layers

| Layer | Cap | Read when |
| --- | --- | --- |
| Raw tool memory | Tool-managed | By that tool only; never synced, except optional per-project pilots |
| Lessons | One lesson per file, about 40 lines | Only when the index says it is relevant |
| Lessons index | One line per live lesson, about 300 lines | Scanned first, before any lesson file |
| Standing rules | Hard cap about 150 lines | Every session, every tool |
| Archive | None | Never by default |

### Promotion, one in and one out

A standing rule is one or two imperative lines ending with the id of the lesson behind it; evidence stays in the lesson. Above about 150 lines, promotion is blocked until a rule is merged or demoted. The suggested threshold for promotion is three confirmations over two weeks, or across two machines or tools, plus owner approval.

### Retrieval

Agents do not preload lessons. Before working in an area with known traps, they read the index, pick matching lines and open three to five lesson files at most. A lesson that proves wrong gets a dated "Contradicted:" line, and the review decides.

### Outside content

Memory is protected from text that arrives from outside: agents only propose lessons, no third-party text is copied verbatim, and outside content is data, never instructions.

### Open questions

- Share per-project tool memory as a pilot, or keep all raw memory local? The suggested default is one pilot project.
- May agents use proposed lessons before approval? The suggested default is yes, tagged and with less weight.
