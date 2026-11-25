# RelayLint GitHub 上传状态（GITHUB_UPLOAD.md）

## 状态：API 推送完成，远程树已逐文件核对一致；4 个网页文件待上传，CI 待核对

- 日期：2026-11-16 ~12:05 GMT（终审 R4 PASS 后）
- 目标仓库：`dcz66614/relaylint`（私有 + MIT）— https://github.com/dcz66614/relaylint
- 上传对象：已通过终审的 v1.2.3 交付包原样
  `RelayLint_R2_Live_v1.2.3_Delivery_2026-11-15.zip`
  SHA-256 `1602a6411786e3c1dd70af2381143f5f89027e61f1acdd5a1b6e7580eb1272fc`
  （推送前再次核对，1,246 条目）

## 推送经过

- 仓库由 Sam 于 2026-11-16 ~11:25 GMT 在浏览器创建（私有、空、无 README/.gitignore/license 初始化）。推送前用连接器确认：仓库存在、私有、`list_commits` 返回 409 "Git Repository is empty"。
- 第 1 次推送：批准卡 30 分钟超时未执行（`approval_expired`，明确说明未执行）。按流程先查远程 head：仓库仍为空（409），未推送成功。
- 第 2 次推送：Sam 批准，~21.5 秒完成。Commit SHA：
  **`4d4cfbfba02a14eb14052887adf35c522d143e88`**（`refs/heads/main`）
  提交信息：`RelayLint R2 v1.2.3 — final review R4 PASS (engineering fixes + delivery acceptance)`
- 推送后 `list_commits` 显示 main 上共 2 个提交：推送方初始化提交 `bc4311855b0a` "Initial commit"（2026-11-16T11:57:04Z，生成 README）+ 本次 snapshot 提交 `4d4cfbfb`（11:57:10Z）。初始化的 README 已被上传集的 README.md 同路径替换，无残留文件（见下远程树核对：extra 0）。
- 同步记录已保存：`~/workspace/relaylint/github-staging/RelayLint_Muse_Package.muse-github-snapshot-sync.json`（1 条，1,244 个路径，commit SHA 如上）。

## 远程树核对（已完成，逐文件 + git blob SHA）

- 方法：`get_file_contents` 递归遍历远程全部 427 个目录，对照本地 API 集 manifest（`~/workspace/relaylint/github-staging/paths-file.txt`，NUL 分隔、NUL 结尾，1,244 条）；每个文件比对大小与 git blob SHA-256…（注：blob SHA 为 git SHA-1）。
- 首次遍历因 8 并发触发 HTTP 429，129 个目录未列出；冷却 60 秒后以 3 并发 + 退避重试重跑全部目录。
- 结果：**VERDICT: MATCH** — 远程 1,244 个文件 / 预期 1,244 个；缺失 0、多余 0、目录列出错误 0、大小不符 0、blob SHA 不符 0。
- 抽查确认：根目录 README.md（2,542 字节）、LICENSE（MIT，Copyright (c) 2026 Sam Du）、MANIFEST.json（delivery_version 1.2.3、preregistration_version 1.2.2）、START_HERE.md 均在位且内容一致；4 个网页集文件确认不在远程树上（见下）。

## 上传集（与上一轮记录一致）

- staging 目录：`~/workspace/relaylint/github-staging/RelayLint_Muse_Package/`
- paths manifest：`~/workspace/relaylint/github-staging/paths-file.txt`
  （NUL 分隔、NUL 结尾，73,288 字节；推送前重核：1,244 条、唯一、无缺失、无非 UTF-8）
- API 集：**1,244 个文件，3,391,364 字节**（< 2,000 文件 / 16 MiB 上限）
  - 交付树 1,246 个文件，减去网页集 4 个，加 GitHub-facing 新增文件 2 个
  - 新增文件（未改动已通过的交付物）：根目录 `LICENSE`（MIT，
    Copyright (c) 2026 Sam Du）与 `README.md`（短而诚实的状态说明：
    R2 v1.2.3、终审 R4 PASS；主比较 vs plain_handoff 为 inconclusive，
    不宣称优越性/已证实非劣效/节省成本；60 个 heldout 待运行）
- 已核实：0 个符号链接、0 个 >1M 文件、0 个 ZIP；交付 ZIP 本身不上传 GitHub
  （留在 Drive）。

