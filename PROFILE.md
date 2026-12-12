# 祈愿 Qiii

**Cybersecurity student in Sichuan, China.**<br />
I build local-first agents and review open source projects.

[Email](mailto:2297740147@qq.com) · [X](https://x.com/Qiyuanqiii) · [Bilibili](https://b23.tv/3WFYwBV) · [LeetCode](https://leetcode.com/u/qiyuanqiii/)

## Open source

**[OpenCodeReview](https://github.com/alibaba/open-code-review)** · Community reviewer<br />
I added [Antigravity support](https://github.com/alibaba/open-code-review/pull/2111) and [CI review coverage reports](https://github.com/alibaba/open-code-review/pull/2107) to Alibaba’s code review tool.

**[VulnGym](https://github.com/Tencent/VulnGym)** · Core contributor<br />
I proposed [dataset integrity checks](https://github.com/Tencent/VulnGym/pull/86) and [trace regression tests](https://github.com/Tencent/VulnGym/pull/87) for Tencent’s benchmark.

619 public pull requests, 522 merged. [All public PRs](https://github.com/search?q=is%3Apr+author%3AQiyuanqiii+is%3Apublic&type=pullrequests)

<!--START_SECTION:community-text-->
### [OpenCodeReview](https://github.com/alibaba/open-code-review)

**Commit contributor rank: #4 / 243**

My contributions:

- **Review memory.** I’m leading work on a memory system that checks past review decisions against new code.
- **Business knowledge extraction.** I lead the effort to extract business rules from code, commit history, and PR discussions.
- **Issue assessment.** I assess the rationale, feasibility, and scope of proposed changes.
- **PR review.** I review pull requests for security vulnerabilities, robustness, and failure handling.
<!--END_SECTION:community-text-->

Snapshot: 12 December 2026. Ranked by 29 attributed commits in [GitHub's contributor list](https://github.com/alibaba/open-code-review/graphs/contributors); bots excluded from both rank and total. Reviews and issues are separate from this rank. [My pull requests](https://github.com/alibaba/open-code-review/pulls?q=is%3Apr+author%3AQiyuanqiii)

The chart counts public PRs I opened across GitHub, including those in my own repositories. [GitHub Actions](./.github/workflows/profile-stats.yml) updates the chart and ranking.

### VulnGym

**Core contributor.** I joined the core team by community vote in October 2026.

![Tencent Open Source Contributor Certificate for VulnGym, October 2026](./assets/sketchbook/vulngym-certificate.jpg)

### VulnGym T2

I built this independent workbench to prepare VulnGym entries locally, in a browser or on the command line.

**From advisory to draft.** It turns a public advisory and a project’s commit history into a 15-field draft.

**Evidence for each field.** Reviewers can trace each value to its source. Fields without evidence stay open for human review.

## My toolbox

Go, Rust, Python, TypeScript, React, Node.js, Wails, Codex, Claude Code

## Working notes

**What would prove the fix works?** I write that down in the issue first.<br />
One agent implements the change. Another reviews it independently. I check the evidence and decide what ships.

<!--START_SECTION:ai-philosophy-text-->
## How I work with AI

I bring AI into every stage of a project, from defining the problem to verifying the result. My role is to give that collaboration direction, structure, and a clear standard of completion.

I start with a goal and its boundaries. Together with the most capable AI available for the task, I research the problem, explore existing products and reusable work, and capture the plan in a GitHub issue. We then break it into smaller issues, each with explicit dependencies, constraints, and acceptance criteria.

Development becomes a collaboration between agents. Several handle implementation, tests, and supporting evidence. My strongest reviewer coordinates their work and critically assesses whether the code is robust, maintainable, and ready to ship. Another agent independently examines those judgments—questioning assumptions, framework choices, and unnecessary complexity. Both the implementation and the reasoning behind its approval remain open to revision.

I stay close to the work throughout: following progress, clarifying intent, keeping scope under control, and resolving consequential trade-offs. I remain responsible for the direction and the outcome.

Software takes many steps. Each conversation can clarify a requirement, challenge an assumption, or produce a small, verified improvement. I believe lasting work grows through the patient accumulation of those steps.

> “A tree that fills the arms grows from a tiny shoot;
> a terrace nine storeys high rises from a mound of earth.”
>
> — *Tao Te Ching*, Chapter 64

*Per aspera ad astra.*
<!--END_SECTION:ai-philosophy-text-->

**Models I use** · GPT-6 Astra, Claude Opus 5, Grok 4.6 and Kimi K3
