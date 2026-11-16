# 研究工作流：上下文工程、交接与协议边界
日期：2026-11-14（Europe/London）
作者角色：研究子任务；供项目设计与验收使用。

## 结论先行

RelayLint 的可辩护定位是“可安装的上下文编译、验证与回放工具”，而不是新的长期记忆算法。已有工作已分别覆盖分层记忆、按需原文检索、增量上下文、压缩候选验证、交接状态 schema、冻结仓库后的真实接手评测。产品机会应落在这些能力的可靠组合、低接入成本、跨宿主能力分级、真实可复现实验和错误可见性上，不能宣称首次发明可验证交接。

核心取舍：维护丰富、可审计的外部状态，向每个接收者装配足够小的工作上下文。不要把外部事实账本也反复压成一段摘要。短上下文是运行约束，外部记录的证据保全是另一件事。

## 一、检索与阅读范围

本工作流使用 Exa Search skill 和 Exa 搜索/抓取。搜索调用请求共 53 个候选结果位，其中含重复；它不是“53 篇全文”。最终逐项阅读范围见 sources_research.json。只以原作者论文、官方文档和官方工程文章支撑技术结论。

“全文文本”指从来源返回的完整可提取正文、表格、参考文献和附录文字，并不等于读取所有图片像素、全部外链、全部仓库代码。ACE 附录 F 提示词是图片，仅收到图题，未把图片内容当作已读；论文图表曲线不据文字猜数。MIRAS、ACON 和 Claude Context editing 只对明确列出的部分形成结论。Handoff Debt 已读完整正文至 Limitations，附录未完整读。

本报告不附第三方全文副本，也不把搜索摘录装成原创证据。NVIDIA 核心论文由主任务单独全文审阅；这里仅确认其 arXiv 标识为 2611.05306，提交日为 2026-11-03，与作者 11 月 4 日传播日期区分。

## 二、可直接用于产品的官方工程实践

### R01 Anthropic：Effective context engineering（2025-09-29）

官方文章将上下文工程定义为持续挑选输入给模型的信息，而非仅优化一句提示词。其现成方法包含工具结果清理、外部笔记、按需文件检索和子代理隔离。子代理保留细节并返回短摘要。

设计含义：不能以“上下文外置 + 检索 + 子代理摘要”作为新颖卖点。RelayLint 要说明保留了哪些约束、证据在哪、为何需要这个条目、缺失时如何恢复。文章明确警告过度压缩可能丢失稍后才重要的细节。

来源：https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

### R02 Anthropic：Code execution with MCP（2025-11-04）

工具定义和中间结果会吞噬上下文；按需加载工具、在执行环境中处理数据、只返回必要输出可减少模型看到的信息。文中的 150,000→2,000 tokens 是具体示例，不是任意 MCP 的普遍实测。沙箱、资源控制与可观测性仍须实现。

设计含义：工具结果裁剪和动态工具加载已经成熟。首版不要再造通用代码执行沙箱；优先兼容宿主已有运行时。大对象返回引用、大小、来源、摘要和可选读取范围。

来源：https://www.anthropic.com/engineering/code-execution-with-mcp

### R05 OpenAI：Compaction 官方文档

服务端阈值压缩与独立 compact endpoint 已存在。压缩结果含不透明加密项；独立 compact 输出应整体当作下一轮上下文，而不是只取摘要项。原生项携带同供应商运行状态。

设计含义：设 provider-native sidecar 与可移植语义状态两个路径。不能解码、臆测或宣称跨供应商可复用 encrypted compaction item。不要在不理解 API 语义时裁剪原生输出；服务端 chaining 与显式 input 数组是不同集成模式。

来源：https://developers.openai.com/api/docs/guides/compaction

### R07 OpenAI：Session memory cookbook

官方例子区分 last-N trimming 与总结：前者可预测但丢早期约束，后者有延迟、失真和错误累积风险。建议按真实用户 turn 保留完整工具序列，用 transcript replay、实体/ID 精确度、回归和 token pressure 检查评价效果。

设计含义：我们的回放应覆盖已删除约束、错误结论传播、超大单次工具输出。cookbook 是教学实现，不应直接把其简化 message sanitization、并发示例当生产库；真实 SDK 项类型需单独测试。

