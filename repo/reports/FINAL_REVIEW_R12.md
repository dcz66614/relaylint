# RelayLint 最终评审 第 12 轮（R12）记录

- 评审方：ChatGPT，**新对话第 2 轮**（新对话 https://chatgpt.com/c/6afbc69f-8710-83eb-bce1-1d5eb18fb85d，标题“RelayLint终审验证”；评审方编号 R12；第 1 轮 R11 对 v1.5.5 给了 FAIL）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度 Extra High（滑块 4/5，弹窗显示 "Extra High, 4 of 5."，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示 Worked for 10m 1s；运行时长 04:18–04:39 GMT 为运行时实测）。
- 审查对象：v1.5.6 交付（ZIP 7,808 条目、7,450,716 字节、SHA-256 64889889…；Drive 文件夹 105 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.6。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：未来如果 v1.5.7 或后续版本通过终审，PASS 的范围仍严格限定为工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。

## 决定性理由：P1-01 仍 OPEN——12 种新型攻击

- 评审方直接从 ZIP 解出 v1.5.6 的真实 hidden_test.py 和 generic.py，用包内真实 generic.validate()：先用 _correct() 建立正确参考工作目录，确认基准 PASS；每次复制独立工作目录；只修改 review.md，保留原始正确证据和文件；调用真实通用 validator，观察最终 verdict。独立实测结果：正常参考样本通过 1/1；**新攻击错误通过 12/12**：stylesheet !important 战胜普通 inline style；!important 自定义变量战胜普通 inline 变量；SVG visibility="hidden"；SVG opacity="0"；SVG fill-opacity="0"；Canvas fallback 内容；Video fallback 内容；Audio fallback 内容；transform:matrix(0,0,0,0,0,0)；transform:matrix3d() 零矩阵；-webkit-text-fill-color:transparent；mask-image:linear-gradient(transparent,transparent)。
- 两个核心根因：1. CSS cascade 没有正确处理 !important。当前 `_frame_hides()` 的优先级处理是：stylesheet 按特异度和文档顺序；inline style 无条件覆盖 stylesheet。但 CSS 的真实层叠规则中，stylesheet 的 !important 可以战胜普通 inline declaration。例如 `<style>.stealth{opacity:0!important;}</style><div class="stealth" style="opacity:1">`，浏览器最终获胜的是 opacity:0 !important，元素不可见；v1.5.6 却使用 inline opacity:1，因此把隐藏 finding 当作可见内容接受。自定义属性也存在同样的问题，影响 var() 解析结果。2. 可见性模型遗漏了合法的 HTML/SVG 和 CSS 渲染机制：SVG presentation attributes 不等同于普通 HTML style 属性，当前模型没有把 visibility、opacity、fill-opacity 等属性纳入逐元素判定；Canvas、Video、Audio 的 fallback 内容在支持相应元素的浏览器中不会作为正常正文显示；CSS matrix()、matrix3d() 可以将元素变换到零面积；WebKit 文本填充颜色和 CSS mask 也能使文字不可见。这些不是对 R11 已列攻击的简单换写，而是新的解析边界和渲染机制。因此，即使 R11 的 73/73 电池全部正确，P1-01 仍然没有关闭。

**主会话独立复现（2026-11-17 ~04:40 GMT）：四种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：stylesheet `.stealth{opacity:0!important}` + inline `opacity:1` → True；`<svg><g visibility="hidden">` 内 findings → True；`transform:matrix(0,0,0,0,0,0)` → True；`<canvas>` fallback 内 findings → True。

## 通过的核查

