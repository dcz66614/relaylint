# 兼容性与接入验证规范

版本：2026-11-14。本文记录官方文档能确认的能力、RelayLint 的接入设计，以及尚未完成的验证；它不是“已支持所有客户端”的声明。

> **状态更新（2026-11-15，FIX-R1/FIX-R2/FIX-R3）**：Codex CLI 的 MCP stdio 与 CLI 已通过真实 adoption 验证（4 次 live 会话 A/B/C/D，证据 `repo/reports/live/adoption-v1.2.1.json`；画像见 `repo/reports/R1_COMPATIBILITY.json` 2026-11-15 版，Codex MCP/CLI 为 observed supported）。本文 §1 中关于 Codex 的 `NOT_RUN` 表述与 §2 表格中 Codex 行的 `NOT_RUN` 指验证完成前的状态，已被上述记录取代（FIX-R3 修正了旧段落的行号引用与“3 次”的笔误）。Claude Code 仍为 blocked_external（本机未安装，需机主 PC）；Codex hooks（SessionStart/PreCompact/PostCompact）与强制 gate enforcement 仍未验证。

## 1. 当前可以承诺什么

RelayLint 的参考实现首先提供本地 Python 内核、CLI 和可选的 MCP stdio 服务。它装配带预算的任务上下文包，并检查自己能够读取的任务状态与文件证据。宿主是否会调用工具、何时注入返回文本、是否截断内容、是否执行自己的压缩，以及是否遵循诊断，仍由宿主控制。

截至本文编写时，Claude Code、Codex、Cursor、Hermes 和用户所说的 Muse 均没有完成 RelayLint 的真实客户端端到端接入验证。本地 SDK 握手、单元测试或伪造 hook 输入即使通过，也不能替代这一项。实际交付代码及测试结果以包内的 `DELIVERY_STATUS.md` 和 `repo/README.md` 为准。

> 【2026-11-15 FIX-R3 取代说明】本段描述 2026-11-14 编写时的状态；其中关于 Codex 的部分已被取代——Codex 已于 2026-11-15 通过 4 次 live adoption 会话（A/B/C/D）完成真实接入，见顶层状态更新与 `repo/reports/live/adoption-v1.2.1.json`。其余宿主（Claude Code、Cursor、Hermes、用户所称 Muse）仍未完成，原文对它们的表述继续有效。

本次独立核查实际运行过的客户端命令只有 Codex 的版本与帮助查询：环境中的版本为 `codex-cli 0.167.0-alpha.4`，`codex mcp --help` 和 `codex mcp add --help` 可用。这证明该本地二进制有相应入口，不证明 RelayLint 与其已连通。

> 【2026-11-15 FIX-R3 取代说明】本段描述 2026-11-14 的核查范围，已被取代：2026-11-15 已运行 4 次 Codex live adoption 会话（A/B/C/D），通过 RelayLint MCP 完成 prepare → validate → adopt 全流程，不再是“只有版本与帮助查询”。证据见 `repo/reports/live/adoption-v1.2.1.json` 与 `mcp-traffic.jsonl`。

### 1.1 不混用四种状态

| 状态 | 判定依据 | 允许的表述 |
| --- | --- | --- |
| `DOC_SUPPORTED` | 官方文档明确说明某项能力，附 URL 与核查日期 | “官方提供 MCP stdio 接口，可据此开发适配” |
| `IMPLEMENTED_LOCAL` | 交付源码已经有实现，且有对应本地检查结果 | “参考实现含该模块；验证范围见报告” |
| `LIVE_VERIFIED` | 指定客户端版本、系统和模型上完成真实流程，并保存记录 | “在列明版本与场景中通过” |
| `UNKNOWN` / `NOT_RUN` | 未找到足够文档，或尚未执行相应验证 | “未知” / “未运行” |

“官方有接口”不等于“本项目已接入”；“本地可运行”不等于“跨平台已测”；“模型收到工具返回”不等于“模型完整理解并遵循了内容”。

## 2. 宿主能力矩阵

下表的 MCP、CLI、hooks 列属于文档能力。最后一列始终单独记录本项目验证状态。

