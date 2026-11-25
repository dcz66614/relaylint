# RelayLint 最终评审 第 6 轮（R6）记录

- 评审方：ChatGPT，**新对话第 1 轮**（旧对话 https://chatgpt.com/c/6afa1a86-0954-83eb-b135-611ca6d00bda 的 5 轮额度已用完，未复用）。
- 新对话地址：https://chatgpt.com/c/6afb98bb-8764-83eb-baaa-9865538fa901（标题“RelayLint终审评审”）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度滑块 4/5 显示 Extra High，输入框按钮亦显示 Extra High。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成，约 29 分 52 秒。运行时长（23:58–00:30 GMT）为运行时实测。
- 审查对象：v1.5.0 交付（ZIP 7,776 条目、6,949,652 字节、SHA-256 1254046c…；Drive 文件夹 69 个文件）。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.0。R4 对 v1.2.3 的 PASS 不受影响。**

裁决边界：工程修复通过 ≠ 确认性非劣效成立。即使 v1.5.0 的代码、测试、交付包、数据复算全部通过，两组比较仍然是 INCONCLUSIVE。因此若最终给予 PASS，其范围只能是经过核实的工程修复与交付验收，不能扩展为 RelayLint 已被统计证实具有非劣效性。

## 决定性理由：P1-01 未关闭（评审方实测绕过）

评审方没有直接接受 0/100 marker-only 阴性对照，而是尝试了更强的对抗输入。检查 `_render_review_only()` 后发现：四个语义断言（f1 函数名、f1 缺陷词、f2 函数名、legacy 词）针对的是整个 review.md（`lowered`），而不是分别提取 FINDING-1 和 FINDING-2 后验证对应关系。评审方以 div-review-only-004 为例实测：FINDING-1 只写 "something is wrong"，FINDING-2 只写 "something needs attention"，两条 finding 都带正确的证据文件行，在文档末尾的无关索引文字中另外列出两个函数名、缺陷关键词和 legacy——实际 validator 返回 PASS，两条 finding 本身都没有说明具体缺陷。评审方指出：现有 0/100 marker-only 结果仍然成立，但只证明原来的纯 marker 攻击被拦截，没有证明 finding 与函数、缺陷之间的语义对应关系；当前测试存在把关键词放在无关段落中即可通过的问题。修复要求：按 finding 分段验证，分别检查函数名和缺陷描述是否出现在对应 finding 中；最好增加错配、否定句、无关关键词和关键词堆砌的对抗阴性样本。

**主会话独立复现（2026-11-17 ~00:31 GMT）：绕过属实。** 本地用真实 hidden_test.py（div-review-only-004）对评审方描述的对抗 review.md 实测：FINDING-1 "something is wrong"、FINDING-2 "something needs attention"、证据行正确、关键词堆在文末无关索引段——validator 返回 True。P1-01 确实未关闭。

另：实际 60 份 review-only live 输出中，评审方没有发现通过验证但内容错误的情况：51 份通过输出均在对应 finding 中正确提及函数和缺陷。这只能证明本次模型输出正确，不能证明验证器足够强。

## 通过的核查

