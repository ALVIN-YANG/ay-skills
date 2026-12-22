---
name: ay-write
description: Write or revise Chinese and English prose. Use when authoring articles, Q&A, guides, stories, speeches, social content, or consumer handoffs for approved/implemented APIs and messages; 中文写作、面试题库、公众号、小红书、视频文案、口播、改稿、去 AI 味、联调文档、客户端升级说明. Exclude contract design, conversations, mock interviews, interview sourcing, UI copy, layout-only work, and assistant-reply shortening.
---

# AY Write

## Approval contract

<!-- ay-contract:start -->
- Read the full request and investigate discoverable facts before asking the user.
- Treat review, diagnosis, explanation, and planning as read-only unless the user also requests change.
- Treat a precise instruction as approval when target, observable result, and acceptance boundary are clear.
- A broad outcome authorizes investigation, not file or artifact changes based on choices the agent must invent.
- For a materially underspecified change, present one recommended proposal and wait for approval.
- After approval, execute autonomously inside the approved boundary; do not ask about ordinary implementation details.
- Reopen approval only when new evidence changes behavior, architecture, data contracts, dependencies, scope, risk, cost, rollback, or external actions.
- Perform external actions only when the request or approved proposal includes them. Confirm the exact target before an irreversible action.
- Preserve unrelated and user-authored work. Verify the real requested outcome before claiming completion.
<!-- ay-contract:end -->

## Writing

Deliver the requested text directly. Give editing notes or alternatives only on request. Match reader, voice, form and length.

Choose a point worth developing. Fulfill the title's promise. Cut empty previews and repeated conclusions. Restore missing reasons, subjects or conditions. Verify factual claims against primary sources. Preserve uncertainty, attribution and literals. Label hypothetical examples. Only requested fiction may invent events.

For rewrites, factual explanations and Chinese articles, read [clear-prose.md](references/clear-prose.md). Learn voice from the draft or supplied samples. For 去 AI 味, remove padding first. Restructure only where the argument or story needs it. Check new claims against the source, even in asides.

## By task

- Q&A and FAQ: answer each question directly. Preserve follow-ups and version conditions. Make entries independently readable.
- Explanations and selection articles: lead with the answer and decisive conditions. Explain mechanisms in understanding order. Include tradeoffs that affect the choice.
- Technical deep dives: use [deep-dive-articles.md](references/deep-dive-articles.md) for question-driven sections, running examples, pinned sources, worked numbers, and hand-written SVG diagrams.
- Tutorials: give prerequisites, actions, observable checks, and relevant failure conditions. Writing instructions does not authorize execution.
- Reference: organize for lookup with stable terms.
- Integration handoffs: document established contracts using [integration-docs.md](references/integration-docs.md).
- Stories and speeches: preserve viewpoint, pacing, and voice.
- Social and video: use [social-writing.md](references/social-writing.md) for platform and timing.

For technical writing beyond factual explanations, read [technical-articles.md](references/technical-articles.md).

## Delivery

Illustrate full explanatory articles at the opening and by module. Use [visuals.md](references/visuals.md) for cinematic realism and the bundled cast. Deep dives use the SVG style above. Honor requested styles and text-only scope.

Verify coverage, facts, links, assets, and layout. Report unavailable images. AI review cannot prove reader comprehension or recall. Publishing, paid tools, dependencies, and skill edits require separate authorization.
