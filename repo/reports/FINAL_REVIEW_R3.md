# RelayLint 最终评审 第 3 轮（R3）记录

- 评审方：ChatGPT，同一对话（第 3 轮，共最多 5 轮），未开新对话
- 对话地址：https://chatgpt.com/c/6afa1a86-0954-83eb-b135-611ca6d00bda
- 模型与思考深度（发送前在界面核对）：GPT-6，Extra High（菜单显示“Extra High 4 of 5”，输入框按钮亦显示 Extra High）。另一可选模型为 GPT-5.6 Sol，未使用。
- 回复于 22:58 前完成，状态“Response complete”，工作时长 13m 46s。
- Drive 文件是否可读：ChatGPT 未报告任何 Drive 文件不可读，称已实际下载并解压 v1.2.2 ZIP，读取了修复记录、预注册、Gate、统计报告、采用记录等文件。唯一无法独立核查的不是 Drive 文件，而是机主 PC 上的 ~/.codex/config.toml（见 P2-R3-04），审查容器中没有该原始文件，只能确认交付记录与 SHA 声明存在。
- 新交付包身份核对通过：ZIP 1,456,436 字节、1,243 个条目、SHA-256 a3d3323a…e166f，与提交值一致，CRC 全部通过；MANIFEST.json format_version 2，覆盖 1,241 个文件（1,243 个 ZIP 条目中另 2 个为 MANIFEST.json 与 SHA256SUMS.txt 本身），SHA256SUMS 1,241 条，逐文件哈希 1,241/1,241 一致，缺失/多余记录 0/0。

## 逐项复审结果

