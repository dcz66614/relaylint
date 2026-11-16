# 来源台账

研究日期 2026 年 11 月 14 日

共 104 条来源记录，涉及 102 个不同 URL；包括网页、论文、仓库文档、议题讨论与元数据快照。记录数量不等于全文论文数量。

每项先列来源与实际阅读范围，再列限制。原始结构化记录保存在 `SOURCE_LEDGER.json`。

## R01 Effective context engineering for AI agents

来源：[Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

阅读深度：`full_extracted_article`。范围：全文正文、分节、脚注及致谢；未展开全部外链

限制：工程文章而非普遍可量化性能保证

## R02 Code execution with MCP for efficient agents

来源：[Code execution with MCP for efficient agents](https://www.anthropic.com/engineering/code-execution-with-mcp)

阅读深度：`full_extracted_article`。范围：全文及代码示例

限制：98.7%是文中具体示例；沙箱运行成本未被消除

## R03 Titans + MIRAS: Helping AI have long-term memory

来源：[Titans + MIRAS: Helping AI have long-term memory](https://research.google/blog/titans-miras-helping-ai-have-long-term-memory/)

阅读深度：`full_extracted_article`。范围：官方总览全文

限制：不是任意闭源API插件的直接实现

## R04 Leave No Context Behind: Efficient Infinite Context Transformers with Infini-attention

来源：[Leave No Context Behind: Efficient Infinite Context Transformers with Infini-attention](https://arxiv.org/html/2404.07143v2)

阅读深度：`full_extracted_paper_text`。范围：正文、公式、表格、参考文献、附录A/B；图像仅图题

限制：不证明任意任务无损；未复现实验

## R05 Compaction

来源：[Compaction](https://developers.openai.com/api/docs/guides/compaction)

阅读深度：`full_extracted_document`。范围：全文与多语言代码示例

限制：不可主张跨provider移植；API文档可能继续变化

## R06 Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models

来源：[Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models](https://arxiv.org/html/2510.04618)

阅读深度：`full_extracted_paper_text_with_image_gap`。范围：全文文字、表格、附录；附录F提示词图片仅图题未读图片内容

限制：并非所有任务适合丰富长上下文；未复现；图像提示词阅读缺口

## R07 Context Engineering - Short-Term Memory Management with Sessions

来源：[Context Engineering - Short-Term Memory Management with Sessions](https://developers.openai.com/cookbook/examples/agents_sdk/session_memory)

阅读深度：`full_extracted_cookbook`。范围：全文、代码、示例输出与eval建议

限制：教学示例需生产化；摘要会累积错误

## R08 Effective harnesses for long-running agents

来源：[Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)

阅读深度：`full_extracted_article`。范围：全文与表格示例；屏幕图片只读图题

限制：演示偏web开发

## R09 How we built our multi-agent research system

来源：[How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)

阅读深度：`full_extracted_article`。范围：全文、附录与图题

限制：内部研究评测不能外推全部任务

## R10 Handoffs - OpenAI Agents SDK

来源：[Handoffs - OpenAI Agents SDK](https://openai.github.io/openai-agents-python/handoffs/)

阅读深度：`full_extracted_document`。范围：全文及input_filter、nested history、guardrail说明

限制：server-managed会话有过滤限制

## R11 MemGPT: Towards LLMs as Operating Systems

来源：[MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/html/2310.08560v2)

阅读深度：`full_extracted_paper_text`。范围：正文、表格、参考文献、附录提示词全文；图像仅图题

限制：旧模型和小样本任务边界；未复现

## R12 Titans: Learning to Memorize at Test Time

来源：[Titans: Learning to Memorize at Test Time](https://research.google/pubs/titans-learning-to-memorize-at-test-time/)

阅读深度：`official_abstract_page`。范围：官方论文页面全文，仅摘要不是论文全文

限制：不可当作论文全文阅读

## R13 It's All Connected: A Journey Through Test-Time Memorization, Attentional Bias, Retention, and Online Optimization

来源：[It's All Connected: A Journey Through Test-Time Memorization, Attentional Bias, Retention, and Online Optimization](https://arxiv.org/abs/2504.13173)

阅读深度：`partial_paper_text`。范围：摘要和引言前段；未完整审阅后续实验

限制：没有全文阅读；性能不作项目预测

## R14 Context editing

来源：[Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing)

阅读深度：`targeted_official_sections`。范围：Overview/server-side strategies/cache interaction及部分配置例

限制：未读全部语言例与下半页；不引用完整兼容列表

## R15 Benchmarking Task Takeover Across Agent Handoffs

来源：[Benchmarking Task Takeover Across Agent Handoffs](https://arxiv.org/html/2610.36523)

阅读深度：`full_extracted_paper_text`。范围：全文文字、表格、参考文献、附录；图像有替代文字

限制：file-work评的是报告非实际文件执行；单次handoff；尚未复现

## R16 MCP specification: Tools

来源：[MCP specification: Tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)

阅读深度：`full_extracted_specification`。范围：全文含schema、调用流与错误处理

限制：未提供替换host全上下文的通用权限

## R17 MCP specification: Sampling

来源：[MCP specification: Sampling](https://modelcontextprotocol.io/specification/2025-11-25/client/sampling)

阅读深度：`full_extracted_specification`。范围：全文含capability、工具采样、message约束与安全说明

限制：不等同host上下文拦截；依赖具体client支持

## R18 Slipstream: Trajectory-Grounded Compaction Validation for Long-Horizon Agents

来源：[Slipstream: Trajectory-Grounded Compaction Validation for Long-Horizon Agents](https://arxiv.org/html/2605.08580)

阅读深度：`full_extracted_paper_text`。范围：正文、表格、参考文献和附录judge/workflow提示词；图像只读图题

限制：有限next-k漏长尾依赖；本地vLLM共享KV收益不能直接外推API；未复现

## R19 Handoff Debt: The Rediscovery Cost When Coding Agents Take Over Interrupted Tasks

来源：[Handoff Debt: The Rediscovery Cost When Coding Agents Take Over Interrupted Tasks](https://arxiv.org/html/2606.02875)

阅读深度：`full_main_text_only`。范围：正文§1–8、Limitations和Ethical considerations；参考文献部分、附录未完整读取

限制：75源任务/单runtime；不是通用模型排名；未复现

## R20 Acon: Optimizing Context Compression for Long-horizon LLM Agents

来源：[Acon: Optimizing Context Compression for Long-horizon LLM Agents](https://arxiv.org/abs/2510.00615)

阅读深度：`abstract_and_introduction`。范围：摘要、引言、贡献；不含完整方法实验阅读

限制：性能数据仅作者摘要，不用于项目承诺

## E01 mksglu/context-mode README

来源：[mksglu/context-mode README](https://github.com/mksglu/context-mode/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README与ADR陈述；未独立运行其bench；字节节省不是总账单节省。

## E02 mem0ai/mem0 README

来源：[mem0ai/mem0 README](https://github.com/mem0ai/mem0/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README明确最新成绩来自managed platform，不应套用到OSS。

## E03 letta-ai/letta-code README

来源：[letta-ai/letta-code README](https://github.com/letta-ai/letta-code/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README功能声明；未运行真实session。

## E04 MemTensor/MemOS README

来源：[MemTensor/MemOS README](https://github.com/MemTensor/MemOS/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README里的bench为项目方数据；未复现。

## E05 Tencent-Hunyuan/Hy-Memory README

来源：[Tencent-Hunyuan/Hy-Memory README](https://github.com/Tencent-Hunyuan/Hy-Memory/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：仅README全文；具体chain_store算法未代码审计。

## E06 reacherwu/ContextSpindle README

来源：[reacherwu/ContextSpindle README](https://github.com/reacherwu/ContextSpindle/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README及S7设计全文；未本地构建；明确criteria hash不覆盖artifact bytes。

## E07 serdardb/context-bridge README

来源：[serdardb/context-bridge README](https://github.com/serdardb/context-bridge/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：开发者预览；模型读懂与delivery不同；未独立运行。

## E08 Ruya-AI/cozempic README

来源：[Ruya-AI/cozempic README](https://github.com/Ruya-AI/cozempic/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README+receipts.py全文；不能把README自报100k用户当独立用户数。

## E09 entireio/cli README

来源：[entireio/cli README](https://github.com/entireio/cli/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README全文；默认transcript remote push是产品披露，非建议执行。

## E10 Gentleman-Programming/engram README

来源：[Gentleman-Programming/engram README](https://github.com/Gentleman-Programming/engram/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README全文；API实现未全面审计。

## E11 volcengine/OpenViking README

来源：[volcengine/OpenViking README](https://github.com/volcengine/OpenViking/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README全文；Python+embedding+VLM server不是零依赖；license按组件。

## E12 muratcankoylan/Agent-Skills-for-Context-Engineering README

来源：[muratcankoylan/Agent-Skills-for-Context-Engineering README](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README全文；非全部skill正文阅读；未执行其benchmark。

## E13 oceanbase/powercontext README

来源：[oceanbase/powercontext README](https://github.com/oceanbase/powercontext/blob/master/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README全文+一个issue全文+models代码选段；未全库审计。

## E14 gastownhall/beads README

来源：[gastownhall/beads README](https://github.com/gastownhall/beads/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：README全文；旧steveyegge/beads已重定向；未执行其claims。

## E15 context-handoff documentation

来源：[context-handoff documentation](https://github.com/mbeacom/context-kit/blob/main/docs/plugins/context-handoff.md)

阅读深度：`full_document`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：无生命周期hooks是文档明确；不能据此推断monorepo全部其他插件能力。

## E16 Handoff validator source

来源：[Handoff validator source](https://github.com/mbeacom/context-kit/blob/main/plugins/context-handoff/scripts/validate-handoff.py)

阅读深度：`full_code_file`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：单独脚本不自行探测git；配套resume命令要求全部anchors，所以不可说正常工作流从不核验。

## E17 Resume command contract

来源：[Resume command contract](https://github.com/mbeacom/context-kit/blob/main/plugins/context-handoff/commands/resume-handoff.md)

阅读深度：`full_document`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：是agent执行契约，不是已证明模型严格遵守。

## E18 S7 stale/cross-task evidence gate

来源：[S7 stale/cross-task evidence gate](https://github.com/reacherwu/ContextSpindle/blob/main/docs/S7-STALE-EVIDENCE.md)

阅读深度：`full_document`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：不验证证据正文真实性，不覆盖artifact bytes，重新attest同文本可重绑定。

## E19 Current-state claim validity design task

来源：[Current-state claim validity design task](https://github.com/oceanbase/powercontext/issues/2545)

阅读深度：`full_issue_body`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：issue是设计任务，不应当作未来机制已实现或独立评估。

## E20 ReceiverChecks and AcknowledgeHandoff

来源：[ReceiverChecks and AcknowledgeHandoff](https://github.com/oceanbase/powercontext/blob/master/src/powercontext/builtin/work/models.py)

阅读深度：`code_range_220_340`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：仅选段阅读；这些值是receiver自证，不自动证明真实世界。

## E21 Budgeted greedy session-state selection ADR

来源：[Budgeted greedy session-state selection ADR](https://github.com/mksglu/context-mode/blob/main/docs/architecture/adr/0009-compaction-and-memory.md)

阅读深度：`full_document`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：长文有历次决策覆盖，不能只引用旧正文忽略末尾changes；未独立复现实验。

## E22 Receipt persistence source

来源：[Receipt persistence source](https://github.com/Ruya-AI/cozempic/blob/main/src/cozempic/receipts.py)

阅读深度：`full_code_file`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：不能把receipt写成功当恢复成功；代码注释关于原子性不作为本研究独立认可。

## P19471 [BUG] CLAUDE.md instructions completely ignored after context compaction

来源：[[BUG] CLAUDE.md instructions completely ignored after context compaction](https://github.com/anthropics/claude-code/issues/19471)

阅读深度：`full_issue_body`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：用户报告；非独立复现、非当前版本仍存在或普遍发生的证明；未读取全部评论。

## P75759 Context compaction loses intra-session work memory — agent forgets actions performed earlier in the same active session

来源：[Context compaction loses intra-session work memory — agent forgets actions performed earlier in the same active session](https://github.com/anthropics/claude-code/issues/75759)

阅读深度：`full_issue_body`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：用户报告；非独立复现、非当前版本仍存在或普遍发生的证明；未读取全部评论。

## P48028 Claude loses in-session context at low utilization, forgets recent decisions and instructions

来源：[Claude loses in-session context at low utilization, forgets recent decisions and instructions](https://github.com/anthropics/claude-code/issues/48028)

阅读深度：`full_issue_body`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：用户报告；非独立复现、非当前版本仍存在或普遍发生的证明；未读取全部评论。

## P52142 Per-agent and per-session MCP server toggles to control context budget

来源：[Per-agent and per-session MCP server toggles to control context budget](https://github.com/anthropics/claude-code/issues/52142)

阅读深度：`full_issue_body`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：用户报告；非独立复现、非当前版本仍存在或普遍发生的证明；未读取全部评论。

## P24677 Compaction death spiral in Cowork: 6 compactions in 3.5min due to system context consuming 86.5% of window

来源：[Compaction death spiral in Cowork: 6 compactions in 3.5min due to system context consuming 86.5% of window](https://github.com/anthropics/claude-code/issues/24677)

阅读深度：`full_issue_body`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：用户报告；非独立复现、非当前版本仍存在或普遍发生的证明；未读取全部评论。

## P29890 [BUG] Context compaction loses critical working knowledge mid-session

来源：[[BUG] Context compaction loses critical working knowledge mid-session](https://github.com/anthropics/claude-code/issues/29890)

阅读深度：`full_issue_body`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：用户报告；非独立复现、非当前版本仍存在或普遍发生的证明；未读取全部评论。

## E23 Letta main repository migration notice

来源：[Letta main repository migration notice](https://github.com/letta-ai/letta/blob/main/README.md)

阅读深度：`full_readme`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：不可把旧star数量当letta-code star。

## E24 MCP server context consumption discussion

来源：[MCP server context consumption discussion](https://news.ycombinator.com/item?id=47193064)

阅读深度：`selected_comments_from_full_page`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：检索到全页79545字符但未逐字读全串；仅使用搜索中可见两条评论，不声称完整论坛阅读。

## M_mem0ai_mem0 mem0ai/mem0 GitHub metadata

来源：[mem0ai/mem0 GitHub metadata](https://api.github.com/repos/mem0ai/mem0)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_letta-ai_letta-code letta-ai/letta-code GitHub metadata

来源：[letta-ai/letta-code GitHub metadata](https://api.github.com/repos/letta-ai/letta-code)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_MemTensor_MemOS MemTensor/MemOS GitHub metadata

来源：[MemTensor/MemOS GitHub metadata](https://api.github.com/repos/MemTensor/MemOS)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_Tencent-Hunyuan_Hy-Memory Tencent-Hunyuan/Hy-Memory GitHub metadata

来源：[Tencent-Hunyuan/Hy-Memory GitHub metadata](https://api.github.com/repos/Tencent-Hunyuan/Hy-Memory)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_reacherwu_ContextSpindle reacherwu/ContextSpindle GitHub metadata

来源：[reacherwu/ContextSpindle GitHub metadata](https://api.github.com/repos/reacherwu/ContextSpindle)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_mbeacom_context-kit mbeacom/context-kit GitHub metadata

来源：[mbeacom/context-kit GitHub metadata](https://api.github.com/repos/mbeacom/context-kit)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_oceanbase_powercontext oceanbase/powercontext GitHub metadata

来源：[oceanbase/powercontext GitHub metadata](https://api.github.com/repos/oceanbase/powercontext)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_serdardb_context-bridge serdardb/context-bridge GitHub metadata

来源：[serdardb/context-bridge GitHub metadata](https://api.github.com/repos/serdardb/context-bridge)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_Ruya-AI_cozempic Ruya-AI/cozempic GitHub metadata

来源：[Ruya-AI/cozempic GitHub metadata](https://api.github.com/repos/Ruya-AI/cozempic)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_entireio_cli entireio/cli GitHub metadata

来源：[entireio/cli GitHub metadata](https://api.github.com/repos/entireio/cli)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_Gentleman-Programming_engram Gentleman-Programming/engram GitHub metadata

来源：[Gentleman-Programming/engram GitHub metadata](https://api.github.com/repos/Gentleman-Programming/engram)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_volcengine_OpenViking volcengine/OpenViking GitHub metadata

来源：[volcengine/OpenViking GitHub metadata](https://api.github.com/repos/volcengine/OpenViking)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_muratcankoylan_Agent-Skills-for-Context-Engineering muratcankoylan/Agent-Skills-for-Context-Engineering GitHub metadata

来源：[muratcankoylan/Agent-Skills-for-Context-Engineering GitHub metadata](https://api.github.com/repos/muratcankoylan/Agent-Skills-for-Context-Engineering)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_mksglu_context-mode mksglu/context-mode GitHub metadata

来源：[mksglu/context-mode GitHub metadata](https://api.github.com/repos/mksglu/context-mode)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## M_gastownhall_beads gastownhall/beads GitHub metadata

来源：[gastownhall/beads GitHub metadata](https://api.github.com/repos/gastownhall/beads)

阅读深度：`repository_metadata`。范围：以所列文档为限；未展开整个仓库或全部外链。

限制：star是关注信号，不代表活跃用户、质量或收购价值；随时变化。

## P01 GitHub - ANVEAI/idea-hunt-skill: Open-source Claude skill for evidence-first AI business idea discovery & validation. Find a painful, already-paid-for workflow AI can replace — then prove willingness-to-pay before building. · GitHub

来源：[GitHub - ANVEAI/idea-hunt-skill: Open-source Claude skill for evidence-first AI business idea discovery & validation. Find a painful, already-paid-for workflow AI can replace — then prove willingness-to-pay before building. · GitHub](https://github.com/ANVEAI/idea-hunt-skill)

阅读深度：`repository_readme_full`。范围：README可见全文；非整个仓库审计

限制：README营销统计未独立核实；不能作为市场验证

## P02 idea-hunt-skill/SKILL.md at main · ANVEAI/idea-hunt-skill · GitHub

来源：[idea-hunt-skill/SKILL.md at main · ANVEAI/idea-hunt-skill · GitHub](https://github.com/ANVEAI/idea-hunt-skill/blob/main/SKILL.md)

阅读深度：`skill_file_full`。范围：实际SKILL.md全部315行的抽取文本

限制：开源项目不必套用其所有商业规则；行业比例、回复率等未核实

## P03 GitHub - elcodabra/validate-idea-skills: 7-step idea-validation agent skills pack for Claude Code — prove demand before you build, no code required · GitHub

来源：[GitHub - elcodabra/validate-idea-skills: 7-step idea-validation agent skills pack for Claude Code — prove demand before you build, no code required · GitHub](https://github.com/elcodabra/validate-idea-skills)

阅读深度：`repository_readme_full`。范围：README可见全文；未读全部子技能

限制：README描述不证明成功率；需要真人营销的步骤不适用于本轮全自主研发前置条件

## P04 GitHub - 4040chan/Ideation-Skills: A focused catalog of AI skills for turning vague motivation into concrete, buildable, validated project ideas. · GitHub

来源：[GitHub - 4040chan/Ideation-Skills: A focused catalog of AI skills for turning vague motivation into concrete, buildable, validated project ideas. · GitHub](https://github.com/4040chan/Ideation-Skills)

阅读深度：`repository_readme_full`。范围：README可见全文；非全仓库代码审计

限制：提示词工作流不是市场成功证据

## P05 Fork compaction drops fork's own task, resumes inherited parent task instead · Issue #106015 · anthropics/claude-code · GitHub

来源：[Fork compaction drops fork's own task, resumes inherited parent task instead · Issue #106015 · anthropics/claude-code · GitHub](https://github.com/anthropics/claude-code/issues/106015)

阅读深度：`issue_extracted_full`。范围：正文与当次抽取全部评论；包含第三方商业宣传

限制：用户报告未独立复现；帖注明由Claude代用户起草；评论不是官方修复说明

## P06 Context compaction drops subagent results, causing redundant re-runs and wasted tokens · Issue #32099 · anthropics/claude-code · GitHub

来源：[Context compaction drops subagent results, causing redundant re-runs and wasted tokens · Issue #32099 · anthropics/claude-code · GitHub](https://github.com/anthropics/claude-code/issues/32099)

阅读深度：`issue_extracted_full`。范围：正文与抽取评论及关闭事件

限制：因不活跃自动关闭为not planned；不能解读为已验证修复

## P07 Agent team lost when lead's context gets compacted during long session · Issue #23620 · anthropics/claude-code · GitHub

来源：[Agent team lost when lead's context gets compacted during long session · Issue #23620 · anthropics/claude-code · GitHub](https://github.com/anthropics/claude-code/issues/23620)

阅读深度：`issue_extracted_full`。范围：正文、当次抽取全部评论及状态

限制：第三方工具效果为作者自述；不能声明checkpoint或receipt是原创

## P08 Context compaction can turn completed plans into active work, causing repeated investigation loops · Issue #38931 · openai/codex · GitHub

来源：[Context compaction can turn completed plans into active work, causing repeated investigation loops · Issue #38931 · openai/codex · GitHub](https://github.com/openai/codex/issues/38931)

阅读深度：`issue_extracted_full`。范围：正文和当次抽取全部评论，含8月26日重要更正

限制：默认OpenAI远程V2不必走本地compact_prompt；不能把早期评论根因当最终结论

## P09 Context compaction loses intra-session work memory — agent forgets actions performed earlier in the same active session · Issue #75759 · anthropics/claude-code · GitHub

来源：[Context compaction loses intra-session work memory — agent forgets actions performed earlier in the same active session · Issue #75759 · anthropics/claude-code · GitHub](https://github.com/anthropics/claude-code/issues/75759)

阅读深度：`issue_extracted_full`。范围：正文和当次抽取全部评论

限制：未独立复现；MemoryRouter/Vestige/Succession效果均为评论者自述

## P10 Context compaction regression in CLI v0.118 — 2x more frequent compactions cause token usage explosion · Issue #16812 · openai/codex · GitHub

来源：[Context compaction regression in CLI v0.118 — 2x more frequent compactions cause token usage explosion · Issue #16812 · openai/codex · GitHub](https://github.com/openai/codex/issues/16812)

阅读深度：`issue_extracted_full`。范围：正文和当次抽取全部评论，包含受控测试撤回

限制：初报v0.118使token翻倍的归因已撤回，不能照抄标题

## P11 Compaction death spiral in Cowork: 6 compactions in 3.5min due to system context consuming 86.5% of window · Issue #24677 · anthropics/claude-code · GitHub

来源：[Compaction death spiral in Cowork: 6 compactions in 3.5min due to system context consuming 86.5% of window · Issue #24677 · anthropics/claude-code · GitHub](https://github.com/anthropics/claude-code/issues/24677)

阅读深度：`issue_extracted_full`。范围：正文和当次抽取全部评论，含同日更正

限制：作者撤回80k工具定义根因并纠正CLAUDE.md大小；关闭集成无效

## P12 How do you handle context loss when switching between Cursor and other AI tools? : r/cursor

来源：[How do you handle context loss when switching between Cursor and other AI tools? : r/cursor](https://www.reddit.com/r/cursor/comments/1rp9emv/how_do_you_handle_context_loss_when_switching/)

阅读深度：`visible_post_and_comments`。范围：完整读取原帖及抽取可见评论；不含折叠/删除回复

限制：发帖者推广本人产品；非随机样本；性能与项目代码未在本研究验证

## P13 How are you all handling context loss between AI coding sessions? : r/cursor

来源：[How are you all handling context loss between AI coding sessions? : r/cursor](https://www.reddit.com/r/cursor/comments/1tywmom/how_are_you_all_handling_context_loss_between_ai/)

阅读深度：`visible_post_and_comments`。范围：完整读取原帖和抽取可见评论；略过推荐帖子广告

限制：用户经验非效果统计；部分评论存在产品利益关联

## P14 How you share contexts between agents? : r/ClaudeCode

来源：[How you share contexts between agents? : r/ClaudeCode](https://www.reddit.com/r/ClaudeCode/comments/1x1vju8/how_you_share_contexts_between_agents)

阅读深度：`visible_post_and_comments`。范围：完整读取原帖及抽取可见评论；不含折叠回复

限制：.gitignore不等于读取权限；不能用商业推广评论证明产品有效

## P15 Show HN: I accidentally built a startup idea validation tool | Hacker News

来源：[Show HN: I accidentally built a startup idea validation tool | Hacker News](https://news.ycombinator.com/item?id=44881440)

阅读深度：`thread_extracted_full`。范围：原帖及抽取全部评论，分两段完整读取

限制：单个发布讨论不能代表所有验证产品；没有独立运行该服务

## P16 Bun is joining Anthropic | Bun Blog

来源：[Bun is joining Anthropic | Bun Blog](https://bun.com/blog/bun-joins-anthropic)

阅读深度：`official_article_full`。范围：完整抽取公告正文

限制：下载及业务数字为作者当时自述；交易价格未披露/未核实

## P17 Remixing Shopify | Remix

来源：[Remixing Shopify | Remix](https://remix.run/blog/remixing-shopify)

阅读深度：`official_article_full`。范围：完整抽取公告正文

限制：本报告未核查交易价格及后续所有产品变化

## P18 Mixing It Up: Remix Joins Shopify to Push the Web Forward - Shopify

来源：[Mixing It Up: Remix Joins Shopify to Push the Web Forward - Shopify](https://shopify.engineering/remix-joins-shopify)

阅读深度：`official_article_full`。范围：完整抽取公告正文

限制：官方战略叙述不证明收购的一般因果规律

## P19 The Astro Technology Company joins Cloudflare | Astro

来源：[The Astro Technology Company joins Cloudflare | Astro](https://astro.build/blog/joining-cloudflare/)

阅读深度：`official_article_full`。范围：完整抽取公告正文

限制：公告时的采用数字为公司自述；不应推导开源一定可盈利

## P20 Cloudflare Acquires Astro to Accelerate the Future of High-Performance Web Development | Cloudflare

来源：[Cloudflare Acquires Astro to Accelerate the Future of High-Performance Web Development | Cloudflare](https://www.cloudflare.com/press/press-releases/2026/cloudflare-acquires-astro-to-accelerate-the-future-of-high-performance-web-development/)

阅读深度：`official_release_full`。范围：公告正文及法律尾注已读取

限制：含前瞻性免责声明；未确认价格，不能把未来整合计划当已实现

## P21 Astral to join OpenAI

来源：[Astral to join OpenAI](https://astral.sh/blog/openai)

阅读深度：`official_article_full`。范围：完整抽取公告正文

限制：本次来源不证明之后交割，不列为已完成收购

## N01 You don't need long context

来源：[You don't need long context](https://arxiv.org/html/2611.05306v1)

阅读深度：`full_extracted_paper_including_appendices`。范围：31页论文的正文1至6节、参考文献、附录A至G；提取文本包含17张表与8幅图的文字及图注。关键结果与PDF文本交叉核对，并查看关键PDF表格页面。未逐幅检查所有图像像素，未复现实验。

限制：7x服务成本差异不等于API账单折扣；较紧预算存在显著模型退化；无独立复现。

## N02 NVIDIA LFI official research page

来源：[NVIDIA LFI official research page](https://research.nvidia.com/labs/lpr/lfi/)

阅读深度：`relevant_official_entry`。范围：定位论文的官方研究入口及原文链接；未宣称整站阅读。

限制：网页元数据不能替代论文实验细节。

## N03 GitHub Trending weekly visible listing

来源：[GitHub Trending weekly visible listing](https://github.com/trending?since=weekly)

阅读深度：`visible_listing_full`。范围：2026-11-14本次返回的11个项目列表全部阅读；导航和语言选项不算项目证据。只选两项进一步阅读全文。

限制：动态榜单随时间和请求变化；不是所有热门项目列表，更不是用户采用或盈利证明。

## N04 google/elephant-goldfish-model README

来源：[google/elephant-goldfish-model README](https://github.com/google/elephant-goldfish-model/blob/main/README.md)

阅读深度：`full_readme`。范围：完整主README；不是整个仓库或关联规范全文。

限制：README声明非Google官方支持产品；原工作流含真人决策，不直接移植到无人值守需求。

## N05 vercel-labs/agent-browser README

来源：[vercel-labs/agent-browser README](https://github.com/vercel-labs/agent-browser/blob/main/README.md)

阅读深度：`full_readme`。范围：完整主README；未运行该浏览器工具或审计整个仓库。

限制：该项目的跨平台支持和性能不是RelayLint的验证证据。

## N06 SpecCompact

来源：[SpecCompact](https://arxiv.org/abs/2611.06876)

阅读深度：`abstract_only`。范围：标题与摘要。

限制：未阅读全文，不据此作细节对比或性能结论。

## N07 SELD

来源：[SELD](https://arxiv.org/abs/2611.12903)

阅读深度：`abstract_only`。范围：标题与摘要；日期字段存在显示差异，未据此排序先后。

限制：未阅读全文，细节待进一步核查。

## C01 Claude Code — MCP

来源：[Claude Code — MCP](https://code.claude.com/docs/en/mcp)

阅读深度：`relevant_sections`。范围：local stdio、命令分隔、项目根环境、stdio 退出规则；其他部分按需检索

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C02 Claude Code — Hooks reference

来源：[Claude Code — Hooks reference](https://code.claude.com/docs/en/hooks)

阅读深度：`relevant_sections`。范围：command/args、exec/shell、additionalContext、SessionStart、PreCompact、PostCompact；未全读巨量页面

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C03 Claude Code — CLI reference

来源：[Claude Code — CLI reference](https://code.claude.com/docs/en/cli-reference)

阅读深度：`relevant_sections`。范围：CLI commands 起始表、交互/print/恢复入口

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C04 OpenAI — Codex MCP

来源：[OpenAI — Codex MCP](https://developers.openai.com/codex/mcp)

阅读深度：`relevant_sections`。范围：当前跳转到 [官方 MCP 文档](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)；支持传输、CLI、TOML、stdio 与服务选项

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C05 OpenAI — Codex Hooks

来源：[OpenAI — Codex Hooks](https://developers.openai.com/codex/hooks)

阅读深度：`relevant_sections`。范围：当前跳转到 [官方 Hooks 文档](https://learn.chatgpt.com/docs/hooks)；事件总表、发现/信任、MCP hooks、model request 与 compact 事件

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C06 Cursor — MCP

来源：[Cursor — MCP](https://cursor.com/docs/mcp)

阅读深度：`relevant_sections`。范围：传输/协议能力、stdio 配置、配置位置与变量

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C07 Cursor — Hooks

来源：[Cursor — Hooks](https://cursor.com/docs/hooks)

阅读深度：`relevant_sections`。范围：分类、cloud 差异、sessionStart/sessionEnd/preCompact、afterAgentResponse/afterAgentThought

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C08 Cursor — CLI overview

来源：[Cursor — CLI overview](https://cursor.com/docs/cli/overview)

阅读深度：`full_article`。范围：已读正文全部；排除导航

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C09 Hermes — MCP

来源：[Hermes — MCP](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp)

阅读深度：`relevant_sections`。范围：stdio/HTTP、基本配置字段、最小配置

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C10 Hermes — Plugin developer guide

来源：[Hermes — Plugin developer guide](https://hermes-agent.nousresearch.com/docs/developer-guide/plugins)

阅读深度：`relevant_sections`。范围：hook 总表、pre_llm_call 注入、context-engine、CLI 扩展；未全读全部插件指南

限制：宿主文档核查不等于已执行真实宿主端到端测试。

## C11 Hermes — CLI commands

来源：[Hermes — CLI commands](https://hermes-agent.nousresearch.com/docs/reference/cli-commands)

阅读深度：`relevant_sections`。范围：官方搜索返回的命令段落；并对照上游 mcp_config.py 命令段落，未全读该页

限制：宿主文档核查不等于已执行真实宿主端到端测试。
