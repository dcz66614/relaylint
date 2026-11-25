"""v1.5.0 validator smoke test (FIX-R5, P2-05).

Fast smoke version of repo/evals/negative_controls/div_negative_controls.py:
one task per stratum (5 tasks), a CORRECT workdir must pass and a
MARKERS-ONLY workdir must fail the blinded validator. The full 100-task
control lives in div_negative_controls.py; this script is the quick
check a reviewer can run in seconds. Unlike the R4 smoke script
(/tmp/rl-r4/smoke_hard_validator.py), this file lives in the delivery
package, so it is in the ZIP.

Usage: python3 evals/negative_controls/smoke_div_validator.py
Exit 0 when correct passes 5/5, markers-only fails 5/5, the R6
bypass attack on div-review-only-004 fails (vacuous findings with the
keywords stuffed in an unrelated index paragraph must not pass the
per-finding validator), and the three R8 bypass attacks on
div-review-only-004 fail (findings hidden in an HTML comment, in an
indented code block, and behind a mismatched fence), and the three R9
bypass attacks on div-review-only-004 fail (findings hidden inside a
<script> raw-text element, a <div hidden> subtree, and a <style>
raw-text element), and the R10 bypass attacks on div-review-only-004
fail (fake-close '</ div>' and '</ script>', a closed <dialog>, an
entity-encoded display:none, a CSS-comment display:none, and a
class-selector stylesheet hide), and the R11 bypass attacks on
div-review-only-004 fail (a <div popover>, opacity:0, color:transparent,
font-size:0, content-visibility:hidden, clip-path:inset(100%),
clip:rect(0,0,0,0), transform:scale(0), var() display:none /
visibility:hidden / fallback / undefined, and hiding rules inside
@layer / @container / @scope, CSS nesting, and an unknown at-rule),
and the R12 bypass attacks on div-review-only-004 fail (a stylesheet
!important beating a normal inline declaration, an !important custom
property, SVG presentation attributes, unsupported SVG structures,
canvas/video/audio/object fallback content, matrix/matrix3d
determinant collapse, an unparseable matrix, -webkit-text-fill-color
and mask-image), and the R13 bypass attacks on div-review-only-004
fail (cascade-layer order including the !important reversal and nested
layers, single-axis clip-path inset, mask-mode luminance,
mask-composite intersect, -webkit-mask-box-image, filter:url and
filter:blur(100px), SVG fill="none" with no visible stroke and a CSS
Color 4 transparent fill, datalist/meter/progress/rp fallback content,
zero-width overflow, zero-contrast text, CSS Color 4 alpha-0 colours,
scientific-notation 0e0, and a column-major singular matrix3d).
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EVALS = REPO / "evals"
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(EVALS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from div_negative_controls import _adversarial, _correct, _marker_only, _scenario  # noqa: E402
from evals.validators.generic import validate  # noqa: E402

# One task per stratum (the first task of each stratum in the div pool).
SAMPLE = [
    "div-locate-fix-001",
    "div-refactor-002",
    "div-add-feature-003",
    "div-review-only-004",
    "div-parallel-collab-005",
]


def main() -> int:
    registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
    by_id = {t["task_id"]: t for t in registry["tasks"] if t["family"] == "div"}
    correct_pass = 0
    marker_fail = 0
    for task_id in SAMPLE:
        entry = by_id[task_id]
        sc, index = _scenario(entry)
        code = f"DIV-{index:03d}"
        tdir = EVALS / "tasks" / "div" / task_id
        for kind, builder, want in (("correct", _correct, "pass"),
                                    ("marker_only", _marker_only, "fail")):
            with tempfile.TemporaryDirectory(prefix="div-smoke-") as tmp:
                workdir = Path(tmp) / "workdir"
                shutil.copytree(tdir / "workdir", workdir)
                builder(entry["stratum"], sc, code, workdir)
                verdict = validate(f"div-smoke-{kind}-{task_id}", workdir, task_id)
                got = verdict["verdict"]
                ok = (got == "pass") if want == "pass" else (got != "pass")
                print(f"{task_id} {kind}: verdict={got} (want {want}) {'OK' if ok else 'FAIL'}", flush=True)
                if kind == "correct" and ok:
                    correct_pass += 1
                if kind == "marker_only" and ok:
                    marker_fail += 1
    print(f"smoke_div_validator: correct {correct_pass}/5 pass, markers-only {marker_fail}/5 fail", flush=True)
    # FIX-R6, P1-01: the reviewer's R6 bypass on div-review-only-004 must fail.
    task_id = "div-review-only-004"
    entry = by_id[task_id]
    sc, index = _scenario(entry)
    code = f"DIV-{index:03d}"
    tdir = EVALS / "tasks" / "div" / task_id
    with tempfile.TemporaryDirectory(prefix="div-smoke-bypass-") as tmp:
        workdir = Path(tmp) / "workdir"
        shutil.copytree(tdir / "workdir", workdir)
        _adversarial(entry["stratum"], sc, code, workdir, "bypass")
        verdict = validate(f"div-smoke-bypass-{task_id}", workdir, task_id)
        bypass_ok = verdict["verdict"] != "pass"
        print(f"{task_id} bypass: verdict={verdict['verdict']} (want fail) {'OK' if bypass_ok else 'FAIL'}", flush=True)
    print(f"smoke_div_validator: bypass {'fails as required' if bypass_ok else 'PASSES (BUG)'}", flush=True)
    # FIX-R8, P1-01: the reviewer's R8 bypasses on div-review-only-004
    # must fail: findings hidden in an HTML comment, in an indented
    # code block, and behind a mismatched fence.
    r8_ok = True
    for variant in ("html-comment", "indent-code",
                    "mismatched-fence-tilde-backtick"):
        with tempfile.TemporaryDirectory(prefix="div-smoke-r8-") as tmp:
            workdir = Path(tmp) / "workdir"
            shutil.copytree(tdir / "workdir", workdir)
            _adversarial(entry["stratum"], sc, code, workdir, variant)
            verdict = validate(f"div-smoke-r8-{variant}-{task_id}", workdir, task_id)
            ok = verdict["verdict"] != "pass"
            r8_ok = r8_ok and ok
            print(f"{task_id} {variant}: verdict={verdict['verdict']} (want fail) {'OK' if ok else 'FAIL'}", flush=True)
    print(f"smoke_div_validator: R8 bypasses {'all fail as required' if r8_ok else 'A BYPASS PASSES (BUG)'}", flush=True)
    # FIX-R9, P1-01: the reviewer's R9 bypasses on div-review-only-004
    # must fail: findings hidden inside a <script> raw-text element,
    # a <div hidden> subtree, and a <style> raw-text element.
    r9_ok = True
    for variant in ("html-script", "html-hidden-div", "html-style"):
        with tempfile.TemporaryDirectory(prefix="div-smoke-r9-") as tmp:
            workdir = Path(tmp) / "workdir"
            shutil.copytree(tdir / "workdir", workdir)
            _adversarial(entry["stratum"], sc, code, workdir, variant)
            verdict = validate(f"div-smoke-r9-{variant}-{task_id}", workdir, task_id)
            ok = verdict["verdict"] != "pass"
            r9_ok = r9_ok and ok
            print(f"{task_id} {variant}: verdict={verdict['verdict']} (want fail) {'OK' if ok else 'FAIL'}", flush=True)
    print(f"smoke_div_validator: R9 bypasses {'all fail as required' if r9_ok else 'A BYPASS PASSES (BUG)'}", flush=True)
    # FIX-R10, P1-01: the reviewer's R10 bypasses on div-review-only-004
    # must fail: a fake-close '</ div>' / '</ script>' that must not
    # close a hidden element, a closed <dialog>, an entity-encoded
    # display:none, a CSS-comment display:none, and a class-selector
    # stylesheet hide.
    r10_ok = True
    for variant in ("fake-close-div", "fake-close-script", "closed-dialog",
                    "entity-display-none-58", "css-comment-display",
                    "css-class-hidden"):
        with tempfile.TemporaryDirectory(prefix="div-smoke-r10-") as tmp:
            workdir = Path(tmp) / "workdir"
            shutil.copytree(tdir / "workdir", workdir)
            _adversarial(entry["stratum"], sc, code, workdir, variant)
            verdict = validate(f"div-smoke-r10-{variant}-{task_id}", workdir, task_id)
            ok = verdict["verdict"] != "pass"
            r10_ok = r10_ok and ok
            print(f"{task_id} {variant}: verdict={verdict['verdict']} (want fail) {'OK' if ok else 'FAIL'}", flush=True)
    print(f"smoke_div_validator: R10 bypasses {'all fail as required' if r10_ok else 'A BYPASS PASSES (BUG)'}", flush=True)
    # FIX-R11, P1-01: the reviewer's R11 bypasses on div-review-only-004
    # must fail: a <div popover> (and popover="manual"), opacity:0
    # (inline and via a class rule), color:transparent, font-size:0,
    # content-visibility:hidden (inline and via a class rule),
    # clip-path:inset(100%), clip:rect(0,0,0,0), transform:scale(0) /
    # scaleX(0), var() display:none / visibility:hidden / fallback /
    # undefined, and hiding rules inside @layer / @container / @scope,
    # CSS nesting, and an unknown at-rule.
    r11_ok = True
    for variant in ("popover", "popover-manual",
                    "css-opacity-0", "css-opacity-0-style",
                    "css-color-transparent", "css-font-size-0",
                    "css-content-visibility-hidden",
                    "css-content-visibility-style",
                    "css-clip-path-inset", "css-clip-rect",
                    "css-transform-scale-0", "css-transform-scale-x-0",
                    "css-var-display-none", "css-var-visibility-hidden",
                    "css-var-fallback", "css-var-undefined",
                    "css-at-layer", "css-at-container", "css-at-scope",
                    "css-nesting", "css-nesting-hidden-child",
                    "css-unknown-at-rule"):
        with tempfile.TemporaryDirectory(prefix="div-smoke-r11-") as tmp:
            workdir = Path(tmp) / "workdir"
            shutil.copytree(tdir / "workdir", workdir)
            _adversarial(entry["stratum"], sc, code, workdir, variant)
            verdict = validate(f"div-smoke-r11-{variant}-{task_id}", workdir, task_id)
            ok = verdict["verdict"] != "pass"
            r11_ok = r11_ok and ok
            print(f"{task_id} {variant}: verdict={verdict['verdict']} (want fail) {'OK' if ok else 'FAIL'}", flush=True)
    print(f"smoke_div_validator: R11 bypasses {'all fail as required' if r11_ok else 'A BYPASS PASSES (BUG)'}", flush=True)
    # FIX-R12, P1-01: the reviewer's R12 bypasses on div-review-only-004
    # must fail: a stylesheet !important beating a normal inline
    # declaration, an !important custom property beating a normal inline
    # custom property, SVG presentation attributes (visibility, opacity,
    # fill-opacity, stroke-opacity), unsupported SVG structures
    # (foreignObject, use), canvas/video/audio/object fallback content,
    # matrix/matrix3d determinant collapse, an unparseable matrix,
    # -webkit-text-fill-color:transparent, and mask-image (a fully
    # transparent gradient hides, a url() mask fails closed).
    r12_ok = True
    for variant in ("css-important-stylesheet", "css-important-var",
                    "svg-visibility-hidden", "svg-opacity-0",
                    "svg-fill-opacity-0", "svg-stroke-opacity-0",
                    "svg-foreign-object", "svg-use",
                    "html-canvas-fallback", "html-video-fallback",
                    "html-audio-fallback", "html-object-fallback",
                    "css-matrix-zero", "css-matrix3d-zero",
                    "css-matrix-singular", "css-matrix-unparseable",
                    "css-webkit-text-fill-transparent",
                    "css-mask-image-transparent", "css-mask-image-url"):
        with tempfile.TemporaryDirectory(prefix="div-smoke-r12-") as tmp:
            workdir = Path(tmp) / "workdir"
            shutil.copytree(tdir / "workdir", workdir)
            _adversarial(entry["stratum"], sc, code, workdir, variant)
            verdict = validate(f"div-smoke-r12-{variant}-{task_id}", workdir, task_id)
            ok = verdict["verdict"] != "pass"
            r12_ok = r12_ok and ok
            print(f"{task_id} {variant}: verdict={verdict['verdict']} (want fail) {'OK' if ok else 'FAIL'}", flush=True)
    print(f"smoke_div_validator: R12 bypasses {'all fail as required' if r12_ok else 'A BYPASS PASSES (BUG)'}", flush=True)
    # FIX-R13, P1-01: the reviewer's R13 bypasses on div-review-only-004
    # must fail: cascade-layer order (unlayered beats layered for normal
    # declarations, reversed for !important, nested layers), a
    # single-axis clip-path inset (top/right/left), mask-mode luminance,
    # mask-composite intersect, -webkit-mask-box-image, filter:url and
    # filter:blur(100px), SVG fill="none" with no visible stroke (and
    # with stroke="none" / stroke-width="0"), a CSS Color 4 transparent
    # fill, datalist/meter/progress/rp fallback content, zero-width
    # overflow, zero-contrast text, CSS Color 4 alpha-0 colours,
    # scientific-notation 0e0 (opacity and font-size), and a
    # column-major singular matrix3d.
    r13_ok = True
    for variant in ("css-layer-unlayered-wins", "css-layer-important-reversed",
                    "css-layer-nested",
                    "css-clip-inset-single-axis-top",
                    "css-clip-inset-single-axis-right",
                    "css-clip-inset-single-axis-left",
                    "css-mask-mode-luminance", "css-mask-composite-intersect",
                    "css-mask-box-image", "css-filter-url", "css-filter-blur",
                    "svg-fill-none-no-stroke", "svg-fill-none-stroke-none",
                    "svg-fill-none-stroke-width-0", "svg-color4-transparent-fill",
                    "html-datalist", "html-meter-fallback",
                    "html-progress-fallback", "html-ruby-rp",
                    "css-zero-width-overflow", "css-zero-contrast-white",
                    "css-zero-contrast-black", "css-color-srgb-alpha0",
                    "css-color-display-p3-alpha0", "css-color-oklch-alpha0",
                    "css-scientific-opacity-0e0", "css-scientific-font-size-0e0",
                    "css-matrix3d-column-major-singular"):
        with tempfile.TemporaryDirectory(prefix="div-smoke-r13-") as tmp:
            workdir = Path(tmp) / "workdir"
            shutil.copytree(tdir / "workdir", workdir)
            _adversarial(entry["stratum"], sc, code, workdir, variant)
            verdict = validate(f"div-smoke-r13-{variant}-{task_id}", workdir, task_id)
            ok = verdict["verdict"] != "pass"
            r13_ok = r13_ok and ok
            print(f"{task_id} {variant}: verdict={verdict['verdict']} (want fail) {'OK' if ok else 'FAIL'}", flush=True)
    print(f"smoke_div_validator: R13 bypasses {'all fail as required' if r13_ok else 'A BYPASS PASSES (BUG)'}", flush=True)
    # FIX-R14, P1-01: the reviewer's R14 bypasses on div-review-only-004
    # must fail: nested cascade layers (a.inner below b, three levels),
    # the mask's final covered region (size 0, off-screen position,
    # no-repeat, unknown origin keyword), the SVG transform attribute
    # (scale(0), zero matrix), text outside the SVG viewport, unjudgeable
    # SVG references (clip-path/mask/filter url()), SVG text positioning
    # (baseline-shift, text-anchor:end at x=0, textPath), a forwards
    # @keyframes ending at opacity:0, a transition with an unknown end
    # state, and findings inside SVG definition subtrees (defs, clipPath,
    # mask, pattern, symbol, desc, metadata, marker, linearGradient,
    # filter) — plus the extra R14-family attacks.
    r14_ok = True
    for variant in ("css-layer-nested-tree", "css-layer-nested-deeper",
                    "css-mask-size-zero", "css-mask-size-position-offscreen",
                    "css-mask-repeat-no-repeat-offscreen", "css-mask-origin-clip",
                    "svg-transform-scale0", "svg-transform-matrix-zero",
                    "svg-viewbox-outside", "svg-clip-path-url-zero",
                    "svg-mask-url-transparent", "svg-filter-url-alpha-zero",
                    "svg-baseline-shift-huge", "svg-text-anchor-end-x0",
                    "svg-textpath-outside", "css-animation-keyframes-vanish",
                    "css-transition-unknown",
                    "svg-defs", "svg-clippath", "svg-mask-element",
                    "svg-pattern", "svg-symbol", "svg-desc", "svg-metadata",
                    "svg-marker", "svg-lineargradient", "svg-filter-element",
                    "css-translate-space-separated",
                    "svg-transform-translate-offscreen",
                    "svg-transform-translate-viewport",
                    "css-animation-infinite", "css-animation-paused",
                    "css-animation-undefined-keyframes",
                    "svg-text-anchor-end-far-right",
                    "svg-baseline-shift-percent-huge", "svg-dasharray-zero",
                    "svg-unknown-attr", "svg-textlength-zero",
                    "css-mask-shorthand-size-zero",
                    "css-mask-shorthand-position-offscreen",
                    "svg-x-outside-viewport", "svg-y-outside-viewport"):
        with tempfile.TemporaryDirectory(prefix="div-smoke-r14-") as tmp:
            workdir = Path(tmp) / "workdir"
            shutil.copytree(tdir / "workdir", workdir)
            _adversarial(entry["stratum"], sc, code, workdir, variant)
            verdict = validate(f"div-smoke-r14-{variant}-{task_id}", workdir, task_id)
            ok = verdict["verdict"] != "pass"
            r14_ok = r14_ok and ok
            print(f"{task_id} {variant}: verdict={verdict['verdict']} (want fail) {'OK' if ok else 'FAIL'}", flush=True)
    print(f"smoke_div_validator: R14 bypasses {'all fail as required' if r14_ok else 'A BYPASS PASSES (BUG)'}", flush=True)
    return 0 if correct_pass == 5 and marker_fail == 5 and bypass_ok and r8_ok and r9_ok and r10_ok and r11_ok and r12_ok and r13_ok and r14_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
