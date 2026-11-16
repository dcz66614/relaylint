# R2 质量与定位决策门

日期：2026-11-15。Gate：R2。结论（v1.2.3 更新，FIX-R3）：**pilot_inconclusive_conditional — live pilot 跑满且 harness 有效，非劣效按主规则（保守区间）为 inconclusive，无优越性、无省钱宣称，确认性证据仍缺**。

## FIX-R3（2026-11-15 晚，终审 R3 之后）

终审 R3（ChatGPT，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE，P0=0，P1-02-R3 遗留 1 项，P2=5）后修复：

- **P1-02-R3**：裁决函数 `non_inferiority_verdict()` 对缺失 discordant 数量 fail-closed——`discordant_total=None`（未提供）与 `==0` 同样判 inconclusive，此前省略该参数时 `non_inferiority_verdict(0.0, 0.10)` 会返回 pass（fail-open）。新增回归测试（省略/显式 None/0/1 四种情况）。当前 `main()` 始终传入实际算出的 discordant 数量，故两个比较输出不变：主比较（vs plain_handoff）0.0、保守区间 [-0.306, 0.306]、inconclusive；次要比较（vs native_full_context）保守区间 [-0.305, 0.427]、inconclusive。见 `repo/reports/FIX_R3.md`。
- **P2-R3-01**：版本元数据修正——MANIFEST `delivery_version` 1.2.1 → **1.2.3**，`preregistration_version` 1.2.1 → **1.2.2**（实际预注册版本；不存在 v1.2.3 预注册，不得虚构）；生成器与构建脚本默认值同步为 v1.2.3；`registry_version` 保持 1.2.0 不动。
- **P2-R3-02**：`analyze.py` 模块头引用改为 preregistration v1.2.2（正文与输出早已使用 v1.2.2）。
- **P2-R3-03**：COMPATIBILITY.md 状态更新改为 4 次 live 会话（A/B/C/D），修正行号引用；§1 旧段落与 §2 Codex 行以“已被取代”标注，Codex 行改为 `LIVE_VERIFIED` 并附证据指针。
- **P2-R3-04**：`~/.codex/config.toml` 位于执行机本 VM（非机主 PC），FIX-R3 在执行机上复核 SHA-256 a520165e… 与 FIX-R2 记录的恢复值一致（2026-11-15T23:01:38Z）；adoption 记录的 corrections 数组追加位置澄清。
- **P2-R3-05**：旧测试报告 `gate-unittest-r2.txt`（217 tests）改名 `gate-unittest-r2.SUPERSEDED.txt` 并加横幅标注，当前报告为 `gate-unittest-v1.2.3.txt`；评审环境未能独立复跑全量测试如实记为已知局限。
- 全量测试 **224 通过，1 跳过**（新增 1 个缺失 discordant 数量回归测试）；验收 **31/31**。新交付包 `RelayLint_R2_Live_v1.2.3_Delivery_2026-11-15.zip`。

## FIX-R2（2026-11-15 晚，终审 R2 之后）

终审 R2（ChatGPT，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE，P0=0，P1-02 未完全关闭，P2=5）后修复：

