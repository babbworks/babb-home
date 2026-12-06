---
---
Outstack's power-governance notes separate the device's current power condition from the importance of a process. A mode describes the system state; a process class describes work. A policy matrix should connect the two and decide what may run, defer, or stop. Outstack Protocol v1 now defines one mode and class vocabulary, while the distribution profile supplies thresholds. Earlier examples use different names and values; the open issue is precedence and profile-level conformance, not the absence of a detailed model.
{: .plain}

### Modes and process classes are different axes

An early Outstack design sketch names five classes: Essential, Interactive, Background, Deferred, and Speculative or Opportunistic. The useful distinction is between work with a user-visible deadline, work that can wait for a while, and work that is purely optional. But the source calls the list a rough sketch and explicitly asks whether it needs four or five classes. The June 2026 protocol defines CRITICAL, INTERACTIVE, BACKGROUND, DEFERRED, and OPPORTUNISTIC. That is a later and more complete vocabulary than the early sketch, but the corpus should identify it as canonical and mark older names as superseded or historical.

A class cannot determine whether a process runs on its own. A mode cannot determine whether a class is worth protecting. The intended policy is a matrix: for each mode, each class receives an action such as allow, defer, suspend, or deny. A critical mode might still allow user interaction, while an emergency mode might retain only essential system services. Those examples appear in design notes; the matrix and its exceptions are not a normative specification.

### The mode examples contain competing thresholds

The February 2025 state-machine examples define these defaults: `STANDARD_FLOOR=50%`, `CONSERVE_FLOOR=20%`, `LOW_FLOOR=10%`, `SHUTDOWN_FLOOR=3%`, and a three-point hysteresis band. They use the names FULL, STD, CONS, CRIT, and EMRG. They also describe a confirmation sample before transitions and separate thermal entry and recovery behavior.

The June 2026 Outstack article uses a different public model: FULL above 80%, NORMAL from 60–80%, CONSERVE from 20–60%, CRITICAL from 5–20%, and EMERGENCY below 5%. The state-machine document therefore does not match the published overview's numerical boundaries or some of its mode names. This is a design-generation difference, not a harmless wording choice: a process can be gated in one scheme and permitted in the other.

The state-machine examples are narrative scenarios, not executable tests. The implementation workspace separately reports host tests for Outstack components; those reports need to be linked to specific protocol cases and reproducible commands before they demonstrate conformance. They include corrections within the walkthroughs, such as revising which classes are gated in CRIT. Their transitions and threshold values are useful candidates for review, but should not be presented as validated implementation behavior until a single table and machine-readable cases agree.

### Admission has several candidate enforcement points

The January sketch proposes checking execution at `execve()`, selecting a policy for the executable, and allowing, deferring, or denying the process. It also imagines a custom scheduler that scores class, budget, priority, and fairness. The standalone Outstack design instead proposes an `outstack-powerd` userspace daemon to read sensors, track budgets, and coordinate violation actions. These mechanisms can coexist, but the boundary between the policy decision and the actual process control is unspecified.

The Android/QM215 register-mapping research explores cgroups and freezer interfaces, with `SIGSTOP`/`SIGCONT` as a fallback. A freezer can stop a group of processes together; signals are widely available but apply process by process. A custom scheduler or kernel `exec` gate could enforce decisions earlier, but increases kernel maintenance and makes policy changes harder to deploy. None of these alternatives is shown as built or measured in the research.

Hysteresis is one concrete requirement raised by the examples. If a device enters a constrained mode at a battery threshold and exits at the same threshold, measurement noise can make it bounce between modes. A dead band reduces oscillation, but its width affects how quickly the system restores work. The notes also raise charging rate and thermal state as independent inputs, which means battery percentage alone may not determine the mode.

### Open questions

#### Which mode names and thresholds are authoritative?

The public article and the state-machine examples disagree. One option is to update the examples to match the overview; another is to revise the overview to the newer thresholds. Either needs one source of truth and boundary tests. Until the owner chooses, neither table should be treated as adopted.

#### What is the canonical process-class vocabulary?

The early sketch differentiates deadline-bound Background work from more tolerant Deferred work and purely optional Speculative work. The examples use CRITICAL and OPPORTUNISTIC. A small stable set is easier to assign and audit; more classes express different urgency but increase policy complexity. A decision requires concrete workloads and a rule for unknown processes.

#### What does a mode transition guarantee?

The protocol describes class-based gating, safe suspension expectations, gate and restoration records, and daemon transition sequencing. Remaining design work is platform-specific: define whether the profile prevents new work, freezes a cgroup, suspends at a checkpoint, or terminates a process, then specify latency, data integrity, and recovery behavior for that mechanism.