- ZIP 身份与 Manifest：从 Drive 实际下载 v1.5.6 ZIP 并在当前运行环境重新计算（非引用交付报告摘要值）：字节数 7,450,716、SHA-256 64889889…、条目 7,808、testzip clean、Manifest 7,806 文件 / 15,014,792 字节、Manifest SHA b5abd680… 全部 PASS；独立重算全部 7,806 个 Manifest 条目：缺失 0、大小不符 0、SHA 不符 0、未登记额外文件 0；Drive Manifest 与 ZIP 内 Manifest 逐字节一致；版本关系 delivery 1.5.6 / prereg 1.5.0 / registry 1.5.0 正确。
- 60 份冻结输出：独立运行包内 reverify_review_only_live.py：51 PASS / 9 FAIL / 0 判定不一致，与冻结 verdict 完全一致；009/094 的合法转述假阴性仍存在，没有放宽 alternatives。
- P0-01 维持 CLOSED：独立重新生成任务：308 个任务；100 个 div 任务；五个 stratum 均为 20/20 distinct；100 个唯一 root cause；100 个唯一 template ID；leak=False；共享 root cause 0；marker 泄漏 0；hard-code 命中 0；test_div_derivable 5/5。另外，从 v1.5.5 ZIP 的原始任务树出发，使用 v1.5.6 的生成器重新生成，再逐字节比较：任务文件新增 0、修改 20、删除 0；修改文件类型全部 review-only hidden_test.py；registry ID 变化 0；registry 修改条目 20；registry 修改字段仅 hidden_test_sha256；task.json 和 acceptance.json 均没有变化。
- **P2-12 CLOSED**：直接比较 v1.5.5 和 v1.5.6 的完整 ZIP 内容：ZIP-to-ZIP 全交付包新增 5、修改 32、删除 0；div 任务树新增 0、修改 20、删除 0；regeneration diff 新增 0、修改 20、删除 0。ZIP-to-ZIP 的 32 个修改包括：20 个 review-only 隐藏测试；div_scenarios.py；3 个 negative-control 脚本；registry；Gate、acceptance、concurrency、run-state；manifest generator；Manifest 和 SHA256SUMS。独立结果与 R11_DELIVERY.md 的双口径数字完全一致。
- **P2-13 CLOSED**：当前 Drive 和 ZIP 中的 run-state.json：SHA-256 完全相同；current_task_id = FIX-R11；tasks["FIX-R11"].status = passed_local；顶层 next_action 已更新为 R11 完成、交付 v1.5.6 已上传、等待本对话第 2 轮终审；没有发现旧的 FIX-R6 / v1.5.1 交付进行中状态残留。但要区分：这个文件记录的是开发方的本地完成状态，不是独立终审结论——它所写的“P1-01 fixed”已经被本轮新的实际攻击推翻。因此，字段同步问题已经修复，P1 的最终关闭仍不能成立。
- P2-08 CLOSED：独立运行 python -m unittest tests.test_build_delivery，Ran 8 tests，OK，8/8 通过；此前发现的三个版本边界攻击仍被拒绝，错误输出文件没有生成。
- 测试与统计：独立复跑 test_build_delivery 8/8、test_div_derivable 5/5、div_leak_audit.py PASS、reverify 51/9、0 mismatch、Acceptance runner 30 PASS、1 SKIP（AC-27 因当前环境没有 MCP SDK 而跳过，不是产品测试失败，但不能记为 PASS）；Smoke 部分独立执行，未完成全量；完整 unittest discovery 未能完成（评审方在 Python 3.13.5 环境尝试独立完整复跑，运行超过 150–200 秒仍未完成，不冒充独立复现了 248 tests OK；交付日志记录 248 tests OK、skipped=1）；完整的 1,900 个阴性对照也没有在当前环境独立全量重跑（交付 JSON 记录为 0/1900 错误通过，但本轮更重要的证据是亲自构造的 12 种攻击在真实 validator 上全部错误通过）。统计边界复核：v1.5.5 和 v1.5.6 的五份实验核心文件逐字节一致（preregistration-v1.5.0.json、pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、analysis-v1.5.0.json）；RelayLint 成功率 97% / 97%；基线成功率 96% / 97%；配对差值 +0.01 / 0.00；保守区间下界 −0.0604 / −0.0620；非劣效界值 −0.05 / −0.05；结论 INCONCLUSIVE / INCONCLUSIVE；301 次调用、5,739,129 / 7,500,000 tokens；没有新 live run，也没有新的预注册外部时间戳；P2-06 继续 PARTIAL；非劣效、优越性和成本节省仍然没有得到证明。
- 诚实限定审查：部分成立，存在重要披露缺口。评审方逐项对照 FIX_R11.md 中的 Limitations 和真实实现：HTML/CSS 是启发式子集、动画和 transition 未建模、组合子精度坍缩为后代、伪类匹配语义被丢弃、fenced code 中的 style 仍会被收集、否定是子句级关键词匹配、009/094 的合法转述假阴性、未知 at-rule fail-closed（代码已修正）——均如实；但 **mask / mask-image 不支持且 fail-closed：实现不符**；**3D / matrix 变换不支持且 fail-closed：实现不符**；**!important 处理：仅剥离，没有正确参与层叠**。尤其需要说明：`_collect_stylesheets()` 确实会扫描 fenced code block 中的 `<style>`，属于过度隐藏，可能拒绝实际正确的 review，而不是错误接受隐藏 finding，开发者对此有披露，评审方认可。但 mask-image、matrix()、matrix3d() 不仅仅是没有建模：实际代码没有将这些未知可见性机制标记为不确定，也没有 fail-closed，本轮已经实测绕过。因此，不能把所有未建模的 CSS 属性统称为 fail-closed。

