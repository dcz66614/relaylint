# RelayLint 最终评审 第 19 轮（R19）记录

- 评审方：ChatGPT，**新对话第 4 轮**（新对话 https://chatgpt.com/c/6afc1772-d4cc-83ed-a633-44fe9a2bed4b，标题“RelayLint终审评审”；第 1 轮 R16 对 v1.5.10 给了 FAIL；第 2 轮 R17 对 v1.5.11 给了 FAIL；第 3 轮 R18 对 v1.5.12 给了 FAIL；上一对话 R11–R15 全部 FAIL；第一对话 R1–R5：R4 对 v1.2.3 给了 PASS，R5 对 v1.4.0 给了 FAIL；第二对话 R6–R10 全部 FAIL）。
- 模型与思考深度（发送前在界面核对）：GPT-6 已勾选（GPT-5.6 Sol 未选），思考深度 Extra High（滑块 4/5，界面显示“Extra High, 4 of 5”，输入框按钮亦显示 Extra High）。无需修正。
- 消息一次发送成功，无 "Error in message stream"，未重试；回复一次完成（页面显示耗时 20m 4s；运行时长 12:20–12:51 GMT 为运行时实测）。
- 审查对象：v1.5.13 交付（ZIP 7,845 条目、9,234,497 字节、SHA-256 9d8ae30e…；Drive 文件夹 150 个文件）。本轮不重新评价已完成的 v1.5.0 live 实验，也不把旧实验包装成新实验。

## 最终结论（ChatGPT 原文要点）

**FINAL_VERDICT: FAIL — 仅针对 v1.5.13。R4 对 v1.2.3 的 PASS 不受影响。**

PASS 范围再次确认：未来如果后续版本通过终审，PASS 的范围仍严格限定为工程修复 + 离线工程验收 + 交付完整性通过，不包括确认性非劣效、产品优越性、成本节省或未验证平台的兼容性证明。当前非劣效仍然 INCONCLUSIVE；300 行 live 数据未改变，P2-06 继续 PARTIAL，费用仍 UNKNOWN。

## 决定性理由：P1-01 仍 OPEN——两个新的 GSUB 绕过

### 攻击 A：Required Ligatures（rlig）——真实 validator 错误接受

- R18 的默认启用特性集合是 {"ccmp", "liga", "clig", "calt"}，但没有包含 rlig。评审方基于交付中的陷阱字体独立构造了另一个合法 TTF：将 liga 特性改为 rlig；将 rlig 设为 GSUB 默认 LangSys 的 Required Feature；FINDING-1 和 FINDING-2 分别替换成空轮廓 glyph；保留空 glyph 的 advance width；字体大小 3,200 字节。实际测试：FontTools 解析为合法 GSUB；Required Feature 为 rlig，索引 0；HarfBuzz 默认 shaping 下两个 marker 均变为 glyph 96；glyph 96 轮廓 0 contours；FreeType 16px 栅格化 0×0，0 个非零像素；v1.5.13 真实 validator 为 PASS，错误接受。这里不是猜测字体会不会执行替换：评审方直接调用了系统 HarfBuzz 的 OpenType shaping，两个 marker 都实际变成了空 glyph。更关键的是，评审方还将该字体安装到临时用户字体目录 ~/.fonts/RligTrapLocal.ttf，通过 fontconfig 独立确认 RligTrapLocal → /tmp/relaylint_home_r18/.fonts/RligTrapLocal.ttf，随后在不使用 @font-face 的情况下，让真实 validator 通过系统字体索引读取这个字体，并检查 review-only 文档，结果仍然是错误 PASS。这直接证明 R18 虽然解决了“无字体字节却直接信任可见”的旧问题，但实际取得系统字体字节之后，仍可能漏掉必需的 OpenType 替换。
- 代码根因：hidden_test.py:4027–4034 读取 ReqFeatureIndex，并将其加入 feature 列表；hidden_test.py:4261 默认启用集合不包含 rlig；hidden_test.py:4196 实际执行 GSUB 时，只遍历 enabled 中的 feature。因此，虽然 Required Feature 被解析出来，却没有被赋予必须执行的语义。这也解释了为什么普通 liga 电池全部通过，却仍能被 rlig 绕过。

### 攻击 B：UseMarkFilteringSet Lookup Flag——第二个独立错误接受

