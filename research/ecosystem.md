# 竞品、用户痛点与差异化审查

研究日期：2026-11-14。用途：RelayLint 项目立项与 Muse 实施交接。研究者先查竞品再讨论定位，以下结论没有假定“别人没写在 README 就代表没有”。

## 1. 结论先行

这个领域已经相当拥挤。工具输出外置、SQLite 检索、持久任务图、压缩后恢复、带来源的跨 agent 交接、哈希校验、按预算选取上下文，分别乃至成组存在于公开项目中。**不能把“给 AI 加一个上下文操作系统”或“可验证 handoff”当作新发明。**

可继续做的项目应是一个边界清楚、容易插入现有工具的工程产品：**在既有 memory / task / harness 之上，把某个任务、某个角色当前可用的上下文编译成一份有限大小的包，并解释每条结论的依据、有效性和遗漏；再用可复现的故障回放证明它改善了恢复后的行为。** 这是一项组合工程与产品化假设，不是学术首创，也尚不是已验证市场缺口。

最值得攻击的具体体验是：换模型、换 agent、压缩或进程重启后，用户不再需要解释“刚才改了哪里、哪些测试已经失效、哪些约束仍有效、哪些操作已做且不能再做”。对应的核心指标应是任务恢复正确率、无效证据接受率、重复副作用次数、重读成本与端到端费用，不是最大“压缩百分比”。

## 2. 阅读范围与方法

本轮完整阅读了 14 个项目的主 README：context-mode、mem0、letta-code、MemOS、Hy-Memory、ContextSpindle、context-bridge、cozempic、Entire CLI、Engram、OpenViking、Agent-Skills-for-Context-Engineering、PowerContext、Beads。另外完整读了 Letta 原仓库迁移说明、context-kit handoff 文档、其 validator 源码与 resume 命令、ContextSpindle S7 文档、context-mode ADR-0009、cozempic receipts.py、PowerContext #2545 issue 正文，以及 6 个用户问题正文；PowerContext models.py 只读 220–340 行相关代码。

“完整”只针对上述指定文档，不包含所有链接、整个仓库、全部评论或 README 引用论文。README 的性能数字是作者自报，本轮没有独立运行这些项目。HN 全页已抓到但没有逐字读完整评论串，因此只把可见相关评论作为补充线索。另有 Hindsight、claude-mem、Context7、Supermemory、LLMLingua 等已获取 README 候选，但未纳入本轮完成全文阅读的计数，也不据此做排他能力判断。

每条证据的 URL、read_depth、file SHA 和局限见 sources_ecosystem.json。仓库 stars 来自 GitHub API 当日快照；它们不是活跃用户数。

## 3. 直接竞品：最需要正面比较的六个项目

### 3.1 context-mode：输出预算与会话恢复已经成熟到可对比

主 README 的当前版本列出 11 个 coding-agent 安装目标，SQLite FTS5 保存原始工具输出，agent 通过检索拿需要的部分；另有独立 hosted Gateway，覆盖跨 session/agent memory、recall 与费用观察。它不是只有一个“减小 tool output”的小脚本。[E01]

ADR-0009 已有按分数/大小进行预算选择、整项保留或变成可回读指针、固定输入输出稳定、session/worktree 过滤、按宿主差异注入。文档包含多轮实验和更正，后面的 Changes 覆盖前面旧规则；例如不要只引用早期“decision 不参与候选”的段落而忽略后续调整。[E21]

**对 RelayLint 的含义：** 不把 budget compiler、raw evidence、resume、determinism 当原创。对比必须包含这个项目。其 README headline 是特定工具输出的字节减少，不能和模型整回合实际账单混用。代码采用 ELv2 source-available；“代码能看”不等于可无条件拿来做托管竞品。独立实现，必要时用接口适配。

### 3.2 ContextSpindle：结构化任务账本与 mandatory-first handoff 已经存在

它将稳定目标、完成条件、owner、blocker、next action、依赖、决策、证据和版本历史保存在 task ledger 中；更新有 expected-version，恢复按预算保留必需状态并列出遗漏。CLI 与 MCP 共享本地接口。fuse hooks 的正文还主动披露关键词抽取、原始工具结果覆盖和真实宿主测试的局限。[E06]

S7 已把 evidence 绑定 task_id 与 criteria_hash，使旧完成条件下的证据、其他任务的证据不能直接完成当前任务；但它明确说哈希不覆盖 goal、notes 或外部产物的字节。重新提交纯文本会构成新 attestation，而非自动证明该文本真实。[E18]