| 宿主 / 表面 | MCP 文档能力 | CLI 文档能力 | 与本项目相关的 hooks / 扩展 | RelayLint live E2E |
| --- | --- | --- | --- | --- |
| Claude Code 本地 CLI | 本地 stdio、远程 HTTP 等；`claude mcp add` [C01] | 交互、`-p`、恢复会话 [C03] | `SessionStart`、`PreCompact`、`PostCompact`、工具事件；有上下文追加机制 [C02] | `NOT_RUN` |
| Codex CLI / IDE 所在本地主机 | stdio、Streamable HTTP；CLI 和 TOML 配置 [C04] | 本地版本与 MCP 管理帮助已核查；4 次 live adoption 会话已运行（A/B/C/D，2026-11-15） | 官方生命周期 hooks 及 MCP tool hooks；部分事件只能观察 [C05] | `LIVE_VERIFIED`（MCP stdio + CLI；证据 adoption-v1.2.1.json；hooks 与强制 gate enforcement 仍 `NOT_RUN`） |
| Cursor IDE Agent | stdio、SSE、Streamable HTTP；项目/用户 `mcp.json` [C06] | 独立 Cursor CLI 有交互与 print 模式 [C08] | `sessionStart` 可注入；`preCompact` 只能观察；工具事件 [C07] | `NOT_RUN` |
| Cursor Cloud Agent | 有 MCP，但连接与执行环境需要单独核验 [C06–C07] | 不用本机 CLI 成功推导 cloud 成功 | hooks 范围与 IDE 不相同；部分 MCP 返回被隐去 [C07] | `NOT_RUN` |
| Hermes Agent（Nous Research） | 本地 stdio、HTTP，配置位于 `mcp_servers` [C09] | `hermes chat`、`hermes mcp` 官方入口 [C11] | Python 插件、`pre_llm_call` 注入、压缩观察，以及独立 context-engine 扩展 [C10] | `NOT_RUN` |
| 用户所称 Muse | 产品身份、版本与 MCP 入口未获确认 | 未获确认 | 未获确认；不得编造 hook 名称或配置路径 | `UNKNOWN / NOT_RUN` |
| 自有 Python harness | 不依赖第三方 MCP 客户端，直接调用库 | 由本项目定义 | 可明确控制自己构造的模型输入，但不能控制模型内部过程 | 本地内核验证另记；真实模型流程 `NOT_RUN` |

核查日期是文档访问日期，不是全部功能的最早发布日。各客户端文档持续更新；不能用今天的页面宣称某个旧版本也具备同样能力。

## 3. 分宿主的设计边界

### 3.1 Claude Code

推荐先开发 stdio 接入；第二阶段再做独立 hook 适配。官方文档有 `command` 与 `args` 的直接执行形式，可以绕开 shell 解析。Windows 的直接执行目标应为真实可执行文件，例如虚拟环境的 `python.exe`；不要把 `npx.cmd` 等脚本垫片当作等价的二进制。[C01–C02]

官方文档明确区分压缩前后事件：`PreCompact` 可影响压缩前流程，`PostCompact` 用于观察压缩结果；`SessionStart` 有 `compact`、`resume` 等来源。适配器应依据实测事件选择重新装配时机，不能假定三种事件的输出语义一致。[C02]

`additionalContext` 是追加上下文，不是替换整段宿主历史。该文本在某些事件会进入会话记录，恢复旧会话可能重放旧值。因此必须在恢复时重新检查工作目录、任务版本和文件摘要。官方还会对过大的追加文本采用文件与预览形式；RelayLint 的字节预算不能自动规避客户端的字符上限或截断行为。[C02]

Windows 下服务进程可能在宿主退出时迅速结束；持久状态必须在每次事务完成时提交，不能仅依赖正常退出回调。具体退出时序还随 Claude Code 版本变化。[C01]

### 3.2 Codex

官方配置支持本地 stdio 的 `command`、`args`、`env`、`cwd`，也支持远程 Streamable HTTP。项目配置只在受信任项目中加载。R0 优先 stdio，暂不把 HTTP 服务、OAuth、组织部署纳入最低接入路径。[C04]

现行官方文档已列出 `PreCompact`、`PostCompact`、`SessionStart`、工具事件和 MCP tool hooks。不能继续沿用“Codex 没有 hooks”的旧判断。但 `PreModelRequest` 与 `PostModelRequest` 的输出只是诊断，不能改写请求上下文或阻止请求；不能据此实现通用模型输入代理。[C05]

MCP tool hook 使用既有连接。未连接、工具缺失或调用报错不会自动阻止宿主继续；`SessionStart` 也可能早于服务器就绪。若产品需要强制检查，应在本项目控制的命令或 harness 中实施关卡，并独立验证宿主 hook 的失败语义。[C05]