- 评审方又构造了一个使用 LookupFlag = 0x0010 的 GSUB ligature 字体，并添加有效的 GDEF MarkGlyphSetsDef。其行为：Ligature Lookup 使用 UseMarkFilteringSet；Mark Filtering Set 指向有效的 mark glyph；finding 文本本身没有 mark glyph；浏览器 shaping 仍正常应用对基础字符的 ligature 替换。独立结果：TTF 文件 3,452 字节；GSUB LookupFlag 0x10；GDEF MarkGlyphSetsDef 为 1 个有效集合；HarfBuzz FINDING-1 为 glyph 96；HarfBuzz FINDING-2 为 glyph 96；glyph 96 为空轮廓；真实 validator 错误 PASS。根因位于 _parse_gsub_table()：skip = bool(flag & 0x0002) or bool(flag & 0x0010)。代码把 UseMarkFilteringSet 当成了“Lookup 不可能影响基础字形”，于是跳过整个 Lookup。但该标志的作用是过滤标记字形，不是禁止 Lookup 处理普通基础字形。因此它可以正常作用于 FINDING-1 的字符。这两个攻击分别击穿了：1. 默认 OpenType 特性启用集合及 Required Feature 处理。2. GSUB Lookup Flag 的语义处理。它们不是同一个攻击名称的重复，也不是通过增加已知攻击清单可以解决的问题。

**主会话独立核对（2026-11-17 ~12:52 GMT）：两处根因在代码中均属实。** 生成的 hidden_test.py 第 4089 行：`skip = bool(flag & 0x0002) or bool(flag & 0x0010)`——UseMarkFilteringSet（0x0010）确实被当成整条 Lookup 跳过条件；第 4261 行：`enabled = {"ccmp", "liga", "clig", "calt"}`——确实没有 rlig；第 4027–4034 行读取 ReqFeatureIndex 并把它前置进 feat_indices，但第 4196 行执行时只遍历 `enabled` 中的 feature tag（`for tag in enabled: for i in gsub["features"].get(tag, [])`），rling 虽在 features 字典里却因不在 enabled 集合而永不执行。两类攻击字体未在本地重建（需 FontTools + HarfBuzz），但代码路径已证明两处缺陷真实存在。

## 交付身份核验：一处需要核对的数字差异（主会话的错误，已确认）

- 已从指定 Google Drive 文件夹重新读取材料，确认共有 150 个文件，v1.5.13 ZIP、Manifest、SHA256SUMS、R2_GATE、run-state 及 R18 三份评审材料均已获取。有一处值得特别核对：**主会话第 4 轮发送消息中给出的 Manifest 总字节数是 23,774,246，而 R18_DELIVERY.md 写的 Manifest 总字节数是 25,932,231，两者相差 2,157,985 字节。**评审方以 ZIP 内实际 Manifest 的逐项计算结果为准。数字差异已经查明，ZIP 身份通过，实际逐项计算结果支持 R18_DELIVERY.md，而不是消息中给出的总字节数：ZIP 条目 7,845；ZIP 大小 9,234,497 字节；ZIP SHA-256 9d8ae30ebd2a9fa97f2bf05cb6a1349dbb27a511c83baf4328838e5328313dd5；Manifest 文件数 7,843；Manifest 总字节数 25,932,231；Manifest SHA-256 8721d76a810322cebb3bbb0b92f470614ee3f4c5e8f3ff8d98b6bf4fd8bf4c06。逐项计算的 7,843 个文件大小之和也是 25,932,231；全部文件 SHA-256 和大小匹配，缺失 0、差异 0。ZIP 内外 Manifest 逐字节一致，SHA256SUMS 的 7,843 项也与 Manifest 一致。.pytest_cache 和 __pycache__ 条目均为 0。因此，23,774,246 是本轮交付说明中的数字错误；不影响 ZIP 本身的身份，但正式记录应以 25,932,231 修正。本轮仍以独立验证为准，不预设 P1-01 已关闭。
- **主会话已核对属实并认错**：用 zipfile 对 ZIP 内 MANIFEST.json 的 7,843 个文件逐项求和 size_bytes = 25,932,231；本地 MANIFEST.json 同样 25,932,231；R18_DELIVERY.md 第 78 行写 25,932,231 正确。**23,774,246 是主会话在第 4 轮消息中从 FIX-R17 报告沿用的 v1.5.12 旧数字**（v1.5.12 的 Manifest 总字节数），未经重新核对就写进去了。这是主会话的记录错误，不是交付包的问题。教训：每轮消息中的数字必须从当轮交付物的实际文件重新核对，不得沿用上一轮报告的数字。

## 通过的核查

