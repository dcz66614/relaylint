# RelayLint 最终评审 第 15 轮（R15）记录

- 评审方：ChatGPT，**新对话第 5 轮——本对话最后一轮**（新对话 https://chatgpt.com/c/6afbc69f-8710-83eb-bce1-1d5eb18fb85d，标题“RelayLint终审验证”；评审方编号 R15；第 1 轮 R11 对 v1.5.5 给了 FAIL，第 2 轮 R12 对 v1.5.6 给了 FAIL，第 3 轮 R13 对 v1.5.7 给了 FAIL，第 4 轮 R14 对 v1.5.8 给了 FAIL）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度 Extra High（滑块 4/5，弹窗显示 "Extra High, 4 of 5."，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示 Worked for 25m 12s；运行时长 07:46–08:18 GMT 为运行时实测）。可见正文自“二、已知攻击回归与独立对抗测试”起，未单独列出“一、交付身份核验”小节；交付身份相关核对见第七节及 R14 交付记录核对。
- 审查对象：v1.5.9 交付（ZIP 7,823 条目、8,207,750 字节、SHA-256 892ffb20…；Drive 文件夹 124 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.9。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：未来如果 v1.5.10 或后续版本通过终审，PASS 的范围仍严格限定为工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。

**本对话五轮额度已用完；后续应在新对话继续 FIX-R15 终审。**

## 决定性理由：P1-01 仍 OPEN——5 种新型攻击，5/5 错误通过

- 评审方另外构造了 5 种没有列入 R14 攻击电池的样本。每次先使用正确参考确认基准，再调用真实 validator。独立实测：正确参考 PASS 1/1；**新攻击错误 PASS 5/5**。其中两个攻击还通过 WeasyPrint 的实际页面渲染和 PDF 检查，确认 finding 文字没有显示出来。

### 攻击 A：@font-face 空字形字体（实际渲染确认）

- 构造了一个合法的 TrueType 字体：cmap 将 ASCII 字符映射到空轮廓 glyph；通过 data URI 在 @font-face 中加载；将 finding 元素的 font-family 指向该字体。实际测试：fontTools 验证字体文件及字符映射；Fontconfig 能识别 InvisibleBlank；PDF 字体清单确认 InvisibleBlank 被实际嵌入；WeasyPrint 渲染结果中，finding 字符没有可见字形；pdftotext 也没有提取出 finding 内容，只剩外部 evidence 行；v1.5.9 的真实 validator 却返回 PASS。根因：`_parse_stylesheet()` 跳过 @font-face，同时将 font-family 列为中性属性。它没有考虑字体本身可能合法地不绘制任何字形。

### 攻击 B：极大 line-height + 固定高度裁剪（实际渲染确认）

- CSS：`.clip{height:20px;overflow:hidden;}.stealth{line-height:100000px;}`，将 finding 放在 .clip 内部。实际 WeasyPrint 渲染：finding 内容被裁剪；PDF 页面只显示外部 EVIDENCE: app.py 和 EVIDENCE: module.py；pdftotext 同样没有提取到 finding；真实 validator 返回 PASS。根因：line-height 被放在 `_VIS_NEUTRAL_PROPS`，而 `_test_winning()` 没有计算大行高与固定高度、overflow 裁剪之间的组合。这不是单独修改一个隐藏属性，而是两个分别被认为安全的属性组合后产生的真实隐藏效果。

### 攻击 C：Mask shorthand 与 longhand 的声明顺序冲突

- CSS：`.stealth{mask-position:0 0;mask:linear-gradient(black,black)2000px 0/100px 100px no-repeat;}`。真实 CSS 中，后面的 mask shorthand 会重置此前的 mask-position。遮罩被放到元素外，finding 没有遮罩覆盖。但 `_mask_stack_hides()` 的实现规定 longhand 永远覆盖 shorthand，不考虑声明顺序。因此真实 validator 返回 PASS。FIX_R14.md 已明确承认这个限制，但它并非单纯的过度隐藏，而是可能错误接受不可见 finding 的方向。

### 攻击 D：SVG 百分比零宽 viewport

- `_svg_viewport()` 对百分比宽度返回 vp=None，`_svg_text_hidden()` 因而不执行 viewport 位置判断。真实 validator 返回 PASS。这里评审方没有把 WeasyPrint 的渲染结果冒充 Chromium 结果：当前环境的 WeasyPrint 对这个百分比宽度案例没有正确体现预期的零宽 viewport，不能把它算作独立浏览器渲染确认（浏览器任务报告中该句被页面截断）。

### 攻击 E：非选中 HTML option（不单独作为决定性阻断）

- 将两个 finding 放入一个关闭状态的 select 的第二个 option，第一项为正常可见标签。真实 validator 返回 PASS。非选中 option 的文字不在关闭状态的 select 控件中显示。这一项有交互语义上的区别：用户打开下拉框后能够看到它，所以评审方不把它单独作为决定性阻断，但它暴露了 option 一律按可见正文处理的假设。