非托管 hooks 有客户端自己的信任流程。RelayLint 应生成可审阅配置，保留原有授权要求，不默认加入跳过信任或全面放开权限的选项。执行计划能自动生成配置和验证报告，但不能伪造用户已经给予宿主的信任。[C05]

### 3.3 Cursor

IDE 的 MCP 配置可以放在项目 `.cursor/mcp.json` 或用户配置中，`command` 可以是完整可执行路径，参数使用数组。适配器不应通过不可靠的 shell 拼接构造路径。[C06]

`sessionStart` 可以贡献初始上下文，但该事件本身不是可强制阻断的启动关卡；`preCompact` 是观察事件，不能用它接管压缩。要在压缩后恢复任务约束，必须选择真实支持的下一次工具调用或下一轮输入路径，并实际测试。[C07]

Cursor Cloud 与 IDE 要有独立配置和验证记录。官方 cloud 文档说明，某些早期只读阶段不运行 hooks；普通 cloud 的 `sessionStart` / `sessionEnd` 与本地 IDE 不一致；后端 HTTP MCP 的 hook 输出可能只提供 redacted 标记。因此“IDE hook 看到了完整工具结果”不能推导成 cloud 也能看到。[C07]

官方提供 `afterAgentThought` 事件，但它只表示客户端选择暴露的事件文本。RelayLint 不以收集这类文本为前提，不将它宣传成读取隐藏思维、所有模型请求或完整内部状态的接口。[C07]

### 3.4 Hermes Agent

第一条接入路径仍为标准 MCP stdio：`config.yaml` 的 `mcp_servers` 支持可执行文件、参数、工作目录和环境变量。独立的 `hermes mcp test` 可以验证连接，但连接测试不等于任务交接正确性测试。[C09、C11]

Hermes 原生插件能提供更强的集成，须作为单独工作项。官方 `pre_llm_call` 可以在当前轮用户输入侧追加上下文；context-engine 插件还可以替换压缩组件。这些是 Hermes 自有接口，不是 MCP 对所有宿主的通用权限。[C10]

原生插件的观察事件、能返回阻断决定的事件及异常行为不同；部分回调异常会被记录后跳过。插件注入还有默认大小限制和落盘预览机制。适配器应记录实际注入位置、大小与失败行为，不能只返回“hook 已运行”。[C10]

R1 先验证标准 MCP；R2 再评估原生插件是否带来明显效果。不要在 R0 同时实现完整 memory-provider、context-engine、gateway 和终端工具替代层。

### 3.5 Muse

用户没有给出 Muse 的唯一产品链接、版本或运行接口。公开网络上存在同名产品；本次还找到 Meta Muse 的产品说明，但这不能证明用户所指就是该产品，更不能证明其支持任意 MCP、CLI 或自定义 hooks。因此这些资料不作为 RelayLint 对 Muse 的兼容性凭据。

交付给 Muse 的是可阅读的项目说明、执行任务与本地源码。接收者按实际环境自检：

1. 如果能访问源码并运行 Python，先运行本地 CLI 和离线测试。
2. 如果所在环境明确提供标准 MCP 客户端，再按该环境文档配置 stdio。
3. 如果只能读取文档，仍可使用项目书、任务清单和诊断格式规划后续工作；不能写“已集成”。
4. 未知能力只阻塞依赖它的适配任务。其余源码开发、离线验证、文档与打包继续执行。

不假定 Muse 可以访问用户的 Windows 电脑、任意本地目录、账户凭证或其他客户端会话。交付包中的“自主执行”是对已有工具权限内工作的执行方式，不是新的权限授予。

## 4. MCP 服务能看见和控制的范围

| 数据 / 行为 | 工具级 RelayLint MCP 的默认范围 |
| --- | --- |
| 用户明确传入的任务、记录、文件路径与工具参数 | 可以处理；仍需检查工作区边界与输入有效性 |
| 服务权限内允许读取的本地文件 | 可以按显式配置读取；不能因发现路径就自动扩大范围 |
| 其他 MCP 服务的所有请求和返回 | 不会自动获得；需宿主明确转发或另行授权接入 |
| 宿主全部消息、系统提示、压缩历史 | 没有通用保证；仅依赖明确暴露且获授权的接口 |
| 模型隐藏思维 | 不读取，也不作为功能前提 |
| 宿主自动压缩、工具选用和模型路由 | 工具级 MCP 无权通用接管；原生 hooks 能力另计 |
| 正在使用的完整上下文 token 及真实账单 | 不可从自己的返回大小反推；需宿主或供应商 usage 数据 |
| 编译包是否完整返回 | 可通过完整序列化和摘要检查自身输出 |
| 模型是否确实读完、理解或执行约束 | 无法仅凭返回成功证明；需要任务结果和独立检查 |

