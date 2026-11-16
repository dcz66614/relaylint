# FIX-R1 记录 — 终审第 1 轮 5 个 P1 的修复

- 日期：2026-11-15（UTC）。终审 R1：ChatGPT，新对话，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE（P0=0，P1=5，P2=3），记录 `repo/reports/FINAL_REVIEW_R1.md`，对话 https://chatgpt.com/c/6afa1a86-0954-83eb-b135-611ca6d00bda。
- 目标：修复 P1-01..P1-05 与 P2-01，终审第 2 轮（同一对话，≤5 轮内）。
- 红线遵守：未改 `muse/TASKS.json`；未启动 heldout 确认性运行（无预算授权）；未改动 heldout/dev/research 任务字节；cost unknown 不填 0；mock 数据带模拟标签。

## P1-01 Manifest 未更新 — 已修复

- `tools/generate_manifest.py`（新）：重新生成 `MANIFEST.json`（format_version 2）与 `SHA256SUMS.txt`，覆盖交付树全部文件（原 manifest 仅 62 项）。每个文件带 layer 标签（release_source / reproducibility_evidence / build_artifact），定义见 `DELIVERY_LAYERS.md`。
- Wheel 重建：`cd repo && python3 -m pip wheel --no-index --no-deps --no-build-isolation . --wheel-dir dist` → `repo/dist/relaylint-0.1.0-py3-none-any.whl`，38,641 字节，SHA-256 `0cf9df229f2bc50198dc8c9b6568c6a2b9f78301607d3a27b50a31e63ac52e3d`（manifest 记录一致；原 manifest 记 12,379 字节 / 59aa7aed… 已作废）。
- 身份字段：包内无 `.git`，如实记录 `vcs.system: none`，不编造 commit；身份 = manifest SHA-256 + 交付 ZIP SHA-256（见本次 FIX-R1 完成报告与 Drive 上传）。
- 原 62 文件 manifest（2026-11-14）未原地销毁：保留在 v1.2.0 交付 ZIP 内（磁盘与 Drive 均有）。
- 验证：独立重算——解压交付 ZIP 后对全部 manifest 条目重算 SHA-256 并比对（命令见下“复核命令”）；wheel 条目与实际 wheel 一致。

## P1-02 非劣效判定规则冲突 — 已修复

- 主规则统一（预注册 v1.2.1、specs/EVALUATION.md §10、`repo/evals/analyze.py` 三处一致）：**Clopper–Pearson 配对保守区间为准**；bootstrap 95% CI 只作描述性；pass 须同时满足保守区间下界 > -0.05、宽度 ≤ 0.20、至少一对 discordant；宽区间或零不一致均为 inconclusive。
- `repo/evals/preregistration-v1.2.1.json`（新，amendment_1.2.1）：规则修订 + 基线改名；delta（0.05）、任务、验证器、模型、预算、原始 live 行均未变；未重采数据。`repo/evals/preregistration.json`（canonical 指针）已同步到 v1.2.1；v1.2.0 文件冻结保留。
- 后果诚实处理：v1.2.0 非劣效结论由 bootstrap 规则 pass 改为 **inconclusive**（保守区间 [-0.263, 0.385]，宽 0.647 > 0.20，下界 -0.263 < -0.05）。数字不变（paired diff +0.083，base_n=12，bootstrap [0.0, 0.25]）。
- 同步更新：`repo/reports/analysis-v1.2.0.json`（重跑 analyze.py 生成；`non_inferiority: inconclusive`，新增 `non_inferiority_rule` / `conservative_interval_width` / `baseline_label_note` 字段）、`quality-cost-v1.2.0.csv`（臂标签已改名）、canonical `analysis.json` / `quality-cost.csv`、R2_GATE.json、R2_DECISION.md、R2_DELIVERY_SUMMARY.md。
- 测试：`repo/tests/test_statistics.py` 的 `test_non_inferiority_gate` 改为新签名（含宽区间与退化用例、v1.2.0 数值用例）；新增 `test_legacy_arm_label_maps_to_native_full_context`。

## P1-03 Native 命名误导 — 已修复

- 全项目改名 `native` → `native_full_context`：`repo/evals/baselines/native.py` 改名为 `native_full_context.py`（模块 docstring 说明改名原因；`run_on_host` 仍报 `not_run_host_unavailable`，真实 native compaction 从未运行）；`live_pilot.py`（ARMS、build_prompt）、`live_preflight.py`、`negative_controls/run_audit.py`、`baselines/check_eligibility.py`、`generate_tasks.py` 注释、`analyze.py`（`PRIMARY_BASELINE`）、测试（`test_baselines.py`、`test_pilot_derivable.py`、`test_eval_registry.py`）全部统一。
- 原始 live 行（`pilot-v1.2.0.jsonl`，36 行）保留旧标签 `native`（冻结证据不改写）；`analyze.py` 的 `LEGACY_ARM_LABELS` 在读取时映射；输出的 analysis 与 CSV 一律用新标签。
- 数字不变：native_full_context 11/12，plain_handoff 12/12，relaylint 12/12。

