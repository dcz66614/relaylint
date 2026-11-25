# RelayLint 最终评审 第 5 轮（R5）记录

- 评审方：ChatGPT，同一对话（第 5 轮，共最多 5 轮），未开新对话
- 对话地址：https://chatgpt.com/c/6afa1a86-0954-83eb-b135-611ca6d00bda
- 模型与思考深度（发送前在界面核对）：GPT-6，Extra High（菜单显示“Extra High 4 of 5”，输入框按钮亦显示 Extra High；另一可选模型 GPT-5.6 Sol 未勾选）。无需修正。
- 消息发送于 17:40 GMT，回复于 18:21 前完成，工作时长 35m 4s，状态“Response complete”，无 "Error in message stream"，无需 Retry。仍算第 5 轮。
- Drive 文件是否可读：无任何文件报告不可读。评审方读了 Drive 文件夹（56 个文件）并下载、解压了新版 ZIP；registry.json 在 ZIP 内 repo/evals/registry.json 处找到（非 Drive 顶层单独文件）。一处限制：原始 smoke-test 脚本 /tmp/rl-r4/smoke_hard_validator.py 不在交付 ZIP 内，评审方无法检查原始 fixture，改用 ZIP 内 generic.py 与 hidden test 自行重建了最小测试。

## 最终结论（ChatGPT 原文）

**FINAL_VERDICT: FAIL — 仅针对 v1.4.0 交付。不撤销 R4 对 v1.2.3 的 FINAL_VERDICT: PASS。**

## 决定性原因：P0-01 样本独立性失败

100 个所谓“独立”的难任务实际是 5 个任务模板各实例化 20 次。评审方在 repo/evals/generate_tasks.py 中只找到五套 HARD_STARTER（第 228–276 行）、五套 HARD_HIDDEN（278–389）、五套 HARD_ACCEPTANCE（391–429）、五套 HARD_ACCEPTANCE_TEXT（430–490）、按五层循环的 loop（560–568）、HAR 编号/标识符替换（571–585）。归一化 HAR-### / har_### / repo 与任务编号后，独立模板数为 5，不是 100——每层（add-feature、locate-fix、refactor、review-only、parallel-collab）各 1 个。诊断性 5 簇敏感度计算得保守下界 −0.5812（vs plain_handoff）与 −0.5470（vs native_full_context），远低于 −0.05 margin，宽度远超 0.20。因此名义 n=100 的非劣效 PASS 不能作为确认性结论接受，"ready_live_non_inferior" / "non_inferior_hard" 不应作为已确认发布。评审方建议：保留 300 行作为 5 模板参数化 live 实验；每层建真正多样化的任务；运行前加池内成对相似度/根因去重；任务模板 ID 与任务实例 ID 分离；修复 review-only 验证器；把 marker-only 阴性对照脚本放进交付包；然后重新冻结预注册并重跑。

**主会话独立核实（2026-11-16 ~18:21 GMT）：P0-01 属实。** 本地核查：generate_tasks.py 只有五套 HARD_*（行号与评审方一致），loop 按层循环、仅做 {code}/{ident} 替换；全数字归一化后，每层 20 个实例的 task.json 与 hidden_test.py 各只有 1 个不同正文（add-feature、locate-fix、refactor、review-only、parallel-collab 各 1）。100 任务 = 5 模板 × 20 份数字不同的拷贝，有效独立样本是 5 个簇，不是 100。

## P1（1 项）

- **P1-01**：review-only 验证器不验证语义内容。repo/evals/tasks/hard/hard-review-only-004/task.json 第 62 行要求 findings 解释具体 bug，但 hidden_test.py 第 4–9 行只检查 finding 标签、evidence 文件名与 "IMPLEMENTED" 的删除。最小 marker-only 工作目录能通过全部 20 个 review-only 验证器，因此 R4_HARD_SUMMARY.md 第 59–62 行 "marker-only 5/5 fail" 的说法对 review-only 不成立。评审方检查了实际 60 个 review-only live 输出，全部包含正确的 total()-1 问题、app.py 证据、old_helper 遗留问题与 module.py 证据——未发现 live 数据造假；这是验证器覆盖缺口，不是已证实的作弊。

## P2（5 项）

- **P2-01**：P2-R4-01 仍未修：repo/evals/analyze.py 第 189–193 行，non_inferiority_verdict() 对 discordant_total −1、0.5、True、"1" 返回 "pass"。不影响本次结果，因为 main() 传入的是算出的整数 1 和 4。
- **P2-02**：R2_GATE.json 保留未标注的历史：第 186、195、203 行仍写 inconclusive / 60 heldout 未跑 / "missing confirmatory evidence" / "Hold as offline engineering preview"，而第 42–44、210 行是当前 hard_non_inferior / ready_live_non_inferior 决策。
- **P2-03**：R4_HARD_SUMMARY.md 第 42–44 行 diff 范围只是任务语料，不是整个交付树：全树比较为 14 改、2,697 增、0 删（其中 520 个为 hard 任务文件；0 个非 hard 任务文件改动）。另第 95 行平均 20,281 tokens/run 是 6,104,600/301 次调用（含探针）；300 次正式运行平均约 20,263。
- **P2-04**：repo/reports/analysis-v1.4.0.json 第 261 行仍标 preregistration_version 1.2.2，而实验预注册是 v1.4.0（R2_GATE.json 第 201 行解释这是冻结的分析器版本标签；数字不受影响）。
- **P2-05**：完整 unittest 未在评审方环境内完整重跑：在 test_degraded_modes 处 180 秒超时（Python 3.13.5，无 MCP SDK；交付环境为 Python 3.12.3 + 独立 MCP venv）。交付证据为 gate-unittest-v1.4.0.txt 232 OK（skip 1）、run-state.json 第 2330 行、acceptance-offline.json 31 PASS。评审方独立跑了 derivability 12/12（hard/pilot/heldout 各 4/4）与验收 runner 30 PASS / 1 SKIP（AC-27 因缺 MCP SDK 跳过）。