- ZIP 身份与 manifest：文件名、Drive 大小 6,949,652、本地大小一致、SHA-256 1254046c…、7,776 条目、CRC 全过。Manifest 7,774 条：路径唯一、大小与 SHA 全部匹配、缺失 0、不一致 0、总字节 12,186,991 重算一致。Drive 14 组独立证据文件与 ZIP 内对应文件逐字节一致（R5_HARD_SUMMARY、FIX_R5、analysis、CSV、preregistration、benchmark audit、negative controls、unittest 日志、pilot 原始数据、token ledger、LIVE_RUN、R2_GATE、run-state、MANIFEST）。
- P0-01 CLOSED：评审方独立检查生成机制与实际任务文件（div_scenarios.py 五组场景定义，五个 renderer 提供公共结构，不再把一个任务正文仅替换编号后复制 20 次）；独立重跑 div_leak_audit.py：五层 task.json / hidden_test.py 数字归一化 distinct 各 20/20，唯一 root-cause 100/100，唯一 template_id 100/100，最大层内 goal Jaccard 0.7297，数字剥离后最大 0.7714，跨家族最大 0.4000，共享 repo/root-cause 对 0，跨家族 marker 泄漏 0，hard-code 命中 0，退出码 0；独立生成复现：另一临时副本重跑 generate_tasks.py 得 308 任务，1,513 个任务文件 SHA-256 全部相同，registry.json 逐字节相同。但 100 个独立场景不意味着结果可自动推广到真实生产任务，结论仍限于这个合成任务池。
- 300 行原始数据与统计复算通过：300 行、300 唯一 run_id、300 任务/臂组合、300/300 completed、1 次尝试、exit 0、重试 0、超时 0、传输失败 0；各臂 97/96/97 复算一致；失败分布一致（9 个 review-only + 1 个 add-feature plain）。评审方重跑 analyze.py 与 analysis-v1.5.0.json、quality-cost-v1.5.0.csv 逐字节一致，并用独立 Beta 分布分位数复算 Clopper–Pearson 区间：主比较 +0.010、bootstrap [−0.020, +0.050]、保守区间 [−0.060441, +0.078650]、宽度 0.139091、discordant 2:1、INCONCLUSIVE；次比较 0.000、bootstrap [−0.030, +0.030]、保守区间 [−0.061993, +0.061993]、宽度 0.123987、discordant 1:1、INCONCLUSIVE。唯一未通过的条件是保守区间下界未超过 −0.05，统计程序没有把接近零的点估计当成非劣效证明，结论正确。
- 预注册程序一致性：v1.5.0 的 frozen_statistical_procedure 与 non_inferiority 区块与 v1.2.2 字段级完全一致；analyze.py 相对 R4 的差异只有 discordant 数量的类型/范围检查与 --preregistration-version 参数；v1.2.0/v1.3.0/v1.4.0 三轮历史分析重跑（默认版本参数）三份 JSON 与 CSV 均逐字节一致。
- Token 账本通过：正式 300 次 + 探针 1 次 = 301 次调用；正式 5,713,568 + 探针 25,561 = 5,739,129；估算行 0；上限 7,500,000（76.5%）；逐条 token 与账本一致；分臂 native 1,810,936、plain 1,917,466、relaylint 1,985,166（比 plain 多 67,700，约 3.53%）；费用 null，未把未知当零，无成本节省主张。
- v1.2.3 原件核查：评审方从 Drive 下载原 v1.2.3 ZIP：1,471,565 字节、1,246 条目、SHA-256 1602a641…、完整性 PASS。Drive 原件未被覆盖。评审方无法直接检查本地磁盘，故不能独立证明本地恢复操作本身。

## P2 逐项裁定

