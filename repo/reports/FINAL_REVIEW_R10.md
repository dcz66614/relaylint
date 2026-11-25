# RelayLint 最终评审 第 10 轮（R10）记录

- 评审方：ChatGPT，**新对话第 5 轮——本对话最后一轮**（对话 https://chatgpt.com/c/6afb98bb-8764-83eb-baaa-9865538fa901，标题“RelayLint终审评审”；未开新对话、未回旧对话）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度滑块 4/5 显示 Extra High，输入框按钮亦显示 Extra High。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成，约 11 分 18 秒。运行时长（02:29–02:45 GMT）为运行时实测。
- 审查对象：v1.5.4 交付（ZIP 7,798 条目、7,129,452 字节、SHA-256 a2ccc710…；Drive 文件夹 93 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.4。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：如果下一轮通过，PASS 仅代表工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效。当前两组 live 比较仍为 INCONCLUSIVE（−0.060 未超过 −0.05；−0.062 未超过 −0.05），不得宣称 RelayLint 已经证明非劣效、优越性或成本节省。

## 决定性理由：P1-01 仍 OPEN——10 种新型攻击

- 评审方检查新生成的 div-review-only-004/hidden_test.py，通过真实的 evals/validators/generic.py 执行攻击和正确样本。R9 的隐藏 HTML 处理确实比 R8 完整，但仍有新的边界问题。
- 本轮独立构造的攻击（均为实际运行结果）：关闭状态的 `<dialog>` 预期 FAIL、实测 PASS；hidden div 中使用非法关闭标签 `</ div>` 预期 FAIL、实测 PASS；script 中使用非法关闭标签 `</ script>` 预期 FAIL、实测 PASS；CSS 注释绕过 display:/**/none 预期 FAIL、实测 PASS；CSS 注释绕过 visibility:/**/hidden 预期 FAIL、实测 PASS；`<style>` 样式表通过 class 隐藏 finding 预期 FAIL、实测 PASS；`<style>` 样式表通过 id 隐藏 finding 预期 FAIL、实测 PASS。
- 攻击 A——关闭状态的 dialog：没有 open 属性的 dialog 默认不显示，当前 validator 没有将其作为隐藏子树处理，两个 finding 都被接受。
- 攻击 B——伪造关闭标签：`<div hidden> </div> - FINDING-1: ... - FINDING-2: ...`——`</ div>` 不是合法的 HTML 结束标签，浏览器不会因此关闭 hidden div。但 `_parse_html_tag()` 允许 `</` 后出现空白，于是错误地弹出了 hidden 元素，后面的 finding 被判为可见。
- 攻击 C——script 的伪关闭标签：`<script type="text/plain"></ script>-FINDING-1:...-FINDING-2:...`——HTML raw-text 结束标签不允许在 `/` 与标签名之间插入空白，实际内容仍处于 script 的 raw-text 区域。但当前关闭标签正则允许这种写法，导致 hidden 状态提前解除。这两项直接违反了 R9 自己声明的 fail-closed 原则：非法关闭标签不能解除未闭合隐藏元素的隐藏状态。
- CSS 隐藏问题：CSS 注释可以分隔 display: 与 none，但浏览器仍会正确解析隐藏规则；`<style>` 元素本身虽然被剥离，其内部样式表仍可能对其他元素生效。因此，不能仅仅因为 `<style>` 标签的内容已经被空白化，就认为它对文档可见性的影响已经消失。
- 额外攻击：3.1 HTML 实体编码——三个合法 HTML 属性值 `<div style="display&#58;none">`、`<div style="display&colon;none">`、`<div style="display:n&#111;ne">`——HTML 解析器会将它们分别解码为 display:none（评审方用 lxml 独立检查，三种都得到 display:none）。但 R9 的 `_parse_html_tag()` 没有解码属性值，`_style_hidden()` 因而无法识别隐藏规则。三个攻击文档均得到 generic.validate() = PASS。3.2 CSS 注释——两种 CSS 声明均能被 CSS 解析器识别（评审方用 tinycss2 检查，均解析为有效 Declaration）：`display:/**/none`、`visibility:/**/hidden`，实际结果两种攻击均 PASS。3.3 样式表选择器——`<style>.stealth{display:none;}</style> <div class="stealth"> - FINDING-1: ... - FINDING-2: ...`——R9 会空白化 style 元素内容，但没有计算样式表对其他元素的影响；同样的攻击使用 ID 选择器也能通过。3.4 关闭状态的 dialog——同攻击 A。
- 新攻击汇总：非法结束标签提前解除隐藏状态 2 种；HTML 实体编码隐藏属性 3 种；CSS 注释隐藏属性 2 种；CSS class/id 样式表隐藏 2 种；closed dialog 1 种。这些攻击不是原有 R6、R7、R8 或 R9 阴性样本的简单改写。R9 的核心问题仍是：验证器自己构造的可见性模型与实际 HTML/CSS 解析行为不一致。建议下一轮不要继续给正则添加更多特殊情况，应选择：使用可靠的 HTML5 解析器并明确 CSS 可见性策略；或者采用严格允许列表，对无法可靠判定可见性的 HTML/CSS 结构直接拒绝。第二种方案可能产生更多假阴性，但比接受读者看不到的 finding 更安全。
- 正向样本没有被误伤：正确 reference PASS；可见 `<div>` 内 finding PASS；`<details open>` 内 finding PASS；行内 HTML 注释 finding PASS；行内 `<code>` finding PASS。所以这些攻击不是通过破坏正常样本或测试环境异常制造出来的。P1-01 仍然不能关闭。

