# RelayLint 最终评审 第 2 轮（R2）记录

- 评审方：ChatGPT，同一对话（第 2 轮，共最多 5 轮），未开新对话
- 对话地址：https://chatgpt.com/c/6afa1a86-0954-83eb-b135-611ca6d00bda
- 模型与思考深度（发送前在界面核对，发送后未更改）：GPT-6，Extra High（菜单显示“Extra High 4 of 5”，输入框按钮亦显示 Extra High）。另一可选模型为 GPT-5.6 Sol，未使用。
- 回复于 22:22 前完成，状态“Response complete”。
- Drive 文件是否可读：ChatGPT 未报告任何 Drive 文件不可读，称已通过 Google Drive 读取新版修复记录、预注册、Gate、统计报告、运行状态、采用记录及交付分层说明，并实际下载、解压了 v1.2.1 ZIP。
- 新交付包身份核对通过：ZIP 1,427,689 字节、1,237 个条目、SHA-256 b89067da…e166f，与提交值完全一致，CRC 无错误。1,237 个条目含不参与自我哈希的 MANIFEST.json 与 SHA256SUMS.txt，故清单应覆盖 1,235 个文件。

## 逐项复审结果

- **P1-01 关闭**：MANIFEST.json format_version 2，1,235 项、唯一路径 1,235，总字节 2,968,347 与实际重算一致；SHA256SUMS.txt 1,235 行，与 manifest 路径集合完全相同；逐文件大小与哈希 1,235/1,235 通过；wheel 38,641 字节、SHA-256 0cf9df22…ac52e3d，与 manifest 完全一致；identity.vcs.system=none，未编造 commit；顶层 Drive 的 MANIFEST.json 与 ZIP 内版本逐字节一致；tools/generate_manifest.py 与 tools/build_delivery.py 相关行已核查。
- **P1-02 未完全关闭**：三处规则现已统一（保守区间 Clopper–Pearson 为主规则，bootstrap 只作描述性；pass 须同时满足保守下界 > −0.05、宽度 ≤ 0.20、至少一对 discordant）；v1.2.0 诚实重分类正确（paired diff +0.083333、base_n=12、bootstrap CI [0.0, 0.25]、保守区间 [−0.262541, 0.384796]、宽度 0.647337、discordant 1 对，最终 inconclusive，未重采数据）；analysis-v1.2.0.json 与 canonical analysis.json 逐字节一致，两份质量成本 CSV 一致且基线标签已改为 native_full_context。**新发现统计实现缺口**：EVALUATION.md §10 第 193 行规定对 b/n 与 c/n 分别构造 97.5% 双侧 Clopper–Pearson 区间、Bonferroni 后联合覆盖至少 95%；而 analyze.py 第 97–123 行 clopper_pearson(k, n, alpha=0.025) 实际为 95% 双侧区间，两个 95% 区间的 Bonferroni 联合保证仅至少 90%，不是 95%。按文档要求的 97.5% 单项区间复算为 [−0.304873, 0.426792]、宽 0.731664；当前代码区间为 [−0.262541, 0.384796]、宽 0.647337。两种计算下 v1.2.0 均仍为 inconclusive，但规范、代码与声称的覆盖水平尚未一致，须修正 alpha 后重新生成 analysis 与 canonical 副本并冻结后续确认性实验统计程序。
- **P1-03 关闭**：native 臂已全项目改为 native_full_context（native.py 已替换为 native_full_context.py；live_pilot.py、analyze.py 新增 LEGACY_ARM_LABELS、generate_tasks.py、live_preflight.py、negative_controls/run_audit.py、测试、EVALUATION.md、R2_GATE.json、R2_DECISION.md、analysis 与 CSV 均已更新）；冻结的 36 行原始记录保留旧标签 native（12 条）被认为正确，分析输出一律新标签；重新执行 analyze.py 得 native_full_context 11/12、plain_handoff 12/12、relaylint 12/12、paired diff +0.083333、base_n=12、bootstrap [0.0, 0.25]、保守区间 [−0.262541, 0.384796]、最终 inconclusive。
- **P1-04 关闭**：R2_GATE.json 现为 engineering_ready passed_local、live_evidence complete_pilot、comparative_claims inconclusive_pilot_only、decision pilot_inconclusive_conditional、verdict not_ready_live，verdict_note 说明未就绪的是产品优势宣称；旧 v1.1.1 live_pilot 统计块、6 条有效记录、507,746/500,000 token 记录、pilot_validated_conditional、non_inferior_pilot_only、“live evidence does not exist”均已删除；当前 36/36、931,430 tokens、non-inferiority inconclusive 正确；Gate 保留的 v1.1.x 信息明确指向归档文件，属历史记录。run-state.json 已更新（updated_at 2026-11-15T21:45:04.204919Z、current_release R2、current_task_id FIX-R1、source_revision_or_manifest 为 delivery v1.2.1 format_version 2、authorization.live_api_budget_usd 10；原 62 文件 manifest 已标记 superseded；新增 FIX-R1 执行记录与五项 P1 修复检查；记录 Codex adoption 91,487 tokens，费用仍 unknown；Claude Code 与 heldout 仍保留阻塞说明；Drive 顶层 run-state 与 ZIP 内版本逐字节一致）。
- **P1-05 在 Codex 显式 MCP adoption 范围内关闭**：mcp-traffic.jsonl 共 27 行、3 个 Codex 会话、6 次 MCP 调用（A：check、compile、inspect、read 共 4 次；B：check(candidate) 1 次；C：check(stale candidate) 1 次）。Session A compile 服务端响应与 reference-pack.json 完整 JSON 对象一致，pack_sha256 0b4bceee…；模型手抄 pack-from-mcp.json 将 resume 项 evidence item_id 错抄为 test-observation（正确为 resume），用交付源码 validate_candidate() 独立验证：正确 reference pack valid=true，错误手抄包报 ValidationError。Session B 的 MCP 请求携带与 reference pack 完全一致的 candidate，check 返回后实际生成 adoption-result.txt，4 行逐字正确，文件 SHA-256 afdf96d2…。Session C：MCP 流量记录 relaylint_check(stale candidate)，服务器返回 isError=true、“evidence hash mismatch”；当前 evidence 文件已恢复原字节，SHA-256 c9d33b15…，Session C 日志只有错误报告、无文件写入命令，adoption-result.txt SHA-256 与 Session B 快照一致。成本：3 次 Codex exec 会话、6 次 MCP 调用，Session A 33,046、Session B 29,575、Session C 28,866 tokens，总计 91,487，cost unknown，与 adoption-ledger-v1.2.1.json 及 summary 一致。Claude Code 仍为 blocked_external（本机未安装，需机主 PC），如实记录；codex.py 头注与 hosts/codex.json observed 状态相符：MCP 与 CLI 为 live-verified / supported，SessionStart / PreCompact / PostCompact、Context injection、Opaque compaction、强制 gate enforcement 仍未验证，Context replacement 为 unsupported。
- **P2-01 关闭**：实际路径扫描确认 repo/build/、repo/demo-output/、repo/repo/ 孤儿副本、.git/ 均不存在，__pycache__ 0 个、*.pyc 0 个、.DS_Store 0 个；分层统计 release_source 1,090、reproducibility_evidence 144、build_artifact 1，合计 1,235，与 Manifest 一致。仅一处维护性细节：build_delivery.py 与 generate_manifest.py 分别定义排除常量、取值一致，但并非从同一公共模块导入，FIX_R1.md 所称“共用排除表”更准确为共用规则约定。
- **P2-02 已大幅缓解、如实记录**：ChatGPT 在解压副本中独立完整复跑一次全量测试套件，222 通过、1 跳过、结果 OK（Python 3.13.5；本次跳过原因为 Codex binary 不在 PATH，交付方跳过原因为 root 下 chmod-000 权限子测试）；但第二次尝试在 tests/test_concurrency.py::test_loads_and_crash_recovery 处超时，故不描述为已证明可重复稳定运行两次。交付包 acceptance-offline.json 记录 31/31、0 skip，run-state 亦记录使用独立 MCP venv 的成功命令；但 ChatGPT 当前环境无默认 Python 下的 MCP SDK，独立运行验收时 AC-27 被跳过，结果为 30 PASS、1 SKIP。
- **P2-03 仍未验证、记录诚实**：R2_GATE.json applicability.unverified、R2_DECISION.md、COMPATIBILITY.md 均未把 Windows PowerShell 5.1/7、macOS、ContextSpindle、Cozempic、context-mode、PowerContext、Claude Code adoption、Codex hooks 与强制 gate enforcement 伪报为通过。另指出 COMPATIBILITY.md 是 2026-11-14 历史版本，第 9、31 行仍称 Codex live E2E 未运行；新版 R1_COMPATIBILITY.json 已于 2026-11-15 更新为 Codex MCP/CLI observed supported，建议添加新版状态说明。