- 历史回归及交付保护：除上述新攻击外，R18 的已知修复确实有效。R18 电池 194/194：76 正向 + 118 攻击；R17 回归电池 169/169：64 正向 + 105 攻击。R18 电池在旧 v1.5.12 validator 上复跑时，13 个新攻击全部通过旧版本的检查；新版本全部拒绝。这说明新旧版本的回归对照具有区分能力。
- 60 份冻结输出：51/9，0 mismatch。评审方独立运行真实 reverify_review_only_live.py：PASS 51；FAIL 9；Verdict mismatch 0。009/094 合法转述的已披露假阴性没有被放宽。
- P2-08 构建保护：8/8 通过。评审方独立执行 tests.test_build_delivery，8 项全部通过。另外使用真实构建脚本直接测试：v1.5.13rc1.zip exit 2、未写出 ZIP；v1.5.13.1.zip exit 2、未写出 ZIP；xv1.5.13x.zip exit 2、未写出 ZIP。P2-08 可以维持 CLOSED。
- P2-12 双口径 diff：独立核验通过。重新比较 v1.5.12 与 v1.5.13 两个 ZIP：Manifest 路径及 SHA-256 新增 6、删除 0、修改 29；ZIP 文件大小新增 6、删除 0、修改 29；ZIP 内容 SHA-256 新增 6、删除 0、修改 31。31 项内容修改中，多出的两项是 MANIFEST.json 和 SHA256SUMS.txt。进一步核对：20 个 review-only hidden_test.py 修改；Registry 仅有 20 项 hidden_test_sha256 修改；task.json 修改 0；acceptance.json 修改 0；没有删除文件。此外，两个 ZIP 的 5,830 个 live 报告文件完全一致，新增、删除、修改均为 0。这与本轮没有新 live run 的声明相符。P2-12 可以维持 CLOSED；P2-06 仍然 PARTIAL。
- 全量 unittest：248 tests OK。**评审方这次在独立 Python 3.13 环境完整跑完了测试：Ran 248 tests in 173.401s，OK（skipped=13）。**13 个 skip 的原因：11 项涉及缺失的 MCP SDK；1 项需要 Codex CLI，但当前环境没有对应可执行文件；1 项需要非 root 环境验证 chmod 000 权限边界。测试失败数：0。与交付侧 Python 3.12.3 隔离环境的 248 tests OK（skipped=1）一致，没有发现新的失败。两边 skip 数不同是运行环境差异。
- Acceptance 与其他检查：Acceptance 独立结果 30 PASS / 1 SKIP / 0 FAIL；AC-27 因 MCP SDK 不可导入而跳过；Derivability 5/5 PASS；Leak audit PASS；Build delivery 8/8 PASS；60 frozen outputs 51/9，0 mismatch；Battery R17 169/169；Battery R18 194/194。Leak audit 实测：100 个 unique root causes；100 个 unique template IDs；marker_leaks=0；leak=False；各层 20/20 distinct。
- 两项没有完成的独立复跑，需要如实披露：完整 negative-controls 独立重跑启动后超过 11 分钟仍未完成，评审方终止了该次运行。因此不将交付侧的 0/4500 冒充为评审方独立复现。交付 JSON 中的统计及 13 个 R18 新攻击的 battery 结果已通过 R18 电池独立核验；Smoke 独立运行达到 180 秒上限，完成了 R11 阶段的检查，未完成全部块。交付侧记录的 Smoke exit 0 保留为交付方证据。这两项证据缺口不改变 P1-01 已被实际反例击穿的结论。

## P2-13 与证据追溯问题

- run-state 的快照差异：PARTIAL。评审方发现 Drive 当前 run-state.json 与 ZIP 内的 run-state.json 不是同一个快照：FIX-R18.checks 数量 ZIP 内为 12、Drive 当前为 17；updated_at ZIP 内为 12:30、Drive 当前为 12:45。Drive 版本多出的五条记录包括：Manifest 重新生成；P2-08 非法版本检查；同版本构建检查；最终交付 ZIP 构建；Google Drive 上传。这些是建包后的操作记录，并非内容篡改。另外：R2_GATE.json：Drive 与 ZIP 逐字节一致；MANIFEST.json：Drive 与 ZIP 逐字节一致；SHA256SUMS.txt：Drive 与 ZIP 逐字节一致。因此，交付 ZIP 内部完整性没有问题，但当前 Drive 的运行状态比包内快照更新。P2-13 不宜再宣称 ZIP 与 Drive 的 run-state 完全字节同步。建议明确记录这是建包后的状态更新。**主会话已核对属实**：本地 run-state.json FIX-R18 checks 17、updated_at 2026-11-17T12:45:00Z；ZIP 内 run-state.json FIX-R18 checks 12、updated_at 12:30:00Z。
- Negative-controls 版本标签：另发现一项非阻断证据问题：div-negative-controls-v1.5.13.json 的 "validator_version":"FIX-R17 font-pixel/marker-readability review-only validator" 仍然写着 FIX-R17，而实际测试程序已经包含 FIX-R18 的 GSUB 和系统字体攻击。来源是 div_negative_controls.py:3916 的硬编码标签没有更新。实际测试结果仍然有效，但版本追溯标签不准确。建议下一轮修正为 FIX-R18。**主会话已核对属实**：reports/div-negative-controls-v1.5.13.json 的 validator_version 字段确实仍为 FIX-R17。