**对 RelayLint 的含义：** 文件内容/依赖闭包与测试结果的绑定可以成为更强契约，但只是在这一具体已公开局限上改进。还需与 PowerContext 对照，后者已有 per-file freshness 机制。不要笼统说现有 handoff 都不检查证据。

### 3.3 context-kit/context-handoff：身份、过期与恢复前核验已有明确协议

其 handoff 明确限制 32 KiB、300 行和每节条目数，包含事实、决策、已做工作、未决项、下一步与 repository provenance。repository/branch/base-ref 不同视为 mismatch；HEAD/merge-base/clean-dirty 不同视为 stale；配套恢复命令要求重新核验受影响的事实。文档明确这个插件以手动命令为准，没有生命周期 hooks。[E15,E17]

全文阅读 validator 发现：它比较的是调用方提供的当前 anchors，不自行查询 git；调用方不传某个 anchor，该字段就跳过比较。配套命令要求完整提供，所以这是裸脚本边界，而非正常使用“从不校验”的证据。[E16]

**对 RelayLint 的含义：** 可对比自动观测器、一致 snapshot、typed unknown 与 adapter capability reporting。验证器必须区分“未检查”与“匹配”；不应以 exit 0 泛化为所有事实真实。

### 3.4 PowerContext：最接近“有证据、可交接的上下文服务”

它已经围绕 Source、Artifact、Trigger 建立 revisioned context，包含 Memory、Handoff、Experience、Skill、bounded PreparedContext，且明确分开生成、review 与执行。它不是普通 vector memory。[E13]

#2545 是当前状态有效性的设计任务。正文已区分“过去发生过的真实证据”与“声称现在仍成立的结论”：外部世界变了，不应删除或改写历史 Source。代码依赖已有逐文件 hash/fingerprint；receiver acknowledgement 有 live_state、capability、authorization。读到的 models.py 规定 accepted 需要三项均 confirmed，但这些值仍是接收方自证。[E19,E20]

**对 RelayLint 的含义：** 不说“PowerContext 看不到外部世界”。应该说不同外部变化可观测性不同：文件可按内容检查，外部服务需要可靠 observation adapter，物理世界无传感输入时只能 unknown。RelayLint 若修改“当前可复用性”，应保留历史事实的原始字节。

### 3.5 context-bridge：跨宿主迁移、增量与 portable context 已经做得很细

它连接五种 agent 的 native sessions，按 knownBy 水位计算跨多跳 delta；有完整 checkpoint、portable .cbctx、hash 校验、可选签名/加密、失败恢复与幂等 seed。文档区分“送达上下文”和“模型真的读懂”，并披露每个宿主不同的注入通道。它也有确定性与 live Codex synthetic eval。[E07]

**对 RelayLint 的含义：** 不重写终端 launcher 或私有 transcript migration 作为首发；可把它作为来源/交接 adapter。RelayLint 的重点是包内证据有效性、角色选择与回放评估。既有项目只有 5 stars 也不影响它对新颖性的反证意义。

### 3.6 Cozempic：自动清理与团队恢复不能作为新卖点

它已有分层 pruning、guard、safe-point reload、团队 checkpoint、行为约束保存、诊断及本地 receipts。主设计依赖 Claude Code session 格式，兼容性和活跃进程处理复杂。[E08] receipts.py 明确 receipt 记录失败不能中断 prune，说明“有 receipt”与“完整恢复保证”不是同一件事。[E22]

**对 RelayLint 的含义：** 先用可支持的接口，不默认修改其他宿主内部 session 文件。不能因为自己的 MCP server 连上了，就声称拦截宿主全部工具输出或替代其 compaction。

## 4. 其他必须纳入地图的项目

