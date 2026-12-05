# Keeping Sync State Intact When Two Runs Meet

Two sync processes can run close enough together to read the same old state and then write competing updates. If each replaces the whole state file, the second write can quietly erase the first. Atomic file replacement alone does not prevent that lost update.

The reviewed Workwarrior Issues changes serialize sync-state updates per profile. They use a bounded lock and separate temporary files, with tests for competing writers, timeouts, and cleanup. The intent is straightforward: a successful update by one process should not disappear because another process was saving state at the same time.

Locks introduce their own questions. A process may stop without cleaning up, and an old lock must not be mistaken for permission to interrupt an active writer. The review includes stale-lock handling and process-level tests; its task record still identifies the stale-owner file format as a low-priority hardening concern.

This is work in the review branch, not a guarantee about every deployment. It illustrates a recurring lesson in local-first tools: protecting the record on disk requires attention to the moments when more than one actor believes it is the only writer.
