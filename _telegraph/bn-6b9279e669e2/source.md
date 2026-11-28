# 10 · The 6-bit and 2-bit split

*2026-11-23. The question: what are verbs in our system, that is, the 6-bit and 2-bit split? This is kept as a reference.*

Every entry's type is one byte:

```
[ p p | b b b | i i i ]
  │ │   └─┬─┘   └─┬─┘
  │ │   block   index        ← the verb (6 bits = 64 verbs)
  └─┴─ phase (2 bits = 4 phases)
```

## The verb: 6 bits, 64 verbs

| Block (bits) | Covers | Verbs |
| --- | --- | --- |
| System (000) | machines and power | POWER_CHANGE, MODE_CHANGE, GATE, RESTORE, CALIBRATE, ASSIGN_CLASS*, SUSPEND, RESUME |
| Identity (001) | who and what exists, and authority | GRANT, REVOKE, DELEGATE, EXPIRE, CREATE, BIND, ATTEST, VERIFY |
| Structural (010) | the record itself | OPEN, CLOSE, JOIN, LEAVE, REMOVE, COMMIT, AMEND, DISPUTE |
| Exchange (011) | dealings between parties | SEND, RECEIVE, ACK, INVOICE, PAY, QUOTE, AGREE, COMPLETE |
| Work (100) | jobs and tasks | ASSIGN, START, PROGRESS, FINISH, INSPECT, REPORT, EXPENSE, TRAVEL |
| Observe (101) | noticing and measuring | OBSERVE, NOTE, JOURNAL, CAPTURE, MEASURE, ESTIMATE, COMPARE, ALERT |
| Schedule (110) | time and plans | SCHEDULE, RESCHEDULE, CANCEL, REMIND, TRIGGER, RECUR, ATTEND, DELEGATE_EVENT* |
| Learning (111) | agents and automation | QUERY, RESPOND, ACT, DEFER, LEARN, TEACH, RECOMMEND, AUTOMATE |

\* ZAKO's Codebook uses the names ASSIGN and DELEGATE twice each. The Rust kernel renames 0x05 to `ASSIGN_CLASS` and 0x37 to `DELEGATE_EVENT`, so every name is unique. Mapping to ZAKO is always by code.

## The phase: 2 bits

| Bits | Phase | Mark | Meaning |
| --- | --- | --- | --- |
| 00 | instant | (none) | the act happened at one moment |
| 01 | begin | `(` | an act that takes time has started |
| 10 | end | `)` | that act has finished; its entry can carry `use` |
| 11 | sample | `*` | one reading in a regular series |

## Examples

| Act | Byte |
| --- | --- |
| Clock on (ATTEND begin) | `0x76` |
| Clock off (ATTEND end) | `0xB6` |
| Tool call starts (ACT begin) | `0x7A` |
| Meter reading in a series (MEASURE sample) | `0xEC` |
| Task completed (FINISH instant) | `0x23` |

## What a verb doesn't say

- **The domain:** declared per run.
- **The object, amounts and actor:** the entry's own values.
- **Local rules:** the profile.

## Decisions

Making the phase its own dimension was recommended and is what the kernel implements. ZAKO's own paired verbs (START/FINISH, OPEN/CLOSE) are kept as instant lifecycle claims.