## 待办（主会话）

- 网页集：**4 个文件**（走浏览器逐个上传）：
  1. `repo/.github/workflows/ci.yml`（唯一的 workflow 文件；API 推送带上它会整个 403）
  2. `docs/IMPLEMENTATION_PLAN.docx`（二进制；push_files 只接受 UTF-8）
  3. `docs/PROJECT_PROPOSAL.docx`（二进制；同上）
  4. `repo/dist/relaylint-0.1.0-py3-none-any.whl`（二进制；同上）
  本地路径均在 `~/workspace/relaylint/github-staging/RelayLint_Muse_Package/` 下。
- CI 状态待核对：4 个网页文件传完后再看 CI 运行（注意：CI 需要 wheel 文件就位；此前 P023/P024 的经验是 API 推送缺失文件会导致 CI 失败，需等 4 个文件齐全后再判断）。

## 未做事项

- P2-R4-01（裁决函数非法输入验证缺失）未修复——按 GPT 建议保留已通过的
  v1.2.3 交付包原样，留作后续 v1.3.0 / heldout 轮次处理。
- 未改动任何已评审文件；未上传交付 ZIP；未碰 R4 heldout 工作（另一条线）。
- 本次推送的是终审通过的 v1.2.3 包，**不是** heldout v1.3.0 交付物。

## FIX-CI round 2 — 2026-11-18（CI run #6 之后，未推送）

- 根因（均已本地复现并验证修复）：
  - macOS：wheel 过期（2026-11-15 构建，0cf9df22…，含旧 core.py `abspath`），venv 安装后 demo 在 /var 符号链接上抛 EvidenceError；已重建 wheel（39,343 字节，dcc6f5c1…），新 wheel 含 realpath；新增 `test_wheel_matches_source` 守卫测试。
  - Windows replay：无 `.gitattributes`，检出转 CRLF 导致 hidden_test/acceptance 哈希与 registry 不符，`invalid_validator`（3 个 test_replay 失败，含 0/12）；新增根目录 `.gitattributes`（`* text=auto eol=lf`）+ 三处 `_sha` 做 CRLF 归一化。
  - Windows cp1252：`__main__.py` / `capabilities.py` 用 `ensure_ascii=False` 打印到 cp1252 控制台抛 UnicodeEncodeError；入口处重配 stdio 为 UTF-8，34 处 subprocess 调用加 `encoding="utf-8"`。
  - Windows 移植性：`signal.SIGKILL` 不存在（3 处）→ `proc.kill()` / `_kill_self()`（POSIX SIGKILL，Windows `os._exit(137)`）；`select.select` 不能用于 Windows 管道 → 读线程 + 队列超时。
  - WinError 32（18 个错误）：进程内无泄漏（全部连接 `closing()`，零 ResourceWarning）；未证实具体持有者，最可能与 kill 路径进程未死有关，已随 SIGKILL 修复一并处理；需在 run #7 日志中核对是否消失。
- 验证：工作副本 249 tests OK（skipped=1，38.2s）+ acceptance runner exit 0；staging 225 tests OK（skipped=1，43.8s）。
- 推送清单：`~/workspace/relaylint/github-staging/paths-fix-ci-r2.txt`（22 个文件，NUL 分隔）；远程 head 仍为 bb52e1c7。
- 网页上传（主会话，Sam 在屏时）：重建的 wheel `repo/dist/relaylint-0.1.0-py3-none-any.whl`（dcc6f5c1…）+ 更新的根 `ci.yml`（`~/workspace/relaylint/fix-ci-r2-work/ci.yml`，新增 wheel 重建步骤）——二者都不走 API。
- 未推送：`repo/tests/test_build_delivery.py`、`repo/evals/negative_controls/reverify_review_only_live.py`（不在仓库中，仅工作副本改动）；`reports/acceptance-offline.json`（仅 duration 变化）。

### FIX-CI round 2 推送 — 2026-11-19 ~18:15 GMT（已推，Sam 点卡）