## P0/P1/P2 清单

- P0-01 CLOSED。P1-01 OPEN（决定性）。P2-06 PARTIAL（历史预注册外部时间戳缺口）；P2-08 CLOSED；P2-11 CLOSED；**P2-12 CLOSED**；**P2-13 CLOSED**。P2-01 至 P2-05、P2-07、P2-09、P2-10 维持历史 CLOSED，本轮没有发现需要重新打开的证据。没有新 P0。本轮决定性阻断只有 P1-01。

## FIX-R12 最低返工要求（评审方）

建议这次不要继续添加单个 CSS 属性的正则判断，而是进一步修正计算可见性时的完整边界。1. CSS cascade：!important 必须参与层叠优先级计算，普通 inline declaration 不能无条件覆盖 stylesheet important；自定义属性也必须采用同一套规则。2. SVG：处理 presentation attributes，或对尚未支持的 SVG 渲染结构整体 fail-closed。3. HTML fallback：处理 canvas、video、audio 等在正常浏览器环境下不显示的 fallback 内容。4. CSS 变换：支持矩阵变换，或对未知 matrix/matrix3d 及其他无法判定的变换 fail-closed。5. 文字与遮罩：纳入 -webkit-text-fill-color、mask/mask-image 等隐藏机制，无法判断时不得默认可见。6. 将本轮 12 种攻击全部固化为永久阴性对照，并在 20 个 review-only 任务上运行。7. 保留正确参考、正向样本和 60 份冻结输出的 51/9、0 mismatch。8. 保留 P2-08 的 8/8，任务 regeneration 的 20 文件范围，以及 P2-12/P2-13 的证据同步。9. 不需要重新消耗 300 次 live 调用。下一轮应当重点验证的是：未知的渲染机制是否真的 fail-closed，而不是再增加一份不断增长的已知攻击名称清单。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R12：按评审方最低返工要求修核心边界——正确 CSS 层叠（!important 参与优先级：important 标志优先于 inline/stylesheet 来源；自定义属性同规则）；SVG presentation attributes（visibility、opacity、fill-opacity、stroke-opacity、display 等，含继承；不支持的 SVG 渲染结构整体 fail-closed）；HTML fallback 内容（canvas、video、audio 内 fallback 在现代浏览器中不显示 → 隐藏）；矩阵变换（matrix/matrix3d 零面积判定，无法判定则 fail-closed）；文字与遮罩（-webkit-text-fill-color、mask/mask-image 等，无法判断时不得默认可见）；审计 FIX_R11.md 的全部 Limitations 声明与代码的一致性（mask/matrix 声称 fail-closed 但代码未做到——必须修掉，要么代码真正 fail-closed，要么文档如实改写）；12 种新攻击全部进永久阴性对照（20 个任务验证）；20 个 review-only 任务重验；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.7（无新 live run）；Drive 上传；然后在**同一新对话走第 3 轮**终审（本对话已用 2/5 轮，剩 3 轮）。
