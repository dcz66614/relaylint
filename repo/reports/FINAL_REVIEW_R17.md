# RelayLint 最终评审 第 17 轮（R17）记录

- 评审方：ChatGPT，**新对话第 2 轮**（新对话 https://chatgpt.com/c/6afc1772-d4cc-83ed-a633-44fe9a2bed4b，标题“RelayLint终审评审”；评审方编号 R17；第 1 轮 R16 对 v1.5.10 给了 FAIL；上一对话 R11–R15 全部 FAIL；第一对话 R1–R5：R4 对 v1.2.3 给了 PASS，R5 对 v1.4.0 给了 FAIL；第二对话 R6–R10 全部 FAIL）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未选），思考深度 Extra High（滑块 4/5，界面显示“Extra High, 4 of 5”，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示耗时 24m 21s；运行时长 10:07–10:38 GMT 为运行时实测）。
- 审查对象：v1.5.11 交付（ZIP 7,833 条目、8,742,125 字节、SHA-256 67dac1f5…；Drive 文件夹 136 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.11。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：未来如果后续版本通过终审，PASS 的范围仍严格限定为工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。当前非劣效仍然 INCONCLUSIVE；300 行 live 数据未改变，P2-06 继续 PARTIAL，费用仍 UNKNOWN。

## 决定性理由：P1-01 仍 OPEN——三个新的错误接受

- 本轮评审方实际找到了 Chromium 可执行文件，因此没有沿用交付方“本机没有浏览器”的限制，而是使用真实 Chromium 加载攻击页面、检查字体加载状态、元素尺寸和截图像素。测试的是 ZIP 内 div-review-only-004/hidden_test.py 的真实 check()，每个测试都使用合法的任务内容、两个 finding 和两条证据行。

### 新攻击 A：font-size-adjust: 0

- 这是一个此前没有列入攻击电池的 CSS 可见性机制。CSS：`.findings{font-family:Arial,sans-serif;font-size:16px;font-size-adjust:0;}`。独立结果：属性分类——validator 将 font-size-adjust 视为中性属性；真实 validator——错误接受；Chromium computed font-size——16px；Chromium computed font-size-adjust——0；元素实际高度——0px；页面截图非白色像素——0。也就是说，虽然 CSS 声明了 16px 字号，Chromium 实际排版却没有任何可见文字。这是一个非常重要的发现：R16 新增的未知属性 fail-closed 规则并不能保护错误归类为 neutral 的属性。

### 新攻击 B：非零填充面积，但栅格化后完全没有字形

- 评审方用 FontTools 独立构造了一个合法 TrueType 字体：所有 ASCII 可打印字符映射到同一个字形；字形是一个宽、高各 1 font unit 的矩形；轮廓面积为正数，不是空轮廓；CSS 字号为 16px；字体通过 data URI 加载。真实浏览器结果：Chromium 字体加载状态 loaded；computed font-family TinyGlyph, sans-serif；元素高度 72px；截图非白色像素 0；真实 validator 错误接受。独立生成的页面截图：纯白，没有任何可见 finding 文字。根因：R16 判断的是轮廓的几何填充面积是否大于零，但没有证明在实际字号、字体单位、栅格化条件下至少有一个可见像素。因此：净填充面积大于零，并不等价于文字可见。这直接暴露了新的计算边界。

### 第三个独立绕过：水平裁剪只剩一个连字符

- 这是评审方另外构造的攻击，没有使用 R16 已列出的 1px 水平裁剪攻击。CSS：`#finding{width:65px;overflow:hidden;white-space:nowrap;text-align:left;text-indent:55px;font:16px mo…}`（页面显示截断）。将两个 finding 和证据行放进这个 HTML 容器。Chromium 实际渲染结果：只剩一个「-」；65px 内容窗口；55px 首行缩进；实际截图中没有 FINDING-1 或 FINDING-2。真实 validator 结果：错误接受。原因在 hidden_test.py 第 5395–5397 行：只有 text-indent >= window 才隐藏；55px 小于 65px，因此不隐藏；没有判断剩余 10px 是否足以显示完整的 finding 标记。评审方又使用 HTML 原始换行而非人为插入 <br> 重测，Chromium 截图仍然只有一个连字符，真实 validator 仍接受。这项测试尤其重要：它证明 validator 检查的是 DOM 中存在的完整文本，而不是实际可读的 finding 标记。

### 两项发现的意义

这两个绕过不是 R16 已知攻击的简单变体：第一项来自 CSS 字体尺寸调整机制，击穿了中性属性 allowlist；第二项来自字体几何到实际像素栅格化的转换，击穿了单纯的填充面积判定。二者都满足同一个关键条件：真实 validator 返回接受，但 Chromium 实际没有显示 finding 内容。仅凭这两项，评审方已经不能给 P1-01 关闭结论。