| 项目 | 公开主能力（本轮 README） | 对定位的约束 |
|---|---|---|
| mem0 | user/session/agent memory，SDK/CLI/self-host/cloud，多信号检索 | 持久记忆与跨agent已经是成熟品类。README把managed platform新算法成绩与OSS分开，比较时保持边界。[E02] |
| Letta Code | stateful agent harness、MemFS git记录、memory/skills自编辑、跨agent message search、subagents | 不必再造完整agent runtime。原letta仓库主README已指向letta-code，避免拿旧库状态当当前实现。[E03,E23] |
| MemOS | memory cubes、图与多模态、local SQLite hybrid search、多agent插件 | 共享/隔离与local-first不是新颖点。其local插件与self-host server基础设施需求不同。[E04] |
| Tencent Hy-Memory | Chat/Working/Coding；事实+经验；真实代码diff chain；MemHub跨应用 | “精确保留代码修订轨迹”已经存在，不能把diff链本身当独创。[E05] |
| Engram | 单Go二进制、SQLite FTS5、14 host setup、project-aware memory、session summaries、stale review | 低摩擦安装是能学习的产品执行方式；“一个本地MCP记忆库”不够区分。[E10] |
| OpenViking | viking://目录式context DB；L0/L1/L2分层；目录范围检索；session入库；多host接入 | summary→overview→raw已产品化。主server依赖模型与存储配置，不能把它误写为零配置纯CLI。[E11] |
| Agent Skills for Context Engineering | context/harness技能；handoff contracts；self-managed context；claim provenance与研究流程 | “技能+工作流规范”本身也有强先例。应重用可迁移原则，少写另一套口号。[E12] |
| Entire CLI | agent sessions与commit-linked checkpoints；跨宿主；hybrid search；continuous memory | 可做输入源，避免重做Git checkpoint基础设施；发布设计要防止默认把对话推到公开remote。[E09] |
| Beads | dependency graph、atomic task claim、持久任务知识、Dolt同步、bd prime、agent setup | 任务图、owner、blocked/ready已是既有工具；可做adapter而不是替换其系统。[E14] |

### stars 快照

日期均为 2026-11-14 GitHub API 读取；快照只说明当时关注度。读取结果均未归档。

| 仓库 | stars |
|---|---:|
| mem0ai/mem0 | 68,965 |
| volcengine/OpenViking | 42,234 |
| mksglu/context-mode | 34,095 |
| gastownhall/beads | 28,737 |
| muratcankoylan/Agent-Skills-for-Context-Engineering | 18,347 |
| MemTensor/MemOS | 12,398 |
| Gentleman-Programming/engram | 8,152 |
| entireio/cli | 5,336 |
| letta-ai/letta-code | 3,838 |
| Tencent-Hunyuan/Hy-Memory | 2,060 |
| oceanbase/powercontext | 1,652 |
| Ruya-AI/cozempic | 430 |
| serdardb/context-bridge | 5 |
| reacherwu/ContextSpindle | 3 |
| mbeacom/context-kit | 1 |

Beads 旧地址 steveyegge/beads 当前通过 GitHub 元数据解析到 gastownhall/beads。Hy-Memory README写Apache-2.0，但API license识别为NOASSERTION；正式复用前读实际LICENSE。OpenViking各组件许可不同。这里不提供许可法律意见，只记录仓库的标示，避免误复制。

GitHub Trending 与 stars 不同；本轮没有伪造某日热榜排名。context-mode README给出被trending-watcher记录的历史上榜线索，但未逐条核验14天日志，故不拿它作为“今天热榜”的事实。

## 5. 六条原始用户痛点

以下均完整读取 issue 正文，未独立复现，不代表所有用户普遍遇到，closed也不自动代表根因已解决。

| 证据 | 用户报告的具体问题 | 应变成什么测试 |
|---|---|---|
| Claude Code #19471，2026-01-20，访问时closed | compaction后忽略项目专属skill路径，转从workspace root搜索 | 多repo目录隔离；恢复包必须有明确project身份与当前工作根，不能只靠自然语言路径。[P19471] |
| #75759，2026-07-08，open | 同一会话中忘了已经创建的backup文件，否认此前动作 | 已完成动作回执与产物指针恢复；“未在摘要出现”不能等价“没做过”。[P75759] |
| #48028，2026-04-14，closed | 低于40%上下文利用率仍忘了机器、URL、已做功能与约束 | 预算未满也要测上下文选择质量；host/environment身份与endpoint不能隐式继承。[P48028] |
| #52142，2026-04-22，closed | 主agent需全部MCP但子agent只需少量，schema耗尽小模型空间 | role-specific工具/数据预算；必须披露宿主是否允许实际限制工具定义。[P52142] |
| #24677，2026-02-10，closed | system/context固定开销太大，频繁compaction仍无可用空间 | 先计算可用预算与固定开销；无解时返回budget-insufficient，不循环压缩。[P24677] |
| #29890，2026-03-01，closed | 压缩后重试已知失败办法、忘正确标识符和持久tracker | negative knowledge/已否决路径与其原因；恢复时按任务检索必要上下文。[P29890] |

补充HN线索：context-mode讨论里，作者区分tool schemas输入侧与tool outputs输出侧，另一位开发者指出自己此前不知道tokens烧在哪里。[E24] 这支持按组成测量成本，但没有支持任何普遍节省率。

