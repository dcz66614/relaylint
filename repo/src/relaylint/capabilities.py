"""Host capability profiles and mode selection (R1-02).

A profile keeps DOCUMENTED capability (what official docs say, with source
and check date) strictly separate from OBSERVED capability (what this
project actually ran). Mode selection uses OBSERVED state only:

* ``automatic`` -- only when every capability the mode needs is
  observed ``supported`` with live evidence. No host reaches this in R1.
* ``explicit`` -- MCP/CLI prepare/check/commit driven by an explicit call.
  This is the only live mode any host gets until a real host run exists.
* ``unsupported`` -- neither MCP nor CLI is available even on paper.

A profile that claims ``automatic`` without observed evidence is rejected
by the loader. Nothing here probes a user account or host private files.
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

CAPABILITIES = (
    "mcp_stdio",
    "cli",
    "lifecycle_hooks",
    "context_inject",
    "context_replace",
    "usage_observable",
    "opaque_compaction",
    "enforce_gate",
)
STATES = ("supported", "unsupported", "unverified")
HOSTS = ("claude-code", "codex", "cursor", "muse", "hermes")

# Capabilities an automatic prepare/check/commit loop would need, observed
# live -- not merely documented -- before it may be switched on.
AUTOMATIC_REQUIRES = ("mcp_stdio", "lifecycle_hooks", "context_replace")


class CapabilityError(ValueError):
    pass


def _cap_entry(host_id: str, name: str, entry) -> dict:
    if not isinstance(entry, dict):
        raise CapabilityError(f"{host_id}.{name}: capability entry must be an object")
    state = entry.get("state")
    if state not in STATES:
        raise CapabilityError(f"{host_id}.{name}: state must be one of {STATES}")
    return {"state": state, "source": entry.get("source"),
            "note": entry.get("note", "")}


def load_profile(path: Path) -> dict:
    """Load and validate one host profile JSON file."""
    try:
        profile = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise CapabilityError(f"cannot load profile {path}: {exc}") from exc
    if not isinstance(profile, dict):
        raise CapabilityError(f"{path}: profile must be an object")
    host_id = profile.get("host")
    if host_id not in HOSTS and host_id is not None:
        raise CapabilityError(f"{path}: unknown host {host_id!r}")
    for section in ("documentation", "observed"):
        entries = profile.get(section)
        if not isinstance(entries, dict):
            raise CapabilityError(f"{host_id}: missing {section} section")
        for name in CAPABILITIES:
            if name not in entries:
                raise CapabilityError(f"{host_id}: {section} missing {name}")
            entries[name] = _cap_entry(host_id, name, entries[name])
    declared = profile.get("mode")
    selected = select_mode(profile)
    if declared is not None and declared != selected["mode"]:
        raise CapabilityError(
            f"{host_id}: declared mode {declared!r} != selected mode "
            f"{selected['mode']!r} ({selected['reason']})")
    if selected["mode"] == "automatic":
        # Defence in depth: automatic must rest on observed evidence.
        for name in AUTOMATIC_REQUIRES:
            if profile["observed"][name]["state"] != "supported":
                raise CapabilityError(
                    f"{host_id}: automatic mode without observed {name}=supported")
    profile["mode"] = selected["mode"]
    profile["mode_reason"] = selected["reason"]
    return profile


def select_mode(profile: dict | None) -> dict:
    """Decide the handoff mode for a profile (observed state only)."""
    if profile is None:
        return {"mode": "explicit",
                "reason": "no capability profile: explicit MCP/CLI only",
                "enabled": [], "disabled": list(CAPABILITIES)}
    observed = profile.get("observed", {})
    doc = profile.get("documentation", {})

    def state(section, name):
        entry = section.get(name) or {}
        return entry.get("state")

    if all(state(observed, name) == "supported" for name in AUTOMATIC_REQUIRES):
        return {"mode": "automatic",
                "reason": "mcp_stdio, lifecycle_hooks and context_replace all "
                          "observed supported with live evidence",
                "enabled": list(AUTOMATIC_REQUIRES), "disabled": []}
    mcp = state(observed, "mcp_stdio")
    cli = state(observed, "cli")
    doc_mcp = state(doc, "mcp_stdio")
    doc_cli = state(doc, "cli")
    if (mcp == "unsupported" and cli == "unsupported") or (
            mcp != "supported" and cli != "supported"
            and doc_mcp == "unsupported" and doc_cli == "unsupported"):
        return {"mode": "unsupported",
                "reason": "neither MCP nor CLI is available for this host",
                "enabled": [], "disabled": list(CAPABILITIES)}
    reasons = []
    if state(observed, "lifecycle_hooks") != "supported":
        reasons.append("lifecycle_hooks not observed supported (no automatic hooks)")
    if state(observed, "context_replace") != "supported":
        reasons.append("context_replace not observed supported")
    return {"mode": "explicit",
            "reason": "explicit MCP/CLI handoff only; " + "; ".join(reasons),
            "enabled": ["mcp_stdio", "cli"],
            "disabled": ["lifecycle_hooks", "context_replace", "enforce_gate"]}


def load_all(hosts_dir: Path) -> dict[str, dict]:
    profiles = {}
    for host_id in HOSTS:
        path = hosts_dir / f"{host_id}.json"
        if not path.exists():
            raise CapabilityError(f"missing profile: {path}")
        profiles[host_id] = load_profile(path)
    return profiles


def build_report(hosts_dir: Path) -> dict:
    profiles = load_all(hosts_dir)
    return {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
        "task": "R1-02",
        "rule": ("Mode selection uses OBSERVED state only; documentation state "
                 "never enables automatic mode. No host is automatic in R1."),
        "hosts": {
            host_id: {
                "mode": p["mode"],
                "mode_reason": p["mode_reason"],
                "documentation": {k: v["state"] for k, v in p["documentation"].items()},
                "observed": {k: v["state"] for k, v in p["observed"].items()},
                "observed_version": (p.get("version_binding") or {}).get("observed_version"),
                "doc_checked_at": (p.get("version_binding") or {}).get("doc_checked_at"),
            }
            for host_id, p in profiles.items()
        },
        "counts": {
            "automatic": sum(1 for p in profiles.values() if p["mode"] == "automatic"),
            "explicit": sum(1 for p in profiles.values() if p["mode"] == "explicit"),
            "unsupported": sum(1 for p in profiles.values() if p["mode"] == "unsupported"),
        },
    }


def main(argv=None) -> int:
    # Windows console default encoding is cp1252: reconfigure stdout to
    # UTF-8 so non-ASCII report content prints instead of raising
    # UnicodeEncodeError (CI run #6, Windows).
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(prog="relaylint-capabilities")
    parser.add_argument("--hosts", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    report = build_report(Path(args.hosts))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
