"""Optional official-SDK stdio server; no implicit access to host history."""
from pathlib import Path
from .core import (check_task, compile_context, digest, load_task,
                   read_item, validate_candidate, visible, WorkspaceRoot)


def serve(root: Path):
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:
        raise ImportError("Install the optional relaylint[mcp] dependency to serve MCP") from exc
    root = WorkspaceRoot(root)
    app = FastMCP("RelayLint", instructions=(
        "Manage explicit local task contracts. No automatic host-context interception. "
        "Roles are caller-selected filters, not authentication. Hash match is not semantic proof."))

    @app.tool()
    def relaylint_check(contract_path: str, candidate: dict | None = None) -> dict:
        """Check a contract's schema, or validate a candidate against current evidence."""
        task = load_task(root, contract_path)
        if candidate is not None:
            return validate_candidate(task, root, candidate)
        return {"valid_structure": True, "task_id": task["task_id"], "revision": task["revision"],
                "item_count": len(check_task(task)), "evidence_check": "not performed"}

    @app.tool()
    def relaylint_compile(contract_path: str, role: str, budget_bytes: int) -> dict:
        """Compile exact UTF-8 context bytes; receipts and host prompts are outside the budget."""
        return compile_context(load_task(root, contract_path), root, role, budget_bytes)

    @app.tool()
    def relaylint_inspect(contract_path: str, role: str) -> dict:
        """List role-visible item metadata; never return private item names or text."""
        task = load_task(root, contract_path)
        # Use the same role grammar as the compiler and bounded reader.
        from .core import _identifier
        _identifier(role)
        return {"task_id": task["task_id"], "revision": task["revision"],
                "snapshot_sha256": digest(task),
                "items": [{"id": x["id"], "kind": x["kind"], "mandatory": x["mandatory"],
                           "has_evidence": "evidence" in x}
                          for x in task["items"] if visible(x, role)]}

    @app.tool()
    def relaylint_read(contract_path: str, role: str, item_id: str,
                       offset: int = 0, max_bytes: int = 4096) -> dict:
        """Read exact evidence bytes as base64 after role, path and full-file SHA checks."""
        return read_item(load_task(root, contract_path), root, role, item_id, offset, max_bytes)

    try:
        app.run(transport="stdio")
    finally:
        root.close()

