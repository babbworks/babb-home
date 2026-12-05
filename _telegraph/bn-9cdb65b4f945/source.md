# Import Issues Into the Right Profile

Workwarrior profiles give different areas of work their own working context. The Issues service uses Bugwarrior to bring external issues into Taskwarrior, so the profile selected for that import matters: it determines which Taskwarrior configuration and data are used.

In the reviewed changes, both the `ww issues pull` route and the shell shortcut pass the selected profile's supported Taskwarrior environment to Bugwarrior. Tests use an isolated temporary profile and a fake executable to check those paths. This is review-branch work, pending the public release process.

The GitHub setup wizard has also been refined to respect a chosen namespace and repository selection. Its reviewed behavior normalizes repository names, rejects filters outside the selected namespace, excludes pull requests, and avoids enabling an account-wide issue feed. A configuration parse was tested locally against Bugwarrior 2.1.0; a live provider import was not verified in the recorded environment.

Importing is one-way. A separate, explicit GitHub sync relationship is needed before Workwarrior exchanges supported changes with a linked issue. Before configuring a real source, decide which account and repositories belong to the profile, how credentials will be supplied, and which data the workflow is intended to bring in.
