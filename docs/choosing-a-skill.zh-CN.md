# 如何选择 Skill

按当前要交付的东西选择主 Skill。命中具体领域或产物时，由专用 Skill 主导；AY Skills 只在需要时补充批准和证据边界。

## 常见产品交接

一条常用顺序是：

```text
ay-product → ay-ui → ay-architecture → ay-api → ay-database → ay-implement → ay-write
```

这不是强制流水线。技术可行性会阻塞 UI 时，可以提前做架构。有其他客户端消费接口变化时，用 `ay-write` 编写联调文档。评审范围不明确时，可以先用 `ay-review` 找到相关专项。跨环节的一致性由它直接核对。每个 Skill 也能从已有输入单独工作。

## 容易混淆的情况

| 请求 | 主 Skill |
|---|---|
| 设计、审查或运行 Agent 行为评测，并据此在授权范围内修复 | `ay-agent-eval`；普通代码审查和单元测试仍用各自技能 |
| 用真实专家的公开方法分析开放问题 | `ay-expert-lens`；具体产物和执行仍由领域 Skill 负责 |
| 第一人称模拟专家或名人 | 专用人格 Skill；`ay-expert-lens` 不冒充本人 |
| 设计产品官网或落地页，并在批准范围内实现 | `ay-website`；用户明确选择建站工具或设计 Skill 时尊重该选择 |
| 在前端实现前设计应用页面和交互状态 | `ay-ui`；通用 Web UI 实现由专用前端 Skill 主导 |
| 设计新的 API、事件或消息契约 | `ay-api` |
| 给某个客户端写本期已确认或已实现的契约变化 | `ay-write` |
| 根据 OpenAPI 生成完整公共参考 | 专用 API 文档生成器 |
| 上传、提交 App Store、检查审核状态或处理拒审 | 专用 App Store 发布 Skill |
| 用发布构建生成真实上架宣传图 | `ay-store-screenshots` |
| 生成并安装 Apple AppIcon 或 `.icns` | 有专用 Apple 图标 Skill 时由它主导；开放的隐喻和方向由 `ay-icon` 主导 |
| 只诊断故障，不要求修复 | 专用诊断流程；需要一并修复时用 `ay-fix` |
| 选择或深化模块接口与边界 | 专用代码库设计 Skill；边界确认后再用 `ay-improve` |
| 审查表、约束、索引或迁移 | `ay-database-review`，按实际引擎及版本取证 |
| 审查实现、代码质量或性能 | `ay-code-review`。指定以固定提交按原需求和仓库规范检查差异时，可用专门的 diff 评审工具 |
| 评估架构取舍和风险 | `ay-architecture-review`，按业务与故障场景评估 |
| 确定评审范围，或核对需求、设计、实现、交付声明之间的差异 | `ay-review` |
| 撰写或修改中文、英文作品 | `ay-write`，纯文字文章也由它负责；用户明确选用其他技能时尊重该选择 |
| 把助手刚才的回答重新讲简短 | 专用回答改写 Skill，不触发文章创作流程 |

仍然难以区分时，只安装拥有当前交付物的那个 Skill，或者在请求中直接点名。
