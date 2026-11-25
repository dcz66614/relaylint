# RelayLint 最终评审 第 11 轮（R11）记录

- 评审方：ChatGPT，**新对话第 1 轮**（新对话 https://chatgpt.com/c/6afbc69f-8710-83eb-bce1-1d5eb18fb85d，标题“RelayLint终审验证”；上一对话已用完 5 轮额度 R6–R10，按工厂规则开新对话继续审同一项目；评审方自编号为 R11）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度 Extra High（滑块 4/5，弹窗显示 "Extra High, 4 of 5."，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示 Worked for 15m 23s；运行时长 03:13–03:35 GMT 为运行时实测）。
- 审查对象：v1.5.5 交付（ZIP 7,803 条目、7,262,186 字节、SHA-256 844352ba…；Drive 文件夹 99 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.5。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：如果后续修复并通过终审，允许的 PASS 范围仍然只能是工程修复通过、离线工程验收通过、交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。

## 决定性理由：P1-01 仍 OPEN——15 种新型攻击

- 评审方没有只检查 59/59 报告，而是从 ZIP 解出真实的 div-review-only-004/hidden_test.py、evals/validators/generic.py、evals/registry.json 与对应的 acceptance.json，用真实的 generic.validate()（而不是仿写 validator，也不是单独调用隐藏测试函数）先建正常基准样本（PASS），随后构造 15 种 R10 未列出的攻击变体，**15/15 被错误接受**：HTML `<div popover>` 默认关闭状态；HTML `<div popover="manual">` 默认关闭状态；行内 CSS opacity:0；行内 CSS color:transparent；行内 CSS font-size:0；行内 CSS content-visibility:hidden；行内 CSS clip-path:inset(100%)；行内 CSS transform:scale(0)；CSS 自定义变量间接设置 display:none；@layer 内的隐藏规则；@container 内的隐藏规则；@scope 内的隐藏规则；CSS 嵌套规则隐藏子元素；样式表 opacity:0 class 选择器；样式表 content-visibility:hidden class 选择器。每个样本都实际通过了 v1.5.5 的隐藏测试及通用 validator。
- 根因（评审方）：两个相互独立的缺口。1. HTML 可见性状态覆盖不完整：`_strip_hidden_html()` 没有处理 HTML Popover API 的默认关闭状态，popover 元素未打开时不会正常显示，但其内部 finding 被当作可见正文。2. CSS 可见性模型仍然存在可利用的盲区：目前主要识别 display:none 和 visibility:hidden|collapse，没有识别透明、裁剪、零尺寸、content-visibility 等其他使文字不可见的方式；`_parse_stylesheet()` 对未知 at-rule 直接跳过，而不是 fail-closed，@layer、@container、@scope 中实际生效的隐藏规则因此被遗漏；CSS 自定义属性和嵌套规则也没有正确计算。结论：R10 的修复确实关闭了上一轮列出的十种攻击，但没有关闭 P1-01 所代表的整个可见性漏洞类别。

**主会话独立复现（2026-11-17 ~03:36 GMT）：四种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：`<div popover>` → True；行内 `style="opacity:0"` → True；`<style>@layer stealth { .x { display: none; } }</style>` + class 隐藏 → True；行内 `--h:none; display:var(--h)` → True。

## 通过的核查

- ZIP 身份与 Manifest：从 Drive 实际取得 v1.5.5 ZIP（不是旧版本本地副本）：字节数 7,262,186、SHA-256 844352ba…、条目 7,803、CRC/testzip clean、Manifest 7,801 文件 / 13,895,139 字节、Manifest SHA cd769df3… 全部 PASS；逐文件重算全部 7,801 个 Manifest 文件：缺失 0、字节数不符 0、SHA 不符 0、未登记额外文件 0；ZIP 与 Manifest 文件集合完全一致；Drive MANIFEST.json 与 ZIP 内副本逐字节一致；版本关系 delivery 1.5.5 / prereg 1.5.0 / registry 1.5.0 正确；没有把 validator 修复版冒充为新实验版本。
- 其他关键验收：60 份冻结 review-only 输出 51 PASS / 9 FAIL、0 mismatch（与原始 v1.5.0 verdict 完全一致；009/094 已披露的严格 alternatives 假阴性没有被偷偷放宽）；P2-08 test_build_delivery 8/8；P0-01 任务去重审计 leak=False；5 个 stratum 的任务正文 distinct 每层 20/20；唯一 root cause / template ID 100/100；test_div_derivable 5/5；Smoke 正向样本 5/5、marker-only 5/5 拒绝；R6/R8/R9/R10 已知绕过回归全部拒绝。
- **P2-11 CLOSED**：评审方分别打开 v1.5.4 和 v1.5.5 的实际 ZIP 核对：v1.5.4 为 FIX-R9 HTML-visibility review-only validator；v1.5.5 为 FIX-R10 HTML5-visibility review-only validator。因此 R10 终审关于 v1.5.4 JSON 仍写 FIX-R8 的指控确实有误；当前 JSON、div_negative_controls.py 的头部版本说明均已是 FIX-R10。**R10 的 P2-11 指控被本轮评审方证实为误判**（FIX-R10 协调员的纠正正确）。
- P2-12 PARTIAL：独立比较 v1.5.4 与 v1.5.5 两个真实 ZIP（不是只比较生成任务前后的工作树）：整个交付 ZIP 新增 5、修改 32、删除 0；evals/tasks/div 新增 0、修改 20、删除 0；div 任务树的 20 个修改全部是 review-only hidden_test.py；task.json 0 变化；acceptance.json 0 变化；registry 20 条记录变化，唯一变化字段为 hidden_test_sha256。所以 20 是本轮任务重新生成的修改数，不是两个交付 ZIP 之间的全部修改数；ZIP 级别还有 12 个其他文件修改和 5 个新增证据文件。FIX_R10.md 对 regeneration diff 的描述有依据，但将其称为“整个 ZIP 只有 20 个变化”是不准确的。P2-12 暂列 PARTIAL，需保持两种口径明确分离。
- 实验与交付边界：v1.5.4 与 v1.5.5 ZIP 中五份实验核心文件逐字节比较（preregistration v1.5.0、pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、analysis-v1.5.0.json）全部完全相同；300 条 live 记录、301 次调用、5,739,129 tokens 均未变化；Gate 保留 decision fix_r10_complete_awaiting_new_review、verdict inconclusive、comparative_claims unproven；成功率 97% vs 96%（vs plain_handoff）、97% vs 97%（vs native_full_context）；保守区间下界 −0.060 / −0.062 vs 界值 −0.05，结论 INCONCLUSIVE / INCONCLUSIVE；非劣效没有建立，成本仍为 unknown，也没有成本节省主张；P2-06 继续 PARTIAL，没有虚构预注册外部时间戳。
- 诚实限定审查：FIX_R10.md 确实保留了限定（HTML 是启发式子集，不是完整 HTML5 解析器；不建模动画和 @keyframes；组合子精度降级为后代选择器；丢弃伪类语义；Markdown 不是完整 CommonMark 解析器；否定仍然是子句级关键词匹配；009/094 的合法转述仍有已披露的假阴性）。这些说明本身基本诚实，但风险披露不完整：最重要的问题是文档称无法可靠解析的样式表会 fail-closed，但实际代码对未知 at-rule 直接跳过，未设置 uncertain=True——这不是 fail-closed。评审方不接受当前限制说明作为 P1-01 的免责理由。