来源：https://developers.openai.com/cookbook/examples/agents_sdk/session_memory

### R08 Anthropic：Effective harnesses for long-running agents（2025-11-26）

作者观察到仅 compaction 不足以完成长期工程：模型会过早宣布完成，或留下无文档半成品。初始化脚本、带状态的特性清单、进度记录、git 状态以及每轮实际验证有帮助。其演示针对 web app，未证明所有领域都适用。

设计含义：Muse 执行计划应该有可机读 acceptance ledger、逐项验收和恢复入口；“测试通过”必须引用命令、退出码、对应文件版本。不要让模型通过改验收条件掩盖未完成实现。

来源：https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents

### R09 Anthropic：Multi-agent research system（2025-06-13）

多代理通过各自上下文并行调查，产物写入外部位置并传引用，以减少转述丢失。文章同时承认大量 token 成本、状态一致性和异步协调困难；内部研究评测优势不能外推到所有编码工作。

设计含义：首版是现有代理之间的状态层，不要另造完整代理调度器。输出证据引用和产物地址；只转发必要状态，且测量整次任务成本，不能只计算交接包大小。

来源：https://www.anthropic.com/engineering/multi-agent-research-system

### R10 OpenAI Agents SDK：Handoffs

handoff input_type 是工具参数，不是替换接收代理上下文；input_filter 才负责修改收到的历史。应用本地状态与模型可见历史也是不同层。嵌套历史和 remove_all_tools 不自动脱敏，已进入普通消息的工具内容可能仍在。服务端会话链不能直接应用某些输入过滤。

设计含义：适配器必须声明实际控制层：只提供状态工具、可导出交接包、可过滤输入、能接管每轮上下文。不能把一个 MCP server 宣传为能在所有宿主自动清空或截获全部历史。

来源：https://openai.github.io/openai-agents-python/handoffs/

### R14 Claude Context editing（定向读）

读了 Overview、server-side strategies、context editing and prompt caching 及部分配置例。工具结果清理在服务器侧进行，客户端继续持有完整历史；清理可能使 prompt cache prefix 失效。

设计含义：节省输入 tokens 不等于节省同样比例的账单或延迟。需要分别记录 cache-read、cache-write、未缓存 input、output、compactor、judge 和重试开销。尚未完整审阅该文档其余语言示例，不引用其全部兼容范围。

来源：https://platform.claude.com/docs/en/build-with-claude/context-editing

## 三、论文：哪些能借鉴，哪些不能直接套用

### R03、R12、R13 Google Titans / MIRAS

完整读了官方总览，Titans 官方论文页面摘要，MIRAS 摘要与引言部分。Titans 的神经长期记忆通过参数更新记忆输入；MIRAS 是围绕记忆架构、attentional bias、retention gate、更新算法的模型设计框架。它们不是给任意闭源 API 加一份 JSON 就能复现的插件。

可借鉴的是区分短期窗口、长期存储及保留/遗忘策略；“惊讶度”启发可变成实验性 novelty 信号，但不得声称复现梯度 surprise memory。首版不训练模型、不引入 GPU 依赖。

来源：
- https://research.google/blog/titans-miras-helping-ai-have-long-term-memory/
- https://research.google/pubs/titans-learning-to-memorize-at-test-time/
- https://arxiv.org/abs/2504.13173

### R04 Infini-attention（2404.07143v2）

全文可提取文字已读，包括方法公式、实验表格和附录。它改造 attention block，以局部注意力配合固定容量压缩记忆；长输入适配使用继续预训练和微调。BookSum、passkey 和语言建模实验不能证明任意长任务无信息损失。

设计含义：可说明模型层与应用层路线互补；不应在 CLI/MCP 原型里宣称实现 Infini-attention 或无限上下文。1M passkey 结果依赖相应训练设置，不是零改造的 API 能力。

来源：https://arxiv.org/html/2404.07143v2

### R11 MemGPT（2310.08560v2）

全文可提取文字及提示词附录已读。虚拟上下文、分层存储、分页检索、内存压力提示和自管理工作区至少在 MemGPT 已出现。其对话与文档任务实验有明确旧模型和数据集边界，不能把历史数值当现在的性能榜。

