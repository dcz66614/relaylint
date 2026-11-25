# RelayLint 最终评审 第 8 轮（R8）记录

- 评审方：ChatGPT，**新对话第 3 轮**（对话 https://chatgpt.com/c/6afb98bb-8764-83eb-baaa-9865538fa901，标题“RelayLint终审评审”；未开新对话、未回旧对话）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未勾选），思考深度滑块 4/5 显示 Extra High，输入框按钮亦显示 Extra High。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成，约 7 分 7 秒。运行时长（01:25–01:36 GMT）为运行时实测。
- 审查对象：v1.5.2 交付（ZIP 7,788 条目、7,031,606 字节、SHA-256 7c84e363…；Drive 文件夹 81 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.2。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：将来签发 PASS，只代表工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效。

## 决定性理由：P1-01 仍 OPEN——评审方自构造的三种新型攻击

- R7 指定的 15 种 review-only 对抗方式逐项复跑（真实 generic.validate()，div-review-only-004）：R6 bypass、swapped、stuffed、negated、index-injection、toc-injection、references-injection、fenced codeblock、repeated、reversed、fake-heading、postposed、question-negation、correctness、denial——**15/15 符合预期（全部 FAIL）**。正确 reference 通过。交付的 div-negative-controls-v1.5.2.json 数字核对：marker-only 0/100、correct 100/100、adversarial 0/340、semantic proof True（评审方未完整重跑 340 次，但独立复跑了上述 15 种攻击）。
- 新攻击 A——HTML 注释注入：`_formal_findings()` 没有处理 HTML 注释。构造的 finding 在 `<!-- ... -->` 注释内，Markdown 渲染中不会显示给读者，但 Python 验证器仍然把它们当作正式 finding。真实 validator：PASS。
- 新攻击 B——缩进代码块注入：R7 的 `_finding_line` 使用 `^\s*`，没有排除 Markdown 的四空格缩进代码块。构造的 finding 在缩进代码块中，Markdown 中是代码块不是正常 finding，但 Python 正则把它们识别为正式 finding。真实 validator：PASS。
- 新攻击 C——混用不同类型的围栏：fence 状态机只要发现任意 ``` 或 ~~~ 行就翻转一次状态，没有检查关闭围栏是否与开启围栏类型一致。混用反引号和波浪号围栏导致代码块逃逸：Markdown 中仍是未关闭的反引号代码块，但验证器已经因 ~~~~ 把 in_fence 设回 False。真实 validator：PASS。
- 评审方结论：这不是单纯的假阴性或文档问题，而是验证器接受了读者实际看不到的 finding，直接影响评审结果的可信度。报告中的 0/340 不能作为整个攻击空间安全的证明。

**主会话独立复现（2026-11-17 ~01:37 GMT）：三种绕过均属实。** 本地用真实 hidden_test.py（div-review-only-004）实测：(A) 仅含注释内 findings 的文档 → True；(B) 仅含四空格缩进代码块内 findings 的文档 → True；(C) ~~~~ 开围栏 + ``` 切换状态的混用围栏逃逸 → True。附注：A/B 的复现只在“隐藏 findings 是文档中唯一的 findings”时成立——若同时存在空洞的真实 findings，重复 marker 会被 R7 的“各一次”规则拦截；但这不改变绕过成立（读者看不到任何 finding，验证器却通过）。

## 通过的核查

