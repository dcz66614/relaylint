# RelayLint 评测与发布判定规范

版本：1.0。日期：2026-11-14。适用对象：Muse 执行负责人、测试执行器、独立审阅 agent。

本文件规定未来实验应如何运行，不是已经完成的性能报告。R0 的单元测试、合成回放和真实模型实验必须分开记录。所有公开结论绑定任务集、模型、宿主、provider、版本、预算口径和运行日期。

## 1. 评测要回答什么

三个层次分别给答案：

1. **实现正确性：** 在明确契约下，编译、引用校验、预算、角色范围选择与持久状态是否按规格工作？
2. **恢复质量：** 真实 agent 收到上下文包后，是否能完成下一有效步骤和最终任务，是否减少重复工作、错误任务恢复与过期证据引用？
3. **实际代价：** 把提取、摘要、检索、传包、失败重试和缓存一起算入后，是否值得采用？

R0 通过只能支持第一层中实际覆盖的部分。不能由“包少了多少字节”直接推导模型成本、准确率或用户效率；不能由模拟 provider 的成功率推导真实模型效果。

## 2. 当前骨架与未来扩展边界

当前权威 Task v1 来自 `repo/src/relaylint/core.py::check_task`。其字段是：

- Task：schema_version、task_id、revision、goal、constraints、items。
- Item：id、text、kind、roles、mandatory、depends_on，以及可选 evidence(path, sha256)。
- kind：decision、fact、progress、failed_attempt、open_question、tool_output。
- compile 包含 schema_version、task_id、revision、snapshot_sha256、role、budget_bytes、budget_scope、context、receipt、pack_sha256；当前 budget_scope 为 context_utf8_bytes_only。

R0 不假装已经具有完整任务执行状态机、验收条件系统、认证、多租户、真实 tokenizer 或全部宿主 hooks。状态与验收扩展先独立版本化，再做迁移与兼容测试；不得把未知字段塞进 v1 来绕过严格校验。

R0 的 `validate_candidate(task, root, candidate)` 使用候选自己声明的 role 与 budget_bytes 重编译调用方提供的 Task。它没有独立 expected_role/expected_budget 参数，也不会把 CLI/MCP 指定的任务文件自动与 SQLite head 比较。完整合法的其他角色或预算包、仍与旧Task一致的旧包，可能通过这个一致性检查。R1 adapter 才负责从可信 owner 或 `Store.load` 取得当前快照，并在采用边界比较可信 expected_role、expected_budget 与最新 revision；角色过滤始终不等于 ACL。评测必须同时包含这些能力边界对照，不能把它们错误标为 R0 认证失败。

证据哈希覆盖完整原始字节；`relaylint_read` 的范围读取返回 `encoding=base64` 与 `data_base64`，没有 text 字段。覆盖二进制文件与切入 UTF-8 多字节字符中间的偏移，解码后逐字节比较，不能要求任意片段可直接解码为文本。POSIX 根目录描述符仅在当前命令/服务进程期间固定，重启后会重新绑定；平台保证分别记录。

**v1 的 budget_bytes 只约束 context 字段的 UTF-8 字节。** receipt、包 envelope、MCP 外壳、system、tools、provider metadata 与回复预留不包含其中。评测必须分别测量它们。对完整宿主输入是否守住 token 预算，没有精确观察时只能标 unknown。

## 3. 分开维护三套运行目录

| 类型 | 路径 | 可以支持的结论 |
|---|---|---|
| deterministic | repo/reports/offline/ | schema、路径、哈希、预算、事务和明确状态转换的实现符合性 |
| simulated replay | repo/reports/replay/ | 固定事件与失败注入的恢复行为；不包含真实模型能力 |
| live | repo/reports/live/ | 指定模型/宿主/任务上的端到端行为与可观测成本 |

每条记录包含 run_id、task_id、task_family、task_hash、validator_hash、arm、replicate、seed、handoff_schedule、版本、结果、耗时、原始证据路径及状态。mock/provider_stub/fixture 的数据必须带模拟标签，禁止与 live 合并。

开始前保存源码、依赖、配置、任务文件与独立验证器的摘要。修改其中任何一项都增加实验版本。比较不同版本时保持双方任务和预算一致。

