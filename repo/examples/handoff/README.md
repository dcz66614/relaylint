# 显式交接示例（R1-03）

`run_handoff.py` 演示 `prepare → validate → adopt`：

```bash
cd repo
PYTHONPATH=src python3 examples/handoff/run_handoff.py
```

输出 4 步 JSON：prepare（rev1）→ adopt 成功 → 旧包在 head 已变为
rev2 后被拒绝（`stale_revision`，旧 context 原样保留）→ 按新 head
重新 prepare 后 adopt 成功。

关键规则（见 `repo/src/relaylint/adapters/explicit.py`）：

- prepare 只从可信 Store head 或 owner 提供的 Task 编译，不把候选
  指定的旧 Task 文件当 head。
- adopt 前重查最新 revision 与证据，并逐项比较可信宿主在请求边界
  保存的 `expected_role` / `expected_budget_bytes`。
- R0 `validate_candidate` 能通过的另一 role/budget 合法包，适配器
  仍拒绝。
- 任何失败都不覆盖调用方旧 context/task；不能原子采纳时只返回
  `prepared_only` 语义，不承诺跨宿主事务。
- MCP 客户端只能拿到包（`prepare_for_mcp`），采纳必须由宿主在
  自己的边界完成。

完整验收见 `repo/tests/test_explicit_handoff.py`（含两个独立进程
重现的 race fixture）。
