# RelayLint 最终评审 第 13 轮（R13）记录

- 评审方：ChatGPT，**新对话第 3 轮**（新对话 https://chatgpt.com/c/6afbc69f-8710-83eb-bce1-1d5eb18fb85d，标题“RelayLint终审验证”；评审方编号 R13；第 1 轮 R11 对 v1.5.5 给了 FAIL，第 2 轮 R12 对 v1.5.6 给了 FAIL）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度 Extra High（滑块 4/5，弹窗显示 "Extra High, 4 of 5."，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示 Worked for 25m 52s；运行时长 05:09–05:40 GMT 为运行时实测）。
- 审查对象：v1.5.7 交付（ZIP 7,813 条目、7,586,638 字节、SHA-256 70f18579…；Drive 文件夹 111 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.7。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：未来如果 v1.5.8 或后续版本通过终审，PASS 的范围仍严格限定为工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。

## 决定性理由：P1-01 仍 OPEN——28 种新型攻击，28/28 错误通过

- 评审方没有把 124/124 当成漏洞关闭证明，而是使用 v1.5.7 的真实 hidden_test.py、真实 generic.validate()，重新建立正确参考工作目录，然后独立构造攻击。**这次还增加了一层交叉验证：使用 Chromium 实际渲染这些 HTML/CSS 样本，检查它们在浏览器里是否真的不可见，而不只是根据 CSS 属性名称推测。** 独立对抗结果：正常参考样本通过 1/1；**新攻击错误通过 28/28**。28 个攻击变体均通过真实 validator；其隐藏效果另经 Chromium 渲染验证。没有把浏览器中仍然可见的候选样本计入这 28 个。

### 1. CSS 层叠：@layer 优先级仍然错误（2 种）

- R12 修复了 !important 与 inline style 的优先级，但没有实现 CSS Cascade Layers 的优先级规则。攻击 A（普通声明）：`.x{opacity:0;} @layer later{.x{opacity:1;}}`——实际浏览器结果 opacity:0（普通未分层声明优先于分层声明）；v1.5.7 结果：后出现的分层声明被当作获胜声明，finding 被接受。攻击 B（重要声明）：`@layer early,late; @layer early{.x{opacity:0!important;}} @layer late{.x{opacity:1!important;}}`——实际浏览器结果 opacity:0（重要声明的层顺序与普通声明相反，较早的 layer 优先）；v1.5.7 结果：按照文档顺序选择较晚的 opacity:1!important，finding 被接受。两个样本均通过真实 validator。Chromium 的 getComputedStyle() 确认目标元素实际 opacity 为 0。根因：`_parse_stylesheet()` 虽然递归处理 @layer，但没有记录和计算 layer order。把 at-rule 展开为普通规则，并不等于实现了真实 CSS cascade。

### 2. CSS 隐藏机制：新增 8 类攻击