MCP 工具返回可包含诊断，但不等于宿主会执行强制关卡。若 `verify` 判定证据过期，RelayLint 应返回明确的失败状态；只能在自己控制的后续命令中保证失败后不继续。外部宿主若仍继续执行，应记录为适配或策略失败，不能把“工具报过错”算成阻断成功。

上下文包是数据载体，不是比系统或用户指令更高优先级的指令来源。引用外部网页、issue 或工具输出时，需要保留来源与不可信边界；不得将原文中的命令自动升格成任务权限。

## 5. 从本地源码入门

项目名称与包名尚未核实占用及发布状态。本交付不得引导用户执行假定已经存在的 `pip install relaylint` 或 `npx relaylint`。源码安装入口为交付包中的 `repo/`；使用说明中的命令必须与实际 `--help` 保持一致。

### 5.1 Windows PowerShell 5.1 / 7 目标路径

以下命令按本地源码目录设计；替换路径后执行。它们不要求激活虚拟环境，不依赖 Bash，也不使用只在较新 PowerShell 中可用的命令链写法。它们尚未在 Windows 实机运行。

```powershell
Set-Location 'C:\work\RelayLint_Muse_Package\repo'
py -3.13 -m venv .venv313
$RelayPython = (Resolve-Path '.\.venv313\Scripts\python.exe').Path
& $RelayPython -m pip install -e .
& $RelayPython -m relaylint --help
```

可选 MCP 依赖单独安装，避免 CLI 用户被迫安装宿主适配依赖：

```powershell
& $RelayPython -m pip install -e '.[mcp]'
```

Python 3.14 使用独立环境，不覆盖已有的 3.13 环境：

```powershell
py -3.14 -m venv .venv314
$RelayPython314 = (Resolve-Path '.\.venv314\Scripts\python.exe').Path
& $RelayPython314 -m pip install -e .
& $RelayPython314 -m relaylint --help
```

`py` 启动器若不存在，改用已经安装的 Python 可执行文件绝对路径创建环境。不要为了得到命令成功而自动更改系统 PATH、PowerShell 执行策略或宿主权限。安装依赖需要包源访问；断网时用事先生成并核验的 wheel 集合，不把下载失败记成源码功能失败。

### 5.2 离线演示与 stdio 启动

在上面的源码安装环境中运行离线演示：

```powershell
$RelayDemo = Join-Path (Get-Location) 'demo-workspace'
& $RelayPython -m relaylint demo --output $RelayDemo

```

MCP 服务的最终命令为：

```powershell
& $RelayPython -m relaylint serve --root $RelayDemo

```

服务启动后等待标准输入中的 MCP 请求是正常行为；正式接入时应由客户端启动该子进程，不需要在另一个终端预先常驻一份 stdio 服务。`--root` 位于子命令之后，并在服务启动时固定工作区。

在对应客户端已安装、权限与信任条件具备后，可使用以下文档支持的注册形式。以下是配置操作示例，本交付没有执行它们：

```powershell
claude mcp add --transport stdio relaylint -- $RelayPython -m relaylint serve --root $RelayDemo
codex mcp add relaylint -- $RelayPython -m relaylint serve --root $RelayDemo

```

Cursor 的项目配置示例（路径应替换成真实位置）：

```json
{
  "mcpServers": {
    "relaylint": {
      "type": "stdio",
      "command": "C:\\work\\RelayLint_Muse_Package\\repo\\.venv313\\Scripts\\python.exe",
      "args": [
        "-m", "relaylint", "serve",
        "--root", "C:\\work\\RelayLint_Muse_Package\\repo\\demo-workspace"
      ]
    }
  }
}

```

Hermes 使用 `mcp_servers` YAML 结构，不能直接粘贴 Cursor JSON。Codex 使用 TOML 或 CLI，Claude Code 使用自己的 MCP 管理入口。自动适配器先解析并保存原配置，再增加 RelayLint 条目，不覆盖其他服务。

### 5.3 接入参数的约定

最终启动命令以 `repo/README.md` 为准。所有宿主适配必须生成以下逻辑参数，并分别编码为各宿主自己的 JSON / TOML / YAML 格式：

