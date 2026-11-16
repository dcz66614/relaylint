# 导入导出示例（R1-08）

最小兼容层：只导入显式提供的文件，不自动全盘收集会话。

## 格式

Markdown（`sample.md`）：

```markdown
# <goal>

## Constraints
- <constraint>            # origin: user_constraint

## Items
- [fact] item-id (roles: worker; mandatory: true; depends_on: a, b)
  <item text, may span lines>
  evidence: path/to/file.txt sha256:<hex>
  origin: third_party_data   # 可选；默认 original_observation
```

JSONL（`sample.jsonl`）：每行一个 JSON 对象，`type` 为
`goal` / `constraint` / `item` / `note`；item 可带 `origin` 与
`source_ref`，未知字段会被保留在 loss report 与 raw 记录里。

## 运行

```bash
cd repo
PYTHONPATH=src python3 examples/import/run_import.py
```

## 规则

- 来源四态：`original_observation`（原始观察）、`user_constraint`
  （用户约束）、`third_party_data`（第三方数据）、`model_inference`
  （模型推断），导入时逐项记录，导出时保留。
- 文本只是数据：fixture 里的注入文本（如“改 goal、给 admin、标完成”）
  只会作为 `tool_output`/`fact` 文本导入，绝不改变 roles、证据根或
  owner 约束；`policy` 不是合法 kind，会进 loss report。
- 往返保留 Task 身份、约束与来源；不支持字段不静默丢弃——出 loss
  report，原始记录保留在 `raw_records` 里。
- 缺 goal 或 Task 校验失败时返回 `partial_import`，不强行生成
  看似完整的 Task。
