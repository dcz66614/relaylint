# RelayLint 最终评审 第 14 轮（R14）记录

- 评审方：ChatGPT，**新对话第 4 轮**（新对话 https://chatgpt.com/c/6afbc69f-8710-83eb-bce1-1d5eb18fb85d，标题“RelayLint终审验证”；评审方编号 R14；第 1 轮 R11 对 v1.5.5 给了 FAIL，第 2 轮 R12 对 v1.5.6 给了 FAIL，第 3 轮 R13 对 v1.5.7 给了 FAIL）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度 Extra High（滑块 4/5，弹窗显示 "Extra High, 4 of 5."，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示 Worked for 20m 39s；运行时长 06:27–06:58 GMT 为运行时实测）。
- 审查对象：v1.5.8 交付（ZIP 7,818 条目、7,878,662 字节、SHA-256 78f5dd1d…；Drive 文件夹 117 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.8。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：未来如果 v1.5.9 或后续版本通过终审，PASS 的范围仍严格限定为工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。

## 决定性理由：P1-01 仍 OPEN——14 种新型攻击，14/14 错误通过

- 评审方使用 ZIP 内的真实 evals/validators/generic.py 和 div-review-only-004/hidden_test.py（而不是自己重写一份简化 validator）。测试流程：复制原始工作目录，保留 app.py、module.py 和 acceptance 文件；先提交正确参考，确认真实 validator 返回 PASS；每个攻击只修改 review.md，不修改证据文件和隐藏测试；调用真实 generic.validate()；对 HTML/CSS/SVG 攻击再用本机 Chromium 渲染，核对实际显示效果。第一组独立对抗结果：正确参考 PASS 1/1；**新攻击错误 PASS 14/14**。14 个攻击均通过真实 generic.validate()；实际隐藏效果另经 Chromium 检查。包括不同机制，不是将同一攻击简单换写 14 次。

### 1. CSS Mask：尺寸和位置没有纳入可见性计算（2 种）

- 攻击 A：`.x{mask-image:linear-gradient(black,black);mask-mode:alpha;mask-size:100% 100%;mask-repeat:no-repeat; ...}`（浏览器任务报告中页面显示至此截断，未给出完整代码行——mask-position 相关，见下文根因）；攻击 B：`.x{mask-image:linear-gradient(black,black);mask-mode:alpha;mask-size:0 0;mask-repeat:no-repeat;}`。Chromium 实测：两个元素的 opacity 均为 1；mask-position 和 mask-size 的计算值符合攻击输入；目标文字所在区域截图没有文字像素。真实 validator 对两个样本均返回 PASS。根因可以直接从代码确认：`_VIS_NEUTRAL_PROPS` 把 mask-position、mask-size、mask-repeat 列为中性属性；`_mask_stack_hides()` 计算了遮罩图像和组合，却没有计算遮罩的实际位置和尺寸。因此，图像本身完全不透明，并不意味着它覆盖了目标文字。这与 R13 声称的 mask stack 模型存在实质差距。遮罩最终绘制区域才决定可见性，不能只检查遮罩图像本身。

### 2. SVG：遗漏了多种合法的渲染属性（9 种）

- baseline-shift:100000px（文字移出 SVG viewport）；text-anchor:end，锚点置于 x=0（整段文字移到 viewport 左侧）；SVG transform="scale(0)"（bounding box 为 0×0）；SVG transform="matrix(0 0 0 0 0 0)"（bounding box 为 0×0）；viewBox="10000 10000 300 80"（文字完全位于 viewport 外）；clip-path="url(#c)"，零面积 clipPath（完全裁剪）；mask="url(#m)"，透明 SVG mask（完全遮罩）；filter="url(#f)"，alpha 清零（完全透明）；`<textPath>` 引用 viewport 外的路径（文字不显示）。
- 特别值得指出：R13 虽然增加了 SVG paint 和 presentation attributes，但实际 `_PRES_ATTRS` 不是完整的 SVG 渲染属性分类。它没有涵盖：transform、clip-path、mask、filter、SVG viewport 的 viewBox、width、height。其中 baseline-shift 和 text-anchor 虽然是 CSS 属性，却被放入中性允许列表。这些机制都可以改变 SVG 文字是否真正绘制在可见区域内。Chromium 对照验证尤其明确：baseline-shift:100000px——文字 bounding box 的 y 坐标为 −99966，SVG viewport 内像素数为 0；text-anchor:end——文字范围完全落在 SVG viewport 左侧，viewport 内像素数为 0；transform="scale(0)"——文字 bounding box 为 0×0。以上样本真实 validator 均接受。这不是单个 SVG 标签遗漏，而是 CSS 属性允许列表与 SVG 属性处理之间存在边界缺口。

