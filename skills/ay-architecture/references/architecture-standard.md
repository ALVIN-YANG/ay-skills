# Architecture decisions and review

Use the product's agreed constraints first. Within them, prefer the option the team can operate with the fewest new failure modes. An existing deployment or modular monolith is a useful comparison for an online service. A device app can have a complete architecture entirely on the device.

## Decide what matters

Describe one concrete event, the conditions under which it occurs, the user or operator affected, and the observable outcome they need. Use measured load and agreed limits where available. If two plausible interpretations would change the design or verdict, resolve the missing context with the user first. An approved preference, an estimate, a measured limit, and a hard requirement carry different weight.

Use only the scenarios the workload has. The following examples show how evidence changes a decision.

| Workload | Decision and decisive evidence |
| --- | --- |
| One team operating an online service | Keep related changes in one deployable unit while ordinary module boundaries meet the requirements. Consider a separate worker or service when independent scaling, deployment, or fault containment solves a demonstrated problem. Account for an extra network boundary, data ownership and on-call work. |
| Device operating offline | Establish which actions must work offline, who owns acknowledged changes, and what happens when devices reconnect with conflicting edits. Walk through disconnection after a local save and reconnection after an interrupted sync. Shared state or cloud storage needs a product reason. |
| High-availability service | Identify the failure the service must survive, the tolerated outage and the acceptable data loss. Check whether replicas still share the failing dependency. A failover or restore exercise with elapsed time and data reconciliation can substantiate a recovery claim. |
| Batch or background job | Start with the completion deadline, arrival pattern, replay cost and consequences of duplication. Compare a scheduled process with a queue or workers against the same backlog. Exercise interruption after a partial write, then replay and check both results and elapsed time. |

## Judge material tradeoffs

When two options plausibly fit, compare them on the same conditions. Name the gain, the cost or guarantee given up, and the observation that would change the choice. Use a trace, representative measurement or recovery exercise proportionate to the claim. A design document can establish intent. A configuration can demonstrate a boundary. A latency or recovery result needs an observation under the stated conditions.

Related approaches include [AWS workload assessment](https://github.com/aws/agent-toolkit-for-aws/blob/c31bf85f757e2a561446d639cc8c6cecc3883c4a/skills/core-skills/aws-well-architected-review/SKILL.md), [Microsoft's cloud tradeoff matrix](https://github.com/microsoft/skills/blob/277bb9865832cd182d28ca2300922ee4acdec406/.github/skills/cloud-solution-architect/SKILL.md) and [Anthropic's comparison of implementation approaches](https://github.com/anthropics/claude-plugins-official/blob/599fbcef8b361848e833ec5e3f5de10f450dac7/plugins/feature-dev/commands/feature-dev.md).