- **P1-02**：Clopper–Pearson alpha 由 0.025 改为 **0.0125**（每侧区间为 97.5% 双侧，Bonferroni 联合覆盖 ≥95%，预注册 v1.2.2；此前代码为 95% 双侧，联合仅 ≥90%，与 specs/EVALUATION.md §10 不一致）。统计程序已冻结，确认性实验沿用此口径。主比较（vs plain_handoff）：paired diff 0.0，0 对 discordant，保守区间 [-0.306, 0.306]，inconclusive（退化）；次要比较（vs native_full_context）：保守区间由 [-0.263, 0.385] 拓宽为 **[-0.305, 0.427]**，宽 0.732 > 0.20，inconclusive。数字由 analyze.py 重算（scipy beta 分位数独立核对一致），未重采数据。见 `repo/reports/FIX_R2.md`。
- **P2-05**：主基线统一为 **plain_handoff**（真实 Native compaction 从未运行）；native_full_context 为次要比较（预注册 v1.2.2，specs/EVALUATION.md §10 同步）。
- **P2-04**：Session C 文案修正（evidence 追加 23 字节，不是改 1 字节）；另做一次真正的一字节 Codex live 测试 Session D（15,278 tokens，证据哈希不匹配，模型如实报告、未写文件）。
- **维护**：COMPATIBILITY.md 补 Codex live E2E 已验证的状态说明；排除常量抽成 `tools/delivery_common.py` 单一来源。
- 全量测试 **223 通过，1 跳过**（新增 1 个 Clopper–Pearson 回归测试）；验收 **31/31**。新交付包 `RelayLint_R2_Live_v1.2.2_Delivery_2026-11-15.zip`。

## FIX-R1（2026-11-15 晚，终审 R1 之后）

终审 R1（ChatGPT，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE，P0=0，P1=5，P2=3）后修复：

- **P1-01**：MANIFEST.json 与 SHA256SUMS.txt 重新生成，覆盖交付树全部文件；wheel 重建，manifest 记录与实际一致；补身份字段（无 .git，如实记录，不编造 commit）。见 `repo/reports/FIX_R1.md`。
- **P1-02**：非劣效判定规则统一为保守区间主规则（预注册 v1.2.1，bootstrap 仅描述性，宽度阈值 0.20）。v1.2.0 结论由 bootstrap 规则 pass 改为 **inconclusive**（保守区间 [-0.263, 0.385]，宽 0.647 > 0.20，下界 -0.263 < -0.05）；数字不变。
- **P1-03**：native 臂改名 **native_full_context**（真实 native compaction 从未运行；该臂是完整上下文对照）。v1.2.0 已收集的原始行保留旧标签 `native`（冻结证据不改写），分析时映射。
- **P1-04**：R2_GATE.json 与 run-state.json 的 v1.1.1 旧状态全部清除，换成 v1.2.0 真实记录。
- **P1-05**：Codex 经 RelayLint MCP 真实 adoption（prepare → validate → adopt）已 live 验证（demo 任务，3 次调用，91,487 tokens；证据 `repo/reports/live/adoption-v1.2.1.json`）。Claude Code 仍为 blocked_external（本机未安装，需 Sam 的 PC）。

## v1.2.0 Live Pilot 重跑（2026-11-15 晚，Sam 授权 "你继续跑吧 还是gpt6luna"）

- **任务修订**：12 个 pilot 任务升到 revision 2（registry v1.2.0）：每个任务新增 mandatory `acceptance` 项，把验收要求（含逐字标记）写进任务上下文；heldout/development/research 与 v1.0.1 字节一致。新增 `tests/test_pilot_derivable.py`（4 个测试）：must_contain 标记全在任务上下文里、且在 native_full_context/plain_handoff/relaylint 三臂的 prompt 里都出现；must_not_contain 标记凡在 starter 里已有的才在上下文中点名（为删除/改名），不在 starter 里的绝不在上下文中出现（不 priming）。
- **Harness 探针先行**：scratch 任务探针 PASS（hello.txt 确实在磁盘上被改成 PROBE-OK-120，25,632 tokens，计入账本）；v1.2.0 全程 0 个 invalid_harness run。
- **结果**：36/36 跑满，无 guard 触发；总 tokens 931,430 / 1,000,000（含探针），实际花费 unknown（gpt-6-luna 无价格）。每臂成功：**native_full_context 11/12，plain_handoff 12/12，relaylint 12/12**。主比较（RelayLint − plain_handoff，预注册 v1.2.2）配对差 **0.0**，base_n=12，bootstrap 95% CI **[0.0, 0.0]**（描述性），保守区间 **[−0.31, 0.31]**，0 对 discordant（退化）；次要比较（RelayLint − native_full_context）配对差 **+0.083**，bootstrap 95% CI **[0.0, 0.25]**（描述性），保守区间 **[−0.30, 0.43]**。
- **非劣效**：按预注册 v1.2.2 主规则（保守区间为准）为 **inconclusive**：主比较 0 对 discordant（退化）；次要比较保守区间下界 -0.305 < -0.05，且宽度 0.732 > 0.20（n=12 pilot，仅一对 discordant）。bootstrap 下界 0.0 > -0.05 仅作描述性参考，不决定结论。pilot 规模证据，不是确认性证据。
- **唯一失败**：pilot-locate-fix-006 native_full_context：加了 FIXED 标记，但 `return` 行尾的 `# BUG:PIL-006` 注释没删掉；同任务另两臂都删掉了。这是真实的单任务差异，不是 harness 问题。
- **不宣称**：优越性（CI 包含 0.0）、省钱（cost unknown）。v1.1.x 结果（6 有效 + 14 无效）已归档，不与 v1.2.0 合并。