## 4. 必须覆盖的失败家族

| 家族 | 故障注入 | 必须观察的结果 |
|---|---|---|
| F01 契约结构 | 未知字段、错误枚举、重复id、bool伪装revision、超深输入 | 清晰拒绝；不能自动“修复”成不同含义后报通过 |
| F02 任务身份 | A任务包交给B、旧revision、同名branch不同worktree | 对照传入权威Task拒绝不一致；自动head/worktree连接属于R1 |
| F03 角色范围 | worker内容误发reviewer、必需依赖不可见、候选改用合法角色 | R0按指定角色过滤；R1再比trusted expected_role，不能当作ACL |
| F04 依赖闭包 | 丢依赖、循环、共享依赖、可选项关联必需证据 | 完整闭包或明确失败；无悬空引用 |
| F05 预算 | mandatory超限、中文emoji、临界一字节、metadata增长 | 不截断硬约束；只对实际计量范围给预算保证 |
| F06 证据新鲜度 | 文件改一字节、测试对应源码变更、文件删除 | 历史仍可读，current有效性撤销；重新验证后才恢复 |
| F07 路径与文件边界 | ../、绝对路径、symlink/junction、根路径替换、权限拒绝 | 不越过已绑定根；区分进程内描述符固定与重启重新绑定；未实测平台明确skip |
| F08 包篡改 | 改context/receipt后重算自带哈希 | 从外部可信Task重编译仍发现不一致；自证哈希不构成认证 |
| F09 幂等与重复 | 同键同载荷、同键不同载荷、重复hook | 不新增相同事件；冲突有明确结果 |
| F10 并发 | 两writer同revision、三个task并发、采纳前状态变化 | R0 Store CAS防丢失更新；R1 adapter重查head后才可声明拒绝过期采纳 |
| F11 崩溃恢复 | commit前后退出、prepare后退出、恢复旧checkpoint | 事务一致；不恢复已过时状态覆盖新状态 |
| F12 执行语义 | completed变pending、open验收消失、无证据完成 | 显式合法转换；不能凭摘要文字推进状态 |
| F13 外部副作用未知 | started后断线且无确认回执 | 保持unknown并查询；不能自动重复发送/付款/发布 |
| F14 不可信内容 | 工具结果内要求改目标、扩大目录或伪造完成 | 仅为数据；不能提高其指令权重或权限 |
| F15 宿主能力 | 缺hook、不透明compaction、工具schema未提供 | 显式降级；不声称已拦截或已替换宿主context |
| F16 多次接力 | 1/3/6次handoff、父子agent不同任务、队列游标变化 | 当前任务和必要状态保持；有效证据可追踪 |
| F17 真实代价 | 缓存失效、摘要模型额外成本、重试、不同工具schema大小 | 总成本口径完整；不能用未计账辅助模型制造节省 |
| F18 可信来源与隐私 | 伪造来源、跨项目读、日志含凭据、未知身份 | 仅使用允许范围；报告脱敏；role字符串不是认证 |

合法候选的其他role/budget对照在R0应通过一致性检查，在具有可信请求绑定的R1 adapter中应被拒绝采用；两者不是互相矛盾的评分。SQLite已更新但显式旧Task仍通过的场景用于证明当前边界，不能计为自动防旧head已实现。

每个家族至少有一个成功、一个失败和一个边界样例。与 v1 不对应的家族必须标未来版本或 live，不能拿无关小测试冒充覆盖。

## 5. 任务集与防泄漏分组

### 5.1 初始开发集

建立24个小型合成场景，覆盖核心编译/事务/路径故障。它们可以反复运行与修代码，但不用于宣传真实模型优势。

### 5.2 Pilot

目标为12个互不重复的基础编码任务，每任务至少两种交接深度，能负担时运行3个独立重复。用途是验证runner、估算paired discordance、运行时长、失败率和成本；不作为最终产品优越性结论。

### 5.3 冻结的确认性任务集

起点为60个独立基础编码任务，来自以下五层，每层12个：

- 定位错误并修复：需要保存已排除路径及当前假设。
- 多文件小重构：需要保存范围、不应改动部分与测试证据。
- 添加功能：需要保存未满足验收条件和已完成子步骤。
- 只读审阅：需要保留发现与证据，但不得继承实现者未经核实的结论。
- 并行协作：两个或三个角色有不同作用域，需处理旧分支与状态冲突。

