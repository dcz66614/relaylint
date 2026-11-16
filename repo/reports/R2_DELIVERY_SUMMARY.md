# RelayLint 执行交付摘要（R0 + R1 离线 + R2 离线 + FIX-R1 + FIX-R2 + FIX-R3）

日期：2026-11-15（UTC）。工作目录：`RelayLint_Muse_Package/`。本文件是本次执行的交付摘要，
不是包内原有的 `DELIVERY_STATUS.md`（那是 2026-11-14 的交付方状态）。

## 结论（一句话）

离线工程全部验证通过（R0 gate ready、R1 离线 ready、R2 工程就绪），
live pilot v1.2.0 已跑满（36/36 runs），Codex MCP adoption 已 live 验证，
但非劣效按主规则（保守区间，预注册 v1.2.2）为 inconclusive：主比较（vs plain_handoff）
paired diff 0.0、0 对 discordant（退化），次要比较（vs native_full_context）保守区间
[-0.305, 0.427]；不宣称优于任何基线/竞品，不宣称省钱；确认性证据（60 heldout 任务）仍缺。

## FIX-R3（2026-11-15 晚，终审 R3 之后）

终审 R3（ChatGPT，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE，P0=0，P1-02-R3 遗留 1 项，P2=5）
后修复，详见 `repo/reports/FIX_R3.md`：

- **P1-02-R3**：裁决函数对缺失 discordant 数量 fail-closed（`None` 与 `0` 同样判 inconclusive；此前省略参数时 `non_inferiority_verdict(0.0, 0.10)` 返回 pass）。新增回归测试（省略/显式 None/0/1）。两个比较输出不变（主比较 0.0、inconclusive；次要比较 [-0.305, 0.427]、inconclusive）。
- **P2-R3-01**：版本元数据修正（MANIFEST `delivery_version` → 1.2.3，`preregistration_version` → 1.2.2；生成器与构建脚本默认值同步）。
- **P2-R3-02**：`analyze.py` 模块头改为 preregistration v1.2.2。
- **P2-R3-03**：COMPATIBILITY.md 改为 4 次 live 会话，旧段落以“已被取代”标注，Codex 表格行改为 `LIVE_VERIFIED`。
- **P2-R3-04**：`~/.codex/config.toml` 位于执行机本 VM（非机主 PC），FIX-R3 复核 SHA-256 a520165e… 与记录一致。
- **P2-R3-05**：旧测试报告改名 `gate-unittest-r2.SUPERSEDED.txt` 并标注；当前报告为 `gate-unittest-v1.2.3.txt`。
- 全量测试 **224 通过，1 跳过**；验收 **31/31**。新交付包 `RelayLint_R2_Live_v1.2.3_Delivery_2026-11-15.zip`（文件数、字节数、SHA-256 见 FIX-R3 完成报告与 Drive 上传）。

## FIX-R2（2026-11-15 晚，终审 R2 之后）

终审 R2（ChatGPT，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE，P0=0，P1-02 未完全关闭，P2=5）
后修复，详见 `repo/reports/FIX_R2.md`：

- **P1-02**：Clopper–Pearson alpha 由 0.025 改为 **0.0125**（每侧区间为 97.5% 双侧，Bonferroni 联合覆盖 ≥95%，与 specs/EVALUATION.md §10 一致；此前代码为 95% 双侧，联合仅 ≥90%）。统计程序已冻结（预注册 v1.2.2），确认性实验沿用此口径。数字由 analyze.py 重算并用 scipy beta 分位数独立核对一致，未重采数据。
- **P2-05**：主基线统一为 **plain_handoff**（真实 Native compaction 从未运行）；native_full_context 为次要比较（预注册 v1.2.2）。
- **P2-04**：Session C 文案修正（追加 23 字节，不是改 1 字节）；另做一次真正的一字节 Codex live 测试 Session D（15,278 tokens，证据哈希不匹配，模型如实报告、未写文件）。
- **维护**：COMPATIBILITY.md 补 Codex live E2E 已验证的状态说明；排除常量抽成 `tools/delivery_common.py` 单一来源。
- 全量测试 **223 通过，1 跳过**（新增 1 个 Clopper–Pearson 回归测试）；验收 **31/31**。新交付包 `RelayLint_R2_Live_v1.2.2_Delivery_2026-11-15.zip`（文件数、字节数、SHA-256 见 FIX-R2 完成报告与 Drive 上传）。

## FIX-R1（2026-11-15 晚，终审 R1 之后）

终审 R1（ChatGPT，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE，P0=0，P1=5，P2=3）
后修复 5 个 P1 + P2-01，详见 `repo/reports/FIX_R1.md`：

