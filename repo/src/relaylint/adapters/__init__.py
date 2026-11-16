"""Explicit handoff adapter package (R1-03+)."""
from .explicit import HandoffError, RequestBoundary, adopt, prepare, prepare_for_mcp, validate

__all__ = ["HandoffError", "RequestBoundary", "adopt", "prepare", "prepare_for_mcp", "validate"]