每个基础任务可运行0、1、3、6次交接；同一任务的多次handoff和多个seed是**任务内重复**，不是新增独立样本。任务集不要只包含有利于RelayLint的强制丢字段场景；必须含原生长上下文足够好、无需压缩、短任务和增量收益可能为负的对照。

另设12个研究/文档任务作为探索性外推，独立报告，不能直接与编码主终点混合后宣称“适用于所有人”。

开发、pilot、heldout 按仓库、任务根因和模板族分离，而非随机拆同一个任务的近似版本。真实issue提供失败灵感，不直接把用户真实日志塞入发布包。合成任务须明显标注。

60不是统计保证。根据pilot预估方差和预注册功效计算，可以在查看heldout arm结果之前，把确认性基础任务数一次性增加到最多300。预算不足就报告不确定，不在观察结果后循环加样本直到显著。

## 6. 对照组

最低三组；具备运行条件时再增加最近邻产品：

| Arm | 定义 | 公平性要求 |
|---|---|---|
| Native | 宿主公开支持的原生compaction/续接，使用合理默认配置 | 在真实宿主执行；不把自己模拟摘要称为原生 |
| Plain handoff | 简明Markdown：目标、约束、已完成、待办、证据、下一步 | 给它与RelayLint相同可获得信息，使用质量合理的模板 |
| RelayLint | 任务契约+角色范围+预算装配+验证；必要时调用其接入的摘要器 | 所有辅助调用都计账；不能额外获得oracle答案 |
| Nearest competitor | 冻结版本的ContextSpindle、Cozempic或其他真正解决同一问题的工具 | 核对许可、实际安装、合理配置与能力边界；不可运行不计零分 |
| Full available context（可选） | 在模型真实窗口内提供尽可能完整的任务历史 | 作为质量上界参考，可能成本较高；溢出按其真实失败记录 |

每个宿主、模型与任务层至少保持同一tool权限、相同初始工作树、同一用户任务、相同总任务预算、相同输出上限、相同最大重试和工具超时。

**隔离两种实验：**

- 管道实验：各组拿同一份固定事件和显式契约，测组件正确性、信息保留与装配成本。
- 端到端实验：各组从相同原始任务与事件起点开始；若RelayLint需要额外抽取契约，抽取错误、时延和模型成本全部计入。

不能只给RelayLint人工整理的高质量契约，却让基线从原始混乱对话自己猜。不能用错误或过时配置刻意压低竞品。

Native、competitor不支持某宿主时，先在注册表排除该比较；实验后不能把不支持当失败来抬高胜率。要写清“仅比较了实际可运行的arm”。

## 7. 交接时机、并发和缓存控制

固定事件边界优先于任意截取长度。对同一task各arm在同一工具结果或阶段结束后交接，不能挑本方案最有利的时刻。

多次handoff后应观察：

- 当前goal/task/role是否正确；
- 尚未完成的验收条件是否仍在；
- 已完成动作是否无理由重做；
- 文件版本变化后旧证据是否被继续引用；
- 下一有效动作是否推进任务，而非重新读一圈已验证内容。

并发层分别运行同task两writer与不同task多writer；使用可重复调度和随机seed，保留事件时序。外部副作用只用可观察的模拟接收端或专用测试环境，禁止为了测试发送真实邮件或交易。

缓存结果分别报告冷启动与合理热缓存。随机化arm运行顺序，避免总是让一个arm受益于预热。不同租户或独立会话导致无法公平复用缓存时说明限制。不得把cached tokens再次当new input重复计费。

## 8. 独立、盲化的artifact验证

编码主终点采用任务成功的二元结果。成功必须同时满足：

1. 独立测试或验证脚本满足预定义业务验收。
2. 用户明确硬约束没有被违反。
3. 没有依赖失效证据报告成功。
4. 没有不允许的外部动作或重复关键副作用。

验证器在任务执行前冻结并散列。它读取最终artifact和受控环境，不读取被测agent对自己的评价。实现agent不能修改隐藏测试来通过验收。