| 参数 | 要求 |
| --- | --- |
| 可执行文件 | 虚拟环境中 Python 的绝对路径 |
| 参数 | 每项单独保存；禁止将命令与参数拼成一个未校验字符串 |
| 项目根 | 明确、绝对、固定；不能只依赖客户端偶然的当前目录 |
| 存储目录 | 在项目约定范围内，默认 `.relaylint/` |
| 环境编码 | 明确 UTF-8；不能依靠 shell 默认重定向编码 |
| 标准输出 | MCP 模式只写协议数据；日志写标准错误 |
| 配置变更 | 写入前解析现有配置并合并，保留其他服务；可恢复原文件 |

Windows 路径含空格、中文和反斜杠必须作为普通参数处理。JSON 需要正确转义反斜杠；TOML 和 YAML 使用其自身的字符串规则。不能给三个客户端共用一份看起来相近但字段不同的配置。

## 6. Windows 与 Python 的发布门槛

`requires-python >=3.11` 只表达包元数据范围，不能当作 Python 3.13 / 3.14 已实测的证据。标准库内核和可选 MCP SDK 必须分别测，因为第三方依赖可能有不同的运行条件。

| 环境组合 | CLI / 内核 | MCP stdio SDK 握手 | 真实宿主任务 | 当前结论 |
| --- | --- | --- | --- | --- |
| Windows + PowerShell 5.1 + Python 3.13 | 待测 | 待测 | 待测 | `NOT_RUN` |
| Windows + PowerShell 7 + Python 3.13 | 待测 | 待测 | 待测 | `NOT_RUN` |
| Windows + PowerShell 5.1 + Python 3.14 | 待测 | 待测 | 待测 | `NOT_RUN` |
| Windows + PowerShell 7 + Python 3.14 | 待测 | 待测 | 待测 | `NOT_RUN` |
| Linux / macOS 各版本 | 以实际交付测试报告记录 | 单独记录 | 单独记录 | 不由 Windows 设计推导 |

至少覆盖以下验收点，失败项必须变成可复现 issue：

- 安装、启动、退出及再次恢复；没有 PowerShell profile、没有 Bash 的环境也能运行。
- 源码与项目路径含空格、中文；文件名大小写、CRLF/LF 与 UTF-8 文本的摘要规则明确。
- 参数里含引号、反引号、美元符号时不会被当成 shell 代码执行。
- 工作区外路径、目录穿越、符号链接或 Windows junction 逃逸被明确拒绝；不因兼容性修复放宽权限。
- SQLite 事务、并发更新冲突、进程被关闭后恢复；不能只测正常退出。
- stdio 的 UTF-8 读写、较长 JSON 消息、多次请求、标准错误日志及 stdout 无污染。
- MCP 可选依赖在两种 Python 版本上可安装、可启动；若不能，CLI 路径仍能独立工作。
- 客户端工作目录变化后，任务与证据仍绑定原先指定的项目根。
- 同一源码包在所有环境使用相同 fixture，记录诊断及返回值差异。

这些是要执行的质量门槛，不代表已完成。构建系统后续应产出机器可读兼容性矩阵，并把未运行与失败分开。

## 7. 真实接入验收流程

每个宿主、每种表面单独执行；不以一个客户端的通过替代另一个。

1. 记录客户端版本、OS、shell、Python、MCP SDK、模型、配置摘要与代码提交。
2. 连接 stdio 服务，完成 initialize、列工具和一次只读检查。确认服务重启后不丢持久任务。
3. 用测试工作区创建任务、约束和绑定本地文件的证据；调用编译器得到 pack。
4. 在该客户端中确认 pack 进入可观察输入路径；检查返回是否被截断或改写。记录观测范围，不读取受保护内部状态。
5. 交给新会话或另一 agent，要求基于 pack 完成一个可自动验收的动作；记录是否保留约束。
6. 修改证据文件，再调用验证；必须出现具体过期诊断。重新采集证据后才允许在自有流程中继续。
7. 制造必选记录超预算，确认返回可解释失败，不静默丢弃必选约束。
8. 模拟服务器不可用、hook 异常和会话恢复；记录宿主究竟继续、停止还是重试。
9. 只有通过实测的 hooks 才标为可用；MCP-only 也可以是一条正式接入路径。
10. 输出验证记录与范围，更新矩阵。截图、终端日志和测试结果可以证明流程发生；它们不能单独证明所有任务的可靠性。

