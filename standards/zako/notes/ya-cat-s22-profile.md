---
layout: note
title: "Ya on Cat S22 is a distribution profile, not the whole standard"
date: 2026-12-06
excerpt: "The device profile binds ZAKO's broad contracts to a specific Android base, Qualcomm platform, carrier context, and constrained battery."
category: research
section: zako
tags: [hardware]
permalink: /standards/zako/notes/ya-cat-s22-profile/
---

The Ya-CatS22 profile applies ZAKO to a particular device: the Bullitt Cat S22 Flip, Qualcomm QM215/MSM8937, 2 GB RAM, 16 GB eMMC, and a 1,450 mAh battery. It names an Android 11 AOSP base, a Linux 4.9 Qualcomm kernel, a Zambia deployment context, carrier configurations, and a set of proposed Outstack power thresholds. These details belong to a distribution profile; they do not redefine the general ZAKO Standard.

The profile makes the engineering tradeoffs concrete. The device is intended for offline-first records, SMS and QR exchange, and mobile money use. It records carrier settings and acknowledges open issues such as VoLTE. Its power table allocates different workloads across five modes and names standby targets. Those targets are goals in the profile, not measured results unless paired with power traces from a device.

The source tree also includes a TeluxOS AOSP prototype study based on the same Cat S22, a separate open-hardware track, and a bedrock assessment of key storage, audit integrity, kernel policy, power domains, and boot trust. The documents expose constraints the profile alone cannot: vendor blobs and bootloader state shape which sovereignty and attestation guarantees are possible.

To turn this profile into a reviewable release claim, the project needs an identified source revision and build artifact, a flash and recovery procedure, a component inventory, protocol test results, device logs, measured battery behavior, and a list of known deviations. The distribution checklist and known-issues files are intended places for that evidence to accumulate.

Sources: [Ya-CatS22 distribution profile](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/DISTRIBUTIONS/PROFILES/Ya-CatS22.md), [distribution checklist](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/DISTRIBUTIONS/distribution-checklist.md), and [TeluxOS Bedrock Purity Assessment](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUXOS-PROBES/TeluxOS-Bedrock-Purity-Assessment.md).