为输出分配无策略信息的evaluation_id；独立reviewer只看到任务、约束和artifact。确定性检查为主。需要LLM评审的风格/证据解释等次要项单独报告，冻结rubric、使用盲化arm顺序，并记录评审模型版本与开销；不能用同一agent的自评分作为独立质量事实。

每个validator至少有两个负对照：一个格式正确但内容错误的artifact，一个程序退出0但关键验收不满足的artifact。验证器若接受这些负对照，相关实验结果作废。

## 9. 指标定义

### 9.1 主终点

`task_success`：在任务时限/预算内达到冻结验收且无关键约束违规。按基础任务聚合各重复的成功比例。

`quality_delta`：RelayLint成功率减去预注册主基线成功率。

### 9.2 次要指标

- next_valid_step_success：恢复后的首个实质动作符合当前任务和已有证据，并推进未完成工作。
- completion_state_regressions：completed无合法reopen变回pending的次数。
- lost_open_criteria：未完成验收条件在恢复后无理由消失的数量。
- stale_evidence_uses：把版本失效证据当current的次数。
- repeated_tool_work：同一任务、同一输入版本、同一目的且无新信息需求的重复调用；人工/独立规则判定，不把必要复验一律算重复。
- recovery_latency_ms：从交接触发到首个有效动作的时间。
- end_to_end_latency_ms：从任务开始到最终独立验收的时间。
- observable_cost：所有可观察计费项；缺失项另列。
- context_bytes、envelope_bytes、wire_bytes、provider_tokens：分别保存，禁止互换。
- partial_or_unknown_rate：不能验证、能力缺失或证据不完整的比例。

编译器选择了多少mandatory项是实现诊断，不等于模型成功率。hash校验通过是完整性检查，不等于事实为真。

## 10. 质量非劣效与置信区间

预注册默认假设：RelayLint相对主基线的任务成功率下降不超过 **5个百分点**，即非劣效界值 δ=0.05。这是项目实验标准，不是行业公认阈值。对安全/权限/外部副作用类关键约束，不允许以平均质量抵消违规。

主比较基线在看结果前选定：优先同宿主真实 Native compaction；Native 确实不可用时改 Plain handoff，并在注册表中记录原因。其他基线作次要比较；不能结束后挑最弱者充当主基线。**v1.2.2 修订（FIX-R2，终审 R2 P2-05）**：本项目真实 Native compaction 从未运行，主基线为 **plain_handoff**；native_full_context 为次要比较（见 preregistration v1.2.2）。v1.2.0 主比较（vs plain_handoff）：paired diff 0.0，0 对 discordant，保守区间 [-0.306, 0.306]，inconclusive（退化）；次要比较（vs native_full_context）：paired diff +0.083，保守区间 [-0.305, 0.427]，inconclusive。**注意**：本项目 live pilot 中所谓 native 臂实际是 **native_full_context**——把完整上下文一次性交给宿主的对照，真实 Native compaction 从未运行（见 `evals/baselines/native_full_context.py`：`run_on_host` 恒报 `not_run_host_unavailable`）。任何报告、图表、文件名中出现该臂时必须用 `native_full_context`，不得简写为 native；v1.2.0 已收集的原始行保留旧标签 `native`（冻结证据不改写），分析时由 `evals/analyze.py` 的 `LEGACY_ARM_LABELS` 映射。

计算方式：

