# FIX-R3（终审 R3 之后）修复记录

日期：2026-11-15（UTC）。终审 R3（ChatGPT，GPT-6 + Extra High，FINAL_VERDICT: EVIDENCE_INCOMPLETE，P0=0，P1-02-R3 遗留 1 项，P2=5）后修复。本轮全部离线完成，**0 次 Codex 调用**（无新 live 数据），未改动 heldout/dev/research 任务字节，未改写已冻结的 36 行 live 原始记录，未改 `muse/TASKS.json`。

## P1-02-R3：裁决函数对缺失 discordant 数量 fail-closed（核心项）

- 问题：`non_inferiority_verdict(cons_lo, cons_hi, discordant_total=None)` 只在显式传入 0 时拒绝 PASS；省略该参数时 `non_inferiority_verdict(0.0, 0.10)` 返回 pass，尽管没有任何 discordant 证据。预注册要求“必须至少一对 discordant”，函数未做到缺失证据时 fail-closed。
- 修复：`repo/evals/analyze.py` 中 `discordant_total is None` 与 `== 0` 同样判 inconclusive（保留可选参数，None → inconclusive，并在 docstring 写明原因：裁决函数不得在未获得的证据上判 pass）。当前 `main()` 始终传入实际算出的 discordant 数量，故两个比较输出不变。
- 回归测试：`repo/tests/test_statistics.py` 新增 `test_missing_discordant_count_fails_closed`，覆盖省略参数、显式 None、0、1 四种情况（省略/None/0 均为 inconclusive，1 且区间条件满足才 pass）。统计测试 10/10 通过。
- 复核：`non_inferiority_verdict(0.0, 0.10)`（省略）→ inconclusive；`(0.0, 0.10, None)` → inconclusive；`(0.0, 0.10, 0)` → inconclusive；`(0.0, 0.10, 1)` → pass。
- 分析重跑：`repo/evals/analyze.py` 重跑，主比较（vs plain_handoff）paired diff 0.0、保守区间 [-0.305921, 0.305921]、0 对 discordant、inconclusive；次要比较（vs native_full_context）paired diff +0.083、保守区间 [-0.304873, 0.426792]、宽 0.732、inconclusive；与 FIX-R2 的输出一致。`pilot-v1.2.0.jsonl` SHA-256 未变（6d275b4c…）。

## P2-R3-01：版本元数据残留

- 问题：MANIFEST.json 的 `delivery_version` 与 `preregistration_version` 仍为 1.2.1；`tools/generate_manifest.py` 硬编码旧版本；`tools/build_delivery.py` 默认 ZIP 输出路径仍为 v1.2.1。
- 修复：`delivery_version` → **1.2.3**（新交付版本）；`preregistration_version` → **1.2.2**——这是实际预注册版本，不存在 v1.2.3 预注册，写成 1.2.3 将是虚构版本号，故不随交付版本走；`registry_version` 保持 1.2.0 不动（注册表本身未变）。生成器 tag 改为 `(FIX-R1, FIX-R3)`；构建脚本默认值与 docstring 同步为 v1.2.3 输出路径。
- 复核：重新生成 MANIFEST.json 后，`delivery_version` 1.2.3、`preregistration_version` 1.2.2、`registry_version` 1.2.0（命令见完成报告）。

## P2-R3-02：统计程序模块头引用旧版

- 问题：`repo/evals/analyze.py` 第 3 行与第 9 行模块头仍引用 preregistration v1.2.1，正文与输出早已使用 v1.2.2。
- 修复：两处均改为 v1.2.2。

## P2-R3-03：兼容性文档残留

- 问题：COMPATIBILITY.md 第 5 行状态更新写“3 次 live 会话”（实际 A/B/C/D 共 4 次），引用的行号不准确；第 11 行仍说“均没有完成真实客户端端到端接入验证”、第 13 行仍说“只运行过 Codex 版本和帮助查询”、第 33 行 Codex 表格仍为 `NOT_RUN`。
- 修复：状态更新改为 4 次 live 会话（A/B/C/D），行号引用改为按 §1/§2 表述（不再用易漂移的行号），FIX 标签补为 FIX-R1/FIX-R2/FIX-R3；§1 两段旧表述各加“”标注（历史行文保留，只标注取代，不悄悄改写）；§2 Codex 行改为 `LIVE_VERIFIED`（MCP stdio + CLI，证据 adoption-v1.2.1.json；hooks 与强制 gate enforcement 仍 `NOT_RUN`），CLI 列改为“4 次 live adoption 会话已运行（A/B/C/D，2026-11-15）”。

