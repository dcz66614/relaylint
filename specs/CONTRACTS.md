# RelayLint 数据与接口合同

## 1 版本权威与边界

R0 的实际 JSON Schema 位于 `repo/docs/task.schema.json`，运行时以 `repo/src/relaylint/core.py` 的校验器和同版本测试为准。下面说明字段含义；R1 扩展必须使用独立版本与迁移，不能向严格 v1 对象偷偷添加字段。

R0 是单机、单个可信宿主调用的参考内核。任务文件由调用方提供；顶层 constraints 与候选 items 分离，是来源边界设计，不是签名认证。roles 控制编译切片，不能代替操作系统权限或远程多租户 ACL。

## 2 Task v1

| 字段 | 类型与语义 |
| --- | --- |
| schema_version | 整数 1；不接受未知版本 |
| task_id | 非空稳定任务标识；不能靠同一句目标判断任务相同 |
| revision | 从 1 开始的递增整数；存储追加时与 expected_revision 比较 |
| goal | 明确的最终结果；原始目标可用完整外部来源另存 |
| constraints | owner 提供的字符串列表；作为固定必需区保留 |
| items | ContextItem 列表；ID 唯一，依赖必须存在且无环 |

JSON 反序列化应拒绝重复键、NaN、Infinity 与无效类型；字符串、数量、嵌套与大小限制和实现保持一致。true/false 不得因 Python 的类型关系误当整数版本或预算。

## 3 ContextItem v1

| 字段 | 类型与语义 |
| --- | --- |
| id | 在 Task 内唯一的稳定标识 |
| text | 候选上下文正文，作为数据呈现 |
| kind | decision、fact、progress、failed_attempt、open_question、tool_output 之一 |
| roles | 接收方角色列表；`*` 表示此任务内所有角色可见 |
| mandatory | 对可见角色是否必须保留；不能用于绕过角色范围 |
| depends_on | 依赖 item ID 列表；编译时作为传递闭包处理 |
| evidence | 可选 EvidenceRef；无证据仍是候选数据，不自动取得真实性 |

items 中没有 policy 或 constraint 类型。检索结果不得被写入 owner constraints。R0 无法识别调用方是否本身伪造 owner；生产版必须由可信 adapter 负责授权和分离写通道。

mandatory 指向隐藏角色依赖时不能将隐藏正文强行加入。应返回 blocked dependency 或角色不可用，并在面向接收者的错误中不暴露私有正文。角色字符串本身必须来自 host policy，不能让不可信工具输入自由请求管理员角色。

## 4 EvidenceRef v1

EvidenceRef 包含相对 `path` 与 64 位十六进制 `sha256`。路径只在启动时确定的项目 root 下解析。读到的完整文件字节用于校验，返回给模型时另外限制范围和大小。

`relaylint_read` 对范围读取返回 base64 原始字节和编码标记；不能默认把任意字节偏移切片解释成完整 UTF-8 字符串。证据可以是二进制，但 R0 只证明当前字节与引用哈希相同，不解析其语义。POSIX 服务生命周期固定根目录描述符；重启服务需重新建立工作区边界，Windows 不具备同样的描述符链保证。

哈希匹配结果使用 `hash_match`，不使用无范围的 `verified=true`。哈希匹配不等于内容真实、测试通过、引用支持结论或请求获得授权。无 evidence 的条目保留 `unverified`；它可作为假设，但不能伪装成已检查事实。

路径不存在、文件不可读、内容变化或 symlink 不被允许时返回错误状态，不更新记录中的旧哈希来强行通过。历史证据不可变；重新观测生成新记录与新 revision。

## 5 编译请求与返回

目标调用是 compile_context(task, workspace_root, role, budget_bytes)。此函数在内存中工作，不执行模型、不改原始文件、不启动外部命令。它只输出为该角色可见的内容。

成功 pack 包含可用于下一 agent 的 context 和检查元数据。元数据应绑定 task_id、revision、任务 canonical digest、role、budget 单位与使用量；提供 included、omitted 与证据状态。准确键名以实际代码为准，新增字段同步版本。

v1 的 `budget_bytes` 只约束最终 context 字符串的 UTF-8 编码长度。receipt、JSON envelope、MCP tool schema、宿主 prompt 和回复预算不在内。生产 adapter 必须再计量完整投递负载。不能向用户宣称 v1 守住了完整模型上下文上限。

失败不输出“可以继续”的成功回执。优先区分 malformed input、dependency conflict、evidence invalid 与 insufficient budget；错误输出不能原样回显秘密或过长恶意输入。

## 6 候选包验证

当前函数为 `validate_candidate(task, root, candidate)`。它从候选的 role 与 budget_bytes 重新编译权威 Task，重新检查证据，再比较完整 pack；不信任候选内部自己填的摘要哈希。调用宿主还必须独立检查候选 role 与预算是否符合本次请求，因为 v1 没有独立的 expected_role 或 expected_budget 参数。