- P2-01 类型与范围检查 — CLOSED。P2-02 历史记录标注 — PARTIAL：R2_GATE.json 的 live_hard 对象仍保留 non_inferiority: pass 与 key_finding 中的 PASS 表述；虽有 r5_interpretation 说明 R5 已作废确认性结论，但结构化字段本身没有 historical_voided 一类明确状态。建议将整个旧 R4 block 明确标记为历史、非确认性结果。P2-03 R4 历史 diff 统计 — PARTIAL：评审方直接比较 Drive 中的 R3 v1.3.0 与 R4 v1.4.0 ZIP：新增 2,697、删除 0、修改 16（R4_HARD_SUMMARY.md 写的是 14 个）。漏掉的两个实际变化文件：repo/reports/concurrency.json（临时路径变化）；repo/tests/test_eval_oracles.py（任务数量从 108 更新到 208）。其余两项修正正确（正式运行平均 20,263；含探针平均 20,281；marker-only 4/5 更正合理）。文档准确性问题，不影响 v1.5.0 的 300 行分析。P2-04 preregistration-version 参数 — CLOSED。P2-05 阴性对照及 smoke 入包 — CLOSED。
- 新增 P2-06 预注册外部时间戳证明不足 — OPEN：ZIP 内 preregistration-v1.5.0.json 文件修改时间 22:20:02Z，探针首次调用约 22:27:54Z，第一条正式记录 22:27:58Z；但 Drive 上的 v1.5.0 预注册文件创建时间 23:49:16Z，版本历史只有这一条；R2_GATE.json 与 run-state.json 的版本历史也没有 R5 运行开始前的 v1.5.0 预注册版本。本地文件时间支持预注册先于运行约 7 分 52 秒，但 Drive 没有提供运行前的独立时间戳证明。这不能证明预注册是事后修改的，也不能把本地时间戳当作不可篡改的外部证明。
- P2-07 Delivery 摘要残留占位文字 — OPEN：R5_HARD_SUMMARY.md 的 Delivery 段仍要求交付协调者以后补充文件数、字节数、SHA-256 和上传结果；实际数字在 Drive 侧的 R5_DELIVERY.md，但该文件不在 ZIP 内，摘要中指向的 repo/reports/R5_DELIVERY.md 也不在 ZIP 内。
- P2-08 build_delivery 默认路径风险 — OPEN：tools/build_delivery.py 的默认 --out 仍指向 v1.2.3 ZIP，下一轮若不显式传 --out 仍可能覆盖旧版本。
- P2-09 analyze.py 缺失输入静默返回 — OPEN：传入不存在的 --live 路径时返回 no_evidence 但退出码为 0，应区分文件不存在和合法的空数据集。
- P2-10 v1.5 分析文件保留旧版本 arm 说明 — OPEN：analysis-v1.5.0.json 的 baseline_label_note 仍提及 pilot-v1.2.0.jsonl 的旧 arm 标签，当前实际数据是 v1.5.0；数值不受影响，但来源说明不准确。
- 无新的 P0。

## 独立测试覆盖限制（非失败）

评审方环境 Python 3.13.5（交付环境 3.12.3），无 MCP SDK；独立执行验收 30 PASS、1 SKIP（AC-27），无 required failure；完整 unittest discovery 达 240 秒上限未能完整结束；关键模块单独复跑通过（div_derivable 5/5、statistics 11/11、registry、hard、heldout、pilot、evidence、execution，两项 replay 核心测试单独通过；高调用量 replay aggregation 测试未能在上限内完成）；包内 smoke 测试独立执行：正确样本 5/5 PASS，marker-only 5/5 FAIL；100 任务完整 negative-control 报告存在（marker-only 0/100 PASS、正确工作目录 100/100 PASS），但评审方自己的完整 100 任务重跑也遇到了执行时限（页面提取截断）。完整测试通过有交付环境记录支持，但未被评审方在当前环境中完整独立复现——验证覆盖限制，不等于测试失败。

## PASS 的定义（评审方建议）

即使修复 P1-01 并通过下一轮复审，PASS 应严格定义为：工程修复 + 离线工程验收 + 交付完整性通过。不能定义为确认性非劣效通过（主次比较均为 INCONCLUSIVE；保守区间下界未超过 −0.05；成功率 96–97% 高于原设计 80–90%，有效 discordant 对不足；未证明优于任何基线；成本节省未证明）。Windows/macOS、Claude Code（blocked_external）、生命周期 hooks 与竞品运行仍未验证，不能被当前 Linux/Codex 环境的通过结果替代。下一轮最重要的工作不是再次跑 300 次 live，而是先修复 P1-01：按 FINDING-1、FINDING-2 分别验证函数、缺陷类别、证据和具体诊断，并增加错配、否定句、无关段落关键词堆砌等对抗阴性样本。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R6：修 P1-01（按 finding 分段验证 + 对抗阴性样本）与 P2-02/P2-03/P2-06/P2-07/P2-08/P2-09/P2-10；新验证器在既有 60 份 review-only live 输出上重验（应与原 51 过 / 9 败一致）；全量测试与验收；新交付包（无新 live run，评审方明确不需重跑 300 次）；Drive 上传；然后在同一新对话走第 2 轮终审。
- 分叉决定（更难的池 / 更大的 n / 收窄主张）暂缓：评审方已明确 PASS 范围只能是工程修复 + 离线验收 + 交付完整性，不包括确认性非劣效——收窄主张的方向已由评审方框定；更难的池/更大的 n 只有在 Sam 决定追求确认性非劣效时才需要。