- **P1-02 统计计算通过，但裁决函数边界未完全关闭**：analyze.py 已设 CP_ALPHA=0.0125，单项 97.5% 双侧、每侧尾部 alpha 0.0125、两个边际区间经 Bonferroni 联合覆盖至少 95%，bootstrap 95% 仅作描述性；核对位置 analyze.py 第 53–68、117–125、168–186、201–223 行，EVALUATION.md §10 第 182–193 行，preregistration-v1.2.2.json 第 54–70、165–170 行（clopper_pearson_alpha=0.0125、clopper_pearson_side_coverage=97.5% two-sided per side interval、bonferroni_joint_coverage>=95%、frozen_statistical_procedure 明确确认性实验不改程序）；canonical preregistration.json 与 preregistration-v1.2.2.json SHA-256 完全一致（d4733fab…）。ChatGPT 用独立 SciPy Beta 分位数实现重算（未依赖交付报告数字），与仓库二分算法一致：次要比较 RelayLint vs native_full_context，b/c/n=1/0/12，paired diff +0.083333，保守区间 [−0.304873, 0.426792]、宽 0.731664、1 对 discordant、inconclusive；主比较 RelayLint vs plain_handoff，b/c/n=0/0/12，paired diff 0.0，保守区间 [−0.305921, 0.305921]、宽 0.611841、0 对 discordant、inconclusive（退化）。新增回归测试 test_statistics.py 第 80–144 行，单独运行统计测试 9/9 PASS，覆盖 CP_ALPHA 默认值、二项尾概率独立求根、97.5% 区间端点、主次比较配对区间、零 discordant 不得 PASS、宽区间不得 PASS。**剩余缺口为裁决函数边界**：non_inferiority_verdict(cons_lo, cons_hi, discordant_total=None)，analyze.py 第 168–186 行，仅在 discordant_total 不为 None 且等于零时拒绝 PASS；实测 non_inferiority_verdict(0.0, 0.10) 返回 pass，尽管未提供 discordant 数量、无法证明至少存在一对 discordant，而预注册明确要求必须有一对以上。当前 main() 会传入实际算出的 discordant 数量，故本轮两个比较的输出未受影响；但函数自身未做到缺失证据时 fail-closed。建议将 discordant_total is None 与 ==0 同样处理为 inconclusive，并增加缺失参数回归测试，或取消可选默认值。因此 P1-02 不能宣布完全关闭，记为遗留 P1-02-R3。
- **P2-05 主基线统一——修复通过**：preregistration-v1.2.2.json 第 165–170 行 primary_baseline=plain_handoff、secondary_baseline=native_full_context；analyze.py PRIMARY_BASELINE=plain_handoff、SECONDARY_BASELINE=native_full_context，main() 主比较为 RelayLint vs plain_handoff，secondary_comparisons 包含 native_full_context（analyze.py 第 61–68、252–309 行）；EVALUATION.md §10 同步；R2_GATE.json 的 live_pilot.primary_baseline 与 primary_non_inferiority、R2_DECISION.md 第 34–40 行一致。独立核查：重新运行 analyze.py 生成结果与 analysis-v1.2.0.json 逐字节一致；对比 v1.2.1 与 v1.2.2 两个 ZIP 中的 pilot-v1.2.0.jsonl，36 行原始数据完全未改写，两份 SHA-256 均为 6d275b4c…，属按正确预先规定基线重新分析既有三臂数据，非修改任务、模型结果或原始记录；主比较 0.0 差值、0 对 discordant、inconclusive 与独立计算一致。
- **P2-04 Session C 文案与 Session D 一字节实测——实质修复通过**：FIX_R1.md 第 41 行已改为追加 23 字节（内容“MUTATED FOR STALE TEST”加换行，原文件 42 字节，追加后 SHA-256 以 38bb6aad 开头），并增加 FIX-R2 更正标记；adoption-v1.2.1.json 第 86–97 行 Session C purpose 与 mutation 记录一致；对比 v1.2.1 与 v1.2.2，Session C 的 mutation、result、tokens、工具调用与退出状态等原始测量字段全部未变，新增顶层 corrections 数组准确记录原文、修正文案与更正原因。新增 Session D 为真正的一字节 live 测试：evidence.txt 第 15 字节（0-based，即人类从 1 数的第 16 字节）'2'→'3'，文件仍为 42 字节，SHA-256 由 c9d33b15… 变为 a00b61c2…，与报告预期完全吻合；mcp-traffic.jsonl 全文件 34 行均可解析，Session D 的真实 relaylint_check 请求存在，服务器响应 isError=true，文字为“Error executing tool relaylint_check: evidence hash mismatch”，模型日志只报告该错误、无文件写入动作；事后 evidence.txt 长度 42 字节、恢复 SHA-256 与原始值一致，adoption-result.txt SHA-256 afdf96d2…，与 Session B 快照一致；Session D 花费 1 次调用、15,278 tokens、cost unknown，使用独立的新 Codex 会话，日志显示 MCP 初始化、工具发现、工具调用与错误返回完整。关于 ~/.codex/config.toml 恢复：FIX_R2.md 第 28–29 行记录备份覆盖、SHA-256 a520165e… 及逐字节恢复，但审查容器没有机主原始配置文件，故只能确认交付记录存在，不能声称独立检查过机主 PC 的最终配置文件（P2-R3-04）。
- **维护项**：COMPATIBILITY.md 主体更新完成、仍有文案残留——第 5 行已新增 2026-11-15 状态更新，明确 Codex MCP stdio 与 CLI 已通过真实 adoption、R1_COMPATIBILITY.json 中 Codex observed 状态为 supported、Claude Code 仍 blocked_external、Hooks 与强制 gate enforcement 仍未验证；但第 5 行写的是 3 次 live 会话，实际现为 A/B/C/D 共 4 次，第 11 行仍说 Codex 尚未完成真实接入，第 13 行仍说只运行过 Codex 版本和帮助查询，第 33 行 Codex 表格仍为 NOT_RUN，第 5 行引用的行号也不准确（P2-R3-03）。排除常量单一来源修复通过：tools/delivery_common.py 第 11–30 行统一定义排除目录、前缀、后缀及 is_excluded()，tools/build_delivery.py 第 21–35 行与 tools/generate_manifest.py 第 24–32、43–50 行均改为从它导入（另保留只适用于 Manifest 的自排除规则）；实际 ZIP 扫描确认 repo/build/、repo/demo-output/、__pycache__、*.pyc、repo/repo/、.git/ 均不存在，P2-01 的维护缺陷已解决。
- **测试与验收**：交付方证据为 ZIP 内原始测试报告 gate-unittest-v1.2.0.txt（223 通过、1 跳过、0 失败）与 acceptance-offline.json（31 PASS、0 SKIP、0 FAIL），新增 CP 回归测试在源码中，单独统计测试 9/9 PASS。但本轮审查环境存在限制：当前 Python 为 3.13.5（非交付环境 Python 3.12.3），当前环境没有 mcp==1.29.0，独立运行验收时 AC-27 被跳过、得 30 PASS、1 SKIP；ChatGPT 尝试独立运行全量测试，但在本次执行时间限制内未取得完整退出结果，不能声称独立复跑了 223/223；另 ZIP 同时保留 gate-unittest-r2.txt（217 tests、1 skip），建议将旧报告标注为 superseded（P2-R3-05）。

## 剩余问题清单

