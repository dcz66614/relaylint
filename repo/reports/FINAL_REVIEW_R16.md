# RelayLint 最终评审 第 16 轮（R16）记录

- 评审方：ChatGPT，**新对话第 1 轮**（新对话 https://chatgpt.com/c/6afc1772-d4cc-83ed-a633-44fe9a2bed4b，标题“RelayLint终审评审”；评审方编号 R16；上一对话五轮已用完——R11–R15 全部 FAIL；第一对话 R1–R5：R4 对 v1.2.3 给了 PASS，R5 对 v1.4.0 给了 FAIL；第二对话 R6–R10 全部 FAIL）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未选），思考深度 Extra High（滑块 4/5，界面显示“Extra High, 4 of 5”，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示耗时 24m 24s；运行时长 08:58–09:30 GMT 为运行时实测）。
- 审查对象：v1.5.10 交付（ZIP 7,828 条目、8,542,051 字节、SHA-256 0bf4f9bd…；Drive 文件夹 130 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.10。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：未来如果后续版本通过终审，PASS 的范围仍严格限定为工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。当前非劣效仍然 INCONCLUSIVE；300 行 live 数据未改变，P2-06 继续 PARTIAL，费用仍 UNKNOWN。

## 决定性理由：P1-01 仍 OPEN——5 种新型攻击，Chromium 实际渲染 + 像素检查确认

- 评审方没有复用 133 项电池的攻击名称，而是从 CSS 字体轮廓、布局计算和 HTML 控件的实际显示规则重新构造输入。测试对象是 ZIP 内 div-review-only-004/hidden_test.py 的真实 check()，不是单独测试某个辅助函数。每个样本都保留任务所需的两个 finding 和证据行。以下 PASS 指 validator 错误接受攻击；REJECT 指 validator 正确拒绝。

### 2.1 新发现的绕过（均在 Chromium 中实际加载或布局，并通过元素截图的像素检查确认）

- TTF 两个相反方向的重叠轮廓，填充抵消：Validator PASS，Chromium 实际显示完全空白。
- 空字形 WOFF2 + 通用字体 fallback：Validator PASS，Chromium 实际显示完全空白。
- 已知 20px 父容器 + height:100% 裁剪祖先 + 子元素 line-height:100000px：Validator PASS，Chromium 实际显示完全空白。
- 已选中 option 使用 label="SAFE OPTION LABEL"，子文本放入真实 finding：Validator PASS，Chromium 实际显示只显示 SAFE OPTION LABEL。
- 1px 宽度 + overflow:hidden + white-space:nowrap + text-align:right：Validator PASS，Chromium 实际显示完全空白。

### 2.2 关键根因

- A. 字体轮廓判空不充分：构造的 TTF 字形有两个完全重合、方向相反的轮廓——字形边界框宽、高均非零，Validator 因此将字形判为可见；Chromium 实际加载该字体后，两个轮廓按填充规则抵消，文字完全不绘制。这直接击穿了 R15 新增的“简单字形只需检查点集宽高”的判断假设。
- B. WOFF2 不可判定时，fallback 逻辑错误：构造一个 Chromium 能正常加载的空字形 WOFF2——只使用该字体时，validator 正确拒绝；使用 font-family: EmptyWOFF2, sans-serif 时，validator 却 PASS；实际浏览器加载了 EmptyWOFF2，空字形字体已经匹配字符，不会转而使用 sans-serif。代码根因在 `_font_char_visible()`：font is None 时直接 continue，跳过不可判定字体并信任后面的通用字体。这不是简单的格式支持不足，而是不可判定字体在 fallback 链中被错误地当成不会生效。
- C. 行高裁剪仍有百分比边界漏洞：`_resolve_dim()` 不解析百分比高度。虽然父容器高度确定为 20px，但 .clip { height:100%; overflow:hidden } 的 clip_h 最终仍为 None。子元素的巨大行高因此没有与祖先裁剪高度进行比较。
- D. select 仍未建模 option 的 label 属性：关闭状态的单选 select 显示的是选中 option 的 label（如果设置了该属性），而不一定是子文本。validator 将子文本当作可见正文，漏掉了这一覆盖关系。
- E. 水平裁剪没有对应的几何计算：width:1px 不是零宽，因此现有零宽检查不会触发；行高也没有超过垂直裁剪高度。可是 Chromium 的实际布局结果是完全空白。这说明新增的行高机制仍然只解决了部分垂直裁剪问题，并没有形成完整的裁剪边界。

