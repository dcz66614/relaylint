# R3 之后：下一步选项（决策输入，非结论）

> 用冻结的 `evals/analyze.py`（`clopper_pearson` + `non_inferiority_verdict`，CP_ALPHA 0.0125，δ=0.05，宽度 ≤0.20，≥1 discordant）直接算出。n 为 base 任务数；(b, c) = （仅 relaylint 赢的任务数，仅基线赢的任务数）。Token 估算按 heldout 实测均值 23,763/run（每任务 3 臂 ≈ 71,289 tokens）。

## 关键事实（先于选项）

1. **主比较（relaylint vs plain_handoff）当前是 (0, 0)：两臂 60/60 全对。按冻结规则，0 discordant 是 fail-closed——任何 n 下都不可能 pass。** 下界在 n≥90 时其实已过 −0.05（n=90 时 [−0.048, +0.048]），但 discordant=0 这一条就判 inconclusive。想让主比较通过，必须出现至少一个能区分两臂的任务。
2. 次比较（vs native_full_context）当前是 (1, 0)，下界 −0.070，差一点：**同样模式下 n=90 即可 pass**（[−0.047, +0.069]，宽度 0.116）。
3. 成功率顶格（179/180）是根本问题：任务太简单，成功率测不出差别。

## 各模式下最小 pass 的 n（δ=0.05）

| 模式 (b, c) | n=60 | n=80 | n=90 | n=100 | n=120 | n=150 |
|---|---|---|---|---|---|---|
| (0, 0) 两臂全对 | inconclusive | inconclusive | inconclusive* | inconclusive* | inconclusive* | inconclusive* |
| (1, 0) relaylint 赢 1 输 0 | inconclusive | inconclusive | **pass** | **pass** | **pass** | **pass** |
| (1, 1) 各赢 1 | inconclusive | inconclusive | inconclusive | inconclusive | inconclusive | **pass** |
| (2, 0) relaylint 赢 2 输 0 | inconclusive | inconclusive | **pass** | **pass** | **pass** | **pass** |
| (2, 1) | inconclusive | inconclusive | inconclusive | inconclusive | inconclusive | **pass** |
| (3, 0) relaylint 赢 3 输 0 | inconclusive | **pass** | **pass** | **pass** | **pass** | **pass** |

\* (0, 0) 在 n≥90 时下界已过 −0.05，但 discordant=0 仍判 inconclusive。

## Token 估算（全新任务池，三臂）

- n=90：约 6.4M tokens；n=100：约 7.1M；n=120：约 8.6M；n=150：约 10.7M。
- 费用始终 unknown（gpt-6-luna 无公开价格）。

## 选项

- **A. 新一轮确认性运行，n≈100，全新任务池，规则不变（δ=0.05）。** 约 7.1M tokens。仅当新池里出现 ≥1 个 relaylint-only discordant 且下界过 −0.05 时才 pass；若两臂再次全对，仍 inconclusive。新预注册 v1.4.0 须在任何 live run 之前冻结。
- **B. 改 margin（δ=0.10）再跑。** n=60 时 (1, 0) 已可 pass，但 (0, 0) 仍因 discordant=0 过不了。且注意：δ 是设计选择，跑完看到数据再改属于事后调整；只能在新一轮开始前、预注册里写死。不能用它“抢救”已收集的主比较数据。
- **C. 改设计：更难的任务池。** 成功率降到 ~80–90% 时 discordant 对自然出现，区间才有区分力；n 需求与上表同类模式一致。这是最符合统计直觉的方向，但要新建任务池并重新验证可推导性。
- **D. 接受 inconclusive，收尾。** R3 即最终结论：RelayLint 未输任何任务，但按预注册保守规则无法宣告非劣效。v1.3.0 按原样上 GitHub（诚实范围声明），不再追加运行。

## 决定权在 Sam

以上任何一轮新运行都需要新的预注册冻结 + 预算批准。60 个 heldout 任务已用过（不再是 pristine heldout）；是否复用、扩充或全新造池，属于新预注册的设计决策，不在本文件内定。
