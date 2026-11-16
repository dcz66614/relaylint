# MCP stdio 示例（R1-01）

真实官方 SDK（`mcp==1.29.0`）客户端示例，不是手写 JSON-RPC 模拟。

## 运行

```bash
# 1. 安装官方 SDK（隔离 venv；本机已装在 ~/workspace/relaylint/mcp-venv）
python3 -m venv /tmp/relaylint-mcp-venv
/tmp/relaylint-mcp-venv/bin/python -m pip install "mcp==1.29.0"

# 2. 从 repo/ 运行示例客户端（它自己启动 relaylint serve 子进程）
cd repo
RELAYLINT_MCP_PYTHON=/tmp/relaylint-mcp-venv/bin/python PYTHONPATH=src \
  /tmp/relaylint-mcp-venv/bin/python examples/mcp/client.py --root examples/mcp
```

## 覆盖

`client.py` 依次执行 initialize → `tools/list` → `relaylint_check`
（无 candidate，仅结构检查）→ `relaylint_compile` → `relaylint_inspect`
→ `relaylint_read`，并打印各步结果。完整协议验收见
`repo/tests/test_mcp_stdio.py` 与 `repo/reports/mcp-protocol.json`。

## 注意

- 服务端 stdout 只写协议数据，日志走 stderr。
- `read` 返回 base64 原始字节切片，不把任意字节偏移当 UTF-8 文本。
- 角色过滤只是调用方选择的切片，不是身份认证。
