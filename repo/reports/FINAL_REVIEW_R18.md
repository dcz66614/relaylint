# RelayLint 最终评审 第 18 轮（R18）记录

- 评审方：ChatGPT，**新对话第 3 轮**（新对话 https://chatgpt.com/c/6afc1772-d4cc-83ed-a633-44fe9a2bed4b，标题“RelayLint终审评审”；第 1 轮 R16 对 v1.5.10 给了 FAIL；第 2 轮 R17 对 v1.5.11 给了 FAIL；上一对话 R11–R15 全部 FAIL；第一对话 R1–R5：R4 对 v1.2.3 给了 PASS，R5 对 v1.4.0 给了 FAIL；第二对话 R6–R10 全部 FAIL）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未选），思考深度 Extra High（滑块 4/5，界面显示“Extra High, 4 of 5”，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示耗时 18m 49s；运行时长 11:07–11:29 GMT 为运行时实测）。
- 审查对象：v1.5.12 交付（ZIP 7,839 条目、8,899,569 字节、SHA-256 68e9ebad…；Drive 文件夹 143 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.12。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：未来如果后续版本通过终审，PASS 的范围仍严格限定为工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。当前非劣效仍然 INCONCLUSIVE；300 行 live 数据未改变，P2-06 继续 PARTIAL，费用仍 UNKNOWN。

## 决定性理由：P1-01 仍 OPEN——新的字体机制绕过（OpenType GSUB 连字替换）

- 本轮评审方没有停留在 font-size-adjust 和微小轮廓两个已知攻击上，而是进一步测试了 R17 保留为 neutral 的 font-feature-settings，发现一个新的绕过：OpenType GSUB 连字替换可以让 finding 标记整体消失，而其余文字仍然显示。
- 攻击构造：评审方用 FontTools 独立生成了一个合法 TrueType 字体：普通 ASCII 字符各自具有非零轮廓面积；字体包含一个 liga 连字替换规则；将整个 FINDING-1 和 FINDING-2 字符序列分别替换为一个空轮廓字形；空字形保留 advance width，但没有任何绘制轮廓。CSS：`.findings{font-family:"LigatureTrap";font-size:16px;font-feature-settings:"liga"1;}`
- 独立结果：字体文件合法 TTF，3,492 字节；Chromium 字体加载 loaded；GSUB liga 特性生效；普通字符轮廓非零；finding 标记轮廓空；真实 validator PASS，错误接受；Chromium 实际显示 finding 标记消失，后面的描述文字仍显示。评审方还做了关闭 liga 的正向对照：关闭时，完整标记正常出现；打开时，标记被替换为空字形。这不是整个元素不可见，而是更危险的情况：正文仍在，但正式 finding 标记不存在。
- 根因：R17 的 `_font_char_visible()` 对每个 Unicode 字符检查 cmap 对应 glyph 的填充面积和像素覆盖。它没有执行 OpenType GSUB shaping，也没有判断 font-feature-settings 启用的替换规则。与此同时，font-feature-settings 仍在 `_VIS_NEUTRAL_PROPS` 中，依据是它只改变字形形态、不移除字形。这个依据不成立：自定义字体可以通过 GSUB 把完整 finding 标记替换成空字形。因此，R17 的字体属性分类审计仍有遗漏，而且遗漏发生在用户明确要求重点审查的计算边界上。

**主会话独立核对（2026-11-17 ~11:30 GMT）：根因在代码中属实。** div_scenarios.py 第 905 行把 font-feature-settings 列在 `_VIS_NEUTRAL_PROPS` 中，第 894 行注释写“font-feature-settings only changes glyph forms”——正是评审方说的被证伪的依据；全文件 grep 找不到任何 GSUB/shaping 处理（仅第 895 行注释提到 ligatures）。生成的 hidden_test.py 第 4053–4057 行：通用字体直接返回可见；没有对应 @font-face 的字体名称也直接返回可见（`if not faces: return True`）；只有已识别的 @font-face 字体无法解析时，才按不可判定隐藏。注释写明“(System fonts are still trusted visible: no font bytes are available to judge them.)”。**主会话还直接实测了信任边界**：未注册字体名 "LigatureTrap"（无 @font-face）→ validator 返回 True。GSUB 攻击本身需 FontTools 构造带 liga 规则的字体，未在本地重建，但代码路径已证明 validator 不可能看到它（逐字符 cmap 检查、无 shaping、未注册字体直接信任可见）。

