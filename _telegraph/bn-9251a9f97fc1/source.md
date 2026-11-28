# The Stream kernel inquiry

Stream's kernel-model documents trace an inquiry into how a small reader might build an understanding of a log from recorded definitions. They are a design inquiry; they do not establish that the proposed unfolding model is implemented by the current Rust kernel.

The inquiry moves from an existing descriptor and log rules toward a proposed seed, a recorded kernel and a model of facts organized around relations, roles and positions. The overview records several generations of this idea, so its earlier proposals should be read as stages in the work rather than as one settled specification.

The repository includes an experimental model and a corpus-based round-trip check. In the documented run, 74 of 75 entries round-tripped byte for byte; the remaining entry is an intentionally non-canonical conformance example. A separate experiment rebuilt the Books from flow facts and obtained the same balances as the existing rules on its example. These results concern those experiments and inputs; they are not general conformance for the proposed kernel.

The design still needs independent implementations, explicit contracts and further validation. The current design vision also distinguishes supplied reader capabilities from definitions that might later be activated in a log.

## Sources

- [Kernel model overview](https://github.com/babbworks/stream/blob/3fd0deb1cd649d9d08b620669a21a5c72b250f38/docs/kernel-model/OVERVIEW.md)
- [Kernel model README and tests](https://github.com/babbworks/stream/blob/3fd0deb1cd649d9d08b620669a21a5c72b250f38/docs/kernel-model/README.md)
- [Current design vision](https://github.com/babbworks/stream/blob/3fd0deb1cd649d9d08b620669a21a5c72b250f38/docs/overview/current-design-vision.md)