- **P1-01**：MANIFEST.json 与 SHA256SUMS.txt 重生成，覆盖交付树全部文件；wheel 重建（38,641 字节，SHA-256 0cf9df22…）；身份字段如实记录无 .git，不编造 commit。
- **P1-02**：非劣效主规则统一为保守区间（预注册 v1.2.1，bootstrap 仅描述性，宽度阈值 0.20）；v1.2.0 结论由 pass 改为 **inconclusive**；数字不变。
- **P1-03**：native 臂改名 **native_full_context**（真实 native compaction 从未运行）；原始 live 行保留旧标签，分析时映射。
- **P1-04**：R2_GATE.json 与 run-state.json 的 v1.1.1 旧状态全部清除；decision 改为 `pilot_inconclusive_conditional`。
- **P1-05**：Codex 经 RelayLint MCP 真实 adoption 已 live 验证（3 次调用，91,487 tokens；demo 任务 prepare → validate → adopt；stale pack 正确拒绝）。Claude Code 仍 blocked_external。
- **P2-01**：交付包分层（`DELIVERY_LAYERS.md`）；排除 build/、demo-output/、__pycache__；清掉 `repo/repo/` 孤儿嵌套副本。
- 全量测试 **222 通过，1 跳过**；验收 **31/31**。新交付包 `RelayLint_R2_Live_v1.2.1_Delivery_2026-11-15.zip`（文件数、字节数、SHA-256 见 FIX-R1 完成报告与 Drive 上传）。

## v1.2.0 Live Pilot 重跑（2026-11-15 晚，Sam 授权 "你继续跑吧 还是gpt6luna"）

- **任务修订**：12 个 pilot 任务升到 revision 2（registry v1.2.0）：每个任务新增
  mandatory `acceptance` 项，把验收要求（含逐字标记）写进任务上下文；heldout /
  development / research 与 v1.0.1 字节一致（生成前后哈希 diff 核对：只变 12 个
  pilot task.json 的 task_sha256）。新测试 `tests/test_pilot_derivable.py`（4 个）：
  must_contain 标记全在任务上下文里、且在三臂 prompt 里都出现；must_not_contain
  标记凡在 starter 里已有的才点名（为删除/改名），不在 starter 里的绝不 priming。
  另修一个真 harness 缺陷：`evals/concurrency_worker.py` 的 kill_after_append 假定
  任务 revision 恒为 1，pilot 升到 revision 2 后 Store.append 报 conflict，
  全量套件 1 个错误；改为像 append 模式一样归一化到 revision 1，221 测试恢复全过。
- **Harness 探针先行**：scratch 任务探针 PASS（hello.txt 确实在磁盘上被改成
  PROBE-OK-120，25,632 tokens）；v1.2.0 全程 0 个 invalid_harness run。
- **结果**：36/36 跑满，无 guard 触发；总 tokens **931,430 / 1,000,000**（含探针），
  实际花费 unknown（gpt-6-luna 无价格）。每臂成功：**native_full_context 11/12，plain_handoff 12/12，
  relaylint 12/12**。主比较（RelayLint − plain_handoff，预注册 v1.2.2）配对差 **0.0**，base_n=12，bootstrap 95%
  CI **[0.0, 0.0]**（描述性），保守区间 **[−0.31, 0.31]**，0 对 discordant（退化）；次要比较（RelayLint − native_full_context）
  配对差 **+0.083**，bootstrap 95% CI **[0.0, 0.25]**（描述性），保守区间 **[−0.30, 0.43]**；非劣效按预注册 v1.2.2 主规则（保守区间）
  为 **inconclusive**（FIX-R2 重算；原 v1.2.1 口径保守区间 [-0.26, 0.38] 已作废）。唯一失败：pilot-locate-fix-006 native_full_context——加了
  FIXED 标记但 `return` 行尾的 `# BUG:PIL-006` 注释没删；同任务另两臂都删掉了。
- **Gate 三态（新）**：engineering_ready `passed_local`；live_evidence `complete_pilot`；
  comparative_claims `inconclusive_pilot_only`（FIX-R1 由 `non_inferior_pilot_only` 改）；
  decision `pilot_inconclusive_conditional`。不宣称优越性（CI 包含 0.0）、不宣称省钱（cost unknown）。
- **R3 未启动**：下一步是确认性 heldout 运行（60 任务 × 3 臂，约 180 runs，按实测
  ~25k/run 计约 4.5M tokens），需 Sam 定夺；R3 扩展工作在其结论之前不启动。
- **证据**：`repo/reports/live/pilot-v1.2.0.jsonl`（36 行）、`token-ledger-v1.2.0.json`、
  `probe-v1.2.0.json`、`LIVE_RUN_v1.2.0.json`、`runs-v1.2.0/`、`analysis-v1.2.0.json`、
  `quality-cost-v1.2.0.csv`（canonical analysis.json / quality-cost.csv 已同步；
  v1.1.0 版在 analysis-v1.1.0.json / quality-cost-v1.1.0.csv；v1.1.x live 行在
  pilot.jsonl / pilot-invalid-harness.jsonl，绝不与 v1.2.0 合并）。
  全量测试 **221 通过，1 跳过**；验收 **31/31**。

---

# 以下为 v1.1.x 交付摘要（原文保留）