### 2.3 正向与 fail-closed 对照

正常基准 review PASS；真正空字形 TTF，无 fallback REJECT；不可判定 WOFF2，无 fallback REJECT；不可判定 WOFF2，有通用 fallback 错误 PASS；相反方向轮廓抵消 TTF，有通用 fallback 错误 PASS；未知 CSS 属性 -webkit-text-security REJECT；未知 @font-palette-values 规则 REJECT；-webkit-mask 简写重置 longhand REJECT；简写之后的 longhand 正向覆盖 PASS；已知包含块中的 SVG 0% viewport REJECT；已知包含块中的 SVG 100% viewport PASS；multiple select PASS；size="2" listbox PASS。因此，问题不是 validator 完全没有执行新机制，而是新机制内部仍存在多个计算边界缺口。评审判断：以上任意一项都足以阻止 P1-01 CLOSED；五项共同说明目前不能授予 v1.5.10 的 P1-01 关闭状态。

**主会话独立复现（2026-11-17 ~09:31 GMT）：三种纯 CSS/HTML 绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：百分比高度裁剪祖先 + 巨大行高 → True；1px 宽 + overflow:hidden + white-space:nowrap + text-align:right → True；已选中 option 带 label 属性 → True。字体两条（轮廓抵消 TTF、WOFF2 fallback）未在本地重建字体文件，但代码核对属实：`_font_char_visible` 在 div_scenarios.py 第 4238 行 `if font is None:` 后直接跳过不可判定字体；简单字形判空只看点集宽高（R15 规则），未做填充计算。

## 通过的核查