设计含义：不要叫“首个 agent context OS”；也不必首版引入复杂向量库。确定性本地事实/证据存储和精确定位可先于语义检索。模型仍可能过早停止检索，保存原文不保证取回正确片段。

来源：https://arxiv.org/html/2310.08560v2

### R06 ACE（2510.04618）

已读全部提取正文、表格、参考文献及附录文字；附录 F 图片提示词未读像素。ACE 用结构化条目和增量 delta 防止整体重写造成 context collapse，并借助反馈持续整理经验。实验也表明缺少可靠反馈时会劣化。

设计含义：原始证据与当前状态用增量事务更新，不反复整体重写。经验性规则和当前任务事实分开。测试失败不能被“反思”自动改写成成功。应保留被替代状态和撤销路径。

反证价值：短并不自动好，长期知识可需要丰富细节。我们优化每轮装配，不对外部知识做不可恢复删减。ACE 的具体性能属于其 benchmark，不是 RelayLint 的预测收益。

来源：https://arxiv.org/html/2510.04618

## 四、必须承认的直接先行工作

### R15 HSC-Bench：Benchmarking Task Takeover Across Agent Handoffs（2610.36523）

全文提取正文、表格与附录已读。包含 300 个仓库证据定位任务和 739 个合成 continuation 任务。后者涵盖会话、工具状态与 file-work report；file-work 不执行真实文件修改或测试。

其重要结果是：结构状态通常好于相同长度最近历史，但完整历史的 continuation 整体更强；不同接收模型与指标给出不同排序。GPT-5.4 structured-state mean 92.76、all-criteria pass 52.1%，full-history 分别94.51与57.9%。高平均分不可等同可靠完成。作者还观察到接收者即使看到操作已经完成，仍会重复执行。

设计含义：只验证状态“写进摘要”不够，要验证下游实际行为。必须测 all-critical-criteria pass、重复副作用、事实更新和错误成功报告；不要只测 retrieval F1。扩展应有连续多次交接和真实版本变化。

来源：https://arxiv.org/html/2610.36523

### R18 Slipstream（2605.08580）

全文提取文字已读，包括 judge 与工作流提示词；图表只使用正文明确给出的数字。其已有异步 compaction：原 agent 在原上下文继续运行，候选摘要与随后轨迹独立产生，judge 检查计划/事实，接受或定向修补。测试使用本地模型和 vLLM，作者报告特定配置最高 +8.8pp 成功率及 -39.7% 延迟。

设计含义：不能把“验证后才采用压缩”称原创。可把它列为未来适配和强基线；首版先做无额外模型依赖的 schema、引用、版本、预算与状态冲突检查。其 next-k 只能覆盖短期依赖，论文明确晚出现的错误仍可能漏掉；API 云服务未必有其共享 KV cache 的系统收益。也不能要求获取服务商不提供的隐藏思维链。

来源：https://arxiv.org/html/2605.08580
代码：https://github.com/chenzhuofu/slipstream

### R19 Handoff Debt（2606.02875）

已读正文§1–8与Limitations，附录未完整读。使用真实冻结仓库接手，而非仅问答：75个SWE-bench Verified源任务，181个交接点，比较repo-only/raw trace/summary/structured notes。不同接收者都减少重发现成本，但最终解题提升更小且不一致。已有 changed files、validation、uncertainty、rollback、verification 等结构字段，并要求接收者把记录当历史证据自行验证。

设计含义：固定交接 schema、真实复现与成本评测均不是新发明。我们应突出可用产品和跨宿主适配。初始包更短也未必整体更省：较长 raw trace 可能通过少走弯路降低总 tokens。评测必须贯穿整个 takeover。

来源：https://arxiv.org/html/2606.02875
代码：https://github.com/anjilab/agent-handoff-debt

### R20 ACON（2510.00615）

已读摘要、引言和贡献，不宣称读完整实验。ACON 通过失败分析优化压缩指南，兼顾 observations 与历史；可适用于闭源模型，其小模型蒸馏是额外阶段。

设计含义：不要重新包装成“自我改进压缩首创”。首版可预留 compressor interface，未来以其作为基线或适配器。当前不采用其摘要中的性能宣传作为项目承诺。

来源：https://arxiv.org/abs/2510.00615
代码：https://github.com/microsoft/acon

## 五、MCP 权限与兼容性边界（R16、R17）