## 新增 P2 问题

- **P2-04 Session C 的“一字节”描述不准确**：FIX_R1.md 第 41 行称 evidence 改了 1 字节，adoption-v1.2.1.json 第 96 行称追加了“MUTATED FOR STALE TEST”；实际核对原文件 42 字节、追加内容 23 字节（含末尾换行），追加后 SHA-256 38bb6aad…，与报告的 mutated hash 一致，故实际为追加 23 字节，不是修改一个字节；不影响 stale-evidence 检查确实拒绝过期 pack，离线 AC-11 已有一字节修改测试，建议修正文案或另做一次真正的一字节 Codex live 测试。
- **P2-05 主基线选择规范需统一**：EVALUATION.md §10 第 182 行规定真实 Native 优先、不可用时主基线应改为 Plain handoff；但 preregistration-v1.2.1.json 第 69–72 行仍将 primary_baseline 设为 native_full_context、fallback 为 plain_handoff，同时明确真实 Native compaction 未运行；当前 pilot 是对完整上下文对照而非真实 Native compaction 或 Plain handoff 的主比较，标签已正确、Gate 未夸大结论，故列为 P2，须在 v1.3.0 前明确。

## 最终结论（ChatGPT 原文）

**FINAL_VERDICT: EVIDENCE_INCOMPLETE**