**主会话独立复现（2026-11-17 ~10:39 GMT）：两种纯 CSS 绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：font-size-adjust:0 → True；width:65px + text-indent:55px（只剩连字符）→ True。攻击 B（1 font-unit 字形）未在本地重建字体文件，但根因机制在代码中可核对：R16 的 `_font_glyph_visible` 只判断净填充面积是否大于零，未做像素栅格化换算。另核对属实：div_scenarios.py 第 882–883 行把 font-size-adjust、font-variation-settings、font-synthesis、font-optical-sizing、font-display 列在中性集合内。

## 通过的核查

- 交付身份核验——独立核验通过：评审方重新从 Google Drive 的 RelayLint 文件夹下载 v1.5.11 ZIP、Manifest 和相关验收材料。实际下载及 SHA-256 核验：ZIP 条目 7,833；ZIP 字节数 8,742,125；Manifest 文件数 7,831；Manifest 总字节数 22,554,772；.pytest_cache 条目 0；ZIP testzip clean；ZIP SHA-256 67dac1f5…；Manifest SHA-256 b50f35fa74e9e710c49c42429ddc35358e9b338f7beef24e0adff5838de64449。全部 7,831 个 Manifest 文件逐项校验通过。ZIP 的 SHA-256 与交付声明完全一致；ZIP 内 Manifest 与 Drive 下载版本逐字节一致；逐项重新计算了 7,831 个文件的大小和 SHA-256，差异为 0；版本字段为 delivery 1.5.11、preregistration 1.5.0、registry 1.5.0；R15_DELIVERY.md 在 ZIP 内，R16_DELIVERY.md 不在 ZIP 内；FIX_R16.md 和 FINAL_REVIEW_R16.md 均在包内；首版 ZIP 的作废记录与最终版身份没有混淆。交付身份及完整性没有发现问题。
- R16 已知五类攻击回归：相反方向轮廓抵消——REJECT（本地复现字体加载失败，未将其冒充渲染验证）；WOFF2 不可判定字体 + fallback——REJECT（本地 WOFF2 测试字体加载失败，未冒充空字形渲染）；20px 父容器 + 100% 高度裁剪 + 巨大行高——REJECT，Chromium 完全不可见；selected option 的非空 label 覆盖子文本——REJECT，Chromium 只显示 label；1px 宽度 + nowrap + 水平裁剪——REJECT，Chromium 完全不可见。R16 对原有五个边界的修复确实有效。字体的两项，本轮另有独立的新型攻击绕过，不能因原攻击被拒绝就判定字体边界已经闭合。
- 未知量 fail-closed 探针：评审方自行构造了额外输入，而不是只依赖报告中的攻击名称。未知视口宽度的 width:50% + overflow——REJECT；width:var(--w) + overflow——REJECT；calc(100% - var(--w)) + overflow——REJECT；height:50% 位于视口高度依赖的裁剪链——REJECT；不可解析 WOFF2 位于通用字体之前——REJECT；通用字体在不可判定 WOFF2 之前——PASS；selected option label=""——PASS；multiple/listbox 中非空 label 的子文本——PASS。这里有一个重要区别：未知宽度探针按要求 fail-closed，即使某些真实浏览器布局其实能够显示文字。这会造成过度隐藏，但符合本轮指定的保守原则。不过，评审方发现交付证据有一处不一致：FIX_R16.md 声称三个布局未知量探针同时进入 battery 和 negative-controls，但它们 css-layout-pct-height-unknown-cb、css-layout-pct-width-unknown-cb、css-layout-unjudgeable-var-width 实际都没有出现在 ZIP 内的 div_negative_controls.py 或 div-negative-controls-v1.5.11.json 中，只出现在 FIX_R16.md 的文字说明里。这不否定评审方刚才对等价输入的独立测试结果，但交付方所称的专门永久阴性对照并没有在本轮交付物中得到相应证据。**主会话已核对属实：三个探针名在 evals/div_negative_controls.py 与 reports/div-negative-controls-v1.5.11.json 中 grep 计数均为 0。**
- 60 份历史输出：独立复跑通过。实际执行 ZIP 中的 reverify_review_only_live.py：PASS 51，FAIL 9，Mismatch 0。与冻结 verdict 完全一致，009/094 的合法转述假阴性仍然保留，没有通过放宽 alternatives 改变历史判定。
- **P2-08 CLOSED**：构建保护——功能独立核验通过。tests.test_build_delivery：8/8 PASS。在真正的 RelayLint_Muse_Package/tools/build_delivery.py 路径下重新测试。三种非法输出文件名均 exit 2，且没有写出文件：v1.5.11rc1、v1.5.11.1、xv1.5.11x。有一处记录问题需要说明：该脚本只接受 --root 和 --out，并不接受 --version。run-state.json 中记录的直接检查命令包含了不支持的 --version 参数，因此那条命令记录本身不准确。评审方使用真正的版本检查方式——将非法版本放入 --out 文件名——重新执行了三次，确认了保护机制有效。因此 P2-08 的功能结论仍为 CLOSED，但执行记录应修正。
- **P2-12 CLOSED**：双口径 diff——独立核验通过。评审方重新下载 v1.5.10 ZIP，与 v1.5.11 ZIP 比较了全部文件内容。ZIP 成员 + 文件大小：新增 5、删除 0、修改 28；ZIP 成员 + 内容 SHA-256：新增 5、删除 0、修改 30；Manifest 路径 + SHA-256：新增 5、删除 0、修改 28。30 项内容变化中，多出的两项是 MANIFEST.json 和 SHA256SUMS.txt，与构建变化预期一致。额外核对：review-only hidden_test.py：20 项修改；div 任务树：20 修改、0 新增、0 删除；task.json：0 修改；acceptance.json：0 修改；Registry：20 项变化，全部只有 hidden_test_sha256 字段；没有发现意外删除或额外任务文件变化。
- **P2-13 CLOSED**（交付前同步通过）：状态同步——交付前同步通过。Drive 和 ZIP 内的文件逐字节一致：run-state.json SHA-256 3c6029ba80bbd0c205d0dd844521bf4d064930bb7a29de2a5f6456bdf95116b5；R2_GATE.json SHA-256 7c0d5fd2e6f6a3a254e05c8e6160c2fef878688446710bf762fd281bb260ff7a；MANIFEST.json SHA-256 b50f35fa74e9e710c49c42429ddc35358e9b338f7beef24e0adff5838de64449；SHA256SUMS.txt SHA-256 832a92203c8b0169146bea46b6d3d2ee7dea50bd3f5358a7531242659f018ada。新增的 p1_01_status_before_round 确实记录了 R16 开始前 P1-01 尚未关闭。这符合上一轮的要求。run-state 的 current_task_id=FIX-R16、状态 passed_local，以及等待第 2 轮终审的 next_action 均与交付阶段相符。P2-13 在交付时可以维持 CLOSED；本轮 FAIL 后应更新状态，不能继续把 P1-01 当作已通过终审。
- 全量测试与证据完整性：独立运行汇总：全量 unittest——交付侧记录 248 OK，1 skip，49.461s；评审侧独立结果 240 秒超时，未完成。4020 个 negative controls——交付侧记录 0/4020 通过；评审侧 240 秒超时，未完成。Smoke validator——交付侧 exit 0；评审侧 120 秒超时，未完成。60 份冻结输出——交付侧 51/9；评审侧 51/9，0 mismatch。Derivability——交付侧 5/5；评审侧 5/5。Leak audit——交付侧 PASS；评审侧 PASS。Build delivery tests——交付侧 8/8；评审侧 8/8。Acceptance——交付侧 30 PASS / 1 SKIP；评审侧 30 PASS / 1 SKIP / 0 FAIL。Acceptance 的 AC-27 因独立环境没有 MCP SDK 而跳过，属于 blocked_external，不是产品测试失败。需要特别区分：248 tests OK 是交付方 Python 3.12.3 隔离环境的真实日志；评审方在 Python 3.13.5 环境尝试完整复跑，但没有完成；因此不将交付侧 248/248 记为评审方独立通过；同样不将交付侧 4020/4020 和 Smoke exit 0 冒充独立复现。

