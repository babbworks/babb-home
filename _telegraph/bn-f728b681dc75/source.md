# A Place for Issues in the Work You Already Do

An issue begins as a request, a question, a defect, or a promise to come back to something. It may live in a repository, but the work it represents rarely stays there. Someone has to decide when to act, what it depends on, and how it fits alongside everything else they are responsible for.

Workwarrior's Issues service is being developed to make that movement more deliberate. It brings external issues into the context of a Workwarrior profile, where Taskwarrior can help a person organize work. For selected GitHub issues, a separate synchronization path can connect an issue with a local task and exchange supported changes. The distinction matters: collecting an issue for personal planning is a different decision from allowing changes to travel back to its source.

This note describes work in the review branch. It is not yet a release announcement. Check the public Workwarrior repository for the current implementation before relying on a particular behavior.

## The issue and the task have different jobs

A GitHub issue is shared context. It may contain a discussion, labels, acceptance criteria, and a history that other contributors need. A Taskwarrior task is a local working object: it can sit in a person's task list beside work from other repositories and sources. It can be reviewed in the rhythm of that person's day.

Those records can refer to the same work without being interchangeable. A local task may include a personal next action that is not appropriate to publish. A repository label may communicate a team convention that needs to survive a round trip. A useful integration needs a clear account of which fields move, in which direction, and under whose control.

Workwarrior already coordinates tools rather than replacing them. For incoming issues it uses Bugwarrior, the existing tool that retrieves issues from supported external services and turns them into Taskwarrior tasks. The recent work clarifies that relationship and makes the selected profile's Taskwarrior configuration and data paths explicit when invoking Bugwarrior. That profile boundary helps keep an import in the workspace the operator intended.

## Import is not permission to write back

Bugwarrior's role here is one-way import. Bringing an external issue into a profile does not by itself authorize a change to the original issue. GitHub synchronization is a separate, explicitly enabled relationship for a task and issue. The distinction is easy to lose when the same fields appear on both sides, so the updated documentation and tests put it near the center of the service.

This also gives a person room to choose. A profile may collect items to review without publishing any edits. Another workflow may deliberately link selected tasks to GitHub issues because maintaining their shared fields in both places is useful. The relation is not simply “GitHub is connected”; it has a source, a target, and a scope.

The proposed configuration work also narrows the GitHub import wizard to a selected namespace and repository filter. The review branch excludes pull requests and avoids enabling an unrelated account-wide issue feed. Those details reflect a broader principle: the default should match what the operator selected, not silently expand it.

## Making the boundary visible

One of the harder questions in an integration is what happens when both sides have changed. The reviewed implementation uses last-write-wins for its conflict strategy; it does not promise a field-by-field merge. That choice can discard independent edits on the losing side, so it deserves to be visible before someone enables a two-way link. Unsupported strategy names are rejected rather than accepted as if they were implemented.

There is more work to do. The operator-owned relationship model still needs choices about source scope, credentials, field ownership, and conflict behavior. A live Bugwarrior provider import has not been verified in the recorded review environment. The review branch has substantial automated coverage, including a full-suite milestone before the final wizard adjustments, but the complete suite has not been confirmed against that exact final state.

The point of the Issues service is not to conceal these boundaries. It is to make external work available in the place where a person plans and acts, while keeping the direction and consequences of a connection understandable. That is a small but important difference between having many tools and having a working environment.