原因：P1-02 的 Clopper–Pearson 置信水平与代码实现尚未一致；其余四项 P1 修复得到独立证据支持，P2-01 关闭。P0：0 项；未完全关闭的 P1：1 项（P1-02）；P2 注意事项：5 项（主基线规则不一致；Session C 一字节描述错误；评审环境验收复跑限制及第二次并发测试超时；Windows/macOS 与竞品未验证；兼容性文档和排除规则配置仍有维护性更新空间）。

60 个 heldout 确认性任务作为独立剩余条件写明（不计入本次 5 个 P1 修复判定）：尚未运行，60 个基础任务、5 层 × 12、3 臂、约 180 runs、约 4.5M tokens、费用 unknown、授权等待机主决定，下一版预注册 v1.3.0 须在运行前冻结；在机主授权前不应启动，也不能把 pilot 的 12 个任务当成 60 个任务的替代品。下一轮建议优先解决：统一 Clopper–Pearson 实际置信水平与预注册文字；重新生成 analysis 和 canonical 副本；在 v1.3.0 冻结前明确主基线选择规则；修正 Session C 的一字节描述。未开启第 3 轮评审。

## 后续

- FIX-R2：修正 Clopper–Pearson alpha（97.5% 单项区间）并重生成 analysis/canonical；修正 Session C 文案；统一主基线规则（preregistration v1.2.2）；COMPATIBILITY.md 补新版状态说明；排除常量抽公共模块。
- 终审第 3 轮（同一对话，GPT-6 + 极高，≤5 轮内）。
- 60 个 heldout 确认性任务仍待 Sam 定夺预算 + 冻结预注册 v1.3.0；GitHub 上传仍以终审 PASS 为条件，未上传。