## 对未知机制保守原则的最终判断——未达到关闭标准

R16 确实改善了 fail-closed 机制：未知 CSS 属性会拒绝；无法解析的变量及几何值会拒绝；不可判定字体在可能匹配字符时不再直接跳过；未知裁剪尺寸会拒绝；未知 SVG、Mask、Transform 仍然拒绝。但它没有实现真正覆盖所有可见性机制的保守边界。决定性反例：未知 CSS 属性——fail-closed——正确；var(--missing) 几何值——fail-closed——正确；font-size-adjust:0——neutral allowlist——错误接受；非零但不可栅格化的字形——面积大于零即判可见——错误接受；只显示 finding 标记的一小部分——不判断标记是否完整可读——错误接受。特别是 font-size-adjust：hidden_test.py 第 259 行将它列在 _VIS_NEUTRAL_PROPS；第 239–245 行将这个集合描述为不会改变文字可见性的属性；Chromium 已经证明这个判断不成立。这意味着当前系统的真正规则仍然是：未知属性 fail-closed，但被错误列入 neutral allowlist 的可见性机制可以直接绕过。此外，font-variation-settings、font-synthesis 等字体属性也在同一中性集合内。本轮没有证明它们分别存在绕过，但应重新审查其分类依据。因此，R16 所述的六个 fail-closed 执行点，并不能证明整个渲染边界已经 fail-closed。

