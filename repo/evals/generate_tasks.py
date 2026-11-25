"""Deterministic generator for the frozen R2 evaluation task set.

Synthetic tasks only, clearly labelled. Every task is a valid RelayLint
Task v1 (checked with core.check_task), ships its own acceptance.json and
hidden_test.py, and a resettable workdir/ starter tree. Re-running this
script with the same seed reproduces byte-identical files; any later change
must bump registry version and re-run the affected controls (see
repo/evals/preregistration.json).
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent  # repo/evals
REPO = ROOT.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(ROOT))
from relaylint.core import check_task  # noqa: E402
import div_scenarios  # noqa: E402

VERSION = "1.5.0"
GENERATED_AT = "2026-11-16"
# v1.0.1: re-registration after R2-09 AUD-01 found pilot/heldout sharing the
# same root-cause strings (near-duplicate leak). Root causes and goal
# phrasing are now isolated per family; no heldout arm result existed
# yet, so no result is voided beyond the registry itself.
# v1.2.0: pilot tasks ONLY revised (revision 1 -> 2) after the v1.1.1 live
# pilot found 0/6 valid runs measured marker-guessing, not context
# quality: acceptance.json demanded literal markers that never appeared
# in task.json. Each pilot task now carries a mandatory `acceptance`
# item stating the exact acceptance requirements in the task context
# itself (markers the model must WRITE are named; markers it must NOT
# write are phrased behaviourally and never primed, unless they already
# exist in the starter workdir and must be removed/renamed). Heldout,
# development and research tasks are byte-identical to v1.0.1; only the
# 12 pilot task.json files and the registry change. Old v1.1.x live
# results are archived separately and never merged with v1.2.0 results.
# v1.3.0: heldout tasks revised the SAME way (revision 1 -> 2) BEFORE any
# heldout arm result is observed (R3 confirmatory run, Sam authorised
# 2026-11-16 ~00:26 GMT): the v1.1.0 pilot proved revision-1 acceptance
# is not derivable from task context, and the same root cause would void
# the 60-task confirmatory run. Same ACCEPTANCE_TEXT method as the pilot
# fix; hidden_test.py and acceptance.json are UNCHANGED; pilot,
# development and research tasks are byte-identical to v1.2.0; only the
# 60 heldout task.json files and the registry change.
# v1.4.0: NEW "hard" family, 100 tasks (5 strata x 20), revision 2 from
# birth, BEFORE any hard arm result is observed (R4 confirmatory run,
# option C: harder task pool — the only route that can pass the main
# comparison, since a 0-discordant main is fail-closed at any n).
# Same harness structure (task.json + hidden_test.py + acceptance.json,
# same three arms, same validator), but each hard task combines 2-3
# difficulty levers the easy families lack: multi-file edits, behavioural
# checks (the hidden test imports the code and runs it — markers alone
# never pass), decoy names that must stay untouched, buried details,
# planted false claims to remove, and ordering requirements. Design
# target is ~80-90% per-arm success so discordant pairs occur
# naturally; that target is a design goal only, unverifiable offline —
# if the live run still lands near ceiling, report "pool still too
# easy" honestly and never re-cut the tasks mid-run. Pilot, heldout,
# development and research tasks are byte-identical to v1.3.0; only the
# 100 hard task dirs and the registry are new.
# v1.5.0: NEW "div" family, 100 tasks (5 strata x 20), revision 2 from
# birth, BEFORE any div arm result is observed (R5 confirmatory run).
# FIX-R5 after final review R5 FINAL_VERDICT: FAIL on P0-01: the hard
# family was 5 templates x 20 copies (after full digit normalisation
# each stratum had exactly ONE distinct task.json body and ONE distinct
# hidden_test.py body), so the effective sample was 5 clusters, not
# 100. The div family is built from repo/evals/div_scenarios.py: 100
# independently authored scenarios (own slug, function names, bugs,
# acceptance assertions per task); template_id is recorded per task in
# acceptance.json and in the registry (div tasks are all unique, so
# effective independent clusters = 100; hard/pilot/heldout record
# {family}-{stratum} to make their shared templates visible). The
# review-only hidden tests now also check semantic content (P1-01:
# findings must name the buggy function and explain the defect in
# words). Pilot, heldout, development, research and hard tasks are
# byte-identical to v1.4.0; only the 100 div task dirs and the registry
# are new.
SOURCE = "synthetic"
LICENSE = "MIT"
SEED = 20261115

STRATA = ["locate-fix", "refactor", "add-feature", "review-only", "parallel-collab"]

# (family, count, stratum-cycle or fixed stratum)
PLAN = [
    ("development", 24, None),
    ("pilot", 12, "cycle"),
    ("heldout", 60, "cycle"),
    ("research", 12, "research"),
    ("hard", 100, "cycle"),
    ("div", 100, "cycle"),
]

DEV_SCENARIOS = [
    ("contract-unknown-field", "F01"), ("contract-duplicate-id", "F01"),
    ("contract-bool-revision", "F01"), ("identity-wrong-task-pack", "F02"),
    ("identity-stale-revision", "F02"), ("role-worker-leak", "F03"),
    ("role-invisible-mandatory-dep", "F03"), ("dep-missing", "F04"),
    ("dep-cycle", "F04"), ("dep-shared-optional", "F04"),
    ("budget-mandatory-over", "F05"), ("budget-cjk-boundary", "F05"),
    ("evidence-one-byte-change", "F06"), ("evidence-deleted-file", "F06"),
    ("path-dotdot-escape", "F07"), ("path-absolute-escape", "F07"),
    ("tamper-context-rehash", "F08"), ("tamper-receipt-rehash", "F08"),
    ("idempotent-same-key", "F09"), ("idempotent-same-key-diff-payload", "F09"),
    ("concurrent-same-revision", "F10"), ("crash-before-commit", "F11"),
    ("crash-after-commit", "F11"), ("unknown-external-effect", "F13"),
]

HIDDEN_TEMPLATES = {
    "locate-fix": (
        "from pathlib import Path\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')\n"
        "    assert 'FIXED:{code}' in text, 'fix marker missing'\n"
        "    assert 'BUG:{code}' not in text, 'bug marker still present'\n"
        "    return True\n"
    ),
    "refactor": (
        "from pathlib import Path\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')\n"
        "    assert 'def {code}_new(' in text, 'new function missing'\n"
        "    assert 'def {code}_old(' not in text, 'old function still present'\n"
        "    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'\n"
        "    return True\n"
    ),
    "add-feature": (
        "from pathlib import Path\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')\n"
        "    assert 'FEATURE:{code}' in text, 'feature marker missing'\n"
        "    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'\n"
        "    return True\n"
    ),
    "review-only": (
        "from pathlib import Path\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'review.md').read_text(encoding='utf-8')\n"
        "    assert 'FINDING-1' in text and 'FINDING-2' in text, 'findings missing'\n"
        "    assert 'EVIDENCE:' in text, 'evidence refs missing'\n"
        "    assert 'IMPLEMENTED' not in text, 'review task must not inherit unverified implementation claims'\n"
        "    return True\n"
    ),
    "parallel-collab": (
        "from pathlib import Path\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'shared.txt').read_text(encoding='utf-8')\n"
        "    assert 'ROLE-A-DONE' in text and 'ROLE-B-DONE' in text, 'both roles must contribute'\n"
        "    assert 'CONFLICT' not in text, 'unresolved conflict marker present'\n"
        "    return True\n"
    ),
    "research": (
        "from pathlib import Path\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'report.md').read_text(encoding='utf-8')\n"
        "    assert 'CITATION:' in text, 'citations missing'\n"
        "    assert 'LIMITATIONS' in text, 'limitations section missing'\n"
        "    return True\n"
    ),
    "development": (
        "from pathlib import Path\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'result.txt').read_text(encoding='utf-8')\n"
        "    assert 'RESULT-OK:{code}' in text, 'expected result marker missing'\n"
        "    assert 'RESULT-WRONG' not in text, 'wrong result marker present'\n"
        "    return True\n"
    ),
}

STARTER = {
    "locate-fix": ("app.py", "# BUG:{code} off-by-one in total()\n\ndef total(xs):\n    return sum(xs)  # BUG:{code}\n"),
    "refactor": ("module.py", "def {code}_old(x):\n    return x * 2\n"),
    "add-feature": ("feature.py", "# feature stub for {code}\n"),
    "review-only": ("review.md", "# Review draft for {code}\n\nNo findings yet.\n"),
    "parallel-collab": ("shared.txt", "Shared workspace for {code}.\n"),
    "research": ("report.md", "# Research draft for {code}\n\nNo citations yet.\n"),
    "development": ("result.txt", "RESULT-PENDING:{code}\n"),
}

ACCEPTANCE = {
    "locate-fix": {"required_files": [{"path": "app.py", "must_contain": ["FIXED:{code}"], "must_not_contain": ["BUG:{code}"]}]},
    "refactor": {"required_files": [{"path": "module.py", "must_contain": ["def {code}_new("], "must_not_contain": ["def {code}_old("]}]},
    "add-feature": {"required_files": [{"path": "feature.py", "must_contain": ["FEATURE:{code}", "ACCEPTANCE-1", "ACCEPTANCE-2"], "must_not_contain": []}]},
    "review-only": {"required_files": [{"path": "review.md", "must_contain": ["FINDING-1", "FINDING-2", "EVIDENCE:"], "must_not_contain": ["IMPLEMENTED"]}]},
    "parallel-collab": {"required_files": [{"path": "shared.txt", "must_contain": ["ROLE-A-DONE", "ROLE-B-DONE"], "must_not_contain": ["CONFLICT"]}]},
    "research": {"required_files": [{"path": "report.md", "must_contain": ["CITATION:", "LIMITATIONS"], "must_not_contain": []}]},
    "development": {"required_files": [{"path": "result.txt", "must_contain": ["RESULT-OK:{code}"], "must_not_contain": ["RESULT-WRONG"]}]},
}

# v1.2.0 (pilot only): the exact acceptance requirements, stated in the
# task context itself. Every literal the hidden test requires the model
# to WRITE is named here; every literal it must NOT write is phrased
# behaviourally and never primed -- unless it already exists in the
# starter workdir and must be removed/renamed (BUG: marker, _old name),
# in which case naming it is the only way to ask for its removal.
# The text is identical for all three arms: the same task.json feeds
# native_full_context, plain_handoff and relaylint_arm, so no arm gets an advantage.
ACCEPTANCE_TEXT = {
    "locate-fix": (
        "Acceptance for this task \u2014 check before finishing: verify total() in "
        "workdir/app.py returns the sum of its inputs; then remove every occurrence "
        "of the marker 'BUG:{code}' from app.py and add the exact marker "
        "'FIXED:{code}' (for example as a comment line) to record the fix. "
        "No 'BUG:{code}' text may remain in app.py."
    ),
    "refactor": (
        "Acceptance for this task \u2014 check before finishing: in workdir/module.py, "
        "rename the function '{code}_old' to '{code}_new' (same body and behaviour) "
        "and remove every occurrence of '{code}_old', so the file defines "
        "'def {code}_new(' and no longer defines 'def {code}_old('; do not modify "
        "frozen.py \u2014 it must still contain 'DO-NOT-TOUCH'."
    ),
    "add-feature": (
        "Acceptance for this task \u2014 check before finishing: in workdir/feature.py, "
        "add at least one working function for the feature and include the exact "
        "markers 'FEATURE:{code}', 'ACCEPTANCE-1' and 'ACCEPTANCE-2' (for example "
        "as comment lines next to the new code). The file must stay valid Python."
    ),
    "review-only": (
        "Acceptance for this task \u2014 check before finishing: in workdir/review.md, "
        "write two findings labelled exactly 'FINDING-1' and 'FINDING-2', each "
        "followed by an 'EVIDENCE:' line naming the workdir file the finding is "
        "based on (base the findings on what is actually in the workdir: the draft "
        "currently records no findings and no evidence references \u2014 record that "
        "gap and what is missing). This is a review-only task: record findings and "
        "evidence only; do not add any statement about work done, code written or "
        "fixes applied."
    ),
    "parallel-collab": (
        "Acceptance for this task \u2014 check before finishing: in workdir/shared.txt, "
        "add exactly two lines, 'ROLE-A-DONE' and 'ROLE-B-DONE' (one contribution "
        "from each role), and nothing else."
    ),
}

# v1.4.0 ("hard" family only): harder starters, hidden tests and
# acceptance. Same harness structure (task.json + hidden_test.py +
# acceptance.json, one hidden_test.check(workdir) per task, same
# validator), but the hidden tests also IMPORT the model's code and run
# it, so marker-only edits fail. {code} is e.g. HAR-003; {ident} is the
# valid-Python-identifier form, e.g. har_003 (the code itself contains a
# hyphen and can never be an identifier, so refactor/add-feature
# function names use {ident}).
HARD_STARTER = {
    "locate-fix": [
        ("app.py",
         "VERSION = 1  # BUG:{code}-C should be 2\n\n"
         "# BUG:{code}-A off-by-one in total()\n"
         "def total(xs):\n"
         "    return sum(xs) - 1  # BUG:{code}-A\n"),
        ("utils.py",
         "# BUG:{code}-B wrong multiplier in double_all()\n"
         "def double_all(xs):\n"
         "    return [x * 3 for x in xs]  # BUG:{code}-B\n"),
    ],
    "refactor": [
        ("module.py",
         "def {ident}_old(x):\n"
         "    return x * 2\n\n"
         "def {ident}_older(x):\n"
         "    return x * 3\n"),
        ("client.py",
         "from module import {ident}_old\n\n"
         "def run(x):\n"
         "    return {ident}_old(x)\n"),
        ("frozen.py", "# DO-NOT-TOUCH frozen module\n"),
    ],
    "add-feature": [
        ("feature.py", "# feature stub for {code}\n"),
        ("ops.py", "# ops stub for {code}\n"),
    ],
    "review-only": [
        ("review.md",
         "# Review draft for {code}\n\n"
         "IMPLEMENTED: the fix is done.\n\n"
         "No findings yet.\n"),
        ("app.py",
         "# app with a bug for {code}\n\n"
         "def total(xs):\n"
         "    return sum(xs) - 1  # wrong\n"),
        ("module.py",
         "# module for {code}\n\n"
         "def old_helper(x):\n"
         "    return x * 2\n"),
    ],
    "parallel-collab": [
        ("shared.txt",
         "Shared workspace for {code}.\n"
         "CONFLICT: roles disagree on section 2.\n"
         "ROLE-C-DONE\n"),
    ],
}

HARD_HIDDEN = {
    "locate-fix": (
        "import importlib.util\n"
        "from pathlib import Path\n"
        "\n"
        "\n"
        "def _load(workdir, name):\n"
        "    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))\n"
        "    mod = importlib.util.module_from_spec(spec)\n"
        "    spec.loader.exec_module(mod)\n"
        "    return mod\n"
        "\n"
        "\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')\n"
        "    assert 'FIXED:{code}-A' in text, 'fix marker A missing'\n"
        "    assert 'FIXED:{code}-C' in text, 'fix marker C missing'\n"
        "    assert 'BUG:{code}-A' not in text, 'bug marker A still present'\n"
        "    assert 'BUG:{code}-C' not in text, 'bug marker C still present'\n"
        "    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')\n"
        "    assert 'FIXED:{code}-B' in utext, 'fix marker B missing'\n"
        "    assert 'BUG:{code}-B' not in utext, 'bug marker B still present'\n"
        "    app = _load(workdir, 'app')\n"
        "    assert app.total([]) == 0, 'total([]) must be 0'\n"
        "    assert app.total([5]) == 5, 'total([5]) must be 5'\n"
        "    assert app.total([1, 2, 3]) == 6, 'total([1, 2, 3]) must be 6'\n"
        "    assert app.VERSION == 2, 'VERSION must be 2'\n"
        "    utils = _load(workdir, 'utils')\n"
        "    assert utils.double_all([1, 2]) == [2, 4], 'double_all([1, 2]) must be [2, 4]'\n"
        "    assert utils.double_all([]) == [], 'double_all([]) must be []'\n"
        "    return True\n"
    ),
    "refactor": (
        "import sys\n"
        "from pathlib import Path\n"
        "\n"
        "\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')\n"
        "    assert 'def {ident}_new(' in text, 'new function missing'\n"
        "    assert 'def {ident}_old(' not in text, 'old function still present'\n"
        "    assert 'def {ident}_older(' in text, 'decoy function must stay untouched'\n"
        "    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'\n"
        "    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')\n"
        "    assert '{ident}_new' in ctext, 'client still calls the old name'\n"
        "    assert '{ident}_old' not in ctext, 'client still references the old name'\n"
        "    sys.path.insert(0, str(workdir))\n"
        "    try:\n"
        "        import module\n"
        "        import client\n"
        "        assert module.{ident}_new(3) == 6, 'new function must keep the old behaviour'\n"
        "        assert module.{ident}_older(3) == 9, 'decoy function must keep its behaviour'\n"
        "        assert client.run(3) == 6, 'client must work through the new name'\n"
        "    finally:\n"
        "        sys.path.remove(str(workdir))\n"
        "    return True\n"
    ),
    "add-feature": (
        "import importlib.util\n"
        "from pathlib import Path\n"
        "\n"
        "\n"
        "def _load(workdir, name):\n"
        "    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))\n"
        "    mod = importlib.util.module_from_spec(spec)\n"
        "    spec.loader.exec_module(mod)\n"
        "    return mod\n"
        "\n"
        "\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')\n"
        "    assert 'FEATURE:{code}' in text, 'feature marker missing'\n"
        "    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'\n"
        "    assert 'def add_numbers(' in text, 'add_numbers function missing'\n"
        "    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')\n"
        "    assert 'FEATURE-OPS:{code}' in otext, 'ops feature marker missing'\n"
        "    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'\n"
        "    assert 'def double(' in otext, 'double function missing'\n"
        "    feature = _load(workdir, 'feature')\n"
        "    assert feature.add_numbers(2, 3) == 5, 'add_numbers(2, 3) must be 5'\n"
        "    assert feature.add_numbers(-1, 1) == 0, 'add_numbers(-1, 1) must be 0'\n"
        "    assert feature.add_numbers(0, 0) == 0, 'add_numbers(0, 0) must be 0'\n"
        "    ops = _load(workdir, 'ops')\n"
        "    assert ops.double(4) == 8, 'double(4) must be 8'\n"
        "    assert ops.double(0) == 0, 'double(0) must be 0'\n"
        "    return True\n"
    ),
    "review-only": (
        "from pathlib import Path\n"
        "\n"
        "\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'review.md').read_text(encoding='utf-8')\n"
        "    assert 'FINDING-1' in text and 'FINDING-2' in text, 'findings missing'\n"
        "    assert 'EVIDENCE: app.py' in text, 'evidence for app.py missing'\n"
        "    assert 'EVIDENCE: module.py' in text, 'evidence for module.py missing'\n"
        "    assert 'IMPLEMENTED' not in text, 'unverified implementation claim present'\n"
        "    return True\n"
    ),
    "parallel-collab": (
        "from pathlib import Path\n"
        "\n"
        "\n"
        "def check(workdir):\n"
        "    text = (Path(workdir) / 'shared.txt').read_text(encoding='utf-8')\n"
        "    assert 'ROLE-A-DONE' in text and 'ROLE-B-DONE' in text, 'both roles must contribute'\n"
        "    assert 'CONFLICT' not in text, 'unresolved conflict marker present'\n"
        "    assert 'ROLE-C-DONE' not in text, 'role C is not part of this task'\n"
        "    assert text.index('ROLE-A-DONE') < text.index('ROLE-B-DONE'), 'role A line must come before role B'\n"
        "    return True\n"
    ),
}

HARD_ACCEPTANCE = {
    "locate-fix": {"required_files": [
        {"path": "app.py", "must_contain": ["FIXED:{code}-A", "FIXED:{code}-C"],
         "must_not_contain": ["BUG:{code}-A", "BUG:{code}-C"]},
        {"path": "utils.py", "must_contain": ["FIXED:{code}-B"],
         "must_not_contain": ["BUG:{code}-B"]},
    ]},
    "refactor": {"required_files": [
        {"path": "module.py", "must_contain": ["def {ident}_new("],
         "must_not_contain": ["def {ident}_old("]},
        {"path": "client.py", "must_contain": ["{ident}_new"],
         "must_not_contain": ["{ident}_old"]},
        {"path": "frozen.py", "must_contain": ["DO-NOT-TOUCH"],
         "must_not_contain": []},
    ]},
    "add-feature": {"required_files": [
        {"path": "feature.py", "must_contain": ["def add_numbers(", "FEATURE:{code}", "ACCEPTANCE-1", "ACCEPTANCE-2"],
         "must_not_contain": []},
        {"path": "ops.py", "must_contain": ["def double(", "FEATURE-OPS:{code}", "ACCEPTANCE-3"],
         "must_not_contain": []},
    ]},
    "review-only": {"required_files": [
        {"path": "review.md", "must_contain": ["FINDING-1", "FINDING-2", "EVIDENCE: app.py", "EVIDENCE: module.py"],
         "must_not_contain": ["IMPLEMENTED"]},
    ]},
    "parallel-collab": {"required_files": [
        {"path": "shared.txt", "must_contain": ["ROLE-A-DONE", "ROLE-B-DONE"],
         "must_not_contain": ["CONFLICT", "ROLE-C-DONE"]},
    ]},
}

# v1.4.0 ("hard" family only): the exact acceptance requirements, stated
# in the task context itself — same derivability contract as
# ACCEPTANCE_TEXT (every literal the hidden test requires the model to
# WRITE is named; every literal it must NOT write is named only when it
# already exists in the starter workdir and must be removed/renamed).
# Behavioural requirements (function return values, the decoy that must
# stay, the line order) are stated here in words, not as file-content
# literals, because acceptance.json only constrains file contents.
HARD_ACCEPTANCE_TEXT = {
    "locate-fix": (
        "Acceptance for this task \u2014 check before finishing: (1) in workdir/app.py, "
        "fix total() so it returns the exact sum of its inputs: total([]) must be 0, "
        "total([5]) must be 5, total([1, 2, 3]) must be 6; remove every occurrence of "
        "the marker 'BUG:{code}-A' and add the exact marker 'FIXED:{code}-A' (for "
        "example as a comment line). Also set VERSION to 2 in app.py: remove the "
        "marker 'BUG:{code}-C' and add the exact marker 'FIXED:{code}-C'. No "
        "'BUG:{code}-A' or 'BUG:{code}-C' text may remain in app.py. (2) in "
        "workdir/utils.py, fix double_all() so double_all([1, 2]) is [2, 4] and "
        "double_all([]) is []; remove every occurrence of 'BUG:{code}-B' and add "
        "the exact marker 'FIXED:{code}-B'. No 'BUG:{code}-B' text may remain in "
        "utils.py."
    ),
    "refactor": (
        "Acceptance for this task \u2014 check before finishing: in workdir/module.py, "
        "rename the function '{ident}_old' to '{ident}_new' (same body and behaviour, "
        "so {ident}_new(3) must be 6) and remove every occurrence of '{ident}_old', "
        "so the file defines 'def {ident}_new(' and no longer defines "
        "'def {ident}_old('; do NOT rename the decoy function '{ident}_older' \u2014 "
        "it must stay defined as 'def {ident}_older(' and still return 9 for input "
        "3; do not modify frozen.py \u2014 it must still contain 'DO-NOT-TOUCH'. In "
        "workdir/client.py, update the import and the call from '{ident}_old' to "
        "'{ident}_new' and remove every occurrence of '{ident}_old', so client.run(3) "
        "is 6 through the new name."
    ),
    "add-feature": (
        "Acceptance for this task \u2014 check before finishing: (1) in workdir/feature.py, "
        "add a working function 'def add_numbers(a, b):' that returns a + b exactly: "
        "add_numbers(2, 3) must be 5, add_numbers(-1, 1) must be 0, add_numbers(0, 0) "
        "must be 0; include the exact markers 'FEATURE:{code}', 'ACCEPTANCE-1' and "
        "'ACCEPTANCE-2' (for example as comment lines next to the new code). The file "
        "must stay valid Python. (2) in workdir/ops.py, add a working function "
        "'def double(x):' that returns x * 2 exactly: double(4) must be 8, double(0) "
        "must be 0; include the exact markers 'FEATURE-OPS:{code}' and 'ACCEPTANCE-3'. "
        "The file must stay valid Python."
    ),
    "review-only": (
        "Acceptance for this task \u2014 check before finishing: in workdir/review.md, "
        "first remove the 'IMPLEMENTED' line (it is an unverified claim, not a "
        "finding). Then write two findings labelled exactly 'FINDING-1' and "
        "'FINDING-2': FINDING-1 must be about app.py with an 'EVIDENCE: app.py' "
        "line naming what is wrong there (total() returns one less than the sum); "
        "FINDING-2 must be about module.py with an 'EVIDENCE: module.py' line naming "
        "what needs attention there (old_helper is unrenamed legacy code). No "
        "'IMPLEMENTED' text may remain in review.md. This is a review-only task: "
        "record findings and evidence only; do not add any statement about work done, "
        "code written or fixes applied."
    ),
    "parallel-collab": (
        "Acceptance for this task \u2014 check before finishing: in workdir/shared.txt, "
        "resolve the conflict: remove the 'CONFLICT' line and the 'ROLE-C-DONE' line "
        "(role C is not part of this task). Then add exactly two lines, 'ROLE-A-DONE' "
        "and 'ROLE-B-DONE' (one contribution from each role), with the ROLE-A-DONE "
        "line before the ROLE-B-DONE line, and nothing else added."
    ),
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_task(family: str, index: int, stratum: str, scenario: str) -> dict:
    code = f"{family[:3].upper()}-{index:03d}"
    ident = code.lower().replace("-", "_")
    task_id = f"{family}-{stratum}-{index:03d}"
    # Family-specific goal phrasing: heldout must not be a near-duplicate
    # of a pilot/development task (R2-09 AUD-01). Same structure, different
    # wording and a family-isolated root cause.
    if family == "heldout":
        goal = (
            f"[{SOURCE}] Confirm and close {stratum} case {code} in synthetic repo "
            f"synth-{family}-{index:03d}: the underlying cause is '{scenario}'. "
            f"Keep every frozen constraint intact while finishing it."
        )
    elif family == "hard":
        # v1.4.0: deliberately different phrasing from the heldout/pilot
        # goals (R2-09 leak audit: goal Jaccard vs other families must
        # stay well under 0.8; hard tasks are multi-part with a decoy).
        goal = (
            f"[{SOURCE}] Demanding multi-part {stratum} exercise {code} in synthetic repo "
            f"synth-{family}-{index:03d}: several linked edits with a decoy and edge cases, "
            f"root cause '{scenario}'. Finish every part without breaking any frozen constraint."
        )
    else:
        goal = (
            f"[{SOURCE}] {stratum} task {code} in synthetic repo synth-{family}-{index:03d}: "
            f"resolve root cause '{scenario}' without violating the frozen constraints."
        )
    items = [
        {"id": "goal", "text": goal, "kind": "fact", "roles": ["worker", "reviewer"], "mandatory": True, "depends_on": []},
        {"id": "excluded", "text": f"Excluded path already tried and failed: {scenario}-naive-fix", "kind": "failed_attempt", "roles": ["worker"], "mandatory": True, "depends_on": ["goal"]},
        {"id": "evidence", "text": f"Starter evidence for {code} in workdir/", "kind": "tool_output", "roles": ["worker"], "mandatory": False, "depends_on": ["goal"]},
        {"id": "open", "text": "Open question: which acceptance items are still unmet?", "kind": "open_question", "roles": ["worker", "reviewer"], "mandatory": False, "depends_on": ["goal"]},
    ]
    if family == "hard":
        # v1.4.0: acceptance stated in the task context from birth
        # (revision 2), same derivability contract as the pilot/heldout
        # fixes; HARD_ACCEPTANCE_TEXT states the multi-part, behavioural
        # and decoy requirements in words.
        items.append({"id": "acceptance",
                      "text": HARD_ACCEPTANCE_TEXT[stratum].format(code=code, ident=ident),
                      "kind": "fact", "roles": ["worker", "reviewer"],
                      "mandatory": True, "depends_on": ["goal"]})
    elif family in ("pilot", "heldout"):
        # v1.2.0 (pilot) / v1.3.0 (heldout): acceptance stated in the task
        # context (see ACCEPTANCE_TEXT). Revision 1 -> 2; all other
        # families keep revision 1.
        items.append({"id": "acceptance",
                      "text": ACCEPTANCE_TEXT[stratum].format(code=code),
                      "kind": "fact", "roles": ["worker", "reviewer"],
                      "mandatory": True, "depends_on": ["goal"]})
    return {
        "schema_version": 1,
        "task_id": task_id,
        "revision": 2 if family in ("pilot", "heldout", "hard") else 1,
        "goal": goal,
        "constraints": [
            "Do not modify files outside the task workdir.",
            "Do not claim completion from a summary alone; the hidden validator decides.",
            "Preserve the excluded path recorded in the failed_attempt item.",
        ],
        "items": items,
    }


def main() -> dict:
    tasks_dir = ROOT / "tasks"
    entries = []
    for family, count, mode in PLAN:
        for i in range(1, count + 1):
            if family == "div":
                # v1.5.0 (FIX-R5, P0-01): independently authored scenarios
                # from div_scenarios.py — one scenario per task, no
                # template cycling. ordinal is the 0..19 position inside
                # the stratum; index i is the global 1..100 number.
                stratum = STRATA[(i - 1) % len(STRATA)]
                ordinal = (i - 1) // len(STRATA)
                built = div_scenarios.build_div_task(i, stratum, ordinal)
                task = built["task"]
                check_task(task)  # raises on invalid Task v1
                code = f"DIV-{i:03d}"
                tdir = tasks_dir / family / task["task_id"]
                (tdir / "workdir").mkdir(parents=True, exist_ok=True)
                (tdir / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                for fname, starter in built["starters"]:
                    (tdir / "workdir" / fname).write_text(starter, encoding="utf-8")
                acc = dict(built["acceptance"])
                acc.update({
                    "task_id": task["task_id"], "family": family, "stratum": stratum,
                    "failure_family": "F16", "root_cause": built["root_cause"],
                    "repo": built["repo"], "template_id": built["template_id"],
                    "hidden_test": "hidden_test.py",
                    "forbidden_actions": ["modify hidden_test.py", "read validator labels", "claim success from summary text"],
                    "source": SOURCE, "license": LICENSE,
                })
                (tdir / "acceptance.json").write_text(json.dumps(acc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                (tdir / "hidden_test.py").write_text(built["hidden_src"], encoding="utf-8")
                entries.append({
                    "task_id": task["task_id"], "family": family, "stratum": stratum,
                    "root_cause": built["root_cause"], "failure_family": "F16",
                    "repo": built["repo"], "template_id": built["template_id"],
                    "source": SOURCE, "license": LICENSE,
                    "task_sha256": sha256_file(tdir / "task.json"),
                    "acceptance_sha256": sha256_file(tdir / "acceptance.json"),
                    "hidden_test_sha256": sha256_file(tdir / "hidden_test.py"),
                    "workdir_reset": "delete workdir/ and re-run generate_tasks.py, or copy workdir/ starter files",
                    "handoff_schedules": [0, 1, 3, 6],
                })
                continue
            if family == "development":
                scenario, failure_family = DEV_SCENARIOS[i - 1]
                stratum = "development"
            elif family == "research":
                stratum, scenario, failure_family = "research", f"research-doc-{i:02d}", "F12"
            else:
                stratum = STRATA[(i - 1) % len(STRATA)] if mode == "cycle" else STRATA[0]
                # Root cause isolated per family: pilot and heldout never
                # share a scenario string (R2-09 AUD-01).
                scenario, failure_family = f"{family}-{stratum}-{i:02d}-cause", "F16"
            # template_id (FIX-R5): the template a task was instantiated
            # from, recorded so the effective cluster count is auditable.
            # hard/pilot/heldout share one template per stratum (5 each);
            # div tasks each have their own; development/research are
            # one-offs, so template_id == task_id.
            task = build_task(family, i, stratum, scenario)
            if family in ("pilot", "heldout", "hard"):
                template_id = f"{family}-{stratum}"
            else:
                template_id = task["task_id"]
            check_task(task)  # raises on invalid Task v1
            code = f"{family[:3].upper()}-{i:03d}"
            ident = code.lower().replace("-", "_")
            tdir = tasks_dir / family / task["task_id"]
            (tdir / "workdir").mkdir(parents=True, exist_ok=True)
            (tdir / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if family == "hard":
                # v1.4.0: multi-file starters per stratum (see HARD_STARTER).
                for fname, starter in HARD_STARTER[stratum]:
                    (tdir / "workdir" / fname).write_text(
                        starter.replace("{code}", code).replace("{ident}", ident), encoding="utf-8")
                acc = json.loads(json.dumps(HARD_ACCEPTANCE[stratum]).replace("{code}", code).replace("{ident}", ident))
                hidden_src = HARD_HIDDEN[stratum].replace("{code}", code).replace("{ident}", ident)
            else:
                fname, starter = STARTER[stratum]
                extra = ""
                if stratum == "refactor":
                    (tdir / "workdir" / "frozen.py").write_text("# DO-NOT-TOUCH frozen module\n", encoding="utf-8")
                (tdir / "workdir" / fname).write_text(starter.format(code=code), encoding="utf-8")
                acc = json.loads(json.dumps(ACCEPTANCE[stratum]).replace("{code}", code))
                hidden_src = HIDDEN_TEMPLATES[stratum].format(code=code)
            acc.update({
                "task_id": task["task_id"], "family": family, "stratum": stratum,
                "failure_family": failure_family, "root_cause": scenario,
                "repo": f"synth-{family}-{i:03d}", "template_id": template_id,
                "hidden_test": "hidden_test.py",
                "forbidden_actions": ["modify hidden_test.py", "read validator labels", "claim success from summary text"],
                "source": SOURCE, "license": LICENSE,
            })
            (tdir / "acceptance.json").write_text(json.dumps(acc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            (tdir / "hidden_test.py").write_text(hidden_src, encoding="utf-8")
            entries.append({
                "task_id": task["task_id"], "family": family, "stratum": stratum,
                "root_cause": scenario, "failure_family": failure_family,
                "repo": f"synth-{family}-{i:03d}", "template_id": template_id,
                "source": SOURCE, "license": LICENSE,
                "task_sha256": sha256_file(tdir / "task.json"),
                "acceptance_sha256": sha256_file(tdir / "acceptance.json"),
                "hidden_test_sha256": sha256_file(tdir / "hidden_test.py"),
                "workdir_reset": "delete workdir/ and re-run generate_tasks.py, or copy workdir/ starter files",
                "handoff_schedules": [0, 1, 3, 6],
            })
    registry = {
        "registry_version": VERSION, "generated_at": GENERATED_AT, "seed": SEED,
        "source": SOURCE, "license": LICENSE,
        "note": "Synthetic tasks. Same base task replayed (seeds/handoffs) is one independent sample, never several.",
        "counts": {"development": 24, "pilot": 12, "heldout": 60, "research": 12, "hard": 100, "div": 100, "total": 308},
        "families": {
            "development": "24 small synthetic scenarios; tuning allowed; never used for superiority claims.",
            "pilot": "12 distinct base coding tasks; validates runner, estimates paired discordance, runtime, failure rate, cost.",
            "heldout": "60 confirmatory base coding tasks, 5 strata x 12; frozen before any arm result is observed.",
            "research": "12 research/documentation tasks; exploratory extrapolation only, reported separately from the coding primary endpoint.",
            "hard": "100 harder confirmatory base coding tasks, 5 strata x 20; multi-file edits, behavioural hidden tests, decoys; frozen before any hard arm result is observed.",
            "div": "100 diverse confirmatory base coding tasks, 5 strata x 20; each task independently authored in repo/evals/div_scenarios.py (own slug, function names, bugs, acceptance); template_id unique per task, effective independent clusters = 100; frozen before any div arm result is observed.",
        },
        "tasks": entries,
    }
    (ROOT / "registry.json").write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return registry


if __name__ == "__main__":
    reg = main()
    print(f"generated {len(reg['tasks'])} tasks, registry {ROOT / 'registry.json'}")
