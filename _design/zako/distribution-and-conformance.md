---
---
A ZAKO distribution is a named implementation profile for specific devices, software sources, services, carriers, and operating conditions. It binds the system standard to what a particular build can actually do. A profile should make assumptions, targets, supported requirements, deviations, and evidence visible without changing the shared standard to fit one device.
{: .plain}

### A profile is the bridge from standard to device

The [Distribution Profile Template](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/DISTRIBUTIONS/distribution-profile-template.md) and [Distribution Checklist](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/DISTRIBUTIONS/distribution-checklist.md) name the information needed to describe a target: device identity and hardware, base operating system, target market, enabled services, power profile, security configuration, build environment, and release process. The profile should state the source revision and distinguish requirements from available capabilities and planned work.

The Ya / BabbCat profile is the main worked example. It targets a Bullitt Cat S22 Flip with a Qualcomm QM215-class platform, Android 11 AOSP base, a 4.9 kernel line, Zambia carrier settings, and a compact battery. It specifies Outstack mode thresholds, expected radio and display behavior, Telux identity configuration, services, boot and encryption settings, and known gaps. The profile calls itself active development and is dated June 2026; its values should be rechecked before they are presented as current deployment facts.

The profile includes targets such as multi-day standby, active-use time, LTE standby draw, and a deep-idle floor. Targets are engineering goals, not measurements. A conformance statement should attach each measured value to a device identifier, battery condition, software build, test procedure, environment, and result. Carrier availability, telephony behavior, and emergency communication need the same treatment.

### The build process is part of conformance

The BASE distribution material describes how a device project can be started, built, secured, tested, and released. It includes build-environment requirements, contributor guidance, de-Googling and security practices, test-plan templates, issue tracking, regression logs, and release procedures. The BabbCat implementation plan expands this into a phased device program with AOSP linkage points, kernel and vendor dependencies, modem and carrier checks, OTA, and security hardening.

This material is a plan and a reusable template set. It describes tasks and exit conditions; those instructions do not show that a build or test has passed. A practical conformance report should record the exact toolchain, manifests, device tree, vendor blobs, patches, signing keys or test key state, build artifacts, test logs, and unresolved failures. It should also state which steps remain manual or depend on proprietary sources.

The [TeluxOS AOSP prototype report](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/RESEARCH/TELUXOS-PROBES/TeluxOS-AOSP-Prototype.md) and [open-hardware report](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/RESEARCH/TELUXOS-PROBES/TeluxOS-OpenHardware-Prototype.md) should be read as feasibility paths. Their claims about device readiness, platform purity, and hardware options remain tied to their report dates and assumptions until reproduced or superseded.

### Conformance should be a requirement matrix

For every normative requirement, a profile should state one of four outcomes:

- **Supported:** implemented and tied to a passing, reproducible test or inspection.
- **Partial:** some behavior exists, with a precise limitation and evidence.
- **Deferred:** intentionally not included in this profile, with a reason and dependency.
- **Unavailable:** the hardware or upstream platform cannot currently provide it.

The matrix should link each result to the protocol clause, implementation component, test procedure, log or artifact, and source revision. It should separate host-side unit tests from cross-compilation, full system builds, boot, device operation, field performance, and security review. Passing a unit test cannot stand in for the later stages.

The sources show why this distinction is necessary. The June 2026 Cat S22 prototyping report states that phases 1–3 are complete and reports 1,207 tests passing, then describes hardware integration as a next step. That is an attributed project report. It is not a device-conformance result, and this page has not rerun those tests. The implementation inventory gives a different snapshot; the discrepancy is recorded in the next chapter rather than silently resolved.

### A profile can preserve alternatives without conflating them

The AOSP/Cat S22 path uses existing phone hardware and vendor support, with constraints around firmware, keys, kernel features, and maintainability. The open-hardware path seeks more control over the device stack but brings different component sourcing, modem integration, power, certification, and build responsibilities. Both can be assessed against the same system requirements, but they need separate profiles and separate evidence.

This is the useful role of the standard/distribution split: a missing platform control is visible as a distribution limitation, not erased from the system model. The profile can still ship a subset, provided it does not describe deferred or unavailable behavior as implemented. A future device can then adopt the same protocol requirements with a different hardware mapping.

### Open questions

#### What is the current profile of record?

The Ya / Cat S22 profile is dated June 2026. The project should identify whether it remains the active target, has been superseded, or is one of several profiles, then refresh its build base, device state, and known gaps.

#### What evidence is required to say “conformant”?

The checklist and test templates provide process material. A release still needs a versioned requirement matrix, interoperable protocol vectors, a reproducible build, device test logs, security findings, power measurements, and explicit deviations.

#### Which profile-specific targets have been measured?

The battery and standby figures are targets in the Cat S22 profile. Each needs a documented measurement method and results before the site describes it as demonstrated behavior.

#### How are deviations carried forward?

The implementation maintains a deviation log for protocol adjustments. The profile needs to link each deviation to its affected requirement, whether the wire format changes, interoperability impact, issue or decision, and the profiles that accept it.