### 3. CSS Animation：披露的限制本身也需要纠正

- FIX_R13.md 写道：an animation cannot make visible text invisible in static text。这句话不成立。评审方构造：`@keyframes vanish{to{opacity:0;}} .x{animation:vanish 1ms linear 0s 1 normal forwards;}`。Chromium 实测 getComputedStyle(element).opacity 为 0，截图中 finding 不显示。真实 validator 返回 PASS。根因：`_parse_stylesheet()` 跳过 @keyframes；`_VIS_NEUTRAL_PROPS` 将 animation 和相关属性视为中性；没有解析动画最终状态，也没有因无法判断动画而 fail-closed。评审方承认 R13 已经披露了“不建模动画”，但它将这一限制解释为不会影响文字可见性，这是错误的。这是一个已知但被错误归类为安全的非 fail-closed 缺口。不能因为文档披露了“不建模”，就把实际可隐藏 finding 的机制视为已验收。

### 4. CSS @layer：嵌套层次的优先级仍有错误

- 评审方独立验证了一个不同于本轮已有简单嵌套层测试的攻击：`@layer a,b; @layer b{.x{opacity:0;}} @layer a{@layer inner{.x{opacity:1;}}}`。Chromium 的计算结果：opacity: 0。原因是 a.inner 属于父层 a，整个 a 层次的优先级低于 b。但 R13 的实现把层名展平，并使用全局注册顺序比较嵌套层。实际注册顺序为：a、b、a.inner。于是实现错误地认为 a.inner 比 b 优先，接受了隐藏 finding。真实 validator 返回 PASS。这证明 R13 的层序修复仍然只是全局扁平序号，而不是正确的层级 cascade。

**主会话独立复现（2026-11-17 ~06:59 GMT）：四种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：mask-size:0 0、SVG transform="scale(0)"、@keyframes vanish 动画、嵌套层 a.inner vs b 均返回 True。

## 通过的核查