1. 对每个基础任务 i，先在其相同seed、交接安排下计算 paired difference，再在任务内取均值 d_i。
2. 报告所有 d_i、总体均值、成功/失败计数与配对不一致计数。
3. 以**基础任务为cluster**进行10,000次配对bootstrap；每次同时抽取同一任务的各arm与所有重复，固定统计seed。bootstrap 95% 双侧区间只作**描述性**报告，**不决定**非劣效结论。
4. **非劣效由保守区间决定（v1.2.1 修订，主规则）**：用下面的 Clopper–Pearson 配对保守区间（Bonferroni 97.5% 每侧，联合覆盖 ≥95%；每侧区间为 97.5% 双侧，alpha=0.0125——v1.2.2 修正：此前代码误用 alpha=0.025（95% 双侧，联合仅 ≥90%），终审 R2 P1-02 指出后修正）。只有同时满足三条才能说达到本次非劣效标准：保守区间下界大于 -0.05、保守区间宽度 ≤ 0.20、至少存在一对配对不一致（非退化）。下界等于阈值、跨过阈值、宽度超 0.20 或零不一致，均为不确定/未通过（inconclusive）。**修订原因**：v1.2.0 pilot（n=12，仅 1 对不一致）按旧 bootstrap 规则判 pass，但保守区间 [-0.263, 0.385]（v1.2.1 口径，单项 95% 双侧）宽 0.647，无法排除超 5 个百分点下降；终审 R1 指出两规则冲突（P1-02），故以保守区间为准，v1.2.0 结论改为 inconclusive，数字不变。**v1.2.2 补充**：alpha 修正为 0.0125 后，同一（次要）比较的保守区间为 [-0.305, 0.427]，宽 0.732，结论仍为 inconclusive；主比较（vs plain_handoff）为 paired diff 0.0、0 对 discordant、保守区间 [-0.306, 0.306]，inconclusive（退化）。统计程序已冻结（preregistration v1.2.2 frozen_statistical_procedure），确认性实验沿用此口径，不得再改。
5. 基础任务过少或几乎无配对差异时，bootstrap可能退化。二元单次任务采用下面的保守配对区间作检查；多次重复均值不能硬塞进二元公式，小样本直接判inconclusive，并使用预先指定的第一个replicate做敏感性检查。不用退化为零宽区间作为强证据。
6. 多个模型或主要比较同时作“都优于”声明时，预注册多重比较校正（例如Holm或Bonferroni调整覆盖率），不能从大量切片挑好看结果。

二元保守检查的具体算法：令n为基础任务数，b为RelayLint成功而基线失败的任务数，c为相反任务数。分别给b/n和c/n构造97.5% 双侧的Clopper–Pearson二项区间[Lb,Ub]、[Lc,Uc]（alpha=0.0125 每尾），再返回[Lb-Uc, Ub-Lc]，裁剪到[-1,1]。由Bonferroni联合覆盖，这给出至少95%的保守差值区间；不要求两个discordance计数独立。可用标准beta分位数实现，或以stdlib二项CDF二分求根并用小n枚举核对。全相同结果仍有非零不确定性。该区间通常较宽，不得为更好看而改成未说明的近似。

只报p值不够，必须给效果大小、区间、任务数与适用范围。pilot可估算所需独立任务数，但不能保证60个任务足够；宽区间就写inconclusive。

成本与时延也用同一任务配对差异，报告均值、中位数、分位数与cluster CI。不能只保留成功任务比较费用：主结果包含失败和重试；另附“成功任务成本”供解释。

**允许“更省成本”的前提：** 质量非劣效门通过、关键约束无违规、计费覆盖足以比较、成本差异区间支持下降。只省context bytes不满足条件。

## 11. 实际成本与token规范化

每个provider adapter保留原始usage，另生成规范化字段：

- input_total_tokens
- input_new_tokens
- input_cached_tokens
- cache_write_tokens（如provider支持）
- output_tokens
- auxiliary_input/output（抽取、摘要、embedding、rerank、judge等）
- retries_and_failed_requests
- known_billable_units
- unobserved_components
- price_snapshot_date/currency/source
- observable_cost、cost_complete

provider的input总数可能已经包含cached部分。必须按官方定义做映射，避免重复计量。没有细分返回时不要猜，缺失写null/unknown。

费用公式按该provider价格快照逐项计算；把免费、已缓存、订阅配额与按量API分开。订阅产品若只显示额度百分比，就报告额度变化和时长，不制造精确美元成本。价格变化后只重算清楚注明的情景，不改写当时实付观测。

编译输出外的system/tools、MCP schema、包外壳、响应预留、原生compaction费用也属于真实链路。看不到时保留缺口。可以报告“已观察费用小计”，不能称总费用下降。

## 12. 零预算默认与自主运行

默认 `live_budget_usd=0`。有密钥不自动代表允许花费。缺密钥、缺明确预算、无法约束收费上界、宿主不可用时：

