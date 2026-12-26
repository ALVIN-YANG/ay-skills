# AY Skills

[![测试](https://img.shields.io/github/actions/workflow/status/ALVIN-YANG/ay-skills/test.yml?branch=main&style=flat-square&label=tests)](https://github.com/ALVIN-YANG/ay-skills/actions/workflows/test.yml)
[![版本](https://img.shields.io/github/v/release/ALVIN-YANG/ay-skills?style=flat-square)](https://github.com/ALVIN-YANG/ay-skills/releases)
[![MIT 许可证](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE)

[English](README.md)

AY Skills 是十九个可以单独安装的 coding-agent Skill。每个 Skill 都写清楚三件事：什么时候可以直接做，什么决定需要你确认，做到哪一步才算有证据。

## 快速开始

先看列表，再选择要安装的 Skill：

```bash
npx skills@latest add ALVIN-YANG/ay-skills -l
npx skills@latest add ALVIN-YANG/ay-skills
```

先描述你要的结果。希望明确指定技能时，可在 Codex 中写 `$ay-implement`，在 Claude Code 中使用已安装技能的斜杠命令。

```text
给这个应用增加 CSV 导出，并验证真实结果。
```

## 轻量版和离线版

默认安装和 `ay-skills-vX.Y.Z.tar.gz` 都包含全部技能。纯文字、示意图和使用自带参考图的任务无需下载角色原图。需要画固定角色时，`ay-write` 先查本地，只从 GitHub 的固定提交下载缺少的角色原图，核对大小和 SHA-256 后缓存到 `${XDG_CACHE_HOME:-~/.cache}/ay-skills`。可用 `AY_SKILLS_CACHE_DIR` 指定缓存位置。

需要预装全部八张原图时，从 [Releases](https://github.com/ALVIN-YANG/ay-skills/releases/latest) 下载 `ay-skills-vX.Y.Z-offline.tar.gz`，解压到新目录，再将 `skills/` 下所需的完整技能目录复制到宿主的技能目录，保留 `ay-write/assets/`。离线版提供本地参考图，生成新图仍需可用的绘图工具。

也可以在安装后的 `ay-write` 目录运行 `python3 scripts/character_assets.py kimi`，单独预取一张原图。脚本只需 Python 3.9 及以上版本的标准库，加上 `--offline` 就只读取校验通过的本地文件。

## 让模型选对技能

19 个技能共用 [Agent Skills 格式](https://agentskills.io/specification)，按任务区分职责。模型和工具由宿主选择，技能文件里没有写死型号。选择时只需要名称和描述，执行时再读正文与相关参考资料。

- **Codex** 如果 `codex features list` 中 `omit_skill_descriptions` 为 `true`，模型可能只看到技能名。遇到误选，可用 `codex --disable omit_skill_descriptions` 启动一次带描述的会话。该选项会增加上下文用量，适合需要区分相近技能的场景。
- **Claude Code** 可以安装单个目录或下方的插件。按宿主列出的命令调用，插件命令可能包含命名空间。
- **Gemini CLI** 可将所需的整个技能目录放到项目的 `.agents/skills/` 下，在受信任的工作区用 `gemini skills list` 核对。保留随附的参考文件和脚本。参见 [Gemini CLI 技能说明](https://geminicli.com/docs/cli/skills/)。

宿主能列出技能、模型选对技能和任务完成是三个独立的检查。跨模型测试方法见 [维护指南](CONTRIBUTING.md)。

## 它怎么工作

- 目标和验收结果明确，直接完成。已委托的设计选择和普通实现细节交给模型处理。
- 影响行为、架构、契约、依赖、风险、范围或费用的关键选择尚未确定时，先给建议并等你决定，其他已授权的工作继续。
- 外部操作限于授权目标。写入结果不明时，先核实实际状态再决定是否重试。
- 评审默认只读，除非你明确要求修复。

这些 Skill 彼此独立，不需要路由器、共享运行时、模式标签、hooks、遥测、自动提交或强制规划文件。

## Skill

### 产品与设计

| Skill | 适合处理 |
|---|---|
| [`ay-expert-lens`](skills/ay-expert-lens/SKILL.md) | 用真实专家公开的方法分析开放问题 |
| [`ay-product`](skills/ay-product/SKILL.md) | 调查产品设想，给出聚焦且可验证的方向 |
| [`ay-ui`](skills/ay-ui/SKILL.md) | 确定视觉方向、设计页面并整理 UI 交接 |
| [`ay-website`](skills/ay-website/SKILL.md) | 设计产品官网、比较视觉方向，并验证响应式页面 |
| [`ay-architecture`](skills/ay-architecture/SKILL.md) | 确定系统边界、归属、部署与故障行为 |
| [`ay-api`](skills/ay-api/SKILL.md) | 设计面向调用方的接口、事件、Webhook 与服务契约 |
| [`ay-database`](skills/ay-database/SKILL.md) | 按具体数据库设计表、索引、事务与迁移 |

### 开发与交接

| Skill | 适合处理 |
|---|---|
| [`ay-implement`](skills/ay-implement/SKILL.md) | 落地确认过的变更并验证结果 |
| [`ay-fix`](skills/ay-fix/SKILL.md) | 确认 Bug 根因，再做最小有效修复 |
| [`ay-improve`](skills/ay-improve/SKILL.md) | 从真实基线出发重构或优化 |
| [`ay-database-review`](skills/ay-database-review/SKILL.md) | 按引擎独立审查表、查询路径、并发与迁移 |
| [`ay-code-review`](skills/ay-code-review/SKILL.md) | 按语言和框架核对实现、回归、可维护性与性能 |
| [`ay-architecture-review`](skills/ay-architecture-review/SKILL.md) | 按业务场景检验架构选择和故障后果 |
| [`ay-review`](skills/ay-review/SKILL.md) | 判断跨版本兼容性、核对交付证据，或在范围不明时确定评审重点 |

### 专项工作

| Skill | 适合处理 |
|---|---|
| [`ay-agent-eval`](skills/ay-agent-eval/SKILL.md) | 检查 Agent 评测可信度，对比版本并在授权范围内迭代修复 |
| [`ay-audio`](skills/ay-audio/SKILL.md) | 实现或排查 Apple 平台的流式 TTS 与语音播放 |
| [`ay-write`](skills/ay-write/SKILL.md) | 按问答、文章、指南、叙事、自媒体和接口联调文档组织写作，共用事实与清晰表达准则 |
| [`ay-icon`](skills/ay-icon/SKILL.md) | 设计并安装商店或启动器图标 |
| [`ay-store-screenshots`](skills/ay-store-screenshots/SKILL.md) | 用发布版本的真实 UI 制作可复现的 App Store 宣传图 |

常见职责冲突和产品交接顺序见 [如何选择 Skill](docs/choosing-a-skill.zh-CN.md)。

从 v0.13.0 起，`ay-integration-docs` 已合并到 `ay-write`。已有安装需更新 `ay-write` 并移除旧的独立技能；接口契约设计仍使用 `ay-api`。

## 一个例子

```text
你：增加离线模式。

AY：当前应用默认一直联网。我建议首版只允许离线查看缓存数据，明确显示
数据更新时间，不做离线写入和自动排队。验收覆盖冷启动、断网查看和恢复联网。
按这个边界做吗？

你：可以。

AY：已按确认范围完成并通过相关测试。离线写入仍不在本次范围；真机恢复联网
是目前唯一没有验证的环节。
```

## 仓库里的验证

测试会检查 Skill 路由、实际行为、受保护文件、生成物复现、独立安装、发布包和连续交接。FieldLog、PairDown、NextStop 三条完整旅程都是合成测试，不冒充用户研究或线上成绩。输入和断言见 [`tests/journey-scenarios.json`](tests/journey-scenarios.json)。

开发命令和各验证层级的边界见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 其他安装方式

给 Codex 和 Claude Code 安装全部十九个 Skill：

```bash
npx skills@latest add ALVIN-YANG/ay-skills -s '*' -a codex claude-code -g -y
```

<details>
<summary>Claude Code 插件和维护命令</summary>

```text
/plugin marketplace add ALVIN-YANG/ay-skills
/plugin install ay-skills@ay-skills
```

```bash
npx skills@latest list -g
npx skills@latest update -g
npx skills@latest remove ay-audio -g
```

</details>

AY Skills 遵循 [Agent Skills 规范](https://agentskills.io/specification)。Codex 清单只用于本地市场测试和以后可能的公共目录提交，本项目没有声称已经公开上架 Codex 插件。

## 来源与许可证

项目代码和说明均为原创，开发时参考过一些 agent-skill 与应用交付项目。具体来源、许可证和借鉴边界记录在 [docs/influences.md](docs/influences.md)。

[MIT](LICENSE) © 2026 Alvin Yang