## P1-04 Gate 与 run-state 旧状态残留 — 已修复

- `repo/reports/R2_GATE.json` 全文重写为 v1.2.0 当前值：`live_pilot` 块为 v1.2.0（36/36，931,430/1,000,000 tokens，paired diff +0.083，保守区间 [-0.263, 0.385]，non-inferiority inconclusive）；删除全部 v1.1.1 旧记录（6 条有效 run、507,746 tokens、500,000 cap、旧 verdict、旧 notes “live evidence does not exist”）；v1.1.x 只剩一行归档指针。`decision` 由 `pilot_validated_conditional` 改为 `pilot_inconclusive_conditional`；`comparative_claims` 由 `non_inferior_pilot_only` 改为 `inconclusive_pilot_only`；`verdict` 保持 `not_ready_live`（附 `verdict_note` 说明：live 证据已完整，未就绪的是产品优势宣称，不再自相矛盾）。
- `run-state.json`：`updated_at` 更新为本次时间；`authorization.live_api_budget_usd` 由 0 改为 10（附授权说明：Sam 授权 $10 / 1,000,000 tokens 重跑；cost unknown，不填 0）；`source_revision_or_manifest` 改为交付 v1.2.1 + 新 manifest 说明（原 “MANIFEST.json sha256 8cc31d41…; source files 23” 已作废）；新增 FIX-R1 任务记录；`current_task_id` 为 FIX-R1。
- `repo/reports/R2_DECISION.md`：v1.2.0 章节与三态表同步更新（222 测试、live complete_pilot、comparative inconclusive_pilot_only）。

## P1-05 真实宿主交接未完成独立验收 — 已修复（Codex；Claude Code 仍 blocked_external）

- 用 RelayLint MCP 完成一次真实的 Codex adoption 全流程（prepare → validate → adopt），证据 `repo/reports/live/adoption-v1.2.1.json` + `repo/reports/live/adoption-ledger-v1.2.1.json` + `repo/reports/live/adoption-v1.2.1/mcp-traffic.jsonl`。
- 方法：`codex mcp add relaylint` 注册 stdio 服务器（命令为 `repo/tools/mcp_log_wrapper.py`，stdio tee，记录全部 JSON-RPC 行，不改动流量；服务器为 mcp-venv python `-m relaylint serve --root <adoption root>`，PYTHONPATH=repo/src）；3 次 `codex exec` 会话（codex-cli 0.164.0-alpha.9，gpt-6-luna，low effort），每次 stdin 关闭、`--skip-git-repo-check`。
- Session A：4 次 MCP 工具调用（relaylint_check 结构、relaylint_compile builder/4096、relaylint_inspect、relaylint_read test-observation），结果与本地编译的 reference pack 完全一致（pack_sha256 0b4bceee…）。附带发现：模型手抄 pack 到文件时抄错 1 个字段（resume 证据的 item_id 写成 test-observation），被 pack receipt 校验当场抓获（CLI validate 报错）；session B 因此用服务器返回的 pack（reference-pack.json），不用手抄副本。
- Session B：新会话，`relaylint_check(candidate=<完整 pack>)` 返回 valid=true，随后模型按 pack 写出 adoption-result.txt（4 行：task_id、revision、snapshot_sha256、resume 决策逐字正确）。
- Session C：evidence.txt 追加 23 字节（'MUTATED FOR STALE TEST' + 换行，原 42 字节 → 追加后 SHA-256 38bb6aad…）后，同一 pack 的 `relaylint_check` 返回 isError “evidence hash mismatch”；模型如实报告，不写文件；adoption-result.txt 的 SHA-256 与 session B 快照一致（未被改动）。事后 evidence.txt 已恢复原字节（SHA-256 c9d33b15… 已核对）。【更正（FIX-R2，终审 R2 P2-04）：本行初版误写“改 1 字节”，实际为追加 23 字节；真正的单字节改动测试见 Session D（FIX-R2 追加）。】
- 花费：3 次调用，91,487 tokens（33,046 + 29,575 + 28,866），cost unknown（gpt-6-luna 无价格）。调用次数遵守上限（3 次）；token 实际高于 ~75k 估算，如实记录。
- 注册已移除：`codex mcp remove relaylint`，`~/.codex/config.toml` 恢复为与运行前逐字节一致（已 diff 核对）。
- 代码与画像同步：`repo/src/relaylint/adapters/codex.py` 头注与 `runbook()` 更新为 live-verified（步骤 1–6 已跑，7–9 hooks/不透明对象仍未跑）；`repo/hosts/codex.json` 的 observed.mcp_stdio / cli 改为 supported（附证据路径）；`claude_code.py` 头注改为 blocked_external（本机未安装，需 Sam 的 PC；未假装已测）。
- 未解决：Claude Code adoption（需 Sam 的 PC，同 P025 T015）；hooks（SessionStart/PreCompact/PostCompact）未验证；默认 provider compaction 路径未触碰。