修改正文后同时重算 pack 自带哈希仍应被拒绝；只改候选 role 而不生成对应内容，也应被拒绝。若调用方传入的 Task 的 revision、goal、constraints 或相关文件内容已变化，旧包不能继续通过。一个为其他角色完整重编译的合格包仍可能通过该函数，因此角色授权必须由宿主检查。权威 Task 自身若来自攻击者，本层不提供真实性保证。

CLI 与 MCP 读取指定的任务文件，不自动把它与 SQLite 的最新 head 比较。若调用方传入了合法但过时的任务文件，本层不能凭空知道有更新版本。R1 adapter 需要从可信 owner 或 `Store.load` 获取当前快照，并在采用前检查最新版本；不能把当前 R0 宣传为自动完成这一连接。

“检查通过”仅表示在本次可观察输入和检查范围内一致，不表示下一动作已经成功，也不允许据此修改外部系统。

## 7 Ledger 接口

Store.append(task, expected_revision, idempotency_key) 是参考内核的持久追加入口。首次提交 task.revision=1，expected_revision=0；之后新 task.revision 必须等于 expected_revision+1，并与数据库当前版本一致。

同一 task_id 与幂等键、相同 canonical payload 的重试返回原结果，不新增事件。相同幂等键但不同 payload 返回冲突。事件写入与当前版本更新必须同事务成功或同事务回滚。SQLite 重开后能读取相同状态，不能只在进程内缓存测试。

canonical JSON 固定键顺序、UTF-8 编码和分隔符，拒绝非有限数字。hash chain 若未来加入，只能用于一致性检查；未签名的整条链可以被有写权限者重建，不能宣传防伪证明。

## 8 R1 独立状态契约

以下是后续版本设计，不能塞进 Task v1 后还声称兼容。

TaskState 包括 acceptance_criteria、state、owner、current_step、next_actions、open_questions、superseded_claims 与 effects。完成条件每项有稳定 criterion_id，变更产生 criteria_revision。完成需要绑定当前条件和对应依赖的验证记录。

VerificationRecord 包含 record_id、task_id、criterion_id、criteria_revision、command_args、working_directory、exit_code、assertion_result、dependency_hashes、test_definition_hash、environment_digest、observed_at、scope_status。command_args 以数组记录，不拼接为可执行字符串；来源中的命令不得自动执行。

EffectRecord 状态为 planned、started、confirmed、unknown、reconciled。confirmed 必须有可检索的提供方回执；unknown 不是失败，不能默认重跑。只有明确配置为可重入且有 provider 幂等支持的动作才能自动重试。

WorkspaceIdentity 由可信 adapter 采集：仓库身份、worktree 标识、base revision、相关 dirty 文件内容 digest。用户名和绝对本机路径不进入默认公开导出。branch 名和 dirty 布尔值单独不足以识别当前内容。

## 9 宿主能力合同

每个 adapter 返回 capabilities：can_read_transcript、can_capture_tool_result、can_inject_context、can_replace_context、can_observe_usage、can_enforce_gate、can_control_tools 和限制说明。每项为 supported、unsupported 或 unknown，并绑定宿主版本与实测证据。

工具级 MCP 的默认能力只是处理传给它的 Task 和 evidence；不能推导出能读取所有对话。hooks 失败时宿主可能 fail-open，必须实测；不能因 RelayLint 返回 blocked 就宣称宿主一定不继续。

## 10 预算与费用合同

BudgetReport 分开记录 context_payload_bytes、wire_bytes、measured_input_tokens、estimated_input_tokens、tokenizer_id、host_overhead_known、output_reserve。不可观测字段用 null，不写 0。字节和 token 的节省率分别计算，不互换。

UsageReport 的 new_input、cache_read、cache_write、output、compaction、judge、retry、embedding 分项由 provider 返回或明确标估算；价格采用任务执行时保存的 price_snapshot。单任务费用是全流程之和。自部署 GPU 成本模型另列假设，不能与 API 发票数字合并。

## 11 Skill 与 MCP 交付合同

Skill 是何时调用检查的操作指南，不实现数据库或上下文访问控制。`repo/integrations/SKILL_SPEC.md` 为待实现技能的规格，未安装为当前个人技能。最终实现必须与 CLI 版本配套，只在触发场景加载详细参考，不能把整个项目书常驻给每个 agent。

MCP 用官方 SDK 协商协议，启动时绑定 workspace root；工具结果返回少量上下文和诊断，完整回执可以用受控 resource 读取。stdio 的日志发 stderr，stdout 保持协议纯净。没有客户端采样能力时也应完成确定性核心检查。