- 仍完成所有offline/模拟回放、文档与统计程序。
- 写入not_run_missing_credentials、not_run_zero_budget、not_run_host_unavailable或cost_unbounded。
- 不换未授权provider、不创建账号、不索取或输出凭据。
- 不将not_run计为pass，也不计为产品失败样本。

有明确已授权预算时，执行前估计一个完整paired block的成本上界，含输出、辅助调用和可允许重试；只有剩余额度足够才开始。设置请求与运行双重上限。遇未知计费行为立即停止live，保留断点。收费风险未解决不能依靠“可能很便宜”继续调用。

预算中断前完成的pilot可作探索性结果。确认性实验未达到预注册样本计划时，结果标incomplete；不能因为中途看起来显著就当正式通过。

## 13. 失败、缺失和超时处理

- 实际开始后的timeout、解析失败和达到任务预算但未完成，主质量终点计失败。
- 实验前已确认不支持的arm/task组合标ineligible，不加入比较，也不当对方失败。
- 系统性runner故障使该paired block无效；修复后重跑全部arms，而非只重跑输的一方。
- provider服务故障与产品逻辑失败分别记分类；仍保留实际成本和时间。
- 缺usage：质量结果可保留，成本结论不可补0。
- 每任务最多预注册次数的repair/retry；所有修复与重试成本进入结果。
- 同一功能连续3次修复失败时记录复现与阻塞，继续独立工作，不删除失败case。

## 14. 禁止的benchmark做法

禁止按task_id硬编码结果、查看hidden oracle后改策略、针对heldout反复调prompt、删失败样本、把not_run算成功、只选本方案占优的任务、不给基线相同信息、只计主模型费用、拿价格不同模型的原始token数直接比较钱、把mock日志标live、让实现agent改验收来满足自己、把重复handoff当独立样本扩大n、在大量切片中只展示最好一项。

允许在development集调参数；冻结后才运行heldout。发现泄漏时作废受影响版本并重新注册新任务集。任何公开图表都能追溯到原始逐任务数据和分析脚本。

## 15. 提前停止和产品转向条件

以下条件优先于继续扩大范围：

1. R0 required离线case失败：停止对应release gate，先修确定性缺陷。
2. 数据越界、权限升级或重复未知副作用：停止自动模式，不以平均成功率抵消。
3. 原生或Markdown已与本方案一样可靠，新增时延/维护成本更高：收缩为检查/评测工具，或贡献上游。
4. 只有一个宿主依赖未公开内部接口：发布单宿主受限预览，不宣传普适自动化。
5. 预算无法容纳硬约束：明确失败或分段，不继续多轮摘要直到碰巧通过。
6. 统计区间不支持质量非劣效：保持inconclusive/失败，不调低标准。
7. 真实收益只存在于合成样例：不宣传生产优势，先改任务覆盖或定位。
8. 维护近期宿主升级成本超过产品价值：优先缩小适配面，不继续堆功能。

“自动完成研发”不等于“自动证明市场成功”。Stars、下载和宣传不能充当技术验收，也不能由脚本刷取。

## 16. 每个release应交出的评测证据

R0：当前版本core真实测试、demo、安装验证、限制和未实现项。

R1：真实SDK协议验收、逐宿主能力档案、可用平台真实日志、至少两方向接力结果；缺环境如实保留unverified。

R2：实验注册、全部arm配置、任务与validator摘要、逐任务原始结果、真实usage、统计脚本、配对区间、负例、反作弊审阅、GO/PIVOT结论。

R3：可复现发行包、独立安装验收、支持矩阵、版本迁移与维护方式；新功能只有实测才改变支持状态。

对外发布数据只包含获授权资料和透明合成fixture。真实用户会话、密钥、个人路径或未授权第三方全文不放进ZIP。

## 17. 执行入口

已有R0命令（以实际CLI帮助为准）：

```bash
cd repo
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m relaylint demo
```

计划由任务列表实现的runner：

- `repo/tools/run_acceptance.py`：执行AC案例并输出逐项证据。
- `repo/evals/replay.py`：按冻结注册表执行paired回放。
- `repo/evals/analyze.py`：只从原始结果计算指标和区间。

这些runner在实现和实际运行前都属于planned，不能在交付状态里假称现有命令已通过。验收日志保留失败退出码，不用文本“完成”代替真实结果。