- 22 个文件 API 推送成功，新提交 `1a0fedfb615c9518f1be8fa882b38b4443fbb385`（"FIX-CI round 2: stale wheel, CRLF hashes, cp1252 stdio, Windows/macOS portability"）；推送前核对远程 head 仍为 bb52e1c7，推送后 `list_commits` 核对 head 已是 1a0fedfb。同步记录已补全：此前只有 4d4cfbf 一条，现补记 round-1 的 bb52e1c7（8 文件）与本次的 1a0fedfb（22 文件），共 3 条。
- **时序注意**：这次推送触发的 CI run #7 仍会红——新守卫测试 `test_wheel_matches_source` 会逐字节比对 wheel 与 src/，而该提交树里的 wheel 仍是旧的（0cf9df22…，API 推不了二进制）。wheel 与 ci.yml 随后走网页上传，上传 wheel 的那次提交触发的 run 才是真正的验证轮次；macOS 那两个 demo 测试在 run #7 里也会照旧失败，原因同上，不是修复无效。

## FIX-CI round 3 — 2026-11-19（CI run #8 / #9 之后，未推送）

- 远程状态：1a0fedfb（round-2 代码）→ wheel 网页上传 ba05add1 → ci.yml 网页上传 7c06f344，head 现为 7c06f344。
- CI run #8（wheel 上传触发，真正的 round-2 验证轮）：Ubuntu + macOS PASS；Windows 仍 FAIL（225 tests，failures=2，errors=16，仍见 cp1252 UnicodeEncodeError）。run #7 按预期红（新守卫测试比对时树里仍是旧 wheel）。run #9（ci.yml 上传触发）：6 个 job 全在 42s 内挂在新 wheel 重建步骤——全新环境无 setuptools，而 `--no-build-isolation` 阻止 pip 拉取它。
- **日志缺口（本轮未解决）**：协调员作为子代理无法调用浏览器任务，云端浏览器对私有仓库返回 404，GitHub MCP 也无 workflow 日志工具；run #8 两个 Windows job 的日志、run #7 的日志均未读到。下述 Windows 诊断来自代码审计 + 本地复现，未经日志逐项核对；16 个错误的归属与第 2 个失败的测试名仍需主会话用 Sam 的 Chrome（device browser）读日志确认。
- 根因（已本地复现并验证修复）：
  - cp1252（失败之一，已钉死）：`test_path_portability.py` 的 CJK venv 里 `python -c "import relaylint; print(relaylint.__file__)"`——`__file__` 含 CJK，venv python 的 stdout 是 cp1252 管道，print 直接抛 `UnicodeEncodeError: 'charmap' codec can't encode`。本地复现：`PYTHONIOENCODING=cp1252` 下 venv python 打印 CJK 路径必现同样报错，UTF-8 下正常。修复：两个 venv 测试（test_path_portability、test_install）的子进程 env 加 `PYTHONIOENCODING=utf-8`；`evals/concurrency_worker.py` 与 `evals/recovery.py` 的 main() 入口加 stdio 重配（与 `__main__.py` 同款，两处都以 `ensure_ascii=False` 打印任务派生内容）；8 处 live/probe runner 的 `text=True` 调用补 `encoding="utf-8"`（AST 审计现为 0 处遗漏）。
  - setuptools（run #9）：全新 `python -m venv` 无 setuptools，`pip wheel --no-deps --no-build-isolation` 原样复现 `ModuleNotFoundError: No module named 'setuptools'`；修复为重建步骤先 `pip install setuptools wheel`，全新 venv 实测出 wheel（39,380 B）。ci.yml 另加 job 级 `PYTHONUTF8: "1"`，覆盖 unittest 自身输出与任何遗漏的子进程（Linux/macOS 下无操作）。
  - WinError 32（16 个错误）：代码审计未找到持有者——全部 sqlite 连接均用 `closing()`，`file_bytes` 的 fd 在 finally 里关闭，所有 Popen 子进程均被 wait/communicate；`append_then_sleep` worker 在 sleep 前已关闭连接。run #6 摘要里的模块名（test_harness/test_policy 等）在仓库中根本不存在，归属不可信。**未修**：没有日志证据，不编造修复；等主会话读 run #8 日志后再定。