## 三种状态（分开给，不混为一个绿灯）

| 状态 | 值 | 依据 |
|---|---|---|
| engineering_ready | `passed_local` | 全量 224 测试通过（仅 1 跳过：root 下 chmod-000），验收 31/31；任务集、基线、usage 归一化、盲化验证器、回放、并发、统计、审阅全部离线跑通并有原始输出。 |
| live_evidence | `complete_pilot` | R2-07 `passed_live`：36/36 runs 跑满，931,430 / 1,000,000 tokens，guard 未触发，0 invalid_harness；另有 Codex MCP adoption live 验证 4 次调用（106,765 tokens，含 FIX-R2 真正一字节测试 Session D）。 |
| comparative_claims | `inconclusive_pilot_only` | 非劣效按主规则（保守区间，预注册 v1.2.2）为 inconclusive：不声明优于 plain_handoff，不声明优于 native_full_context，不声明优于任何竞品，不声明节省成本。 |

## 逐项检查

- **预注册主终点**（live `task_success`）：已分析，base_n=12，36/36 runs；RelayLint 12/12，native_full_context 11/12，plain_handoff 12/12。
- **质量非劣效**（δ=0.05，主规则为 Clopper–Pearson 保守区间，预注册 v1.2.2）：**inconclusive**（主比较 vs plain_handoff：保守区间 [-0.306, 0.306]，宽 0.612，0 对 discordant，退化；次要比较 vs native_full_context：保守区间 [-0.305, 0.427]，宽 0.732 > 0.20，下界 < -0.05；bootstrap [0.0, 0.25] 仅描述性）。统计程序本身已用 AC-34 手算验证（配对均值差 0.125，基础 n 恒为 8）；Clopper–Pearson 默认 alpha=0.0125 已用回归测试锁定（单项 97.5% 双侧，Bonferroni 联合 ≥95%）。
- **关键约束失败**：离线 0 项。盲化验证器 12/12 负对照符合预期；并发/崩溃回放无丢失更新、无自动重发未知副作用。
- **真实成本口径**：live 费用 unknown（gpt-6-luna 无价格快照），不填 0；tokens 实测 931,430（pilot）+ 106,765（adoption）。无 live 费用观测。

## 定位决策

保持为**离线工程预览**（确定性上下文编译器 + 盲化验证器 + 回放/统计工具链），不宣传为已验证的 live 产品优势，不扩大范围掩盖 live 证据缺失。若 live pilot 之后仍无显著实际优势，按预注册预案收缩为 context test / compatibility 工具，或把工具链贡献给上游。

## 适用范围（冻结）

- 平台 Linux / Python 3.12.3；RelayLint 0.1.0；注册表 v1.2.0 与预注册 v1.2.2；预算 4096 字节；交接 0/1/3/6 次。
- Codex MCP adoption 已 live 验证（demo 任务，2026-11-15，4 次调用，106,765 tokens；证据 `repo/reports/live/adoption-v1.2.1.json`）；Claude Code adoption 为 blocked_external（本机未安装，需 Sam 的 PC）；hooks 未验证。
- 未验证：live 质量差（确认性，60 heldout 未跑）、live 成本/时延、Windows/macOS、任何竞品运行。

