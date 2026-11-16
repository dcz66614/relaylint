# FIX-R2 记录 — 终审第 2 轮遗留 P1-02 与新增 P2-04、P2-05 的修复

- 日期：2026-11-15（UTC）。终审 R2：ChatGPT，同一对话，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE（P0=0，P1-02 未完全关闭，P2=5），记录 `repo/reports/FINAL_REVIEW_R2.md`，对话 https://chatgpt.com/c/6afa1a86-0954-83eb-b135-611ca6d00bda。
- 目标：修复 P1-02（Clopper–Pearson 置信水平）、P2-04（Session C 文案）、P2-05（主基线统一）及评审建议的维护项，终审第 3 轮（同一对话，≤5 轮内）。
- 红线遵守：未改 `muse/TASKS.json`；未启动 heldout 确认性运行（无预算授权）；未改动 heldout/dev/research 任务字节；未重采 live 数据（除批准的 1 次 Session D 调用外，不开新的 Codex 调用）；cost unknown 不填 0；mock 数据带模拟标签。

## P1-02 Clopper–Pearson 置信水平与代码不一致 — 已修复

- 根因：EVALUATION.md §10 规定对 b/n 与 c/n 分别构造 97.5% 双侧 Clopper–Pearson 区间、Bonferroni 后联合覆盖 ≥95%；但 `repo/evals/analyze.py` 的 `clopper_pearson(k, n, alpha=0.025)` 实际是 95% 双侧区间（docstring 自称 1-2*alpha），两个 95% 区间的 Bonferroni 联合保证仅 ≥90%，不是 95%。
- 修复：`CP_ALPHA = 0.0125`（`repo/evals/analyze.py`），`clopper_pearson` 默认 alpha 改为 0.0125；docstring、模块头注、`non_inferiority_verdict` docstring、`non_inferiority_rule` 文案、`conservative_interval_coverage` 字段三处写明同一口径（单项 97.5% 双侧，联合 ≥95%）。specs/EVALUATION.md §10 第 4 步与算法段同步写明 alpha=0.0125，并记录 v1.2.2 修正。预注册 v1.2.2（`repo/evals/preregistration-v1.2.2.json`，canonical `preregistration.json` 已同步）新增 `clopper_pearson_alpha` / `clopper_pearson_side_coverage` / `bonferroni_joint_coverage` / `frozen_statistical_procedure` 字段；统计程序已冻结，确认性实验沿用此口径，不得再改。
- 独立核对（未照抄评审数字）：用系统 Python scipy 1.11.4 的 beta 分位数独立重算，与仓库二分实现在 alpha=0.0125 下一致到约 1e-6。旧 alpha=0.025：配对保守区间 [-0.262541, 0.384796]，宽 0.647337；新 alpha=0.0125：**[-0.304873, 0.426792]，宽 0.731664**。主比较（vs plain_handoff，b=0，c=0，n=12）：**[-0.305921, 0.305921]，宽 0.611841**。
- 后果诚实处理：v1.2.0 非劣效仍为 **inconclusive**（主比较 0 对 discordant，退化；次要比较下界 -0.305 < -0.05 且宽度 0.732 > 0.20）。未重采数据。
- 同步更新：`repo/reports/analysis-v1.2.0.json`（重跑 analyze.py 生成；`non_inferiority: inconclusive`，新增 `secondary_comparisons` / `conservative_interval_coverage` 字段）、canonical `analysis.json` / `quality-cost.csv`（已同步，逐字节一致）、R2_GATE.json、R2_DECISION.md、R2_DELIVERY_SUMMARY.md。
- 测试：`repo/tests/test_statistics.py` 新增 `test_clopper_pearson_default_is_97_5_percent_two_sided`（断言 `CP_ALPHA == 0.0125`；用二项尾方程独立求解核对区间端点到 1e-9；断言 v1.2.0 主/次比较的区间与宽度；断言 0 对 discordant 时 inconclusive），`test_non_inferiority_gate` 的 v1.2.0 数值用例更新为新区间。`repo/tests/test_eval_registry.py` 的主基线断言与版本号同步为 v1.2.2（见 P2-05）。
- 附：写新测试时曾把配对列表的 arm 顺序写反（b/c 互换），验证时被期望值当场抓住——是测试作者错误，不是产品缺陷；已修正并重跑通过。