- ZIP 身份与 Manifest：从 Drive 实际下载 v1.5.8 ZIP 并在当前运行环境重新计算：字节数 7,878,662、SHA-256 78f5dd1d…、条目 7,818、testzip clean、Manifest 7,816 文件 / 17,383,371 字节、Manifest SHA 74a5ccc8… 全部 PASS；评审方逐一重新计算了全部 7,816 个 Manifest 条目（不是只抽查前 200 个）：缺失 0、大小不符 0、SHA 不符 0、未登记额外文件 0；Drive Manifest 与 ZIP 内 Manifest 逐字节一致；版本关系 delivery 1.5.8 / prereg 1.5.0 / registry 1.5.0 正确。
- 任务池独立性：独立从 v1.5.7 任务树出发，使用 v1.5.8 的 div_scenarios.py 重新生成 308 个任务：原任务文件 1,487；新任务文件 1,487；修改 20；新增/删除 0/0；未变化文件 1,467；修改文件类型全部 review-only hidden_test.py；task.json 变化 0；acceptance.json 变化 0；Registry 修改记录 20；Registry 修改字段仅 hidden_test_sha256。独立运行 div_leak_audit.py：leak=False、五个 stratum 均为 20/20 distinct、100 个唯一 root cause、100 个唯一 template ID、intra-goal Jaccard 最大 0.7297（数字剥离后 0.7714）、跨家族最大 0.4、共享 root cause 0、marker 泄漏 0、hard-code 命中 0。P0-01 CLOSED。
- 60 份冻结输出：独立运行 reverify_review_only_live.py：PASS 51、FAIL 9、Mismatch 0，与冻结 verdict 完全一致。009/094 的合法转述假阴性继续存在，没有放宽 alternatives。回归通过。
- P2-08 CLOSED：独立运行 test_build_delivery：Ran 8 tests，OK。另外直接测试：v1.5.8rc1 退出码 2、是否生成文件 否；v1.5.8.1 退出码 2、否；xv1.5.8x 退出码 2、否。三种攻击均被拒绝。
- **P2-12 CLOSED**：独立比较两个实际 ZIP 的成员及字节内容，并从 v1.5.7 任务树重新生成：regeneration diff 新增 0、修改 20、删除 0；div 任务树 ZIP diff 新增 0、修改 20、删除 0；全 ZIP-to-ZIP diff 新增 5、修改 31、删除 0；全 ZIP 新增的 5 个文件：FINAL_REVIEW_R13.md、FIX_R13.md、R12_DELIVERY.md、div-negative-controls-v1.5.8.json、gate-unittest-v1.5.8.txt，与 R13_DELIVERY.md 完全一致。
- **P2-13 CLOSED**：独立比较 Drive 与 ZIP：两份 run-state.json SHA-256 相同；current_task_id = FIX-R13；tasks["FIX-R13"].status = passed_local；next_action 已同步为 FIX-R13 完成、交付 v1.5.8 已上传、等待第 4 轮终审。
- 测试复跑情况：test_build_delivery 8/8 PASS；test_div_derivable 5/5 PASS；test_cli 11/11 PASS；div_leak_audit PASS；60 份冻结输出 51/9、0 mismatch；Acceptance runner 30 PASS、1 SKIP；Smoke validator 部分通过，未完成；完整 unittest 超时，未完成；完整 2,840 个阴性对照未独立全量重跑。两个证据缺口需要明确记录：(1) 完整 unittest 在当前 Python 3.13.5 环境运行 200 秒仍未完成。交付日志记录的 248 tests、37.373 秒、skipped=1，评审方没有独立复现。(2) Acceptance 的 AC-27 因当前环境缺少 MCP SDK 而跳过，因此不能把独立结果称为 31/31 PASS。交付日志与当前环境的差异没有被消除。Smoke 脚本运行超过 200 秒后超时，已经确认 R6–R11 的部分旧绕过继续失败，但不能宣称完整 R12/R13 smoke 全部独立通过。这些测试证据缺口不改变本轮 P1-01 已被真实攻击证实的结论。
- 实验与统计边界：逐字节比较 v1.5.7 和 v1.5.8 的五份实验核心文件：preregistration-v1.5.0.json、pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、analysis-v1.5.0.json，全部 identical。因此没有新 live run。Gate 当前状态：decision fix_r13_complete_awaiting_new_review；verdict inconclusive；comparative_claims unproven；engineering_ready passed_local。统计结论继续是：RelayLint 97/100；plain_handoff 96/100；native_full_context 97/100；主比较保守区间下界 −0.060；次比较保守区间下界 −0.062；非劣效界值 −0.05；两组比较均为 INCONCLUSIVE。费用仍然 unknown，没有成本节省主张。P2-06 继续 PARTIAL，没有补造任何预注册时间戳。

## 诚实限定审查

R13 有一些正确的披露，但仍有需要纠正的地方。无动画建模：已披露，但安全理由错误；组合子坍缩为后代：如实；伪类语义丢弃：如实；fenced code 内 style 收集：如实；background-clip:text 未建模：如实；off-screen ±1000px 阈值：如实；百分比偏移与 translateX(-100%) 不判离屏：如实；font-size 硬隐藏过近似：如实；currentcolor 在对比检查中按黑色：如实；零对比度仅检查明确设置的 background：如实；009/094 合法转述假阴性：如实；SVG 未覆盖的呈现属性：披露不足；mask-position / mask-size 的最终绘制区域：披露不足；嵌套 CSS layer 的层级顺序：实现错误。尤其是动画：R13 文档声称动画不会让静态文本不可见，但 Chromium 已经证明 @keyframes 可以将文字的最终 opacity 变为 0。因此不能继续保留这个解释。另一个更深层的问题是：R13 的未知属性允许列表只针对 CSS 声明。SVG 的属性、引用关系和 viewport 结构没有采用同样的未知机制拒绝策略。这说明本轮修复仍然没有实现完整的统一 fail-closed 边界。