**主会话独立复现（2026-11-17 ~02:46 GMT）：四种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：非法关闭标签 `</ div>`（hidden div 后）→ True；非法关闭标签 `</ script>`（script 后）→ True；关闭状态 `<dialog>` → True；实体编码 `style="display&#58;none"` → True。

## 通过的核查

- ZIP 身份与 Manifest：从 Drive 实际下载本轮 ZIP 并解压核验（没有沿用 v1.5.3 的交付物）：字节数 7,129,452、SHA-256 a2ccc710…、条目 7,798、CRC/testzip clean、Manifest 7,796 文件 / 13,120,511 字节、Manifest SHA fb936db7… 全部 PASS；全部 7,796 个 Manifest 文件重算：缺失 0、大小不符 0、SHA 不符 0、未登记额外文件 0；唯一额外的两个 ZIP 条目是 MANIFEST.json 和 SHA256SUMS.txt，符合交付规则；Drive Manifest 与 ZIP 内副本逐字节相同；版本关系 delivery 1.5.4 / prereg 1.5.0 / registry 1.5.0 正确；不存在版本混淆。
- P0-01 维持 CLOSED：实际执行 generate_tasks.py、div_leak_audit.py、test_div_derivable：生成任务 308；div 任务 100；每层 distinct 20/20；唯一 root-cause 100；唯一 template_id 100；最大层内 goal Jaccard 0.7297；数字剥离后 0.7714；跨家族最大 Jaccard 0.4000；共享 root-cause 0；marker 泄漏 0；hard-code 命中 0；leak=False；可推导 5/5 PASS。v1.5.3 与 v1.5.4 ZIP 全树 SHA-256 比较：整个 ZIP 新增 5、删除 0、修改 31；div 任务树新增 0、删除 0、修改 20，全部是 review-only hidden_test.py；task.json 0 变化；acceptance.json 0 变化；registry 308 个 task ID 不变，20 条记录变化且字段全部只有 hidden_test_sha256。报告口径修正：如果消息中的“全树”指整个 ZIP，那么不是只有 20 个文件变化（整个 ZIP 实际新增 5、修改 31；只有 div 任务树是 20 个变化）——该差异不影响任务池结论（见 P2-12）。
- 60 份冻结输出：独立运行 reverify_review_only_live.py：51 PASS / 9 FAIL / 0 Mismatch，独立复核通过，冻结 verdict 完全一致。009/094 的合法转述假阴性仍然存在，未通过放宽 alternatives 来改善历史结果，披露正确。
- P2-08 回归 CLOSED：独立运行完整 test_build_delivery：v1.5.2rc1 拒绝、v1.5.2.1 拒绝、xv1.5.2x 拒绝、正确版本生成、无 --out 拒绝、v1.5.10 子串问题回归、错误版本名不写文件、完整版本 token 匹配——8/8 PASS，没有发现 R8 之前的版本边界漏洞复发。
- 测试与验收：交付测试日志 248 tests OK、skipped=1；Acceptance runner 独立执行 30 PASS、1 SKIP、required failures 0；Div derivability 5/5；Build delivery 8/8；Smoke 全部通过；60 份历史输出 51/9，0 mismatch；Leakage audit PASS。独立复现限制：评审方在 Python 3.13.5 环境运行完整 unittest discovery 达 300 秒上限未能完成，不能声称独立复现了 248/248；完整 div_negative_controls.py 的 880 个对抗检查运行达 360 秒上限未完成，交付 JSON 的 0/880 结果核对了报告内容，但没有冒充独立全量重跑成功。关键测试和 Acceptance 已经独立通过。这些限制不改变 P1 的实际攻击证据。
- Live 数据与统计：逐字节比较 v1.5.3 与 v1.5.4 的五份核心文件（pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、preregistration-v1.5.0.json、analysis-v1.5.0.json）全部相同；重新运行 analyze.py：输入 300 行原始 live 数据、预注册 1.5.0、输出 analysis JSON 与交付文件逐字段完全一致；native 97/100、plain 96/100、relaylint 97/100；调用数 301；总 token 5,739,129 / 上限 7,500,000；主比较 +0.01、[−0.060, +0.079]、INCONCLUSIVE；次比较 0.00、[−0.062, +0.062]、INCONCLUSIVE；无新 live run，无确认性非劣效、优越性或成本节省主张。P2-06 继续 PARTIAL。