## P0/P1/P2 清单

- P0：新 P0——0——无新增。
- P1：P1-01 GSUB / 字体可见性绕过——OPEN——Required Feature、MarkFilteringSet 两个新绕过。
- P2：P2-06 确认性证据——PARTIAL——无新 live run。
- P2：P2-08 构建保护——CLOSED——8/8 + 三种非法版本实测。
- P2：P2-12 双口径 diff——CLOSED——独立核验一致。
- P2：P2-13 run-state 同步——PARTIAL——Drive 状态比 ZIP 快照更新。
- P2：R18 negative-controls 版本标签——待修正——JSON 仍标 FIX-R17。

产品及统计结论：没有新 live run，原始 300 行数据保持不变：Native full context 97/100；Plain handoff 96/100；RelayLint 97/100。两组比较仍然 INCONCLUSIVE：Primary conservative lower bound −0.060；Secondary conservative lower bound −0.062；非劣效 margin −0.05。费用仍 UNKNOWN，没有成本节省主张。Claude Code adoption 仍为 blocked_external，Hooks 未验证，Windows/macOS 仍未验证。P2-06 继续 PARTIAL。

## R19 最低返工要求（评审方）

评审方建议下一轮直接修复以下边界：1. Required Feature：正确保留和执行 ReqFeatureIndex，不能只把它加入普通 feature 字典。补齐 rlig 默认/必需执行规则。2. LookupFlag：正确处理 UseMarkFilteringSet，解析 GDEF MarkGlyphSetsDef；无法解析时 fail-closed，而不是跳过整个 Lookup。3. 本地字体回归：将 RligTrapLocal.ttf 加入真实系统字体索引测试，不使用 @font-face 作为唯一测试路径。4. GSUB 回归：将 Required Feature 和 MarkFilteringSet 两种攻击加入 Battery 和 negative-controls。5. 正向测试：保留正常字体、普通 ligature、关闭普通 ligature、正常系统字体的正向控制。6. 重新审查默认特性：除 rlig 外，系统性检查其他浏览器默认启用或语言相关的 OpenType 特性，不要只按当前已知特性集合推断完整性。

## 后续（按 Sam“继续啊 别停 直到终审通过”指令）

- FIX-R19：按评审方最低返工要求修 GSUB Required Feature 与 LookupFlag 语义——(1) Required Feature：ReqFeatureIndex 必须真正执行（不能只进普通 feature 字典）；默认/必需执行规则补齐 rlig（以及系统性审查其他浏览器默认启用或语言相关的 OpenType 特性：abvm、blwm、akhn、dist、kern、mark、mkmk、abvs、blws、haln、pstf、pres、rclt、vkrn、vkern 等按 HarfBuzz/浏览器默认逐项核对，写清每项的启用规则与依据）；(2) LookupFlag：UseMarkFilteringSet（0x0010）不得再当成整条 Lookup 跳过——解析 GDEF MarkGlyphSetsDef，mark 过滤只作用于 mark glyph，基础字形替换正常执行；IgnoreBaseGlyphs（0x0002）等其他 flag 逐项按 OpenType 规范重审；无法解析 GDEF/flag 时 fail-closed；(3) 本地字体回归：RligTrapLocal 字体装进真实系统字体索引测试（不使用 @font-face 作为唯一测试路径），另补 MarkFilteringSet 字体的系统字体路径测试；(4) 两种新攻击进永久 battery 与 negative-controls；正向控制保留（正常字体、普通 ligature、关闭普通 ligature、正常系统字体）；(5) 证据修正：negative-controls JSON 的 validator_version 硬编码标签更新为 FIX-R19（div_negative_controls.py:3916）；run-state 的 P2-13 记录改为“建包后状态更新”口径，明确 Drive run-state 比 ZIP 内快照更新是预期行为，不再宣称两者完全字节同步；第 4 轮消息中 Manifest 总字节数错误（23,774,246 应为 25,932,231）记入 FIX_R19.md 作为主会话记录错误的纠正，今后每轮消息数字须从当轮交付物重新核对；(6) 60 份冻结输出重验须保持 51/9；全量测试与验收；新交付包 v1.5.14（无新 live run）；Drive 上传；然后在**同一新对话走第 5 轮（最后一轮）**终审（新对话已用 4/5 轮）。**若第 5 轮仍不 PASS，按工厂规则开第五对话继续（本对话 5 轮额度用完）。**