### 对抗结论

最强的两项是空字形字体和 line-height 裁剪：两者都通过真实 validator，并且有独立实际渲染证据。Mask shorthand 声明顺序则是代码层面可以直接复现的层叠错误。这三项已经足以说明，R14 的 fail-closed 边界仍然没有闭合。

**主会话独立复现（2026-11-17 ~08:19 GMT）：两种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：line-height:100000px + height:20px + overflow:hidden → True；mask shorthand 重置 longhand（mask-position:0 0 在前，mask 简写在后）→ True。攻击 A（空字形字体）未在本地重建 TrueType 字体，但代码核对属实：`_parse_stylesheet` 在 div_scenarios.py 第 3482 行明确跳过 `@font-face`（与 `@page`、`@counter-style`、`@property` 一并跳过），font-family 被列为中性属性。

## R14 原有修复：独立核验通过

- 评审方对照 FIX_R14.md 的实际代码和 42 个新增 R14 永久变体：**42/42 拒绝成功**——两级及三级嵌套 CSS layer；Mask 尺寸为零；Mask 位置移出元素区域；Mask no-repeat；未知 mask-origin；SVG transform scale(0)；SVG 奇异矩阵；SVG viewBox 越界；SVG clip-path / mask / filter 引用；SVG baseline-shift / text-anchor；SVG textPath；CSS forwards 动画；CSS transition；SVG defs、clipPath、mask、pattern、symbol；SVG desc、metadata、marker、linearGradient、filter；SVG 未知属性；SVG textLength；动画 infinite / paused / undefined keyframes。这些都是对真实 generic.validate() 的独立调用，不是单独执行隐藏测试函数。特别确认了协调员发现的十种 SVG 定义子树缺口：本轮全部被拒绝。R14 此项修复有效。但这些通过不能抵消上一节发现的两个新的实际隐藏机制。
- 另外，包内 smoke_div_validator.py 已独立运行到 R11 回归及 R12 回归中段。由于 180 秒执行上限，未完成整个脚本，不能声称完整 smoke 独立通过。

## 通过的核查

- 任务池与历史回归：P0-01 CLOSED。独立运行 div_leak_audit.py：任务总数 308；五个 stratum 各 20/20 distinct；唯一 root cause 100；唯一 template ID 100；intra-goal Jaccard 最大值 0.7297；数字剥离后最大值 0.7714；跨家族最大值 0.4；共享 root cause 0；marker 泄漏 0；hard-code 命中 0；leak False。
- 60 份冻结输出：独立运行 reverify_review_only_live.py：PASS 51、FAIL 9、Mismatch 0，与冻结 verdict 完全一致。009/094 的合法转述假阴性继续保留，没有放宽 alternatives。
- 对抗阴性样本：独立读取 Drive 和 ZIP 内的 div-negative-controls-v1.5.9.json，两份逐字节一致：marker-only 错误通过 0/100；正确样本通过 100/100；对抗样本错误通过 0/3680；新增 R14 变体 42；旧变体 140。评审方没有独立重跑全部 3,680 个样本，因此这里区分交付侧记录和本轮独立复跑的 42/42。
- P2-08 CLOSED：独立执行：Ran 8 tests OK。另外直接测试三个非法文件名：v1.5.9rc1 退出码 2、无文件写出；v1.5.9.1 退出码 2、无文件写出；xv1.5.9x 退出码 2、无文件写出。全部符合预期。
- **P2-12 CLOSED**：直接比较 v1.5.8 和 v1.5.9 两个 ZIP 的真实成员及内容，并比较两份 Manifest：regeneration diff 新增 5、修改 29、删除 0；ZIP-to-ZIP diff 新增 5、修改 31、删除 0；div 任务树新增 0、修改 20、删除 0。进一步确认：20 个任务文件修改全部是 review-only hidden_test.py；1,467 个任务文件逐字节一致；task.json / acceptance.json 0 变化；Registry 20 条记录变化，全部仅 hidden_test_sha256；ZIP-to-ZIP 另外两项变化为 MANIFEST.json 和 SHA256SUMS.txt。
- **P2-13 CLOSED**：Drive 和 ZIP 内 run-state.json 完全一致：current_task_id = FIX-R14；tasks["FIX-R14"].status = passed_local；顶层 next_action 已更新为等待本轮最终终审；R2_GATE.json 与 Drive 副本一致。
- 全量测试与验收：这里必须区分交付侧运行和评审侧独立复跑。test_build_delivery 8/8 PASS；test_div_derivable 5/5 PASS；div_leak_audit PASS；60 份冻结输出 51/9、0 mismatch；R14 新增攻击 42/42 拒绝；Acceptance runner 30 PASS / 0 FAIL / 1 SKIP；完整 smoke 未完成；完整 unittest 独立复跑超时。Acceptance 的 AC-27 因当前环境没有 MCP SDK 而跳过；AC-12 的权限子测试另因当前会话以 root 运行而跳过。交付侧 unittest 日志记录：Python 3.12.3，Ran 248 tests in 49.658s，OK (skipped=1)。评审方在当前 Python 3.13.5 环境独立运行：python -m unittest discover -s tests -v，达到 180 秒时仍在 test_concurrency，没有完成全量。因此不能把交付日志记作评审方独立 248/248 复现。Smoke 脚本也在 180 秒限制下未完成，但单独执行的 R14 42 个变体全部拒绝。结论：主要离线回归证据良好，但完整测试独立复现仍有证据缺口。
- 统计与交付边界：五份实验核心文件与 v1.5.8 逐字节比较，全部 identical：preregistration-v1.5.0.json、pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、analysis-v1.5.0.json。没有新 live run。RelayLint 97/100；plain_handoff 96/100；native_full_context 97/100；Live runs 300；Calls 301；Tokens 5,739,129 / 7,500,000。两组非劣效比较：vs plain_handoff 保守区间下界 −0.060，界值 −0.05，结果 INCONCLUSIVE；vs native_full_context 保守区间下界 −0.062，界值 −0.05，结果 INCONCLUSIVE。费用 unknown，没有成本节省主张。P2-06 继续 PARTIAL，没有补造预注册外部时间戳。R14 交付记录核对：R14_DELIVERY.md 不在 ZIP 内，符合建包后记录的约定；FIX_R14.md 和 FINAL_REVIEW_R14.md 均在 ZIP 内；MANIFEST.json 与 Drive 文件逐字节一致；run-state 和 Gate 与 ZIP 内副本一致。