## P0/P1/P2 清单

- P0-01 CLOSED。P1-01 OPEN（决定性）。P2-01 CLOSED、P2-02 CLOSED、P2-03 CLOSED、P2-04 CLOSED、P2-05 CLOSED、**P2-06 PARTIAL**（历史预注册外部时间戳缺口）、P2-07 CLOSED、P2-08 CLOSED、P2-09 CLOSED、P2-10 CLOSED、**P2-11 OPEN**（negative-controls JSON 的 validator_version 仍标记为 FIX-R8：div-negative-controls-v1.5.4.json 中的 "validator_version":"FIX-R8 strict Markdown-visibility review-only validator" 仍然使用 R8 版本说明，而实际交付对象是 R9 HTML-visibility validator；不影响测试结果，但属于应修正的证据元数据）、**P2-12 OPEN**（整个 ZIP 与 div 任务树的 diff 统计口径需要明确：整个 ZIP 实际新增 5、修改 31，仅 div 任务树为 20 改）。

## 下一轮最小返工建议（评审方）

本轮已经是当前对话第 5/5 轮。如果继续修复，应按工厂规则开启新对话。建议下一轮集中做：1. 修复 HTML 结束标签语法，非法结束标签不能解除隐藏状态。2. 处理 HTML 属性实体解码，或对无法可靠解码的属性 fail-closed。3. 处理 CSS 注释及样式表对元素可见性的影响。4. 覆盖 closed dialog 等其他明确隐藏状态。5. 对所有新攻击增加永久阴性对照。6. 保留 R9 的正向样本：正确 reference、可见 div、details open、行内注释和行内 code。7. 60 份历史输出仍须保持 51/9、0 mismatch。8. 保持 P2-08 的 8/8 回归。9. 修正 validator_version 和全树 diff 的统计口径。不需要重新消耗 300 次 live 调用。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R10：按评审方建议修核心边界——二选一（或结合）：(a) 使用可靠的 HTML5 解析器（严格的结束标签语法：`</` 后不得有空白，raw-text 结束标签同样；属性值用 html.unescape 解码后判定；CSS 注释剥离后再解析 style 声明；解析 `<style>` 样式表并计算 class/id 选择器对其他元素的可见性影响；覆盖 closed dialog 等默认隐藏元素）；(b) 严格允许列表：对无法可靠判定可见性的 HTML/CSS 结构直接拒绝（fail-closed，接受更多假阴性）。同时修 P2-11（validator_version 改为当前实际版本）与 P2-12（diff 口径区分整个 ZIP 与 div 任务树）；10 种新攻击全部进永久阴性对照；20 个 review-only 任务重验；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.5（无新 live run）；Drive 上传；然后按工厂规则**开新对话**走第 1 轮终审（本对话 5 轮额度已用完）。