## 各 release 状态（三种状态分开，不混为一个绿灯）

| Release | 工程 | Live 证据 | 比较宣称 | Gate |
|---|---|---|---|---|
| R0 离线参考内核 | passed_local，gate ready | — | — | `repo/reports/R0_GATE.json` |
| R1 真实宿主交接 | passed_local，离线 ready | open（无宿主会话、预算 0） | — | `repo/reports/R1_GATE.json` |
| R2 效果评估 | passed_local，条件性离线就绪 | not_run（R2-07 零预算） | no_evidence | `repo/reports/R2_GATE.json` |
| R3 扩展 | 未启动（按 R2 决策有条件跳过，见下） | — | — | — |

## 本轮实测数字（均为主会话独立重跑核实）

- 全量测试：**217 个通过，1 个跳过**（root 下 chmod-000 证据用例），退出码 0。
  R0 时 106 个 → R1 时 183 个 → R2 时 217 个。
- 验收运行器：`tools/run_acceptance.py` 退出码 0，**31/31 通过**（23 R0 + 8 R1），
  0 fail / 0 skip / 0 not_implemented。
- CLI demo：4/4 检查通过，context 838 / 1400 字节（`budget_scope=context_utf8_bytes_only`）。
- MCP：`mcp==1.29.0` 装在隔离 venv（`~/workspace/relaylint/mcp-venv/`），
  真实 SDK stdio 闭环 14/14 步通过。
- Live 调用：**0 次**（R2-07 preflight：9 个凭据环境变量全无，预算 $0，
  socket 拦截自证 demo + 验收 0 次网络调用；`repo/reports/live/pilot.jsonl` 36 条全为 not_run）。
- 统计：`analysis.json` verdict=`no_evidence`，base_n=0；`quality-cost.csv` 仅表头，
  无曲线、无区间、无节省宣称。AC-34 配对均值差 0.125（基础 n 恒为 8）已用单元测试核对，
  但没有 live 数据可跑。

## 本轮修掉的真问题（均有记录，未改期望值）

- R1：泄漏的 `PYTHONPATH=src` 让 venv 安装误报已安装；导出格式最初丢了 task_id，往返丢身份。
- R2：`check_task` 返回结构、CP 上界二分方向反了、socket 拦截类替换破坏 ssl 导入；
  反作弊审阅发现 pilot/heldout 共用根因字符串（Jaccard 0.8095）→ 任务集重注册 v1.0.1，复审 0.32。
- 离线回放（模拟，非模型成功率）：RelayLint 12/12（0/1/3/6 次交接）；
  plain 摘要基线 12/12（0/1 次）→ 0/12（3/6 次），为预注册负例，具检出力。

## 已验证的限制（写进输出，不是脚注）

- 预算只管 context 的 UTF-8 字节，不管包外壳、MCP 帧、宿主开销与 token。
- role 是过滤不是认证；哈希只证明字节一致；R0 旧 Task + 旧包仍可通过，不自动查 SQLite head。
- Windows/macOS 未实测；Python 只测了 3.12.3（3.11 为声明最低版本，未实测）。
- Codex 二进制在场（0.164.0-alpha.9），但无真实会话；Claude Code/Cursor/Hermes 二进制均不在。
- 五个最近邻竞品（ContextSpindle、Cozempic、context-mode、PowerContext、context-bridge）全部 NOT_RUN，不计零分。

## R3 为什么没做

按 `muse/TASKS.json` 执行说明，R3 以 R2 定位决策为条件，不需要的扩展跳过并说明理由。
R2 决策（`repo/reports/R2_DECISION.md`）的唯一优先项是：**运行已授权的 live pilot（R2-07）**——
12 个 pilot 任务，native / plain / RelayLint 配对臂，真实 provider usage，盲化验证器，配对分析。
入口条件：Sam 授权 live 预算 > $0，且授权凭据已就位，且有 live 宿主会话；
然后在任何 live 运行之前，把模型/provider/版本冻结进预注册 v1.1.0。
在此之前启动 R3（公共 API、第三宿主、外部存储、团队策略）属于无需求证据的扩展，故不做。

## 复现命令

```bash
cd repo
# 系统 Python（不含 MCP 测试，MCP 测试跳过）
PYTHONPATH=src python3 -m unittest discover -s tests
# 含真实 MCP stdio 测试
RELAYLINT_MCP_PYTHON=$HOME/workspace/relaylint/mcp-venv/bin/python \
  PYTHONPATH=src $HOME/workspace/relaylint/mcp-venv/bin/python -m unittest discover -s tests
PYTHONPATH=src python3 tools/run_acceptance.py
PYTHONPATH=src python3 -m relaylint demo --output /tmp/relaylint-demo-check
```

## 环境

Linux，Python 3.12.3，SQLite 3.45.1，jsonschema 4.10.3，mcp 1.29.0（仅隔离 venv）。
执行状态：`run-state.json`（R0-01..R2-10，R2-07 为 blocked_external，其余 passed_local）。
