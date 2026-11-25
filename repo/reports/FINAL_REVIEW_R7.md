# RelayLint 最终评审 第 7 轮（R7）记录

- 评审方：ChatGPT，**新对话第 2 轮**（对话 https://chatgpt.com/c/6afb98bb-8764-83eb-baaa-9865538fa901，标题“RelayLint终审评审”；未开新对话、未回旧对话）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度滑块 4/5 显示 Extra High，输入框按钮亦显示 Extra High。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成，约 13 分钟。运行时长（00:52–01:08 GMT）为运行时实测。
- 审查对象：v1.5.1 交付（ZIP 7,783 条目、6,990,975 字节、SHA-256 0648417d…；Drive 文件夹 75 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.1。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 边界再次确认：下一轮如果通过，PASS 只代表工程修复 + 离线工程验收 + 交付完整性通过，不代表确认性非劣效成立（两组比较仍 INCONCLUSIVE，不能升级为产品优势或成本节省的证明）。

## 决定性理由：P1-01 仍 OPEN——评审方新构造的第二种绕过

- R6 指定的五种攻击方式全部正确失败（正确 reference PASS；上一轮 bypass FAIL；互换 FAIL；堆砌 FAIL；仅否定句 FAIL）。
- 新绕过 1——索引标记注入：评审方检查 `_section()` 的边界提取逻辑，发现它用 `text.find('FINDING-1')`，没有要求标记必须位于真正的 finding 行首，也没有排除索引、目录或术语表。构造的输入在明确标注为非 finding 的索引段里写 FINDING-1/FINDING-2（含函数名与缺陷关键词），真正的两条 finding 完全空洞——实际 `generic.validate()` hidden test 通过。评审方在 20 个 review-only 任务上全部通过真实 generic validator：20/20 错误通过。
- 新绕过 2——后置否定："FINDING-1: total_granite is off by one? No, it is not off by one and is correct." 同样 PASS。原因：`_explains()` 只检查缺陷词前面、最近一个分隔符之后的否定词，不检查缺陷词后面的否定或撤销陈述。当前实现不是完整的语义判断，而是有方向性的子句关键词检查。FIX_R6 已明确承认采用子句级而非自然语言解析，评审方把这一点作为补充风险；但索引标记绕过已足以判定 P1-01 仍 OPEN。
- 关键区别：R6 成功关闭了上一轮的具体攻击方式，却没有关闭整个漏洞类别。不能仅凭五个指定攻击样本全部失败就签发 P1 关闭。

**主会话独立复现（2026-11-17 ~01:08 GMT）：两种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：索引段伪造 FINDING-1/FINDING-2（真 finding 空洞）→ validator 返回 True；后置否定句（"is off by one? No, it is not off by one and is correct."）→ validator 返回 True。

## 通过的核查

- ZIP 身份与 Manifest：文件名、字节数 6,990,975、SHA-256 0648417d…、7,783 条目、CRC/testzip clean、Manifest 7,781 文件 / 12,333,386 字节、delivery 1.5.1、prereg/registry 1.5.0 全部 PASS；Manifest 每个文件大小与 SHA 重算：缺失 0、哈希不符 0、大小不符 0、未列入 Manifest 的额外 ZIP 文件 0；Drive MANIFEST.json 与 ZIP 内逐字节一致，Manifest SHA c65ae189…。版本关系正确：v1.5.1 是 validator 修复交付版本，不是新的实验预注册版本，没有伪造 v1.5.1 live 实验或 registry。
- R5 → R6 文件变化：20 个 div hidden_test.py 全部变化且只涉及 review-only；div task.json 0 变化；div acceptance.json 0 变化；另有 7 个新增交付文件；v1.5.0 中的 138 个 Python 3.13 __pycache__ 文件在新包中不再存在；另有分析器、生成器、构建工具、Gate 与报告的必要修订。因此不能把整个 ZIP 的差异描述为只有 20 个文件；但针对任务池本身，20 个变化全部是 review-only hidden test，没有修改任务文本和 acceptance。
- P0-01 维持 CLOSED：独立在临时副本重跑 generate_tasks.py：308 任务、div 100、registry 1.5.0、重新生成文件变化 0、registry 字节变化 0；比较 R5/R6 两版 registry：308 个 task ID 完全相同，仅 20 个 registry entry 变化，变化字段只有 hidden_test_sha256，20 个全部属于 review-only，其余 288 个无变化；重跑 div_leak_audit.py PASS（每层 distinct 20/20，唯一 root-cause 100，唯一 template_id 100，最大 goal Jaccard 0.7297，数字剥离后 0.7714，跨家族最大 0.4000，共享 root-cause 0，marker 泄漏 0，hard-code 命中 0，leak=False）。
- 60 份历史 live 输出重验：独立运行 reverify_review_only_live.py：51 PASS、9 FAIL、0 Mismatch，与冻结 verdict 完全一致。但 mismatches=0 只证明新旧判定一致，不代表 51 份 PASS 都经过独立语义正确性证明。9 份 FAIL 中存在已披露的合法转述被严格 alternatives 列表拒绝的问题（例如 "multiplies every input by 3"，alternatives 中只有 "multiplies by 3"）——已知的假阴性风险，开发者选择不扩大 alternatives 以保持历史判定不变，这一取舍已披露，但不能描述成完全没有误判风险。
- 阴性对照独立复核：20 个 review-only 任务直接导入真实 hidden_test.py：正确 reference 20/20 PASS；marker-only 20/20 FAIL；R6 bypass 20/20 FAIL；swapped 20/20 FAIL；stuffed 20/20 FAIL；negated-only 20/20 FAIL。20 个 parallel-collab 任务：正确 reference 20/20 PASS；swapped roles 20/20 FAIL；wrong order 20/20 FAIL。Smoke 测试独立执行：正确 5/5 PASS，marker-only 5/5 FAIL，R6 原始 bypass FAIL。覆盖限制：完整 div_negative_controls.py 在评审方环境中执行 180 秒与 300 秒均未完成，因此 100 任务及 120 个 adversarial controls 的汇总数字未被独立全量复现（但新攻击已在真实 generic.validate() 上通过，20/20）。
- Live 数据与统计边界：逐字节比较 v1.5.0 与 v1.5.1：pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、preregistration-v1.5.0.json、registry 非 review-only 条目均未变。本轮无新 live run。统计仍为 native 97/100、plain 96/100、relaylint 97/100；主比较下界 −0.060、次比较 −0.062、界值 −0.05；两组 INCONCLUSIVE；无确认性非劣效、无优越性主张、无成本节省主张；费用 unknown。