- ZIP 身份与 Manifest：ZIP 大小 7,031,606、SHA-256 7c84e363…、条目 7,788、CRC clean、Manifest 7,786 文件 / 12,528,961 字节、Manifest SHA 20133d5f… 全部 PASS；全部 Manifest 文件重算：缺失 0、大小不符 0、SHA 不符 0、未登记额外载荷 0；Manifest 与 ZIP 内副本逐字节相同；版本标记 delivery 1.5.2 / prereg 1.5.0 / registry 1.5.0 正确；R7_DELIVERY.md 虽是建包后上传的 Drive 记录、不在 ZIP 内，但明确披露了这一点；ZIP 内有 FIX_R7.md 与 FINAL_REVIEW_R7.md。没有把本轮离线修复冒充成新 live 实验。
- P0-01 维持 CLOSED：重跑 generate_tasks.py、div_leak_audit.py、test_div_derivable：308 任务生成成功；再生成前后 301 个 div 相关文件及 registry 0 变化；div 任务 100；每层 distinct 20/20；唯一 root-cause 100；唯一 template_id 100；最大 goal Jaccard 0.7297；leak=False；可推导 5/5。R6 → R7 完整 ZIP 比较：新增 5、删除 0、修改 32；review-only hidden_test.py 修改 20；308 个 task ID 完全一致，registry 只有 20 条记录变化且只变 hidden_test_sha256；任务文本和 acceptance 没有变化。
- 60 份历史输出重验：独立运行 reverify_review_only_live.py：51 PASS / 9 FAIL / 0 Mismatch，一致。9 个假阴性风险仍然存在，不能通过扩大 alternatives 列表来人为改善历史结果。
- 测试：关键独立测试通过——ZIP/Manifest 全部通过；Div leakage audit PASS；Div derivability 5/5；R7 smoke PASS；R7 指定对抗 15/15 正确拒绝；历史输出 51/9；build_delivery 5/5；Acceptance runner 30 PASS、1 SKIP、0 required failure。完整 unittest 交付日志 245 tests、68.312 秒、OK、skipped=1；评审方在 Python 3.13.5 环境独立运行完整 discovery 到 180 秒上限未完成（停在 test_degraded_modes）——独立复现限制，不是发现了其他产品功能测试失败。
- Live 数据与统计：R6 与 R7 ZIP 中的 pilot-v1.5.0.jsonl、token-ledger-v1.5.0.json、LIVE_RUN_v1.5.0.json、preregistration-v1.5.0.json 全部逐字节一致；无新 live run，无篡改原始实验记录；native 97/100、plain 96/100、relaylint 97/100；总 token 5,739,129 / 上限 7,500,000；两组比较 INCONCLUSIVE（下界 −0.060/−0.062 vs −0.05）；费用 unknown，无成本节省主张。

## P2 逐项裁定

- P0-01 CLOSED；P1-01 OPEN（决定性）。P2-01 CLOSED、P2-02 CLOSED、P2-03 CLOSED、P2-04 CLOSED、P2-05 CLOSED、**P2-06 PARTIAL**（历史预注册外部时间戳）、**P2-08 PARTIAL**（见下）、P2-09 CLOSED、P2-10 CLOSED。
- P2-08：1.5.10 子串漏洞已修复（manifest 1.5.1 + 输出 v1.5.10 → exit 2 不写文件；1.5.1 + v1.5.1 → exit 0；1.5.2 + v1.5.2 → exit 0；1.5.2 + v1.5.2 + v1.5.10 → exit 2；test_build_delivery 5/5）。但正则 `re.findall(r"v(\d+\.\d+\.\d+)", out.name)` 没有限制版本 token 的左右边界，评审方用真实 build_delivery.py 实测：输出文件名 v1.5.2rc1（manifest 1.5.2）→ 接受；v1.5.2.1 → 接受；xv1.5.2x → 接受；三个文件都实际生成了 ZIP。这些字符串都不是独立、完整的 v1.5.2 版本 token。建议使用带左右边界的版本 token 正则，并增加以上三个拒绝测试。

## 下一轮最低修复要求（评审方）

1. 正式 finding 不能从 HTML 注释中提取。2. 必须排除 Markdown 缩进代码块。3. 围栏必须按类型及长度正确匹配，不能任意切换状态。4. 对 HTML comment、indent code、mismatched fence 增加永久阴性对照。5. 在 20 个 review-only 任务上重新验证。6. 正确 reference 仍须通过。7. 60 份冻结输出仍须保持 51/9、0 mismatch。8. P2-08 增加 token 左右边界验证。无需为了这轮 validator 修复再次消耗 300 次 live 调用。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R8：HTML 注释剥离（含多行、未闭合）+ 缩进代码块排除 + 围栏按类型与长度正确匹配 + 三类永久阴性对照 + P2-08 token 左右边界验证与三项回归测试；20 个 review-only 任务重验；60 份冻结输出重验（须保持 51/9）；全量测试与验收；新交付包 v1.5.3（无新 live run）；Drive 上传；然后在同一新对话走第 4 轮终审（本对话剩 2 轮额度：已用 3 轮，限 5 轮）。