## 新增证据记录问题（评审方建议另登记一项 P2）

1. FIX_R16 声称的三个布局未知机制探针没有进入交付包中的 negative-controls 程序和 JSON 报告。
2. R16 的 P2-08 执行记录使用了构建脚本不支持的 --version 参数。虽然评审方通过正确的 --out 文件名检查独立验证了保护有效，但原始命令记录需要修正。
3. battery_r16.py 位于交付包之外的工作目录，154 项电池无法仅凭交付包完整重建。
这些属于证据可追溯性问题。它们不是本次 FAIL 的决定性原因，真正决定裁决的是前述三个实际错误接受。

## P0/P1/P2 清单

- P0：新 P0——0 项——无新增。
- P1：P1-01 可见性验证绕过——OPEN——三类新绕过。
- P2：P2-06 确认性证据——PARTIAL——未补造时间戳。
- P2：P2-08 构建保护——CLOSED——8/8 + 三种非法文件名（执行记录需修正 --version 参数问题）。
- P2：P2-12 双口径 diff——CLOSED——独立核验一致。
- P2：P2-13 状态同步——CLOSED——交付前字节级一致。
- P2：R16 新增证据追溯问题——待登记——探针缺失、命令记录不准确。

## R17 最低返工要求（评审方）

评审方建议下一轮不再单独增加这三个攻击名称，而是从计算模型上修复：1. 字体属性分类：重新审核所有字体相关 neutral 属性，尤其是 font-size-adjust 和可变字体属性。不能把可能改变实际文字尺寸或字形的属性无条件视为中性。2. 字体像素可见性：填充面积大于零不能直接作为可见证明。必须对亚像素、极小轮廓和栅格化不确定性采取保守处理。3. Finding 标记可读性：裁剪不能只判断整个文本是否完全移出窗口。必须判断正式 finding 标记及其必要内容是否真正可见。4. 未知机制测试：把本轮三个新绕过及三个缺失的未知布局探针纳入交付内的可重复测试；既测试 fail-closed，也测试正常文字的正向显示。5. 完整回归：重新完成 60 份冻结输出、全量 unittest、negative controls、Smoke 和双口径 diff。6. 状态更新：R2_GATE 和 run-state 必须记录本轮 P1-01 仍未关闭，不能继续将其标记为终审通过。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R17：按评审方最低返工要求修计算边界——字体属性分类审计（font-size-adjust、font-variation-settings、font-synthesis、font-optical-sizing、font-display 等全部字体相关 neutral 属性逐项重审：可能改变实际文字尺寸或字形的属性一律移出中性表并纳入可见性判定或 fail-closed；中性表须逐项写清分类依据，不得再有“不会改变文字可见性”的无证据断言）；字体像素可见性（填充面积大于零不能直接作为可见证明：按实际字号 × units-per-em 换算栅格化尺寸，字形在目标像素网格上的覆盖像素数 < 1 → 隐藏；亚像素、极小轮廓、栅格化不确定性一律 fail-closed；须写清换算公式与保守阈值）；Finding 标记可读性（裁剪判定改为标记级：正式 finding 标记（如 FINDING-1）及其必要内容（缺陷描述关键词与 evidence 行）是否真正可见——text-indent/水平裁剪后剩余窗口不足以显示完整标记 → 隐藏；只剩一个连字符或标记片段 → 隐藏；无法计算剩余窗口内可读内容 → fail-closed）；未知机制测试（本轮三个新绕过 + 三个缺失的未知布局探针 css-layout-pct-height-unknown-cb、css-layout-pct-width-unknown-cb、css-layout-unjudgeable-var-width 全部纳入交付内的可重复测试——div_negative_controls.py 与 div-negative-controls JSON 中必须真实存在，battery 也须进交付包或交付内可重建路径；既测 fail-closed 也测正向显示）；证据追溯修复（修正 run-state 中 P2-08 的 --version 命令记录为真实支持的参数；battery 须可从交付包内完整重建或随包附带）；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.12（无新 live run）；Drive 上传；然后在**同一新对话走第 3 轮**终审（新对话已用 2/5 轮）。
