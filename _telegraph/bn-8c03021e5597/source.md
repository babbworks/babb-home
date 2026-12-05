# When an Issue Makes the Round Trip

Connecting a local task to a GitHub issue sounds simple until a change travels in both directions. An issue has a title, a body, labels, state, and comments. A Taskwarrior task has its own description, tags, annotations, and user-defined attributes. Some fields resemble each other; others have no safe automatic equivalent.

The recent Workwarrior Issues review focused on making these exchanges more complete and more honest about their limits. This is a report on the review branch, not a claim that its changes are already in the public release.

## A pull has to do more than read

The earlier synchronization path could write selected tags and user-defined attributes toward GitHub, but the pull side did not apply all the corresponding information. The reviewed changes add handling for labels and mapped attributes coming back to Taskwarrior. They also preserve Taskwarrior system tags when applying user-facing labels.

Consider a linked issue whose team adds a label indicating its area of work. If that label is within the configured mapping, the local task can reflect it on pull. The person reviewing the task should not have to discover later that the label was fetched but never applied. Equally, updating user labels should not erase system tags that Taskwarrior uses for its own behavior.

Issue bodies introduce another boundary. Workwarrior can maintain a marked metadata block for mapped attributes while leaving ordinary prose outside that block alone. The review added coverage for values that are easy for serializers to mishandle: empty values, quotation marks, multiple lines, and backslashes. Compatibility with older metadata blocks matters too; an upgrade should not make previously written information unreadable.

## A mapping is part of the agreement

A mapping says more than “copy this value.” It establishes which representation belongs to which field. If a mapping changes, yesterday's sync baseline may no longer mean the same thing today. A previously comparable pair of records can suddenly be interpreted under a different set of rules.

The reviewed branch fingerprints its body and label mappings in new synchronization baselines. It rejects missing or stale fingerprints before proceeding, and it rejects overlapping mapping ownership rather than guessing which rule should win. An explicit rebaseline command is available to refresh the comparison snapshot when the operator accepts the current state. Rebaselining is a decision about the baseline; it is not a merge of the records' contents.

This is deliberately conservative. A helpful integration should tell a person when its understanding of the relationship has changed, instead of treating a configuration edit as though it could not affect data.

## Conflict is still a real choice

Two-way synchronization cannot make simultaneous edits disappear. The current reviewed engine implements last-write-wins, choosing a whole direction when resolving a conflict. If someone changes a local field while another person independently edits the remote issue, the losing direction can contain work that is not preserved by a field-level merge.

Earlier configuration accepted names for strategies that the engine did not actually implement. The review changed that behavior to reject unsupported choices. An explicit limitation is more useful than a setting that appears to provide a safety property it cannot deliver.

Comments require their own treatment. Counting comments alone is fragile: deletions, ordering changes, and pagination can make a count point at the wrong items. The review work uses stable comment identifiers and includes a synthetic migration case spanning more than one page. Actual behavior against an older live count-only baseline remains to be checked.

## What has and has not been proved

The review branch received independent review and focused automated tests. A live integration run passed five scenarios before later hardening, and a broader suite passed 1,123 tests before the final wizard changes. Focused tests covered those later changes, but the final full regression and a post-hardening live run were not confirmed in the recorded handoff.

That distinction is important because synchronization touches records people depend on. The work improves the exchange and makes more failure cases testable; it does not turn every possible edit into a lossless merge. The right next step is to qualify the final code against a disposable source and isolated profile, then describe the released behavior as precisely as the evidence allows.
