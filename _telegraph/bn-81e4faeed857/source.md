# When Sync Stops Halfway Through

A synchronization operation can succeed in one place and fail in another. A label might be updated on GitHub before a later comment write fails. A local task might receive some fields before another step encounters an error. The result is not a clean success, and it is not necessarily a clean rollback.

The Workwarrior Issues service review treats that partial state as a condition the operator needs to know about. Its changes are in the review branch; they should not be read as a release announcement.

## Success has to mean the required work succeeded

Before the review, some paths could report success or advance their comparison state after a required step had failed. That makes the next run harder to reason about: the system may believe it has a reliable shared baseline when one side never received all the intended changes.

The reviewed code propagates failures through pull, push, and bidirectional operations. When required work fails, it avoids advancing the baseline as though the entire operation had succeeded. Comment helpers likewise report failures to their callers instead of merely printing a warning and allowing the enclosing operation to look successful.

Keeping the last fully successful baseline is valuable, but it does not undo a remote write that already happened. A user can still be looking at a partially applied operation. Error reporting needs to say that plainly.

## Retrying without repeating the wrong effect

Comments are especially sensitive to retries. If a comment was posted successfully but a later operation failed, blindly repeating the batch can create a duplicate. The review added stable markers and identifier handling intended to recognize work already performed, alongside tests that simulate failures and retries.

There is a difference between a useful safeguard and a complete recovery system. The review branch has failure propagation and baseline protection; its notes do not claim a durable, per-effect review queue. A separate proposal explores recording an operation's intended effects, outcomes, retryability, and relationship to a baseline. Ownership, authorization, retention, and the operator's review surface still need decisions.

That future design matters because an error message alone may not answer the question a person has after an interrupted sync: “What changed, what did not, and what can I safely do next?” A durable record could make that answer available after a terminal session closes. It would also have to avoid copying private issue content or credentials into an inappropriate store.

## The test harness is part of the safety story

Live integration tests can themselves change data. The reviewed runner now requires explicit mutation opt-in and confirmation of the repository and profile. Its cleanup is scoped to issue IDs and task UUIDs recorded by that run, rather than deleting everything that happens to carry a shared test label.

A prior live run against a disposable repository passed five scenarios and cleaned up its created resources. The runner was hardened afterward; a further live run was blocked in the recorded environment by invalid GitHub authentication. That is useful evidence, but it is not the same as a successful live test of the final version.

The work reflects a practical standard for integrations: make failure visible, retain a trustworthy comparison point, and be specific about what remains uncertain. A system earns confidence not by claiming failures cannot happen, but by making them easier to recognize and recover from.