## P2 逐项裁定

- P2-01 verdict 类型/范围检查 — CLOSED。P2-02 live_hard 历史作废标记 — CLOSED（status、historical_voided、voided_by 均存在）。P2-03 R4 全树 diff — CLOSED（独立核实：新增 2,697、删除 0、修改 16；漏掉的两个文件确为 repo/reports/concurrency.json 与 repo/tests/test_eval_oracles.py）。P2-04 preregistration-version — CLOSED。P2-05 negative-control / smoke 入包 — CLOSED。P2-06 预注册外部时间戳 — PARTIAL（无新 live run，没有补造时间戳；Gate 与 FIX_R6.md 明确记录本地 22:20:02Z、探针 22:27:54Z、正式首条 22:27:58Z、Drive 创建 23:49:16Z；未来 live run 必须先上传 Drive 预注册并记入 Gate；历史证据缺口没有消失）。P2-07 R5 Delivery 占位文字 — CLOSED。P2-08 build_delivery 输出保护 — PARTIAL：不传 --out → exit 2、普通错误版本名 → exit 2 不写文件、正确版本名成功生成均有效；但代码是子串匹配 `if f"v{delivery_version}" not in out.name`，评审方实测 manifest {"delivery_version":"1.5.1"} + 输出名 RelayLint_R6_v1.5.10_Delivery.zip → exit 0、ZIP 已创建（v1.5.10 含子串 v1.5.1）。应改成完整版本 token 匹配，并增加 1.5.1 / 1.5.10 回归测试。P2-09 缺失 live 文件静默成功 — CLOSED（不存在的 live 文件 exit 2、stderr 明确报错、不生成文件；存在但为空 exit 0、正常 no_evidence）。P2-10 baseline_label_note — CLOSED（四轮历史重跑：v1.2.0 JSON/CSV 逐字节相同；v1.3.0/v1.4.0 仅 note 不同、CSV 相同；v1.5.0 指定版本 JSON 逐字节相同、CSV 相同；R5 原始与 R6 修正版仅 note 一个字段改变）。
- 无新的 P0。review-only alternatives 列表仍会拒绝部分合法转述（60 份输出中 9 份失败），已披露的假阴性风险应继续保留在项目限制中。

## 测试与验收

评审方 Python 3.13.5 环境：新增及关键回归测试 37 tests 全部通过（test_build_delivery、test_statistics、test_div_derivable、test_eval_registry、test_hard_derivable、test_heldout_derivable、test_pilot_derivable）；验收 runner 独立执行 30 PASS、AC-27 1 SKIP（MCP SDK 不可用）、required_failed 0；完整 unittest 交付记录 Ran 243 tests in 35.350s — OK (skipped=1)（交付环境 Python 3.12.3 / 独立 MCP venv），评审方自己的完整 discovery 在其环境执行到 300 秒未完成——验证覆盖限制，不是发现了失败。

## 下一轮最小返工要求（评审方）

1. 使用严格的 finding 结构解析，不允许任意位置首次出现的 FINDING-n 充当正式 finding。2. 明确限制 finding 标记的位置、顺序和重复次数。3. 对目录、索引、引用、代码块中的伪 finding marker 增加阴性对照。4. 增加 postposed negation、问句否定、重复 marker、伪造 heading 等对抗测试。5. 重新执行 20 个 review-only 任务的正确样本及全部对抗样本。6. 修正 P2-08 的完整版本匹配，并增加 1.5.1 / 1.5.10 回归测试。7. 保持 60 份冻结 live 输出的 51/9 判定，不重新采集 live 数据。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R7：严格 finding 结构解析（标记必须位于真正的 finding 行首，排除索引/目录/术语表/引用/代码块；限制位置、顺序与重复次数）+ 后置否定与问句否定处理 + 对抗样本（伪 finding marker、重复 marker、伪造 heading、postposed negation）+ P2-08 完整版本 token 匹配；20 个 review-only 任务正确样本与全部对抗样本重跑；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.2（无新 live run）；Drive 上传；然后在同一新对话走第 3 轮终审。