## 通过的核查

- 交付身份核验——全部通过：独立下载并解压 ZIP 后，完成了比文件大小比较更严格的内容校验。ZIP 条目 7,839；ZIP 字节数 8,899,569；ZIP SHA-256 与声明完全一致；Manifest 文件数 7,837；Manifest 总字节数 23,774,246；Manifest SHA-256 与声明完全一致；SHA256SUMS 7,837/7,837；文件缺失 0；文件内容或大小不匹配 0；.pytest_cache 0；__pycache__ 0；ZIP testzip clean。另外确认：ZIP 内 Manifest 与 Drive 下载的 Manifest 逐字节一致；版本号 delivery 1.5.12、preregistration 1.5.0、registry 1.5.0 正确；R16_DELIVERY.md 在包内，R17_DELIVERY.md 不在包内；battery_r17.py 确实已经进入交付包；排除规则这次不仅体现在报告中，也进入了实际构建工具 delivery_common.py，没有再次发生 R15/R16 的缓存文件漏包事故。交付身份、文件完整性和构建卫生均通过。
- R17 修复及历史回归：修复有效。169/169 独立通过。评审方运行了交付包内的 repo/evals/negative_controls/battery_r17.py，直接加载本轮的真实 div-review-only-004/hidden_test.py：正向样本 64/64 通过，攻击样本 105/105 拒绝。包括：font-size-adjust:0：REJECT；1 font-unit 字形：REJECT；font-size-adjust:0.05 导致亚像素覆盖：REJECT；未知 x-height ratio：REJECT；font-variation-settings:'wght' 100：REJECT；65px 窗口、55px 缩进、部分 finding 标记：REJECT；行高裁剪导致标记被截断：REJECT。正向控制也通过，包括正常字号、正常字体、已知字体比例、font-size-adjust:none、正常缩进以及行高足够的裁剪盒。这说明 R17 针对上一轮三个攻击的修复不是无效补丁；问题在于它仍未覆盖 OpenType shaping 对实际文字的影响。
- 三个未知布局探针：交付证据已经补齐。代码、JSON、Battery 均存在。本轮与 R16 的证据缺口不同，评审方实际检查了三个交付文件：repo/evals/negative_controls/div_negative_controls.py、repo/evals/negative_controls/battery_r17.py、repo/reports/div-negative-controls-v1.5.12.json。三个探针在 JSON 中各有 22 次出现记录，且每个变体均为 0/20 错误接受：css-layout-pct-height-unknown-cb 0/20，独立单任务实测 REJECT；css-layout-pct-width-unknown-cb 0/20，独立单任务实测 REJECT；css-layout-unjudgeable-var-width 0/20，独立单任务实测 REJECT。这次没有发现 R16 那种“报告声称有探针，但程序中实际不存在”的问题。**主会话先前已核对属实（grep 计数：.py 中各 2–3 次，JSON 中各 22 次）。**
- 60 份冻结输出：51/9，0 mismatch。独立运行 ZIP 内的 reverify_review_only_live.py：PASS 51，FAIL 9，Verdict mismatch 0。009/094 的已披露假阴性仍然保留，没有为了通过回归而放宽 alternatives。
- P2-12 双口径 diff：独立核验通过。评审方重新下载 v1.5.11 和 v1.5.12 两个 ZIP，比较全部成员的 SHA-256，并另外比较两个 Manifest。Manifest 路径 + SHA-256：新增 6、删除 0、修改 29；ZIP 文件大小：新增 6、删除 0、修改 29；ZIP 内容 SHA-256：新增 6、删除 0、修改 31。多出的两个内容变化是 MANIFEST.json 和 SHA256SUMS.txt。进一步确认：20 个 review-only hidden_test.py 修改；Registry 恰好 20 项修改，每项只有 hidden_test_sha256 变化；task.json 修改 0；acceptance.json 修改 0；没有额外删除或隐藏的任务文件。P2-12 可以继续 CLOSED。
- P2-08：CLOSED，独立核验通过。tests.test_build_delivery：8/8 PASS；v1.5.12rc1：exit 2，无文件写出；v1.5.12.1：exit 2，无文件写出；xv1.5.12x：exit 2，无文件写出。三次均通过真实 tools/build_delivery.py，使用有效的 --out 参数执行。
- P2-13：交付前同步通过，字节级一致。Drive 下载文件与 ZIP 内文件完全一致：MANIFEST.json SHA-256 f391f759487e1e7e2a71c71f0e1ead03908f36ddfc2ab2637527373f7d867f5a；SHA256SUMS.txt SHA-256 7097d3fecf33e7598f603ec2691d44631f0c7487149d443eab8c6449d7e944a5；R2_GATE.json SHA-256 ffb052e11c72f3db1e43cfa5e3282ac470a6da72fcd46522335f577b4d25a81f；run-state.json SHA-256 e3e1b0884769c31473b16b5f70aa3d4372655576850bd468a8911d9127f9b756。R2_GATE 正确记录了 P1-01 在本轮开始前尚未关闭。不过，当前状态文件仍然是终审前的状态：FIX-R17.status = passed_local，decision = fix_r17_complete_awaiting_new_review。本轮出现新的决定性反例后，应更新状态，不能继续将 P1-01 视为已关闭。
- 独立测试完成度（严格区分交付方记录与评审方复现）：Battery R17：交付方记录 169/169，评审方独立结果 169/169；Negative controls：交付方记录 0/4240 通过，评审方全量运行超时、报告和探针已核验；Smoke：交付方 exit 0，评审方 180 秒超时、部分通过；60 frozen outputs：交付方 51/9，评审方 51/9，0 mismatch；Derivability：交付方 5/5，评审方 5/5；Leak audit：交付方 PASS，评审方 PASS；Build tests：交付方 8/8，评审方 8/8；Acceptance：交付方 31/31，评审方 30 PASS / 1 SKIP / 0 FAIL；Full unittest：交付方 248 OK，1 skip，评审方 300 秒超时、未完成。独立全量 unittest 在 Python 3.13.5 环境运行至 test_concurrency.TestConcurrency.test_loads_and_crash_recovery，随后达到 300 秒上限，不能将它记为 248/248 独立通过。Acceptance 的 AC-27 因当前 Python 环境缺少 MCP SDK 而跳过。交付方 Python 3.12.3、MCP SDK 1.29.0 隔离环境的 31/31 记录保留为交付侧证据。因此，本轮全量回归证据仍有独立复现缺口，但这不是本轮 FAIL 的决定性原因。
- 剩余限制的真实性审查：以下限制有实际代码或文档依据，应继续保留：CSS 可见性模型仍是启发式子集，不是完整浏览器引擎；font-size-adjust: from-font 按恒等处理，首个可解析字体与实际使用字体不一致时存在误差；1 px² 阈值是保守判定，不等价于精确的浏览器栅格化；垂直 marker 使用 em-box 底界，可能过度隐藏；009/094 合法转述仍被严格 alternatives 拒绝；否定仍然是子句级处理；非劣效仍未建立。另发现一处文档不一致：FIX_R17.md 一处说系统字体仍被信任为可见，另一处却说系统字体没有字节可判断时 fail-closed。实际代码在 hidden_test.py 第 4053–4057 行：通用字体直接返回可见；没有对应 @font-face 的字体名称也直接返回可见；只有已识别的 @font-face 字体无法解析时，才按不可判定隐藏。所以实际行为是：系统/本地字体仍然可能被信任为可见，不是普遍 fail-closed。这项文档问题建议列入下一轮修正。