- 验证（主会话复核口径）：工作副本 249 tests OK（skipped=1，36.0s，PYTHONUTF8=1）+ acceptance runner exit 0；staging 225 tests OK（skipped=1，63.6s，PYTHONUTF8=1）。定向模拟（CJK TMPDIR + `PYTHONIOENCODING=cp1252`，不用 PYTHONUTF8）：工作副本与 staging 各 12 tests OK（test_path_portability + test_install）。
- 推送清单：`~/workspace/relaylint/github-staging/paths-fix-ci-r3.txt`（6 个文件，NUL 分隔；仅 staging 树里存在的文件）。ci.yml 修复不进清单，仍走网页上传。另 6 个仅工作副本有的文件（live_div/live_hard/live_heldout/probe_div/probe_hard/probe_heldout，v1.5.x 树独有）已在本地修好，不随本轮推送，随 v1.5.17 快照再上。
- 远程 head 推送前核对仍为 7c06f344。
- Round-3 推送未成：API 批准卡 30 分钟超时（Sam 走开），什么都没推，head 仍为 7c06f344；由 round-4 合并清单接替。

## FIX-CI round 4 — 2026-11-19（run #8 日志已由主会话读过，未推送）

- run #8 Windows（3.11 与 3.12 完全相同）：225 tests，failures=2，errors=16，skipped=8；Ubuntu + macOS 过。3 个 test_replay 失败已消失，wheel 守卫过，run #7 确认为仅守卫测试失败（旧 wheel，符合预期）。
- **根因 1（FAIL 1，round-2 回归）**：`test_crlf_evidence_is_byte_significant`（EvidenceError 未抛）。机制不是 round-2 的 `_sha` 归一化越界——三处 `_sha`（generic.py、test_eval_registry.py、reverify_review_only_live.py）只用于 registry 校验，从未碰 evidence；真正泄漏点是 `core.py::file_bytes` 的 `os.open`：Windows 下默认文本模式（MSVCRT _O_TEXT），`os.read` 把 CRLF 译成 LF，于是 CRLF evidence 按 LF 哈希。证据链：证据文件 `write_bytes` 写原始字节、`hashlib` 逐字节哈希，读路径上唯一能改字节的是 OS 层；Linux 同测试过，Windows 上恰好含 `\r\n` 的 fixture 全败。修复：`file_bytes` 两个 `os.open` 调用加 `getattr(os, "O_BINARY", 0)`（POSIX 下为 0，无操作）。registry 的 `_sha` 归一化保持不动（run #6 replay 修复就靠它）。
- **根因 2（2 个 hash mismatch + 5 个 MCP，同一根因）**：`test_evidence` 两处（`bytes(range(256))` 含 `\r\n`，`_evidence`/`read_item` 哈希不符）与 5 个 MCP ExceptionGroup（`binary.bin` = `bytes(range(256))*4` 作 evidence，compile 在服务端抛 EvidenceError → `result_is_error` 为真；`test_invalid_candidate...` 在测试进程内直接抛 core.py:314）。O_BINARY 修复后应一并清除；若仍有残留，需独立诊断，不可掩盖。
- **根因 3（9 个 WinError 32，已钉死持有者）**：`with sqlite3.connect(...) as db:` 只提交/回滚，从不关闭；且 Connection 落入引用环，`del db` 后仍不释放（实测：`del` 后 3 个 fd 仍在，`gc.collect()` 才关）。`/proc/self/fd` 实测：cleanup 时 state.sqlite/-wal/-shm 上多个 fd 仍开着（跨测试累积）。round-3 “全部连接都用 closing()” 的审计是错的——Store/ExecutionLedger 确实都用 closing()，但测试与工具里的直接连接用的是裸 `with sqlite3.connect`。修复：全部 15 处裸连接改 `closing(...)`（test_core 4、test_store 4、test_codex_contract 2、test_claude_contract 2、concurrency.py 2 个临时连接、run_acceptance.py 3）；其中 5 处写操作（UPDATE ×2、CREATE TRIGGER ×3）另补显式 `db.commit()`——`closing()` 不提交，初版漏了导致两处 corruption 测试把 UPDATE 回滚掉而失效（已修好）。`tests/_store_worker.py` 的 2 处不动：只在短命子进程里跑，进程退出即关 fd。
- 回归测试（新增 2 个，总数 249→251）：`test_evidence.test_file_bytes_opens_binary_mode`（仅 Windows 跑，mock `os.open` 断言 O_BINARY 标志；Linux 下 skip，因该 bug 在 Linux 不可见）；`test_store.test_no_open_handles_remain_after_store_and_direct_queries`（仅 POSIX + /proc，扫描 `/proc/self/fd` 断言无残留 fd；敏感性已验证：旧写法留 5 个 fd，`gc.collect()` 后仍剩 4 个）。
- wheel 已重建（含新 core.py，sha `2b1ad0fe…`，21 条目）；守卫测试因此先红后绿。ci.yml 未动，仍用 fix-ci-r2-work/ci.yml（setuptools + PYTHONUTF8）。
- 验证：工作副本 **251 tests OK（skipped=2，33.7s）** + acceptance exit 0 + 定向模拟（CJK TMPDIR + `PYTHONIOENCODING=cp1252`，不用 PYTHONUTF8）12/12 OK；staging **227 tests OK（skipped=2，30.9s）** + acceptance exit 0 + 同模拟 12/12 OK。9 个 round-4 文件两边逐字节一致；round-3 的 6 个文件仍一致。
- 推送清单：`~/workspace/relaylint/github-staging/paths-fix-ci-r4.txt`（14 个文件，NUL 分隔 = round-3 的 6 个 + 本轮 8 个；wheel 不进清单，走网页上传）。ci.yml 仍走网页上传。
- 远程 head 推送前核对仍为 7c06f344。
- 仍未验证：Windows/macOS 绿色只能由下一轮 CI 证明；5 个 MCP 错误“下游于哈希不符”只是有证据的推论（inner 错误与 fixture 完全吻合），需下一轮日志确认；O_BINARY 的 Windows 文本模式机制是代码路径 + 失败签名的演绎（Linux 上无法直接复现 Windows 的 `os.open` 行为），新加的标志断言测试只在 Windows 跑。

