# Strong tools for one person at a time

There is a quiet assumption in most work software: serious capability is for organizations. The person gets an app; the organization gets the administration console, the automation, the audit trail, the integrations. If you want real control over your own machines, your own AI tools and your own records, you are expected to be an IT department.

`mach` is built on the opposite assumption. One person, working across several computers and several AI agents, should have the kind of command over their setup that used to belong to whole teams, and should keep it on their own terms.

## Capability that answers to you

`mach` gives an individual five jobs in one command: setting up workspaces, keeping machines in order, wiring AI tools to shared instructions, routing work to agents through reviewed runs, and keeping tracking sheets honest. None of it reports to a central service. Scans and reports stay on your machine unless you explicitly review and share a summary. It does not pair your devices, push your code, or send your data anywhere on its own.

## The agentic era needs gates, not blind trust

Agents are now good enough to do real work: research, writing, code, upkeep. That makes the question of control sharper, not softer. `mach` puts approval gates where they belong. Administrative changes preview first and act only on an explicit flag. Runs pause at a gate and wait for a person, with a distinct exit code for "waiting for you". Outward actions, such as opening a pull request or posting, are never executed by the tool: once approved, they become a ready-to-run handoff that the person carries out.

That is what autonomy looks like in practice. Not a person replaced by agents, and not a person buried in permission dialogs, but a person who sets the direction, lets the agents run, and holds the keys to anything that leaves the building.

## Learning, recorded where it belongs

Every run leaves a record: what was asked, which tool did the work, what it produced, where it stopped. Lessons feed back into the shared instructions every tool reads. Over time, the system gets better because the person using it gets better, and both improvements stay with that person.

## Small, open, and yours

`mach` runs on Bash, Python and Git, using the Python standard library. It is MIT licensed. It lives outside your workspace folders, so you update it deliberately rather than having it change under you. It is deliberately modest in size and deliberately strong in what it lets one person do.

## Why Babb builds this

Babb builds tools for the people we cover: people doing real work in the working world, often without a department behind them. We think the next decade of work will be shaped less by bigger platforms and more by capable individuals directing capable agents. `mach` is one small piece of that bet: a command line for running your own operation.