## P0/P1/P2 清单

- P0：新增 P0——0。
- P1：P1-01 review-only 可见性验证绕过——OPEN。
- P2：P2-06 确认性证据——PARTIAL。
- P2：P2-08 交付构建保护——CLOSED。
- P2：P2-12 双口径 diff——CLOSED。
- P2：P2-13 交付状态同步——CLOSED（交付前）。
- P2：R17 系统字体处理文档不一致——待修正。

P1-01 的决定性新反例是：本地已安装字体 + GSUB 默认 ligature 将 finding 标记替换为空字形，而 validator 将未声明为 @font-face 的字体直接判定可见。它同时击穿了 R17 关于系统字体处理的预期，以及字体像素面积检查的完整性。

## R18 最低返工要求（评审方）

这次不建议仅把 font-feature-settings 从 neutral 移到 hide，因为评审方构造的攻击在 font-feature-settings:normal、没有显式声明该属性时也成立。真正需要修复的是字体实际 shaping 与系统字体信任边界：1. 本地字体机制：不能将所有没有 @font-face 的字体名称直接判为可见。无法取得字节、无法判断实际使用字体时，应 fail-closed。2. OpenType shaping：必须处理 GSUB、默认 ligature、空字形替换以及实际使用 glyph 的像素覆盖，或者对无法建模的字体 shaping 保守拒绝。3. 字体属性分类：重新审查 font-feature-settings、font-variant、font-optical-sizing 等属性，不能仅凭它们改变的是 glyph 形态就认定不会隐藏文字。4. 标记级验证：继续保留 marker 可读性机制，但要把字体 shaping 后的实际 marker 可见性纳入判定。5. 回归测试：将本轮本地字体 GSUB 攻击加入永久电池；保留 64 个正向样本和历史攻击，不能通过过度拒绝所有正常 review 来换取攻击全绿。6. 状态与文档：更新 R2_GATE、run-state，并纠正系统字体 fail-closed 的矛盾描述。7. 完整回归：尽量提供可独立复现的全量 unittest、negative-controls 和 smoke 结果。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R18：按评审方最低返工要求修字体 shaping 与系统字体信任边界——(1) 本地/系统字体信任边界：没有 @font-face 的字体名不得直接判可见；无法取得字节、无法判断实际使用字体时 fail-closed；通用字体族（sans-serif 等）的处理须写清：要么查系统字体库实际匹配，要么保守处理，禁止默认信任。(2) OpenType shaping：用 FontTools 解析 GSUB（至少 liga/calt/clig/dlig 等默认开启的替换特性 + font-feature-settings/font-variant 启用的特性），对 finding 标记字符序列执行替换后按实际使用 glyph 判像素覆盖；无法解析 GSUB/无法建模 shaping 时 fail-closed；默认 liga 在 font-feature-settings:normal 时仍生效，不得以“未声明该属性”作为安全理由。(3) 字体属性分类再审计：font-feature-settings、font-variant、font-optical-sizing、font-variant-ligatures、font-variant-caps 等逐项重审，写清依据。(4) 标记级验证：shaping 后的实际 marker 可见性纳入判定；GSUB 攻击进永久电池（用 FontTools 构造带 liga 规则的字体复现攻击样本，评审方样本字体 3,492 字节、FINDING-1/2 序列替换为空轮廓字形）；保留 64 个正向样本与历史攻击，不得通过过度拒绝正常 review 换攻击全绿。(5) 文档纠正：FIX_R17.md 的系统字体描述矛盾（FIX_R17.md 是历史记录不改写，纠正写在 FIX_R18.md 中）。(6) 60 份冻结输出重验须保持 51/9；全量测试与验收；新交付包 v1.5.13（无新 live run）；Drive 上传；然后在**同一新对话走第 4 轮**终审（新对话已用 3/5 轮）。