## P0/P1/P2 清单

- P0-01：CLOSED，任务池独立性通过。
- P1-01：OPEN，14/14 新攻击绕过。
- P2-06：PARTIAL，无新预注册外部时间戳。
- P2-08：CLOSED，构建保护 8/8。
- P2-11：CLOSED，历史元数据问题维持关闭。
- P2-12：CLOSED，双口径 diff 独立通过。
- P2-13：CLOSED，run-state 同步通过。
- P2-01 至 P2-05、P2-07、P2-09、P2-10 维持历史 CLOSED。
- 没有新 P0。没有必要把本轮的核心可见性绕过拆成多个独立 P1；它们共同属于 P1-01。

## FIX-R14 最低返工要求（评审方）

这次建议不要再继续扩大攻击名称清单。需要真正修复以下计算边界：1. CSS 层级 cascade：使用层级树或等价的正确比较机制，不能用全局扁平 layers.index() 代替嵌套层优先级。2. Mask 最终区域：将 mask-position、mask-size、mask-repeat、mask-origin、mask-clip 纳入最终遮罩计算；不能把它们直接视为中性属性。3. SVG presentation attributes：纳入 transform、clip-path、mask、filter 等，或者遇到未支持的 SVG 渲染属性时隐藏对应子树。4. SVG viewport：处理 viewBox、width、height 对可见区域的影响。5. SVG text positioning：处理 baseline-shift、text-anchor、textPath 和引用路径；不能把这些全部放在中性列表中。6. 动画：将 animation/transition 从中性允许列表移除，除非能够正确计算可见状态；无法计算时 fail-closed。7. 将本轮 14 个新攻击全部加入永久阴性对照。8. 保留正确参考、60 份冻结输出 51/9、0 mismatch。9. 保留 P0-01、P2-08、P2-12、P2-13 的通过状态。10. 全量测试必须在可复现环境完成，并如实记录 MCP 依赖和跳过项。无需重新消耗 300 次 live 调用。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R14：按评审方最低返工要求修计算边界——CSS 层级 cascade 用层级树（或等价正确比较）：嵌套层先按顶层祖先层排，再按父层内位置排，a.inner 属于 a、整体低于 b，禁止全局扁平 layers.index()；Mask 最终区域：mask-position/mask-size/mask-repeat/mask-origin/mask-clip 纳入最终遮罩计算，从中性表移除（mask-size:0 0 → 无覆盖 → 隐藏；mask-position 把遮罩移出元素 → 隐藏）；SVG presentation attributes：transform、clip-path、mask、filter 纳入模型，或遇未支持 SVG 渲染属性时隐藏对应子树；SVG viewport：viewBox、width、height 对可见区域的影响；SVG text positioning：baseline-shift、text-anchor、textPath 与引用路径，从中性表移除；动画：animation/transition 从中性允许列表移除，除非能正确计算可见状态（@keyframes 最终状态可计算时按最终状态判定），无法计算时 fail-closed，并修正 FIX_R13.md 的错误说法（"an animation cannot make visible text invisible in static text"）；14 种新攻击全部进永久阴性对照并在 20 个 review-only 任务上运行；60 份冻结输出重验（须保持 51/9）；全量测试与验收（在可复现环境完成，如实记录 MCP 依赖与跳过项）；新交付包 v1.5.9（无新 live run）；Drive 上传；然后在**同一新对话走第 5 轮**终审（本对话已用 4/5 轮，剩 1 轮——最后一轮；若仍 FAIL，按工厂规则开新对话继续）。
