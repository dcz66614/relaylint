# RelayLint

RelayLint 检查一个 agent 交给下一个 agent 的任务包。它把明确约束和文件证据放在一起，指出证据已变化、任务包被改动或必需上下文放不下的情况。

当前是 R0 参考实现：本地 Python 库、CLI、SQLite 快照日志，以及可选的 MCP stdio 服务。核心功能不调用模型。

[English](README.md) · [API 与数据约定](docs/API.md) · [独立审阅](docs/INDEPENDENT_REVIEW.md)

## 两分钟离线演示

已安装 Python 后，在本仓库目录中运行下面的源码命令。PowerShell 与普通终端都可采用这一写法：

```text
python -c "import sys; sys.path.insert(0, 'src'); from relaylint.__main__ import main; raise SystemExit(main(['demo', '--output', 'demo-output']))"
```

不需要模型密钥、Docker、安装 RelayLint 包或网络访问。命令会向 `demo-output/` 写入合成夹具；如果该目录已有自己的资料，请换一个新输出目录。

演示先生成正常任务包，然后拒绝篡改包、拒绝过小预算，再修改证据文件验证旧包失效，最后恢复夹具。当前交付版的关键输出：

```json
{
  "checks": {
    "valid_pack": true,
    "tamper_rejected": true,
    "undersized_budget_rejected": true,
    "stale_evidence_rejected": true
  },
  "context_bytes": 838,
  "budget_bytes": 1400,
  "budget_scope": "context_utf8_bytes_only"
}
```

查看 `demo-output/task.json`、`pack.json` 与 `demo-result.json`，可以看到输入和结果。夹具里的“测试通过”文字是合成数据；演示没有运行应用测试，也没有测量模型效果。“两分钟”表示这段简短操作流程，不是对全新电脑安装耗时的保证。

## 从本地源码安装

包元数据允许 Python 3.11 及以上。本次实际验证的是 **Linux + Python 3.12.14**。Windows PowerShell 5.1/7、Python 3.13/3.14 是待验证目标。

创建虚拟环境：

```text
python -m venv .venv
```