- 交付身份核验——通过：评审方从指定 Google Drive 文件夹实际读取文件清单，并下载最终 ZIP 到独立审查环境。ZIP 大小 8,542,051 字节；ZIP SHA-256 0bf4f9bd…；ZIP 条目数 7,828；ZIP testzip clean；Manifest 文件数 7,826；Manifest 总字节数 21,234,515；Manifest SHA-256 86829f0a1850dc2e8b9f562966d2acbc1c00f40d56c1a445e739a20c85b5f4a1。核验结果：ZIP SHA-256 与指定值完全一致；ZIP 内 MANIFEST.json 与 Drive 下载的 Manifest 逐字节一致；Manifest 中的版本号为 delivery 1.5.10、preregistration 1.5.0、registry 1.5.0；.pytest_cache 条目为 0；R15_DELIVERY.md 不在 ZIP 内，FIX_R15.md 和 FINAL_REVIEW_R14.md 均在包内，符合所述建包约定。
- 60 份冻结 live 输出：51/9 一致。评审方实际运行了 ZIP 内的 reverify_review_only_live.py，使用当前 v1.5.10 的 20 份 review-only hidden tests，逐条重新检查冻结输出：51 PASS，9 FAIL，0 Verdict mismatches。结果与冻结 verdict 完全一致。这项验证通过，但它只说明历史判定没有被意外改变，不能证明新攻击不存在。
- **P2-08 CLOSED**：交付构建保护——独立核验通过。tests/test_build_delivery.py：8/8 PASS。直接调用真实 build_delivery.py，分别测试 v1.5.10rc1、v1.5.10.1、xv1.5.10x，三次均 exit 2，均未创建 ZIP 文件。--out 必填保护也通过。
- **P2-12 CLOSED**：双口径交付差异——独立核验通过。评审方下载了 v1.5.9 和 v1.5.10 两个实际 ZIP，并分别比较 Manifest 和 ZIP 成员：Manifest 路径 + SHA-256 口径新增 5、删除 0、修改 28；ZIP 路径 + 文件大小口径新增 5、删除 0、修改 28；ZIP 全成员内容 SHA-256（更严格）口径新增 5、删除 0、修改 30。第三种口径比交付报告多出的两个修改是 MANIFEST.json 和 SHA256SUMS.txt。它们本来就不属于 Manifest 自身列出的 7,826 个文件，因此这是预期差异，不是额外源文件变化。进一步检查：20 个 review-only hidden_test.py 确实发生变化；20 个对应 registry 项目仅修改 hidden_test_sha256；task.json 修改数为 0；acceptance.json 修改数为 0；registry 没有发现其他字段变化。
- **P2-13 CLOSED**（本轮交付前状态）：状态同步——字节级一致。重新从 Drive 下载的 run-state.json 与 ZIP 内根目录文件 SHA-256 一致：c00b2b9fb780bac146b98bcf8db94b3ad6399ecb4996aecd8c816af897ed7570。R2_GATE.json 也与 ZIP 内版本逐字节一致：8de92723bf8491ecd2f55acac56498af4ac32a6d16a8fded8c58c44c8c3cfbc8。两者共同记录：current_task_id = FIX-R15；FIX-R15.status = passed_local；decision = fix_r15_complete_awaiting_new_review；verdict = inconclusive；comparative_claims = unproven。同步机制本身没有发现问题。不过，这只是评审前的状态；本轮新发现的 P1-01 绕过必须在下一次状态更新中反映，不能继续把 P1-01 标记为已关闭。
- 离线测试与复现能力：test_div_derivable.py 5/5 PASS；test_build_delivery.py 8/8 PASS；Acceptance runner 30 PASS / 0 FAIL / 1 SKIP；60 份冻结输出 51/9，0 mismatch；Smoke validator 部分通过，未完成。Acceptance 的唯一 SKIP 是 AC-27：当前独立 Python 3.13.5 环境没有可导入的 MCP SDK，因此标记为 blocked_external。交付方 Python 3.12.3 隔离环境的 31/0/0 记录与此不同，不能把两者混为一谈。全量 unittest 的独立复跑没有完成：评审方启动了全部测试，但在 240 秒上限到达时仍运行到 test_core.CoreTests.test_concurrent_cas_has_one_winner，因此不能宣称独立复现了 248/248。交付方的 248 tests OK（skipped=1）日志确实存在，记录为 Python 3.12.3、34.048 秒，但它仍是交付侧证据。同样，旧 smoke 脚本在 180 秒后超时；已通过的部分包括 5/5 正确样本、5/5 marker-only 拒绝及 R6、R8、R9、R10 对抗样本，不能把未完成部分记为 PASS。

## 已披露限制的真实性审查

评审方对照了 ZIP 内的 FIX_R15.md 和历史 FIX_R14.md。结论：大部分旧限制确实有文档依据，但有两处需要纠正，且本轮新发现的五个缺口尚未被充分披露。核验表：CSS 可见性只是启发式子集——已披露；sfnt/WOFF 支持，CFF/WOFF2/local 不可判定——已披露，但 fail-closed 结论不成立于 fallback 场景；finding/evidence 字符并集可能导致部分字体欠隐藏——已披露；bolder/lighter 近似——已披露；lh/2 声界、strut 未建模——已披露；否定仅作子句级关键词匹配——已披露；组合子坍缩、伪类丢弃——在 FIX_R14 中披露；fenced code 内 style 收集导致过隐藏——在 FIX_R14 中披露；off-screen ±1000px 阈值——在 FIX_R14 中披露；动画延迟未建模——在 FIX_R14 中披露；-webkit-mask-box-image 区域未建模——在 FIX_R14 中披露；嵌套 SVG viewport 合成未建模——在 FIX_R14 中披露；mask 简写与 longhand 的声明顺序——R15 已修复，不再是旧限制。特别指出两个问题：1. 文档把 WOFF2/CFF/local 的不可判定描述成 fail-closed，但实现会跳过不可判定字体，再使用后续通用字体作出可见判断。这一描述需要纠正。2. 文档将非零宽高的简单字形点集视为非空轮廓，但没有判断重叠轮廓的实际填充结果。本轮已经用真实 Chromium 渲染证明该假设不成立。因此，不能仅凭文档中存在 limitations 章节就认定模型边界已经被充分披露。