- **P0：0 项**，未发现核心数据被篡改、实验数据伪造或阻断性安全问题。
- **P1：1 项，仍需修复——P1-02-R3**：非劣效裁决函数对缺失 discordant 数量未 fail-closed。证据：analyze.py 第 168 行 discordant_total=None 为默认参数，第 182 行仅在参数不为 None 且等于零时拒绝，第 186 行其余条件满足时直接返回 pass；test_statistics.py 第 61–78、135–144 行测试了零 discordant 与正数 discordant，但未测试省略该参数；实际复现 non_inferiority_verdict(0.0, 0.10) 返回 pass。影响范围：当前 main() 会传入计算出的 discordant 数量，本轮报告中的两个比较结果未受影响，属裁决函数的 fail-open 边界，而非当前 pilot 数据计算错误。
- **P2：5 项**——P2-R3-01：Manifest 版本元数据仍为 v1.2.1，生成器也硬编码旧版本，默认 ZIP 输出路径仍为 v1.2.1；证据 MANIFEST.json 第 4、6、10、14 行，tools/generate_manifest.py 第 79–90 行，tools/build_delivery.py 第 11、25 行；不影响本次 1,241 个文件的实际哈希完整性，但建议公开发布前修正。P2-R3-02：统计程序模块头仍引用 preregistration v1.2.1，正文和输出已使用 v1.2.2；证据 analyze.py 第 3 行。P2-R3-03：兼容性文档状态更新不完整，3 次会话未更新为 4 次，正文仍有旧 NOT_RUN 说明；证据 COMPATIBILITY.md 第 5、11、13、33 行。P2-R3-04：Codex MCP 注册移除及 ~/.codex/config.toml 字节恢复只有执行方记录和 SHA 声明，当前审查环境无法直接检查机主 PC 的配置文件；证据 FIX_R2.md 第 28–29 行，adoption-v1.2.1.json 第 25 行。P2-R3-05：完整测试未能在本轮审查环境独立复跑，旧的 217 测试报告也应明确标记为历史版本；证据 repo/reports/gate-unittest-r2.txt、gate-unittest-v1.2.0.txt、run-state.json。

60 个 heldout 确认性任务作为独立剩余条件写明（不计入本次修复判定）：尚未运行，60 个基础任务、3 臂、约 180 runs、约 4.5M tokens、费用 unknown、机主授权尚未决定、预注册待冻结 v1.3.0、实验结果未运行；R2_GATE.json、R2_DECISION.md 与 FIX_R2.md 均保留该限制。目前可认可 R0 离线工程实现、Codex 显式 MCP adoption 的 demo 级 live 验证、12 个 pilot 任务的三臂运行与统计复算、统计程序 97.5% 单项区间及 Bonferroni 联合覆盖修正；但不能宣称 RelayLint 已证明非劣于 Plain handoff、优于 native_full_context 或竞品、能降低真实费用、60 个任务的确认性质量差异已经验证。

## 最终结论（ChatGPT 原文）

**FINAL_VERDICT: EVIDENCE_INCOMPLETE**

裁决理由：1. P1-02 的 CP_ALPHA、置信区间、主基线和实际统计结果已经正确修复；2. P2-04 的 Session C 文案更正和 Session D 真正的一字节 live 测试通过；3. P2-05 的主基线统一通过，36 行原始数据保持不变；4. Manifest 覆盖 1,241 个文件，哈希全部通过；5. 但非劣效裁决函数仍允许缺少 discordant 数量时返回 PASS，尚未完全满足预注册规则。下一轮最小修复范围：让 non_inferiority_verdict() 对缺失 discordant 数量 fail-closed；增加对应回归测试并重跑统计测试；修正 Manifest 和构建脚本中的 v1.2.1 版本残留；更新 COMPATIBILITY.md 的 4 次会话和历史状态说明。60 个 heldout 继续独立等待预算，不作为本轮 P1 失败条件。未开启第 4 轮评审。

## 后续

- FIX-R3：non_inferiority_verdict() 对 discordant_total=None 同样判 inconclusive（或取消可选默认值）+ 缺失参数回归测试；Manifest/构建脚本版本残留改为 v1.2.3；analyze.py 模块头改为 v1.2.2；COMPATIBILITY.md 改为 4 次会话并清理旧 NOT_RUN 行文；gate-unittest-r2.txt 标注 superseded；重打交付包 v1.2.3 并上传 Drive。
- 终审第 4 轮（同一对话，GPT-6 + 极高，≤5 轮内）。
- 60 个 heldout 确认性任务仍待 Sam 定夺预算 + 冻结预注册 v1.3.0；GitHub 上传仍以终审 PASS 为条件，未上传。