## P2-01 交付包夹带构建与执行产物 — 已修复

- `DELIVERY_LAYERS.md`（新）：四层说明（release_source / reproducibility_evidence / build_artifact / excluded），含重建命令。
- `tools/build_delivery.py`（新）：与 manifest 生成器共用排除表——排除 `repo/build/`、`repo/demo-output/`、`**/__pycache__/`、`*.pyc`；ZIP 内顶层目录 `RelayLint_Muse_Package/`，条目按序排列。
- 另清掉 `repo/repo/`（两份报告的孤儿嵌套副本，非证据）：已移出交付树， recoverable 备份在 `/tmp/relaylint-fixr1-backup/repo-replica-20261115/`。

## P2-02 / P2-03 — 如实记录为已知局限（未修代码）

- P2-02：完整测试套件未由评审方环境复跑——这是评审方环境限制，非本包缺陷；本轮已在本机重跑全量 222 测试与验收 31/31（见下）。
- P2-03：Windows/macOS 与竞品（ContextSpindle、Cozempic、context-mode、PowerContext）仍未验证——超出本轮范围；R2_GATE.json 的 unverified 列表如实保留。

## 复核命令（本次 FIX-R1 实际跑过）

- 全量测试：`cd repo && /home/hatch/workspace/relaylint/mcp-venv/bin/python -m unittest discover -s tests` → Ran 222 tests，OK（skipped=1：root 下 chmod-000）。
- 验收：`cd repo && PYTHONPATH=src /home/hatch/workspace/relaylint/mcp-venv/bin/python tools/run_acceptance.py` → exit 0，required_failed=[]，31/31。
- 统计重算：`cd repo && PYTHONPATH=src:. /home/hatch/workspace/relaylint/mcp-venv/bin/python evals/analyze.py` → analyzed base_n=12，non_inferiority inconclusive。
- 基线资格重算：`cd repo && PYTHONPATH=src:. /home/hatch/workspace/relaylint/mcp-venv/bin/python evals/baselines/check_eligibility.py` → 12 任务，native_full_context 离线 12/12 ok，真实 native not_run x12。
- Manifest 独立重算：解压交付 ZIP → 对 MANIFEST.json 全部条目重算 SHA-256 并比对 → 全部一致（命令：`python3 -c` 校验脚本，见完成报告）。
- Wheel：`sha256sum repo/dist/relaylint-0.1.0-py3-none-any.whl` → 0cf9df22…（与 manifest 条目一致）。
- 交付 ZIP：`RelayLint_R2_Live_v1.2.1_Delivery_2026-11-15.zip`（文件数、字节数、SHA-256、testzip 见本次 FIX-R1 完成报告与 Drive 上传）。

## 仍未解决

- 60 个 heldout 确认性任务（60 × 3 臂，约 180 runs，约 4.5M tokens）未运行：需 Sam 定夺预算并冻结预注册 v1.3.0；R3 不启动。
- Claude Code adoption（blocked_external）、hooks 未验证、Windows/macOS、竞品运行（见 P2-03）。
- 终审第 2 轮尚未进行（同一对话，≤5 轮内）。

## 附：P1-05 引发的 3 个测试期望更新（非产品缺陷）

Codex 画像改为 live-verified 后，全量套件一度出现 3 个失败，均为测试期望仍写着 R1 时的
“未验证”状态，不是产品回归，已同步更新：

- `tests/test_capabilities.py::test_no_profile_is_automatic_without_observed_evidence`：原断言任何宿主的
  observed 都不得出现 supported；改为“supported 必须引用 live 证据”（source 以 `repo/reports/live/` 开头），
  Codex 的 mcp_stdio/cli 因 adoption 实测而 supported。
- `tests/test_capabilities.py::test_codex_observed_version_mismatch_is_recorded`：mcp_stdio 期望值由
  unverified 改为 supported（source 含 adoption-v1.2.1.json）。
- `tests/test_codex_contract.py::test_runbook_lists_reproduction_steps`：runbook 已写明步骤 1–6 在 FIX-R1
  中跑过，断言改为检查该记录与证据路径，同时仍要求 hooks 步骤标注 NOT RUN。

另重生成 `repo/reports/R1_COMPATIBILITY.json`（与当前画像一致）。最终全量：Ran 222 tests，OK（skipped=1）。