## P0/P1/P2 清单

- P0：新增 P0——0。
- P1：P1-01 review-only 可见性验证绕过——OPEN，修复不充分。
- P2：P2-06 确认性证据——PARTIAL。
- P2：P2-08 构建文件名保护——CLOSED。
- P2：P2-12 双口径 diff——CLOSED。
- P2：P2-13 Drive/run-state 同步——CLOSED（本轮交付前状态）。
- P1-01 的五个独立反例：1. 字形轮廓抵消。2. WOFF2 不可判定字体加通用 fallback。3. 百分比高度裁剪祖先与巨大行高。4. selected option 的 label 属性覆盖子文本。5. 非零宽度的水平溢出裁剪。这些问题属于同一项核心安全边界失效，不应通过增加五个攻击名称补丁来结案。

## 下一轮最低返工要求（R16，评审方）

字体：按实际 glyph 填充结果判定可见性；不可判定字体不能在可能匹配字符时直接跳过并信任 fallback。布局：百分比高度必须根据真实包含块解析；同时处理水平和垂直裁剪、nowrap 等布局组合。包含块无法判定时必须 fail-closed。HTML：按实际显示规则处理 selected option 的 label 属性。测试方法：除纯 Python 断言外，使用真实 Chromium 渲染结果作为独立对照；既测隐藏攻击，也测合法内容的正向显示。验收范围：不再以已知攻击数量作为 P1 关闭的充分条件。必须有一套对未知机制的保守判定原则，并验证它确实执行。另外，R2_GATE 和 run-state 应在下一次状态更新中将 P1-01 改为未关闭，并记录本轮反例。当前 Drive 文件仍是评审前状态，评审方没有擅自修改它们。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R16：按评审方最低返工要求修计算边界——字体填充判定（简单字形按实际填充规则计算：重叠轮廓按 nonzero/evenodd 填充规则求净覆盖面积，净面积为零 → 隐藏；复合字形同理；不可判定字体在 fallback 链中不得跳过——当不可判定字体可能匹配字符时，该字符视为不可判定 → fail-closed，不得信任后续通用字体；修正 FIX_R15.md 的两处错误描述：WOFF2/CFF/local 的“fail-closed”结论在 fallback 场景不成立、非零宽高点集不等于非空轮廓）；布局百分比高度（_resolve_dim 解析百分比高度：按真实包含块链逐级解析，包含块高度确定时百分比可算；包含块无法判定 → fail-closed；line-height 裁剪须与所有裁剪祖先的解析后高度比较）；水平裁剪几何（width/height × overflow × white-space × text-align/text-indent 的完整裁剪计算：水平方向按行内方向与对齐方式算可见区间，1px 宽 + nowrap + 右对齐 → 内容整体在可见区间外 → 隐藏；无法计算 → fail-closed）；option label（已选中 option 的 label 属性覆盖子文本：label 存在时显示 label 而非子文本，finding 在子文本中 → 隐藏；label 为空字符串时回落子文本；未选中 option 仍按 R15 定义隐藏）；本轮 5 种新攻击全部进永久阴性对照并在 20 个 review-only 任务上运行；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.11（无新 live run）；Drive 上传；然后在**同一新对话走第 2 轮**终审（新对话已用 1/5 轮）。