## P2-05 主基线选择规范不统一 — 已修复

- 根因：EVALUATION.md §10 规定真实 Native 优先、不可用时主基线改为 Plain handoff；preregistration-v1.2.1.json 第 69–72 行却把 primary_baseline 设为 native_full_context。
- 修复：统一为真实 Native 未运行时主基线 = **plain_handoff**，native_full_context 为次要比较。`repo/evals/preregistration-v1.2.2.json`（amendment_1.2.2）：`primary_baseline: plain_handoff`，`primary_baseline_fallback` 改为 `primary_baseline_rule` + `secondary_baseline`（arm: native_full_context）；`analyze.py` 的 `PRIMARY_BASELINE = "plain_handoff"`，新增 `SECONDARY_BASELINE = "native_full_context"`；`main()` 同时输出主比较与 `secondary_comparisons`；EVALUATION.md §10 主基线段落加 v1.2.2 修订说明。
- 主比较输出（vs plain_handoff）：paired diff **0.0**，base_n=12，bootstrap 95% CI [0.0, 0.0]（描述性，全部差值为 0 故退化为零宽），保守区间 [-0.305921, 0.305921]，宽 0.612，0 对 discordant，inconclusive（退化）。次要比较（vs native_full_context）数字见 P1-02。v1.2.0 冻结的 36 行原始记录不改写。
- 同步更新：R2_GATE.json（`live_pilot` 块新增 `primary_*` 字段，`paired_mean_difference` 等标注为次要比较）、R2_DECISION.md、R2_DELIVERY_SUMMARY.md。

## P2-04 Session C “一字节”描述错误 — 已修复

- 根因：FIX_R1.md 第 41 行写“evidence.txt 改 1 字节后”，实际是追加了 'MUTATED FOR STALE TEST'（23 字节，含换行）；adoption-v1.2.1.json 第 96 行 mutation 字段本身写的是追加，Session C purpose 字段写的是“one evidence byte changes”，两处不一致。
- 文案修正：FIX_R1.md 第 41 行改为“追加 23 字节（'MUTATED FOR STALE TEST' + 换行，原 42 字节 → 追加后 SHA-256 38bb6aad…）”，并附更正标记；adoption-v1.2.1.json 的 Session C purpose 改为追加 23 字节的准确描述，并新增顶层 `corrections` 数组记录原文、今文与原因；mutation/result 等测量字段未动（其余字段逐项核对无变化）。
- 真正的一字节 live 测试 Session D（FIX-R2 批准的 1 次额外调用）：evidence.txt 第 15 字节由 '2' 改为 '3'（文件仍为 42 字节；SHA-256 c9d33b15… → a00b61c2…），通过 RelayLint MCP 做 `relaylint_check`，返回 isError “evidence hash mismatch”，模型如实报告、未写文件。事后 evidence.txt 已恢复原字节（SHA-256 c9d33b15… 已核对）；adoption-result.txt 的 SHA-256 与 session B 快照一致（afdf96d2…，未被改动）。花费：1 次调用，**15,278 tokens**，cost unknown。MCP 注册已移除，`~/.codex/config.toml` 恢复为与运行前逐字节一致（SHA-256 a520165e… 已核对）。证据：`repo/reports/live/adoption-v1.2.1.json`（sessions D）、`session-d.log` / `session-d.err`、流量日志 `mcp-traffic.jsonl`（27 行 → 34 行）、`adoption-ledger-v1.2.1.json`（总计 106,765 tokens，4 次调用）。
- 注意：`codex mcp add` 会重写 config.toml 的格式（注释移位、`startup_timeout_sec = 20` 变 `20.0`、env 表格重排），因此“恢复逐字节一致”靠的是事后用备份文件直接覆盖，不是靠 `codex mcp remove` 本身。