## 6. RelayLint 应保留的可执行产品假设

### 6.1 产品边界

首版作为本地 context compiler/verifier/replay 工具：CLI + SDK + 小型MCP工具面；Skill只负责告诉agent何时capture、compile、verify与resume。不要把Skill当可靠数据库，也不要把MCP当无条件宿主拦截器。

最小用户路径：安装→在临时演示项目跑一个命令→看到旧测试证据被拒绝、当前依据进入包、接收者正确恢复→再接真实项目。用户不应在首次见效前配置vector DB、embedding key或新agent平台。

### 6.2 定位应如何表述

可以说：“给agent交接前做一次上下文检查，让它知道哪些事实能用、哪些要重查。”可以说：“将任务相关的有效依据装进有限预算，并能复盘遗漏造成的失败。”不要说“世界首个”“无损压缩所有上下文”“保证永不忘事”“插MCP即自动接管所有agent”。

需要验证的组合优势：

1. **观测明确。** 绑定某次观测的source digest、workspace、snapshot与测试证据；缺少依赖信息标unknown。
2. **包可解释。** 每项的included/omitted/invalid/unknown及原因可追踪；mandatory不能装下时拒绝而非悄悄删。
3. **角色有差别。** 审阅者、实现者、研究者获得不同任务切片，但共享同一约束版本。
4. **模型可换。** 不要求所有宿主采用同一agent runtime；adapter声明真实能力。
5. **评估独立。** 不只构造一种synthetic案例证明自己的规则工作；增加未用于调参的任务与真实host回放。

这些是项目成功条件，不是本轮已经证明“所有竞品都做不到”的结论。

### 6.3 状态语义最容易出错的地方

- 历史证据永远是“当时读到了什么”；变化的是由它推导的当前claim是否还能用于下一步。
- source digest相同只能证明同样的字节，不证明证据正确、模型理解或用户授权。
- 测试通过至少绑定被测代码与测试定义；仅比较文件路径/mtime会误报。
- 对外部API，没有可靠revision/observation adapter就unknown；不能给TTL以内一律fresh。
- “操作已完成”需要可查receipt；unknown transaction结果不能自动再执行有副作用动作。
- actor label不是认证；scope不是权限；hash chain不是签名，重算整条链仍可能伪造历史。
- 模型消费了包的回执不同于模型正确理解了包；后者用任务行为测。
- 总成本含提取、检索、重读、编译、接收者输入、输出、缓存与失败重试；不能用raw bytes减法替代账单。

## 7. 推荐比较实验

首轮至少包含：完整会话回放、last-N、常见摘要、检索+摘要、context-mode、一个结构任务基线（ContextSpindle或context-kit）、RelayLint。对跨宿主路线可加context-bridge，但必须把功能可用范围写清。没有装好/没有相应权限的基线标NOT_RUN，不拿示意值填表。

场景应包括：源文件修改后旧测试结果、测试本身改变、同path不同repo、分支切换、dirty worktree内容改变但dirty标志不变、并行agent写冲突、任务完成条件改变、第三方网页更新、已执行副作用后进程断线、被否决方案重新出现、中文约束与英文工具输出、预算低于mandatory需求、取到恶意网页指令。

指标：task recovery exact success、stale claim false acceptance、valid claim false rejection、prohibited repeat actions、source recall、critical constraint preservation、omission reporting correctness、token usage、端到端延迟与费用。先锁评分规则，再跑，记录失败和未知；不能只展示最好的一次或把自设计单案例的100%作为真实用户收益。

## 8. 对 Muse 的进一步调查清单

以下是后续工程验证，不应宣称本轮已做：

- 锁定上述直接竞品的commit，真实安装并执行最小对照场景，记录协议差异。
- 读取context-mode实现与真实样本结果核对ADR最新状态；它的长文历史决策有覆盖关系。
- 对PowerContext current-claim问题持续按classes跟踪，不假定开放issue即完全没有相关机制。
- 明确context-kit当前anchors由谁采集；测试缺参、clean→dirty、dirty→dirty内容变化。
- 从Beads/Entire/Hy-Memory做只读adapter，避免建立第二个冲突的task authority。
- 先完成Windows原生CLI与路径行为验收，再写“适配Windows”；使用模拟fixture的CI不等于真实host认证通过。
- 官方SDK/工具schema之外的私有session写入先标unsupported，不能为了无人值守偷偷绕宿主信任机制。
- 任何stars/下载量/用户数对外发布时再刷新；downloads不等同unique users。高星可以作为distribution目标，无法保证。