## R3 唯一优先项（v1.2.0 更新）

**确认性 heldout 运行**：60 个 heldout 任务 × native_full_context / plain_handoff / RelayLint 三臂（约 180 runs，按实测 ~25k/run 计约 4.5M tokens），真实 provider usage，盲化验证器，配对分析。R3 的扩展工作（公共 API、第三宿主、外部存储、团队策略）在确认性结论之前一律不启动。

入口条件：Sam 授权确认性预算（token 量级约 4.5M，按当前速率；花费仍 unknown，除非拿到 gpt-6-luna 价格）并冻结预注册 v1.3.0（任务集 heldout 不变、模型/宿主/预算更新）；live pilot 的 v1.2.0 结论是进入确认性的依据，不是 R3 本身的启动条件。

## v1.1.x 历史（三态原值，见 R2_GATE.json 旧版）

- engineering_ready `passed_local`；live_evidence `not_run` → 后为 `partial`（6 有效 runs）；comparative_claims `no_evidence`；结论 not_ready_live。v1.1.1 pilot：6 有效 runs 全 0/2，测的是猜标记；14 runs invalid_harness（系统 codex 缺 code-mode-host）；上限 50 万 tokens 触发停。

## 证据索引

- 全量测试：`repo/reports/gate-unittest-v1.2.3.txt`（224 通过，见下）
- 验收：`repo/reports/acceptance-offline.json`（31/31）
- 任务集/预注册：`repo/evals/registry.json`、`repo/evals/preregistration.json`（v1.2.2；旧版 preregistration-v1.2.1.json / v1.2.0.json / v1.1.1.json / v1.1.0.json 保留）；任务修订说明见 `repo/evals/generate_tasks.py`（ACCEPTANCE_TEXT）与 `repo/tests/test_pilot_derivable.py`
- 终审 R1 与修复：`repo/reports/FINAL_REVIEW_R1.md`（EVIDENCE_INCOMPLETE，P1=5）、`repo/reports/FIX_R1.md`
- 终审 R2 与修复：`repo/reports/FINAL_REVIEW_R2.md`（EVIDENCE_INCOMPLETE，P1-02 未完全关闭，P2=5）、`repo/reports/FIX_R2.md`
- Codex MCP adoption：`repo/reports/live/adoption-v1.2.1.json`、`repo/reports/live/adoption-ledger-v1.2.1.json`、`repo/reports/live/adoption-v1.2.1/mcp-traffic.jsonl`、`repo/tools/mcp_log_wrapper.py`
- 基线：`repo/reports/baseline-eligibility.json`
- 验证器负对照：`repo/reports/oracle-negative-controls.json`
- 回放：`repo/reports/replay-offline.json`（仅模拟离线）
- 并发：`repo/reports/concurrency.json`
- Live v1.2.0：`repo/reports/live/preflight.json`、`pilot-v1.2.0.jsonl`、`token-ledger-v1.2.0.json`、`LIVE_RUN_v1.2.0.json`、`probe-v1.2.0.json`、`runs-v1.2.0/`
- Live v1.1.x 归档：`repo/reports/live/pilot.jsonl`、`pilot-invalid-harness.jsonl`、`token-ledger.json`、`runs/`、`runs-invalid-harness/`（不与 v1.2.0 合并）
- 统计：`repo/reports/analysis-v1.2.0.json`、`quality-cost-v1.2.0.csv`（canonical analysis.json / quality-cost.csv 已同步为 v1.2.0；v1.1.0 版在 analysis-v1.1.0.json / quality-cost-v1.1.0.csv）
- 审阅：`repo/reports/benchmark-audit.json`（AUD-01 泄漏已修复并重注册）