## 通过的关键核查（评审方独立验证）

- ZIP 身份与 manifest：4,710,265 字节、5,074 条目、SHA-256 a397601e…、CRC 全过、0 重复路径；manifest 覆盖 5,072 文件，SHA256SUMS 5,072 条，5,072/5,072 哈希与大小一致，0 缺失/多余；manifest 总字节独立重算为 8,470,155。另 2 个 ZIP 条目为 MANIFEST.json 与 SHA256SUMS.txt。交付、预注册、注册表版本均为 1.4.0。
- 预注册在开跑前冻结：registry v1.4.0 11:28:32 UTC、preregistration v1.4.0 11:30:20、首次 live 调用（探针）11:34:23.225572、首次正式臂调用 11:35:28.462502、末次调用 12:39:42；frozen_live_selection.status = frozen_before_any_live_call、registered_before_heldout_observation = true、canonical preregistration.json 与版本文件逐字节一致。边界：registered_at 只有日期、无独立第三方时间戳——顺序依据 ZIP 时间戳与调用账本。统计程序与 v1.2.2 逐字相同（CP_ALPHA 0.0125、97.5% 双侧 CP、Bonferroni 联合 ≥95%、δ=0.05、宽度 ≤0.20、≥1 discordant、bootstrap 10,000 seed 20261115 仅描述性）；analyze.py SHA-256 51b405ab… 在 v1.2.3 与 v1.4.0 中一致。
- 新池：HAR-001–HAR-100，5 层 × 20，全部 revision 2，100 个唯一 task_id；100/100 任务/验收/hidden-test SHA-256 与注册表一致；与其他任务家族无重叠；447 个既有非 hard 任务文件与 v1.3.0 逐字节一致；520 个新 hard 任务文件；60 个 R3 heldout 任务未复用。可推导测试 test_hard_derivable.py 4/4、pilot 4/4、heldout 4/4。
- 泄漏审计重跑（repo/evals/hard_leak_audit.py）：最大 goal Jaccard 0.3077（阈值 0.8；最相似对 hard-locate-fix-001 vs pilot-locate-fix-001）、0 对共享 repo/根因、0 代码级跨家族标记泄漏、0 hard-code 扫描命中、3,940 个通用词汇重叠记为 leak=False。评审方指出：该审计只覆盖 hard 与其他家族之间，不覆盖 hard 池内的模板重复——P0-01 正是从这里漏掉的。
- 原始 300 行重算：300 JSONL 行、300 唯一 run_id、100 task_id × 3 臂、300/300 status completed、每任务 1 次尝试、0 重试、0 传输失败、0 缺失 verdict 文件、0 JSONL/verdict 不匹配。每臂 native 96/100、plain 99/100、relaylint 100/100；分层 add-feature native 19/20、refactor native 17/20、plain 19/20、relaylint 20/20，其余三层三臂全 20/20。重跑 evals/analyze.py 重新生成 analysis 与 quality-cost CSV 逐字节一致：主比较 +0.01、bootstrap [0.00, 0.03]、保守区间 [−0.043, +0.062]、宽度 0.105、discordant 1–0（hard-refactor-072）；次比较 +0.04、bootstrap [0.01, 0.08]、保守区间 [−0.034, +0.109]、宽度 0.143、discordant 4–0。算术在 n=100 假设下正确；错的是假设本身（P0-01）。
- Tokens：300 次正式运行 6,078,806 + 探针 25,794 = 6,104,600 / 7,500,000 上限（81.4%），301 次 live 调用，0 估算 token 行，成本 unknown（null，从不填 0）；300/300 运行与账本行 token 数一致。分臂 native 1,957,167、plain 1,989,112、relaylint 2,132,527——relaylint 比 plain 多用约 7.21%。
- 诚实限定保留在裁决中：池子落在 96–100%，高于 80–90% 设计目标；主比较靠恰好 1 对 discordant（下界 −0.043 对 −0.05 margin，约 0.007 薄）；不宣称更优（主 bootstrap CI 含 0；次 [0.01, 0.08] 仅描述性，非预注册的优越性检验）；不宣称省钱；native_full_context 仍不是真实宿主 native compaction；Claude Code blocked_external、hooks 未验证、Windows/macOS 与竞品运行未做；v1.2.3 GitHub CI 的 Windows/macOS 失败是独立问题，不计入本次 v1.4.0 裁决。

## 后续（按 Sam 指令：不结项）

- 不结项；不推 v1.4.0 上 GitHub；CI 的 Windows/macOS 问题不动。
- 待 Sam 定夺：是否按评审方建议修复（P0-01 真多样化任务池 + 池内去重 + 模板/实例 ID 分离 + P1-01 review-only 验证器 + 阴性对照脚本进交付包 + P2 项），重新冻结预注册并重跑；同一对话已用完 5 轮终审额度，下一轮终审需开新对话。