## P2-R3-04：config.toml 恢复的可验证性

- 问题：评审容器无法直接检查 `~/.codex/config.toml`，且报告被读作该文件在机主 PC 上。
- 澄清与复核：该文件位于**执行机本 VM**（`/home/hatch/.codex/config.toml`），不在 Sam 的 PC 上；FIX-R3 在执行机上复核：2026-11-15T23:01:38Z，SHA-256 `a520165efbaf49bfe0f064bc5b4d6456547661b885c31fda3fddfd969b8490d5`，与 FIX-R2 记录的恢复值一致；文件 mtime 2026-11-15 22:29 UTC，自 Session D 恢复后未被改动（FIX-R3 无 Codex 调用）。`repo/reports/live/adoption-v1.2.1.json` 的 `corrections` 数组追加第二条记录，说明位置澄清与复核时间/结果；measurement 字段未动（sessions 仍为 A/B/C/D，总 tokens 106,765）。
- 局限如实记录：没有执行机访问权的评审方仍无法直接检查该文件；本项的可验证性止于执行机上的 SHA 复核。

## P2-R3-05：旧测试报告标注

- 问题：ZIP 同时保留旧报告 `gate-unittest-r2.txt`（217 tests），未标注为历史版本；评审环境未能独立复跑全量测试。
- 修复：文件改名 `repo/reports/gate-unittest-r2.SUPERSEDED.txt`，文件头加横幅标注（历史测试日志，当前报告为 `gate-unittest-v1.2.3.txt`，上一版为 `gate-unittest-v1.2.0.txt`；正文未改动）。当前全量测试报告为 `gate-unittest-v1.2.3.txt`（224 通过，1 跳过）。
- 说明：`run-state.json` 中 R2-10 任务的 `changed_files` 仍列旧文件名——那是 R2-10 执行当时的冻结历史记录，不改写；改名事实记在本文件与 FIX-R3 任务记录里。`R2_GATE.json` 与 `R2_DECISION.md` 早已引用 `gate-unittest-v1.2.0.txt`，现已同步为 `gate-unittest-v1.2.3.txt`。
- 局限如实记录：评审环境未能独立复跑全量测试（Python 3.13.5、缺 MCP SDK、执行时间限制）仍是已知局限；交付方证据为 ZIP 内 `gate-unittest-v1.2.3.txt`（224 通过、1 跳过）与 `acceptance-offline.json`（31 PASS），不得宣称评审方已复跑。

## 验证（全部实测）

- 全量 unittest：Ran **224 tests**，OK（skipped=1：root 下 chmod-000），见 `repo/reports/gate-unittest-v1.2.3.txt`。
- 验收 runner：exit 0，**31/31**（pass 31、fail 0、skip 0），`required_failed=[]`，见 `repo/reports/acceptance-offline.json`。
- 统计测试：`tests.test_statistics` 10/10 通过（含新增缺失 discordant 回归测试）。
- Manifest 独立重算：解压交付 ZIP 后对 MANIFEST.json 全部条目重算 SHA-256 并比对 → 全部一致（命令见完成报告）。
- 交付 ZIP：`RelayLint_R2_Live_v1.2.3_Delivery_2026-11-15.zip`（文件数、字节数、SHA-256、testzip 见本次 FIX-R3 完成报告与 Drive 上传）。

## 仍未解决

- **60 个 heldout 确认性任务**（60 × 3 臂，约 180 runs，约 4.5M tokens）未运行：需 Sam 定夺预算并冻结预注册 v1.3.0；R3 不启动。
- Claude Code adoption（blocked_external，需 Sam 的 PC）、hooks 未验证、Windows/macOS、竞品运行。
- **终审第 4 轮尚未进行**（同一 ChatGPT 对话，GPT-6 + Extra High，≤5 轮内）；GitHub 上传仍以终审 PASS 为条件，未上传。
- 评审环境未能独立复跑全量测试（见 P2-R3-05 局限说明）。