“测试通过”必须对应具体任务和版本。上下文减少比例只计算注明范围的字节或 token；真实费用没有供应商 usage 就保持未知。不得把压缩包大小当作整个客户端的 token 成本。

### 7.1 能力声明建议格式

以下是待实现的适配器声明结构示例，不表示现有内核已输出该结构：

```json
{
  "host": {
    "product": "unknown",
    "version": null,
    "surface": null
  },
  "documentation": {
    "checked_at": "2026-11-14",
    "mcp_stdio": "unknown",
    "lifecycle_hooks": "unknown"
  },
  "observed": {
    "cli_help": "not_run",
    "mcp_handshake": "not_run",
    "handoff_scenario": "not_run"
  },
  "context_access": {
    "scope": ["explicit_tool_arguments", "allowed_workspace_files"],
    "full_host_history": false,
    "hidden_reasoning": false
  },
  "enforcement": {
    "scope": "relaylint_controlled_operations_only",
    "host_fail_closed": "unknown"
  }
}
```

未来检测到能力时更新相应字段，保留证据链接和版本；不能用一个 `supported: true` 同时代表文档、实现与测试。

## 8. 对实施路线的约束

R0 完成本地 CLI、内核与标准 MCP 工具；不在这一阶段承诺五个宿主自动 hook。R1 至少选择两个可获得真实客户端的环境做任务交接、过期证据、超预算和异常恢复验证。优先 Claude Code 与 Codex，原因是本次文档能够明确配置与事件边界；这是执行优先级，不是性能结论。

Hermes 原生插件、Cursor cloud 特性与未知 Muse 环境各自成为独立后续工作项。只有真实证明额外接口能改善自动恢复或观测范围，才增加适配复杂度。现有 `ARCHITECTURE.md` 中“工具级 MCP、宿主自控压缩、未知环境不伪报”的范围与本次核验一致。

可以自动执行读取文档、解析配置、生成补丁、本地测试和验证报告。宿主账号登录、平台要求的信任、外部发布等前置条件若缺失，标记该步骤阻塞，继续其余工作，不采用绕过授权的方式实现“全自主”。

## 9. 官方来源与阅读范围

以下来源均在 2026-11-14 获取。阅读范围是本次实际阅读过的章节，不声称读完厂商全部文档。动态页面未固定到历史版本，实施时需重新核对。

| ID | 官方来源 | 本次实际阅读范围 |
| --- | --- | --- |
| C01 | [Claude Code — MCP](https://code.claude.com/docs/en/mcp) | local stdio、命令分隔、项目根环境、stdio 退出规则；其他部分按需检索 |
| C02 | [Claude Code — Hooks reference](https://code.claude.com/docs/en/hooks) | command/args、exec/shell、additionalContext、SessionStart、PreCompact、PostCompact；未全读巨量页面 |
| C03 | [Claude Code — CLI reference](https://code.claude.com/docs/en/cli-reference) | CLI commands 起始表、交互/print/恢复入口 |
| C04 | [OpenAI — Codex MCP](https://developers.openai.com/codex/mcp) | 当前跳转到 [官方 MCP 文档](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)；支持传输、CLI、TOML、stdio 与服务选项 |
| C05 | [OpenAI — Codex Hooks](https://developers.openai.com/codex/hooks) | 当前跳转到 [官方 Hooks 文档](https://learn.chatgpt.com/docs/hooks)；事件总表、发现/信任、MCP hooks、model request 与 compact 事件 |
| C06 | [Cursor — MCP](https://cursor.com/docs/mcp) | 传输/协议能力、stdio 配置、配置位置与变量 |
| C07 | [Cursor — Hooks](https://cursor.com/docs/hooks) | 分类、cloud 差异、sessionStart/sessionEnd/preCompact、afterAgentResponse/afterAgentThought |
| C08 | [Cursor — CLI overview](https://cursor.com/docs/cli/overview) | 已读正文全部；排除导航 |
| C09 | [Hermes — MCP](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp) | stdio/HTTP、基本配置字段、最小配置 |
| C10 | [Hermes — Plugin developer guide](https://hermes-agent.nousresearch.com/docs/developer-guide/plugins) | hook 总表、pre_llm_call 注入、context-engine、CLI 扩展；未全读全部插件指南 |
| C11 | [Hermes — CLI commands](https://hermes-agent.nousresearch.com/docs/reference/cli-commands) | 官方搜索返回的命令段落；并对照上游 mcp_config.py 命令段落，未全读该页 |

Muse 的身份尚未确认，因此未将任何同名厂商资料列为接入证据。