完整读取了 2025-11-25 版本 Tools 与 Sampling 规范。

Tools 规范定义的是 server 暴露工具以及 client 发起 tools/list、tools/call，响应可含结构化内容或资源引用。它没有定义“读取宿主全部聊天记录”“替换宿主 system prompt”或“自动清空上下文”的通用 API。因此仅安装 MCP 不代表获这些权限。

Sampling 是 server 请求 client 进行模型调用，client 仍控制访问、模型与权限。需先协商 sampling capability；工具采样还需 sampling.tools。includeContext 的 thisServer/allServers 值在该版本已软弃用，并非宿主会话注入接口。工具调用及结果配对也是协议约束，不能为省 tokens 随意拆断。

建议兼容性分级：
1. Skill：教宿主何时写状态、何时拿交接包；依赖模型遵守流程。
2. MCP：明确调用 ingest/build/verify/replay 等工具；可管理传给它的数据，不能拦截未传给它的会话。
3. 插件/hook：在已支持的宿主生命周期点自动抓取授权记录和注入状态；每个宿主独立验收。
4. SDK middleware：拥有每轮请求构造权，才可强制预算、精确过滤并自动恢复。
5. API proxy：额外部署与凭据面，首版不必要，不能用它绕过宿主访问限制。

来源：
- https://modelcontextprotocol.io/specification/2025-11-25/server/tools
- https://modelcontextprotocol.io/specification/2025-11-25/client/sampling

## 六、给 RelayLint 的落地研究决策

### 应保留

- 原始事件与证据不可被摘要覆盖；当前状态为可重建投影。
- 每条可验证声明带来源 ID、文件版本/hash 或工具执行证据；无证据的模型断言明确标未验证。
- 必须保留当前目标、用户硬约束、失败尝试、完成操作、待确认事项与下一动作。
- 同一键并发变更用版本冲突暴露，不能 last-writer-wins 静默覆盖。
- 确定性装配器优先保证必须项；必须项总量超过预算时显式失败或提出更大预算，不悄悄丢。
- 证据可寻址读取，能说明压缩包遗漏哪些证据、为何遗漏。
- 本地无 API 演示用于验证工程正确性；真实 LLM 指标单独标未测/实测。
- 支持只导出交接包的最低共同能力，不承诺所有宿主自动透明集成。

### 应避免

- “无限上下文”“无损压缩”“所有模型都提高”“降低90%费用”一类未验证宣传。
- 让模型自报测试成功后直接写 verified=true。
- 把引用存在当作引用支持结论；hash只能证明内容未变，不能证明语义正确。
- 把事实真实性、来源完整性、当前版本有效性混成一个 confidence。
- 用频繁总结默认覆盖外部知识库。
- 将所有任务都拆成多代理，增加成本后仍宣称省 tokens。
- 以 git commit 存在代替运行证据。
- 在 MCP 模式假装拥有 host hook 的自动捕获能力。

### 建议的开源验证矩阵

基线包含 full history、last-N、普通摘要、结构状态、RelayLint，并在可行时加入 ACE/ACON/Slipstream/Handoff Debt 的适配。固定模型、任务、工具和可用信息，记录预算与所有附加调用。

指标同时报告：最终任务成功、所有关键约束通过率、旧状态误用、无依据成功断言、重复不可重入动作、检索恢复成功、完整任务输入/输出/缓存/压缩/评审 tokens、延迟和失败降级。避免只展示最有利的节省图。

反例必须有：长尾细节晚出现、文件改了但测试证据没变、并发两个agent写冲突事实、摘要声称成功但exit_code非0、一次工具输出已超预算、原始证据不可达、跨provider转交不透明压缩项、多轮交接放大错误。

以上是基于已读资料提出的工程设计与实验建议，并非已证实的产品增益。

## 七、供主任务补充的发现

主任务另外发现 SpecCompact 2611.06876、SELD 2611.12903。本工作流没有独立获取其正文，不能将其加入“已读全文”统计。它们应在总清单标为主任务发现/摘要审阅，待后续复现阶段审查。

本工作流没有对任何论文进行复现实验，没有执行第三方仓库代码，没有确认这些仓库的license或最新commit；上线前应由实现阶段做依赖、许可证与可重复性验证。