## FIX-CI round 5（2026-11-25，run #12 0/6 后）
- 根因（已证实）：run #12 六个 job 只剩同一个失败 `test_install.test_wheel_metadata_and_entry_point`（test_install.py:46）。setuptools 写 wheel METADATA 时会对 requirement 重新拼写，且拼写随版本变：旧 setuptools 68.1.2 写 `mcp ==1.29.0 ; extra == 'mcp'`（本地树 wheel 的拼写，测试原期望值），新 setuptools 84.2.1（CI 全新 venv 装的最新版）写 `mcp==1.29.0; extra == "mcp"`——与 run #12 日志逐字一致。本地能过是因为 mcp-venv 里根本没有 setuptools，测试读的是旧 setuptools 建的树 wheel；CI 在跑测试前用新 setuptools 重建了 wheel，于是字符串全等断言失败。
- 修法（仅 `repo/tests/test_install.py`）：新增纯 stdlib 的 `canonical_requirement()`（去全部空白、单引号归一为双引号），断言改为比较规范化后的 requirement（仍要求恰好一条、mcp==1.29.0、mcp extra，不放宽意图；mcp-venv 没有 `packaging`，故不用 `packaging.requirements.Requirement`）。新增回归测试 `test_requires_dist_canonicalization_ignores_setuptools_spelling`：新旧两种拼写须相等，改名/改版本/改 extra 须不等。
- 验证：工作副本 **252 tests OK（skipped=2，58.5s）** + acceptance exit 0；staging **228 tests OK（skipped=2，51.1s）** + acceptance exit 0。fresh-venv 实证：全新 venv 装 setuptools 84.2.1 重建 wheel，其 METADATA 即新拼写，把该 wheel 换进两边 dist 后 metadata 测试（含 wheel-matches-source）全过，随后把树 wheel 恢复（sha256 回到 `2b1ad0fe…`）。定向模拟（CJK TMPDIR + `PYTHONIOENCODING=cp1252`，不用 PYTHONUTF8）test_path_portability + test_install 13/13 OK（12 旧 + 1 新回归测试）。
- 推送清单：`~/workspace/relaylint/github-staging/paths-fix-ci-r5.txt`（1 个文件 `repo/tests/test_install.py`，NUL 分隔；wheel 与 ci.yml 已在远端，不进清单）。远程 head 推送前核对仍为 9417791f。
- 仍未验证：Windows/macOS/Ubuntu 全绿只能由下一轮 CI 证明。