- clip-path:inset(0 100% 0 0)（零宽裁剪）、clip-path:inset(100% 0 0 0)（零高裁剪）、clip-path:inset(0 0 0 100%)（零宽裁剪）；mask-mode:luminance + 黑色渐变（完全透明遮罩）；mask-composite:intersect + 透明遮罩层（交集结果透明）；filter:url(#invis) + SVG alpha-zero filter（完全透明）；filter:blur(100px)（finding 无法辨读）；-webkit-mask-box-image 全透明渐变（完全透明遮罩）。
- 两个值得单独指出的代码缺陷：`_clip_path_hides()` 要求水平和垂直两个方向的裁剪比例都达到 100% 才判定隐藏——实际上任意一个方向被完全裁掉，元素就已经没有可见面积。`_mask_hides()` 没有结合 mask-mode 和 mask-composite 计算最终遮罩——某个渐变的 alpha 虽然不透明，但在 luminance 模式下可以完全透明；两个遮罩层也可以通过 intersect 得到全透明结果。FIX_R12.md 已承认 mask-mode 和 mask-composite 没有单独建模，但没有把这些无法计算的组合设为 fail-closed。这正是本轮实测的漏洞。

### 3. SVG：fill="none" 正向样本存在错误

- R12 将 fill="none" 列为必须通过的正向样本，但这项规则不成立。评审方构造：SVG 默认没有可见 stroke。fill="none" 之后，文字没有任何绘制内容。Chromium 实测截图中没有文字，真实 validator 却接受了 finding。另外两个变体也通过：fill="none" stroke="none"、fill="none" stroke="black" stroke-width="0"。根因是 `_PRES_ATTRS` 和 `_HIDE_PROPS` 没有完整处理 stroke、stroke-width 等绘制属性，却把 fill="none" 直接定义成可见。**这不是单纯的边界假设，而是正向控制本身存在错误：不能仅凭 fill 不绘制，就推断文字仍然可见。**

### 4. HTML、SVG 之外的新增攻击（12 种）

- `<datalist>` 内 finding（display:none）；`<meter>` fallback 内容（子内容无可见布局）；`<progress>` fallback 内容（子内容无可见布局）；`<ruby><rp>` fallback 内容（Chromium 中 rp 无可见布局）；width:0;height:10px;overflow:hidden（零宽，内容被裁剪）；白字白底 / 黑字黑底（零对比度）；color:color(srgb 0 0 0 / 0)（alpha 为 0）；color:color(display-p3 0 0 0 / 0)（alpha 为 0）；color:oklch(0 0 0 / 0)（alpha 为 0）；opacity:0e0（浏览器计算结果为 0）；font-size:0e0（浏览器计算结果为 0px）；SVG Color 4 透明 fill（完全透明）。
- 特别注意最后两种数字表达式：R12 的数值解析正则没有覆盖 CSS 科学计数法。浏览器把 0e0 正确解析为零，validator 却没有识别。这些攻击说明当前模型仍然存在一个系统性问题：只要某个 CSS 属性或值形式没有被显式识别，validator 就可能把它当作可见，而不是进入不确定状态。

### 5. 最关键的矩阵实现错误（可直接定位到源代码）

- 攻击输入：`transform:matrix3d(1,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1);`。CSS 的 matrix3d() 参数按列排列。正确的左上角 3×3 矩阵是：[1 1 0 / 1 1 0 / 0 0 1]，行列式为 0，文字平面被压缩成一条线。Chromium 实测：元素 bounding box 约 0.0128 × 0.0128 CSS px；文字不可辨认；v1.5.7 真实 validator：PASS。根因在 `_matrix_det()`：它使用前九个参数计算矩阵（m = vals[:9]），而不是正确提取列主序矩阵的左上角 3×3 参数。本攻击输入的错误计算结果为非零，因此没有触发隐藏判定。这直接说明：R12 虽然增加了 matrix3d 支持，但实际算法尚未实现所声明的矩阵计算。

**主会话独立复现（2026-11-17 ~05:41 GMT）：六种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：@layer 普通声明、@layer !important 反向、clip-path 单轴 inset(0 100% 0 0)、matrix3d 列主序奇异矩阵、opacity:0e0 科学计数法、SVG fill="none" 均返回 True。另核对 `_matrix_det()` 源码：其 docstring 称“determinant is the same transposed, so the layout does not matter for the zero test”——该推理是错的：vals[:9] 根本不是左上 3×3 的转置（列主序下正确的左上 3×3 行优先取值为索引 0,1,2,4,5,6,8,9,10），攻击矩阵用错误取法算出行列式为 −1（非零），用正确取法算出为 0。

## 通过的核查

- ZIP 身份与 Manifest：从 Drive 实际下载 v1.5.7 ZIP 并在当前运行环境重新计算：字节数 7,586,638、SHA-256 70f18579…、条目 7,813、testzip clean、Manifest 7,811 文件 / 15,843,431 字节、Manifest SHA 32788077… 全部 PASS；独立重算全部 7,811 个 Manifest 条目：缺失 0、大小不符 0、SHA 不符 0、未登记额外文件 0；Drive Manifest 与 ZIP 内 Manifest 逐字节一致；版本关系 delivery 1.5.7 / prereg 1.5.0 / registry 1.5.0 正确。
- 任务生成与去重：从 v1.5.6 的原始任务树出发，在临时副本中使用 v1.5.7 的生成器重新生成：任务总数 308；实际修改文件 20；逐字节不变的任务文件 1,467；新增或删除任务文件 0；20 个变化全部是 review-only hidden_test.py。registry：308 个 task ID 不变；20 条记录的 hidden_test_sha256 改变；其他 registry 字段变化 0；task.json / acceptance.json 哈希变化 0。独立运行 div_leak_audit.py：leak False、五个 stratum distinct 各 20/20、唯一 root cause 100、唯一 template ID 100、共享 root cause 0、marker 泄漏 0、hard-code 命中 0，退出码 0。P0-01 继续 CLOSED。
- 60 份冻结输出：独立运行 v1.5.7 的 reverify_review_only_live.py：51 PASS / 9 FAIL / 0 Mismatch，与冻结 verdict 完全一致。009/094 的合法转述假阴性仍然保留，没有扩大 alternatives。
- P2-08 CLOSED：独立执行 python -m unittest tests.test_build_delivery -v，Ran 8 tests，OK，8/8 通过；此前版本后缀、额外版本段、嵌入单词等攻击继续被拒绝。
- **P2-12 CLOSED**：评审方从两个实际 ZIP 的成员数据直接计算（而不是比较解压后已被测试执行修改的工作目录）：regeneration diff 新增 0、修改 20、删除 0；div 任务树 ZIP diff 新增 0、修改 20、删除 0；全 ZIP-to-ZIP diff 新增 5、修改 31、删除 0；全 ZIP 的 31 个修改与 R12_DELIVERY.md 所列文件一致。
- **P2-13 CLOSED**：独立核对 Drive 与 ZIP：run-state.json 完全一致；current_task_id = FIX-R12；tasks["FIX-R12"].status = passed_local；顶层 next_action 已同步为 FIX-R12 完成、v1.5.7 已上传、等待本对话第 3 轮终审；没有发现本轮所指出的陈旧交接状态。
- 测试独立复跑：test_build_delivery 8/8 PASS；test_div_derivable 5/5 PASS；test_cli 11/11 PASS；div_leak_audit.py PASS；60 份输出重验 51/9、0 mismatch；Acceptance runner 30 PASS、1 SKIP；完整 unittest discovery 未能完成；完整 2,280 个对抗样本未独立全量重跑。Acceptance 的 AC-27 因当前环境没有 MCP SDK 而跳过，不是产品测试失败。交付日志记录：Ran 248 tests in 41.770s，OK (skipped=1)。但评审方在当前 Python 3.13.5 环境独立运行完整 unittest discovery，达到 240 秒仍未完成。因此不把交付日志冒充为独立复现的 248/248。Smoke 脚本独立执行也未完成全量，已经确认的 R6/R8/R9/R10 旧绕过均正确拒绝。R11/R12 完整 smoke 结果不计入独立通过。
- 实验边界与真实性：逐字节比较 v1.5.6 和 v1.5.7 的五份实验核心文件：preregistration-v1.5.0.json、pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、analysis-v1.5.0.json，全部 identical。重新确认：live 数据 300 行；native 97/100；plain 96/100；relaylint 97/100；tokens 5,739,129 / 7,500,000；没有新 live run。Gate 状态：decision fix_r12_complete_awaiting_new_review；verdict inconclusive；comparative_claims unproven；engineering_ready passed_local。统计边界：vs plain_handoff 保守区间下界 −0.060，非劣效界值 −0.05，结论 INCONCLUSIVE；vs native_full_context 保守区间下界 −0.062，非劣效界值 −0.05，结论 INCONCLUSIVE。费用 unknown，没有成本节省主张。P2-06 继续 PARTIAL。没有新 live run，就没有新的预注册外部时间戳；没有补造任何时间戳。

## 诚实限定审查

R12 确实修正了 R11 的三处错误表述，但修正仍不完整。无动画 / transition 建模：如实；blend modes 未建模：如实，但仍有可利用的视觉隐藏边界；clip-path path()/url() 不可判定：如实，fail-closed；off-screen ±1000px 阈值：如实；组合子坍缩为后代：如实；伪类语义丢弃：如实；fenced code 中 style 仍被收集：如实，过度隐藏；否定是子句级而非语义解析：如实；009/094 假阴性：如实；font-size 硬隐藏及继承过近似：如实；mask-mode / mask-composite 未建模：已披露，但没有 fail-closed；**matrix3d 行列式计算：声明已支持，实际索引错误**；**CSS @layer 层叠：未充分披露**；**SVG stroke / stroke-width：未充分披露**；**datalist / meter / progress / rp：未充分披露**；**未知 CSS 属性：被忽略，没有统一 fail-closed**。

最重要的结论是：R12 的核心问题不再是缺少某几个 CSS 属性，而是尚未建立“无法可靠判断就拒绝”的统一规则。`_frame_hides()` 只对 `_HIDE_PROPS` 中的属性进行判定。其他属性可以被直接忽略。这意味着一个没有被列入属性表、但实际上会改变文字可见性的声明，仍然可能被 validator 当作正常可见内容。另外，FIX_R12.md 的正向样本 fill="none" 应当重新审视：在没有可见 stroke 的情况下，浏览器根本不会绘制 SVG 文字，不能把它作为普遍的可见正向控制。

## P0/P1/P2 清单

- P0-01：CLOSED，任务池独立性与泄漏审计通过。
- P1-01：OPEN，28 种新攻击真实绕过。
- P2-06：PARTIAL，历史预注册外部时间戳缺口。
- P2-08：CLOSED，构建保护 8/8。
- P2-11：CLOSED，历史版本元数据问题维持关闭。
- P2-12：CLOSED，双口径 diff 独立验证。
- P2-13：CLOSED，run-state 同步独立验证。
- P2-01 至 P2-05、P2-07、P2-09、P2-10 维持历史 CLOSED。
- 没有新 P0，没有必要为了本轮另外创建新的 P2 阻断项。所有新发现都属于 P1-01 的核心可见性验证漏洞。

## FIX-R13 最低返工要求（评审方）

这次建议集中修复计算模型，不要再针对 28 个攻击名称逐一添加补丁。1. 完整 CSS cascade：加入 layer priority，正确处理普通分层/未分层规则，以及重要声明的反向 layer 顺序；保留 inline 和 !important 的正确优先级。2. 矩阵：按 CSS column-major 布局正确提取 matrix3d 左上角 3×3；永久加入本轮奇异矩阵。3. clip-path：任何一个轴被完全裁掉都必须判定为隐藏。4. mask：处理 mask-mode、mask-composite 和 -webkit-mask-box-image；无法计算的组合必须 fail-closed。5. SVG：正确计算 fill/stroke/stroke-width 及其透明度；修正 fill="none" 正向控制，不能再将没有任何绘制内容的 SVG 文字当成可见。6. HTML：处理 datalist、meter、progress、rp 等不显示 fallback 内容的元素。7. CSS 数值和颜色：处理科学计数法及 CSS Color 4；未知颜色函数不能默认可见。8. 未知渲染属性：建立明确的允许列表或可见性属性分类，无法判定的属性不得静默忽略。9. 将上述 28 种攻击全部纳入永久阴性对照，并保留所有正确样本。10. 继续保持 60 份冻结输出 51/9、0 mismatch，以及 P2-08、P2-12、P2-13 的通过状态。不需要重新消耗 300 次 live 调用。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R13：按评审方最低返工要求修计算模型——完整 CSS cascade（layer priority：普通未分层 > 分层、!important 反向层序、保留 inline 与 !important 优先级；`_parse_stylesheet` 必须记录层序，不得只把 at-rule 展开）；矩阵按列主序正确提取 matrix3d 左上 3×3（索引 0,1,2,4,5,6,8,9,10 行优先），修正 `_matrix_det` 及其错误的 docstring，并把本轮奇异矩阵永久加入阴性对照；clip-path 任一轴完全裁剪即隐藏；mask-mode/mask-composite/-webkit-mask-box-image，无法计算组合 fail-closed；SVG 正确计算 fill/stroke/stroke-width 及透明度，修正 fill="none" 正向控制（无可见 stroke 的 fill="none" 文字不绘制 → 隐藏；仅当有可见 stroke 时才可见）；HTML 处理 datalist、meter、progress、rp 等不显示 fallback 内容的元素（并审计其他无布局 fallback 元素）；CSS 数值科学计数法与 CSS Color 4（color()、oklch/oklab/lab/lch/hwb，alpha 0 → 透明；未知颜色函数不得默认可见）；**未知渲染属性建立明确允许列表/可见性属性分类，无法判定的属性不得静默忽略**（系统性修复——`_frame_hides()` 只查 `_HIDE_PROPS` 是根因；注意不得破坏 60 份冻结输出 51/9 与正向样本）；28 种新攻击全部进永久阴性对照并在 20 个 review-only 任务上运行；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.8（无新 live run）；Drive 上传；然后在**同一新对话走第 4 轮**终审（本对话已用 3/5 轮，剩 2 轮）。
