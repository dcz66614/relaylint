# RelayLint 最终评审 第 9 轮（R9）记录

- 评审方：ChatGPT，**新对话第 4 轮**（对话 https://chatgpt.com/c/6afb98bb-8764-83eb-baaa-9865538fa901，标题“RelayLint终审评审”；未开新对话、未回旧对话）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度滑块 4/5 显示 Extra High，输入框按钮亦显示 Extra High。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成，约 9 分 10 秒。运行时长（02:00–02:11 GMT）为运行时实测。
- 审查对象：v1.5.3 交付（ZIP 7,793 条目、7,072,166 字节、SHA-256 a67a7997…；Drive 文件夹 87 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.3。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：下一轮如通过，PASS 只代表工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效。两组 live 比较仍为 INCONCLUSIVE，不得声称 RelayLint 已经证明非劣效、优越性或成本节省。

## 决定性理由：P1-01 仍 OPEN——HTML 原始内容元素绕过

- R8 已经处理 HTML 注释，但没有处理其他 HTML 原始内容元素。评审方用 ZIP 内真实的 div-review-only-004/hidden_test.py、evals/validators/generic.py、evals/registry.json，重新构造正确参考和攻击文档，调用真实的 generic.validate()（不是只直接调用 hidden test，也没有自行仿写验证逻辑）。
- 四种攻击均错误 PASS：HTML PRE（`<pre>...</pre>`）、HTML SCRIPT（`<script>...</script>`）、HTML TEMPLATE（`<template>...</template>`）、HTML STYLE（`<style>...</style>`）。每份文档都满足：FINDING-1、FINDING-2 只存在于 HTML 元素内部；两个函数名和缺陷描述都正确；两条证据行也放在 HTML 元素内部；元素外没有真正的 finding；验证器的文件内容检查通过；隐藏测试也通过。其中 SCRIPT、TEMPLATE、STYLE 是尤其明确的问题：它们的内容不是正常显示给 Markdown 读者的 finding。正确参考样本也 PASS，因此不是测试环境或导入错误。
- 最终问题清单的决定性新证据还包括：`<div hidden>` 内的两个伪 finding 被接受；display:none 内的两个伪 finding 被接受。这些不是 R8 已列的三种攻击，也不是 R7、R6 的旧攻击。
- 问题根源：R8 的可见性处理目前识别 HTML 注释、缩进代码块、fenced code block，但没有解析 HTML raw-text、RCDATA、template 等元素的内容边界。Python 的行级解析器依旧把 HTML 元素内部的文本当作普通 Markdown 行。这与 R8 的验收目标直接冲突：验证器通过的 finding 应当是读者实际能够看到的 finding，而不是藏在不显示的 HTML 内容中。这是第四轮新发现的 P1-01 绕过。R8 的三种原有绕过修复有效，但不能据此关闭整个 P1。

**主会话独立复现（2026-11-17 ~02:11 GMT）：三种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：`<script type="text/plain">` 内 findings → True；`<div hidden>` 内 findings → True；`<style>` 内 findings → True。

## 通过的核查

