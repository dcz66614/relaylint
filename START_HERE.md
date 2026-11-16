# RelayLint 项目交付包

研究截至 2026 年 11 月 14 日。工作名称为 RelayLint，尚未注册商标、域名或软件包名。

## 你拿到的是什么

这是给 Muse 的研究、产品设计、执行规范与参考实现交付包。目标是做一个容易接入的多 agent 上下文检查与装配工具：在压缩、切换模型或交接任务时，保留下一步工作需要的约束、证据和状态；遇到证据过期、预算不足或任务冲突时，给出具体诊断及恢复路径。

项目以 NVIDIA 的《You don't need long context》为核心研究起点，结合已有工程与反例形成。它不声称发明上下文压缩、持久记忆、交接协议或压缩验证。竞争优势需要通过接入便利性、明确的检查范围和公开对照实验建立。

## Muse 的阅读顺序

1. 读取 `muse/BOOT_PROMPT.md`，采用其中的执行方式。
2. 完整读取 `docs/PROJECT_PROPOSAL.md` 与 `docs/IMPLEMENTATION_PLAN.md`。同名 DOCX 是内容对应的可编辑阅读版。
3. 读取 `specs/ARCHITECTURE.md`、`specs/CONTRACTS.md`、`specs/EVALUATION.md`、`specs/COMPATIBILITY.md`、`specs/ADOPTION_PLAN.md`。
4. 阅读 `research/RESEARCH_SYNTHESIS.md`、`research/READING_LOG.md`、`research/SOURCE_LEDGER.json`，再读需要核验的原始来源。研究笔记不能替代原文证据。
5. 在 `repo/` 中运行 README 列出的离线演示和测试，核对 `DELIVERY_STATUS.md`，从任务清单第一个未完成任务开始。

## 执行原则

默认完成本地可执行开发，不因普通实现选择反复询问真人。没有模型凭证时完成离线功能；没有某个宿主时标记该集成为未验证；没有实测账单时费用字段为未知。阻塞只能影响依赖它的工作，不得把模拟结果标成真实结果。

发布、购买服务、联系他人及操作用户真实项目，需要对应环境中已有的授权；本包不会自动取得这些权限。默认交付可审阅的本地 release 包，不要求真人参与常规开发。

## 阅读范围

核心 NVIDIA 论文的正文、参考文献与附录 A 至 G 已逐段阅读，关键结果表与 PDF 文本交叉核对。其余资料按来源台账标明全文、部分、摘要或搜索发现。不存在“搜尽全网”或“所有仓库全部审计”的承诺。

原论文版权归权利人；本包提供原始链接与原创研究综合，不分发论文全文或复制第三方项目源码。