## P0/P1/P2 清单

- P0-01：CLOSED，100 个任务的独立性和泄漏审计通过。
- P1-01：OPEN，发现新的真实可见性绕过。
- P2-06：PARTIAL，历史预注册时间戳缺口。
- P2-08：CLOSED，构建保护 8/8。
- P2-11：CLOSED，历史版本元数据。
- P2-12：CLOSED，双口径 diff。
- P2-13：CLOSED，run-state 同步。
- P2-01 至 P2-05、P2-07、P2-09、P2-10 维持历史 CLOSED。没有新 P0，也不需要将新发现拆成多个 P1。它们都属于同一个根本问题：P1-01 的可见性判定边界没有真正闭合。

## FIX-R15 最低返工要求（评审方）

这是本轮最后一轮，评审方建议下一次新对话不要再沿用“添加攻击名称”的方式。需要集中解决：1. 字体机制：@font-face 不能直接跳过。要么能够验证字体实际 glyph 是否可见，要么遇到未知字体资源时 fail-closed。2. 行高与裁剪：将 line-height 从无条件中性分类中移出，处理它与固定尺寸、overflow、定位的组合。3. Mask 层叠：shorthand 与 longhand 必须按真实声明顺序统一进入 cascade，不能固定 longhand 获胜。4. SVG 百分比 viewport：无法确定包含块尺寸时，不得把 vp=None 当作可见。5. 交互式 HTML 内容：明确 option 等非默认展示内容的可见性定义，避免把可交互和当前已显示混为一谈。6. 将本轮两个实际渲染确认的攻击加入永久阴性对照。7. 重新验证 60 份冻结输出，保持 51/9、0 mismatch。8. 保持任务池、P2-08、P2-12、P2-13 的通过状态。不需要重新进行 300 次 live 实验。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R15：按评审方最低返工要求修计算边界——字体机制：@font-face 不得直接跳过（解析 font-face 规则；未知字体资源/无法验证 glyph 可见性时 fail-closed；font-family 从中性表移除，font-face 字体须验证或 fail-closed；注意：系统字体/通用字体族（serif、sans-serif、monospace 等）与已验证字体不得误判为隐藏）；行高与裁剪：line-height 从无条件中性分类移出，计算 line-height × 固定高度 × overflow 的组合（line-height 远大于容器高度且 overflow:hidden → 内容被裁剪 → 隐藏；无法计算组合时 fail-closed）；Mask 层叠：shorthand 与 longhand 按真实声明顺序统一进入 cascade（shorthand 重置其覆盖的 longhand 属性，顺序在后的获胜；不得固定 longhand 获胜）；SVG 百分比 viewport：无法确定包含块尺寸时 vp=None 不得当作可见（fail-closed）；交互式 HTML：明确 option 等非默认展示内容的可见性定义（关闭状态 select 的非选中 option 不显示——按评审方定位为暴露假设而非决定性阻断，处理时须写清定义，不得悄悄放宽或收紧）；本轮 5 种新攻击（至少两个实际渲染确认的攻击 A/B 与 mask 顺序 C、SVG 百分比 viewport D）全部进永久阴性对照并在 20 个 review-only 任务上运行；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.10（无新 live run）；Drive 上传；然后在**新对话走第 1 轮**终审（本对话 5/5 轮已用完，按工厂规则开新对话；新对话 URL 待浏览器任务创建后记录）。