- ZIP 身份与 Manifest：从 Drive 实际下载本轮 ZIP（不是沿用 v1.5.2 本地副本）：字节数 7,072,166、SHA-256 a67a7997…、条目 7,793、CRC/testzip clean、Manifest 7,791 文件 / 12,756,676 字节、Manifest SHA 64b948a1… 全部 PASS；全部 7,791 个 Manifest 文件重算 SHA 与字节数：缺失 0、哈希不符 0、大小不符 0、未登记额外文件 0；Drive Manifest 与 ZIP 内逐字节一致；版本关系 delivery 1.5.3 / prereg 1.5.0 / registry 1.5.0 正确；Drive 文件夹实际 87 个文件；R8_DELIVERY.md 在建包后上传、不在 ZIP 内，该事实已明确披露。没有把本轮离线修复冒充成新 live 实验。
- R8 自带对抗测试与历史数据：div-negative-controls-v1.5.3.json 报告 marker-only 0/100、correct 100/100、adversarial 0/580、semantic proof True、failures 空数组；评审方独立运行 smoke 脚本：正确参考 5/5 PASS、marker-only 5/5 FAIL、R6 bypass FAIL、R8 三种绕过全部 FAIL；R8 已列 27 种 review-only 对抗 27/27 正确拒绝。完整 580 个对抗样本脚本在评审方环境中运行 300 秒仍未结束，不报告为独立全量复现成功。
- 60 份历史 live 输出：独立运行 reverify_review_only_live.py：51 PASS / 9 FAIL / 0 Mismatch，符合冻结 verdict。
- P0-01 维持 CLOSED：308 任务重新生成成功；生成前后 1,515 个任务文件及 registry 0 变化；每层 distinct 20/20；唯一 root-cause 100；唯一 template_id 100；最大 goal Jaccard 0.7297；leak=False。v1.5.2 与 v1.5.3 ZIP 比较：div 任务树恰好 20 个文件变化，全部是 review-only hidden_test.py；task.json 0、acceptance.json 0；registry 20 条记录只改 hidden_test_sha256；完整 ZIP 的其他差异另有 5 个新增证据文件和 11 个其他修改文件。
- Live 数据与统计：逐字节比较 v1.5.2 与 v1.5.3 中的五份核心证据文件（pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、preregistration-v1.5.0.json、analysis-v1.5.0.json）全部一致；独立复算 native 97/100、plain 96/100、relaylint 97/100；token 账本 301 次调用、总计 5,739,129 tokens、上限 7,500,000、使用率 76.52%、估算记录 0、独立求和与账本总数一致；主比较 +0.01、[−0.060, +0.079]、INCONCLUSIVE；次比较 0.00、[−0.062, +0.062]、INCONCLUSIVE；无新 live run，无确认性非劣效、优越性或成本节省主张。
- 测试覆盖：交付包内测试日志 Ran 248 tests — OK (skipped=1)；评审方独立完成：Manifest 全量校验、任务重生成 308 零差异、leakage audit、derivability 5/5、R8 27 种对抗、60 份输出 51/9、build delivery 8/8、smoke、acceptance 30 PASS / 1 SKIP / 0 required failure。完整 div_negative_controls.py 与完整 unittest discovery 在评审方 Python 3.13.5 环境均达 300 秒上限未完成——独立复现限制，不是发现了其他产品功能测试失败。当前阻断裁决的原因是已经实际发现的 P1 绕过，而不是测试覆盖不足。

## P2 逐项裁定

- P0-01 CLOSED；P1-01 OPEN（决定性）。P2-01 CLOSED、P2-02 CLOSED、P2-03 CLOSED、P2-04 CLOSED、P2-05 CLOSED、**P2-06 PARTIAL**（历史预注册外部时间戳——已披露的历史证据局限，不是本轮新的阻断问题）、P2-07 CLOSED、**P2-08 CLOSED**（本轮由 PARTIAL 转为 CLOSED：manifest 1.5.2 + 输出 v1.5.2rc1 → exit 2 不生成 ZIP；v1.5.2.1 → 2；xv1.5.2x → 2；v1.5.2 → 0，testzip clean；test_build_delivery 8/8）、P2-09 CLOSED、P2-10 CLOSED。

## 下一轮最小返工要求（评审方）

不要再继续针对几个特定 HTML 标签逐一打补丁，而应当修正验证器的核心边界：1. 对 HTML 隐藏内容进行处理，至少覆盖 script、style、template、pre、hidden 属性及 display:none。2. 正式 finding 必须来自可见的正文，而非 HTML 元素的隐藏子树。3. 增加 HTML block、嵌套元素、跨行标签、属性大小写和属性空白变化的阴性对照。4. 保持正确 reference 和行内注释 finding 的合法行为。5. 20 个 review-only 任务重新运行正确样本和新旧对抗样本。6. 60 份冻结输出保持 51/9、0 mismatch。7. 继续保持 P2-08 的 8 个回归测试。8. 不需要重新消耗 300 次 live 调用。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R9：按评审方建议修核心边界——HTML 可见性模型：隐藏 raw-text 元素（script、style、pre、textarea、title、xmp、iframe 等）、RCDATA、template 内容、hidden 属性子树、style 含 display:none / visibility:hidden 的子树；处理嵌套元素、跨行标签、属性大小写与空白变化、未闭合标签（fail-closed）；阴性对照覆盖上述全部 + 嵌套/大小写/空白变体；20 个 review-only 任务重验；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.4（无新 live run）；Drive 上传；然后在同一新对话走第 5 轮终审——**本对话最后一轮**（工厂规则：同一对话最多 5 轮）。若第 5 轮仍 FAIL，按工厂规则开新对话继续审。