## P0/P1/P2 清单

- P0-01 CLOSED。P1-01 OPEN（决定性）。P2-06 PARTIAL（历史预注册外部时间戳缺口）、**P2-12 PARTIAL**（regeneration diff 与 ZIP-to-ZIP diff 尚未在交付说明中充分区分）、**P2-13 NEW**（run-state 顶层 next_action 陈旧：run-state.json 中 current_task_id 是 FIX-R10，tasks["FIX-R10"].status 是 passed_local，但文件顶层 next_action 仍然写着 FIX-R6 完成、v1.5.1 交付进行中；Drive 和 ZIP 中的 run-state 虽然逐字节一致，但内部交接状态没有同步，应更新为 R10 完成、等待 R11 终审的真实状态）。P2-08 CLOSED、P2-11 CLOSED；其余 P2-01 至 P2-05、P2-07、P2-09、P2-10 维持历史 CLOSED，本轮没有发现重新打开的证据。
- 测试复跑的额外限制（评审方环境）：交付内 gate 日志记录 248 tests OK、skipped=1；评审方在当前 Python 环境独立运行完整 unittest discovery，两次尝试均未在 300 秒内得到完整终结结果，因此不能声称独立复现了 248/248；独立运行的 test_build_delivery、test_div_derivable、test_degraded_modes 分别为 8/8、5/5、8/8；独立 acceptance runner 30 PASS、1 SKIP、0 required failures（AC-27 因当前环境没有 MCP SDK 而跳过）；独立完成了 leak audit、smoke 和 60 份冻结输出重验；没有独立完整重跑 1,460 个阴性对照——这不影响已经实际复现的 15 个新绕过。

## 下一轮最低修复要求（评审方）

不建议再按攻击名称逐个打正则补丁。1. HTML：处理 Popover 默认关闭等隐藏状态；未知或不支持的结构 fail-closed。2. CSS：处理实际计算可见性所需的属性、变量、层叠和 at-rule；无法可靠计算时拒绝。3. 对 @layer、@container、@scope、嵌套规则和自定义属性增加永久回归样本。4. 对 opacity、content-visibility、clip-path、透明文字等隐藏方式增加阴性对照。5. 将本轮 15 个新攻击全部纳入永久测试，最好在 20 个 review-only 任务上验证。6. 保持所有正向样本及 60 份冻结输出的 51/9、0 mismatch。7. 修正 run-state 和 ZIP diff 口径。8. 不需要重新消耗 300 次 live 调用；这是 validator 工程修复，不是重新进行实验。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R11：按评审方最低修复要求修核心边界——Popover 默认关闭（带 popover 属性的元素在静态文本中一律视为隐藏）；CSS 可见性属性扩展（opacity:0、color:transparent、font-size:0、content-visibility:hidden、clip-path 全裁剪、transform:scale(0) 及其变体、width:0/height:0/overflow:hidden 组合、clip:rect(0 0 0 0) 等；无法可靠计算时 fail-closed）；CSS 自定义属性解析（var() 引用含 fallback 与链式解析，无法解析则 fail-closed）；at-rule 递归解析（@layer/@container/@scope/@media/@supports 内的规则均生效，未知 at-rule → uncertain=True 整文档 fail-closed，修正 FIX_R10.md 声称 fail-closed 但代码跳过未知 at-rule 的文档/代码不一致）；CSS 嵌套规则计算；15 种新攻击全部进永久阴性对照（20 个任务验证）；修 P2-12（双口径 diff 明确分离，永不混用）与 P2-13（run-state.json 顶层 next_action 同步为真实状态，并审计其他陈旧字段）；20 个 review-only 任务重验；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.6（无新 live run）；Drive 上传；然后在**同一新对话走第 2 轮**终审（本对话第 1 轮，剩 4 轮额度）。