**Windows PowerShell** 无需激活环境，直接调用可执行文件：

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m relaylint demo --output demo-installed
```

**Linux / macOS 的命令形式**：

```text
./.venv/bin/python -m pip install -e .
./.venv/bin/python -m relaylint demo --output demo-installed
```

这些命令安装当前目录，不依赖已经发布的同名公共软件包。核心没有运行时第三方依赖，但 pip 安装时可能下载构建依赖；开头的源码演示不需要这一步。

下文的 `python` 指该虚拟环境的解释器。未激活环境时，继续使用对应可执行文件的完整路径。测试其他 Python 版本时请分别建立环境，不把元数据允许范围当作已实测支持范围。

## 操作一个任务

```text
python -m relaylint check --root demo-output --task task.json
python -m relaylint compile --root demo-output --task task.json --role builder --budget-bytes 1400 --out demo-output/pack-custom.json
python -m relaylint validate --root demo-output --task task.json --candidate pack-custom.json
```

- `check` 只校验任务结构，不检查证据文件是否存在或哈希是否匹配。
- `compile` 保留目标、约束、当前角色的必需条目及依赖闭包，再装入能放下的可选条目。必需证据过期会失败；可选证据过期会被略去并说明原因。
- `validate` 使用传入任务、当前证据，以及候选包自带的 role 和 budget，重建预期包并比较。调用者必须另外检查角色与预算是否符合自己的要求。
- `--task`、`--candidate` 相对 `--root`；`--out` 相对进程当前目录，或使用显式绝对输出路径。
- 字节预算仅覆盖 `context` 字符串的 UTF-8 字节，不包括 receipt、完整包、MCP 协议、宿主提示词或模型 token。

显式提交快照：

```text
python -m relaylint commit --root demo-output --task task.json --db demo-output/committed.sqlite --expected-revision 0 --idempotency-key first-snapshot
```

这会把 revision 1 存入另一份数据库。同一幂等键重试相同请求会返回同一回执；旧 revision 写入或同键不同内容会失败。

编译与候选验证不会自动比较任务文件和数据库最新状态。使用账本的应用需要先取得当前快照，再落实采用前的版本检查。账本本身不提供身份认证或外部操作恰好执行一次的保证。

## 可选 MCP 服务

使用同一个解释器安装本地 extra：

```text
python -m pip install -e ".[mcp]"
```

它锁定官方 Python MCP SDK `mcp==1.29.0`。服务启动命令：

```text
python -m relaylint serve --root /absolute/path/to/workspace
```

Windows 可将 root 换成明确的本地目录，例如 `C:\work\project`。stdio 客户端应自行启动这个子进程；手动启动后持续等待标准输入是正常行为。配置中使用 Python 可执行文件绝对路径和独立参数数组，不把整条 shell 命令塞进 executable 字段。

实际暴露四个工具：

| 工具 | 参数 | 行为 |
| --- | --- | --- |
| `relaylint_check` | `contract_path`，可选 `candidate` 对象 | 无 candidate 时仅检查结构；有 candidate 时校验完整候选包 |
| `relaylint_compile` | `contract_path`、`role`、`budget_bytes` | 编译按角色过滤的上下文包 |
| `relaylint_inspect` | `contract_path`、`role` | 返回可见条目的元数据 |
| `relaylint_read` | `contract_path`、`role`、`item_id`，可选 `offset=0`、`max_bytes=4096` | 检查完整证据文件哈希，再以 base64 返回精确字节片段 |

服务根目录在启动时选择，工具参数不能切换根目录。当前 MCP 不提供账本写入工具，不自动调用模型，不拦截其他工具、不接管宿主上下文，也不会自动获取完整聊天记录。

客户端能力证据与配置示例见交付包的[兼容性规范](../specs/COMPATIBILITY.md)。真实 SDK 协议往返已经通过；Claude Code、Codex、Cursor、Hermes 和用户所称 Muse 的实际任务接入均未运行。

## 如何理解“检查通过”

- 文件哈希一致表示字节符合预期，不证明一句话真实，也不证明测试实际运行过。
- role 是调用者选择的过滤条件，不是 ACL、身份认证或租户隔离。
- 候选验证面向本实现的确定性任务包，不是任意自然语言摘要的语义审计。
- 旧但自洽的任务不会自动与 SQLite 最新快照比较。
- 快照哈希覆盖整个任务，包括被过滤记录；不能承诺私有状态变化完全不可观察。
- 输入记录的正文会按原样导出；当前没有自动秘密脱敏。
- 证据可以是二进制。读取返回 base64 字节，不再把无效 UTF-8 或半个汉字静默替换成其他字符。

POSIX 的 CLI check/compile/validate/commit 命令与 MCP 服务在操作生命周期内绑定目录 fd，并拒绝根路径或证据路径中的 symlink。服务重启会重新绑定选定目录；这还不是持久的工作区身份。库调用方可使用 `WorkspaceRoot`，让多个操作共享同一次绑定。demo 单独写入合成夹具，不是对已有项目执行的目录隔离操作。

Windows fallback **不能作为抵御恶意并发路径替换的安全边界**。本次没有实测 Windows 或 macOS；当前按本地可信宿主范围使用。

## 验证状态

安装源码后运行：

```text
python -m unittest discover -s tests -v
```

没有 MCP 可选依赖时，SDK 协议测试会跳过。交付包的[验证报告](../verification/report.json)记录了安装该依赖后的 **29 通过、0 失败、0 跳过**，以及 CLI、wheel 构建与安装检查。[独立审阅](docs/INDEPENDENT_REVIEW.md)保留了六组补充场景、三个发现及修复复验。

| 范围 | 当前结果 |
| --- | --- |
| Linux / Python 3.12.14 核心与 CLI | 通过 |
| MCP SDK 1.29.0 stdio 初始化、列工具、实际调用 | 通过 |
| 五个目标宿主中的真实交接任务 | 未运行 |
| Windows / macOS / Python 3.13 / Python 3.14 | 未运行 |
| 托管 CI | 未运行 |
| 模型任务质量、token 节省与 API 账单 | 未测量 |

日志保留了来自 `pydantic_settings`、涉及 FastMCP `lifespan` 注解的上游警告；它没有阻止本次协议调用通过。

## 研究起点

项目参考 NVIDIA 的 [You don't need long context](https://research.nvidia.com/labs/lpr/lfi/)，并对照现有记忆与交接工具。本实现没有复现该论文实验，也不继承其性能数字。详细推理见交付包中的[研究综合](../research/RESEARCH_SYNTHESIS.md)与来源台账。

版本 0.1.0。许可证：[MIT](LICENSE)。