## 维护项 — 已修复

- COMPATIBILITY.md：顶层补状态更新（2026-11-15，FIX-R1/FIX-R2）：Codex CLI 的 MCP stdio 与 CLI 已通过真实 adoption 验证（画像见 `repo/reports/R1_COMPATIBILITY.json` 2026-11-15 版）；第 9 行段落与第 31 行表格的 Codex `NOT_RUN` 表述指验证完成前的状态，已被上述记录取代；Claude Code 仍 blocked_external，hooks 与强制 gate 仍未验证。历史行文未改写（ dated 文档），以状态更新为准。
- 排除常量单一来源：新建 `tools/delivery_common.py`（`EXCLUDE_DIRS` / `EXCLUDE_PREFIXES` / `EXCLUDE_SUFFIXES` / `is_excluded()`），`tools/build_delivery.py` 与 `tools/generate_manifest.py` 改为从它导入（manifest 自排除 `MANIFEST.json` / `SHA256SUMS.txt` 仍保留在 generate_manifest.py 内，因其仅 manifest 需要）。FIX-R1.md 所称“共用排除表”现名副其实。功能验证：`is_excluded` 对 `__pycache__` / `repo/build/` / 正常文件 / manifest 自身四种情况返回正确。

## P2-02 / P2-03 — 如实记录为已知局限（未修代码）

- P2-02：评审环境验收复跑限制与第二次并发测试超时——评审方环境限制，非本包缺陷；本轮已在本机重跑全量 223 测试与验收 31/31（见下）。另：终审 R2 评审方已在其环境独立完整复跑一次全量套件（222 通过、1 跳过），见 FINAL_REVIEW_R2.md。
- P2-03：Windows/macOS 与竞品（ContextSpindle、Cozempic、context-mode、PowerContext）仍未验证——超出本轮范围；R2_GATE.json 的 unverified 列表如实保留。

## 复核命令（本次 FIX-R2 实际跑过）

- Clopper–Pearson 独立核对：系统 python3 + scipy 1.11.4 beta 分位数（见 P1-02；与仓库二分实现一致到约 1e-6）。
- 统计重算：`cd repo && PYTHONPATH=src:. /home/hatch/workspace/relaylint/mcp-venv/bin/python evals/analyze.py` → analyzed base_n=12 mean_diff=0.0（主比较 vs plain_handoff）。
- 全量测试：`cd repo && /home/hatch/workspace/relaylint/mcp-venv/bin/python -m unittest discover -s tests` → Ran 223 tests，OK（skipped=1：root 下 chmod-000）；输出存 `repo/reports/gate-unittest-v1.2.0.txt`。
- 验收：`cd repo && PYTHONPATH=src /home/hatch/workspace/relaylint/mcp-venv/bin/python tools/run_acceptance.py` → exit 0，required_failed=[]，31/31。
- Session D：`cd repo/reports/live/adoption-v1.2.1 && timeout 600 ~/workspace/codex-bin/codex exec --skip-git-repo-check --approve-for-me -m gpt-6-luna -c model_reasoning_effort=low "$(cat /tmp/session-d-prompt.txt)" < /dev/null > session-d.log 2> session-d.err` → exit 0，15,278 tokens，isError "evidence hash mismatch"。
- Manifest 独立重算：解压交付 ZIP 后对 MANIFEST.json 全部条目重算 SHA-256 并比对 → 全部一致（命令见完成报告）。
- 交付 ZIP：`RelayLint_R2_Live_v1.2.2_Delivery_2026-11-15.zip`（文件数、字节数、SHA-256、testzip 见本次 FIX-R2 完成报告与 Drive 上传）。

## 仍未解决

- 60 个 heldout 确认性任务（60 × 3 臂，约 180 runs，约 4.5M tokens）未运行：需 Sam 定夺预算并冻结预注册 v1.3.0；R3 不启动。
- Claude Code adoption（blocked_external）、hooks 未验证、Windows/macOS、竞品运行（见 P2-03）。
- 终审第 3 轮尚未进行（同一对话，≤5 轮内）。
