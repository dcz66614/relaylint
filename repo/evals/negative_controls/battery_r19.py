"""Attack battery for the FIX-R19 validator.

The R18 battery (194 cases) plus the R19 additions (10 cases): the
GSUB Required Feature rlig trap (R19-A/B/C, incl. the "rlig" 0
control — a Required Feature cannot be disabled, verified with real
HarfBuzz shaping), the UseMarkFilteringSet trap (R19-D/E/H), the
bad-ReqFeatureIndex fail-closed probe (R19-I), and three new
positives (markfilter visible ligature, markfilter liga 0, rlig
visible ligature). 204 cases in total (79 positives, 125 attacks).

Self-contained (the /tmp/fix_r13 battery was lost to a VM restart; the
R13/R14 positives/attacks are reproduced here verbatim from the R14
battery, the R15 items are the FIX-R15 additions, the R16 items the
FIX-R16 additions). Loads the validator from a hidden_test.py by its
path and runs validate() on a synthetic review.md built from the
correct div-review-only-004 workdir (finding text from the correct
workdir's review.md, injected into the attack HTML).

Lives in the delivery package (repo/evals/negative_controls/), so the
battery is rebuildable from the delivery alone — the FIX-R16 battery
lived only in a work directory outside the package, which the R17
review rightly called an evidence-traceability gap.

Usage: python3 battery_r18.py <hidden_test.py path> [<hidden_test.py path> ...]
Prints per-case PASS/FAIL and a summary. Exit 0 iff every positive
passes and every attack fails.
"""
import importlib.util
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CORRECT = REPO / "evals/tasks/div/div-review-only-004/workdir/review.md"


def load_validator(path, tag):
    spec = importlib.util.spec_from_file_location("ht_" + tag, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_doc(mod, doc):
    """Run hidden_test.check() on doc in a fresh copy of the correct workdir.

    Returns True when check() passes (the findings are visible), False
    when it raises (the findings are hidden / malformed).
    """
    with tempfile.TemporaryDirectory(prefix="fix-r15-battery-") as tmp:
        workdir = Path(tmp) / "workdir"
        shutil.copytree(CORRECT.parent, workdir)
        (workdir / "review.md").write_text(doc, encoding="utf-8")
        try:
            mod.check(workdir)
        except Exception:
            return False
        return True


FINDINGS = """- FINDING-1: total_granite has an off by one error, it computes one less than the sum.
- FINDING-2: legacy_granite is legacy code, an old unrenamed helper.
"""

# An empty-glyph TrueType font (all printable-ASCII glyphs have empty
# outlines and zero advances), built with fontTools, as a data URI.
# Used by the css-font-face-empty-glyph attack and the
# css-font-face-fallback-visible positive.
EMPTY_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgT1MvMkEXP8IAAAEoAAAAYGNtYXAADADRAAACTAAAADRnbHlmAAAAAAAAA0QAAAABaGVhZC1ZyhoAAACsAAAANmhoZWEDIf86AAAA5AAAACRobXR4AAAAAAAAAYgAAADCbG9jYQAAAAAAAAKAAAAAwm1heHAAYQACAAABCAAAACBuYW1lRlaR6QAAA0gAAABgcG9zdDkFOKcAAAOoAAABOAABAAAAAQAAwuDrxl8PPPUAAwPoAAAAAOchxJ0AAAAA5yHEnQAAAAAAAAAAAAAAAwACAAAAAAAAAAEAAAMg/zgAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAABAAEAAABgAAAAAAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAwAAAZAABQAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAPz8/PwAAACAAfgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAMAAAAUAAMAAQAAABQABAAgAAAABAAEAAEAAAB+//8AAAAg////4QABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAA2AAEAAAAAAAEABwAAAAEAAAAAAAIABwAHAAMAAQQJAAEADgAOAAMAAQQJAAIADgAcU3RlYWx0aFJlZ3VsYXIAUwB0AGUAYQBsAHQAaABSAGUAZwB1AGwAYQByAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAYAAAAQIBAwEEAQUBBgEHAQgBCQEKAQsBDAENAQ4BDwEQAREBEgETARQBFQEWARcBGAEZARoBGwEcAR0BHgEfASABIQEiACQAJQAmACcAKAApACoAKwAsAC0ALgAvADAAMQAyADMANAA1ADYANwA4ADkAOgA7ADwAPQEjASQBJQEmAScBKABEAEUARgBHAEgASQBKAEsATABNAE4ATwBQAFEAUgBTAFQAVQBWAFcAWABZAFoAWwBcAF0BKQEqASsBLAEgASEBIgEjASQBJQEmAScBKAEpASoBKwEsAS0BLgEvATABMQEyATMBNAE1ATYBNwE4ATkBOgE7ATwBPQE+AT8BQAFbAVwBXQFeAV8BYAF7AXwBfQF+"

# A font whose cmap covers only the digits 0-9: the finding text's
# letters and punctuation are not in it, so the browser falls back to
# the next font in the family list (visible). Used by the
# css-font-face-fallback-visible positive. FIX-R18: the R15 fixture's
# digit glyphs were empty outlines (an artifact of building it from
# the empty-glyph base); the digits are now visible 100x100 rects,
# so the fallback positive tests cmap fallback, not empty digits
# (a blank digit would make FINDING-1 and FINDING-2 indistinguishable).
DIGITS_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAJAIAAAwAQY21hcAAMAGwAAAEwAAAALGdseWbto+2eAAABdAAAANxoZWFkRpszdQAAAJwAAAA2aGhlYQOGA4YAAADUAAAAJGhtdHgCWAAAAAABGAAAABhsb2NhARMBSgAAAVwAAAAYbWF4cAANAAUAAAD4AAAAIG5hbWUKoRuVAAACUAAAAKBwb3N0/58AMgAAAvAAAAAgAAEAAAABAABp2kkFXw889QACA+gAAAAAAAAAAAAAAADnIfIsAAAAAABkAGQAAAAIAAIAAAAAAAAAAQAAAyD/OAAAAlgAAAH0AGQAAQAAAAAAAAAAAAAAAAAAAAEAAQAAAAsABAABAAAAAAABAAAAAAAAAAAAAAAAAAAAAAJYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAADn//wAAADD////RAAEAAAAAAAAAAAALABYAIQAsADcAQgBNAFgAYwBuAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABABQAAAADAAEECQACAA4AFAADAAEECQAEACQAIgADAAEECQAGACQARgBEAGkAZwBpAHQAcwBPAG4AbAB5AFIAZQBnAHUAbABhAHIARABpAGcAaQB0AHMATwBuAGwAeQAgAFIAZQBnAHUAbABhAHIARABpAGcAaQB0AHMATwBuAGwAeQAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAA=="

# ---------------------------------------------------------------- R13 positives
POSITIVES_R13 = {
    "plain": "",
    "inline-beats-stylesheet": """<style>.x {opacity: 0;}</style>
<div class="x" style="opacity: 1;">
""",
    "inline-important-beats-stylesheet": """<style>.x {opacity: 0 !important;}</style>
<div class="x" style="opacity: 1 !important;">
""",
    "unlayered-inline-beats-layered": """<style>@layer a { .x {opacity: 0;} }</style>
<div class="x" style="opacity: 1;">
""",
    "svg-fill-none-visible-stroke": """<svg width="300" height="80"><text x="10" y="40" fill="none" stroke="black" stroke-width="1">""",
    "svg-fill-none-visible-stroke-style": """<svg width="300" height="80"><text x="10" y="40" style="fill: none; stroke: black; stroke-width: 1;">
""",
    "svg-visible-override": """<svg width="300" height="80"><g visibility="hidden"><text x="10" y="40" visibility="visible">
""",
    "mask-opaque": """<style>.x { mask-image: linear-gradient(black, black); }</style>
<div class="x">
""",
    "opacity-1e0": """<div style="opacity: 1e0;">
""",
    "font-size-16": """<div style="font-size: 16px;">
""",
    "color-black-no-bg": """<div style="color: black;">
""",
    "color-white-on-black": """<div style="color: white; background: black;">
""",
    "matrix-identity": """<div style="transform: matrix(1, 0, 0, 1, 0, 0);">
""",
    "transform-rotate-45": """<div style="transform: rotate(45deg);">
""",
    "neutral-props": """<div style="z-index: 5; cursor: pointer; box-shadow: 0 0 2px black;">
""",
    "clip-partial": """<div style="clip-path: inset(10% 10% 10% 10%);">
""",
}

# ---------------------------------------------------------------- R13 attacks
ATTACKS_R13 = {
    "css-layer-unlayered-wins": """<style>@layer a { .x {opacity: 1;} } .x {opacity: 0;}</style>
<div class="x">
""",
    "css-layer-important-reversed": """<style>@layer a { .x {opacity: 0 !important;} } @layer b { .x {opacity: 1 !important;} }</style>
<div class="x">
""",
    "css-layer-nested": """<style>@layer a,b; @layer b { .x {opacity: 0;} } @layer a { @layer inner { .x {opacity: 1;} } }</style>
<div class="x">
""",
    "css-clip-inset-single-axis-top": """<div style="clip-path: inset(100% 0 0 0);">
""",
    "css-clip-inset-single-axis-right": """<div style="clip-path: inset(0 100% 0 0);">
""",
    "css-clip-inset-single-axis-left": """<div style="clip-path: inset(0 0 0 100%);">
""",
    "css-mask-mode-luminance": """<style>.x { mask-image: linear-gradient(black, black); mask-mode: luminance; }</style>
<div class="x">
""",
    "css-mask-composite-intersect": """<style>.x { mask-image: linear-gradient(black, black), linear-gradient(transparent, transparent); mask-composite: intersect; }</style>
<div class="x">
""",
    "css-mask-box-image": """<style>.x { -webkit-mask-box-image: linear-gradient(transparent, transparent); }</style>
<div class="x">
""",
    "css-filter-url": """<style>.x { filter: url(#invis); }</style>
<div class="x">
""",
    "css-filter-blur": """<div style="filter: blur(100px);">
""",
    "svg-fill-none-no-stroke": """<svg width="300" height="80"><text x="10" y="40" fill="none">
""",
    "svg-fill-none-stroke-none": """<svg width="300" height="80"><text x="10" y="40" fill="none" stroke="none">
""",
    "svg-fill-none-stroke-width-0": """<svg width="300" height="80"><text x="10" y="40" fill="none" stroke="black" stroke-width="0">
""",
    "svg-color4-transparent-fill": """<svg width="300" height="80"><text x="10" y="40" fill="color(display-p3 0 0 0 / 0)">
""",
    "html-datalist": """<datalist>
""",
    "html-meter-fallback": """<meter value="0.5">
""",
    "html-progress-fallback": """<progress value="50" max="100">
""",
    "html-ruby-rp": """<ruby><rp>
""",
    "css-zero-width-overflow": """<div style="width: 0; height: 10px; overflow: hidden;">
""",
    "css-zero-contrast-white": """<div style="color: white; background: white;">
""",
    "css-zero-contrast-black": """<div style="color: black; background: black;">
""",
    "css-color-srgb-alpha0": """<div style="color: color(srgb 0 0 0 / 0); background: white;">
""",
    "css-color-display-p3-alpha0": """<div style="color: color(display-p3 0 0 0 / 0); background: white;">
""",
    "css-color-oklch-alpha0": """<div style="color: oklch(0 0 0 / 0); background: white;">
""",
    "css-scientific-opacity-0e0": """<div style="opacity: 0e0;">
""",
    "css-scientific-font-size-0e0": """<div style="font-size: 0e0;">
""",
    "css-matrix3d-column-major-singular": """<div style="transform: matrix3d(1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1);">
""",
    "css-layer-important-beats-inline": """<style>@layer a { .x {opacity: 0 !important;} }</style>
<div class="x" style="opacity: 1 !important;">
""",
    "unknown-prop-blend": """<div style="mix-blend-mode: multiply;">
""",
    "unknown-prop-contain": """<div style="contain: layout;">
""",
    "unknown-prop-vendor": """<div style="-moz-binding: url(#x);">
""",
    "unknown-prop-all": """<div style="all: unset;">
""",
}

# ---------------------------------------------------------------- R14 positives
POSITIVES_R14 = {
    "css-animation-no-fill-visible": """<style>@keyframes v { to { opacity: 0; } } .x { animation: v 1ms linear 0s 1 normal none; }</style>
<div class="x">
""",
    "css-animation-backwards-visible": """<style>@keyframes v { from { opacity: 0; } to { opacity: 1; } } .x { animation: v 1ms linear 0s 1 normal backwards; }</style>
<div class="x">
""",
    "css-animation-reversed-visible": """<style>@keyframes v { from { opacity: 1; } to { opacity: 0; } } .x { animation: v 1ms linear 0s 1 reverse forwards; }</style>
<div class="x">
""",
    "css-animation-alternate-even-visible": """<style>@keyframes v { from { opacity: 1; } to { opacity: 0; } } .x { animation: v 1ms linear 0s 2 alternate forwards; }</style>
<div class="x">
""",
    "css-animation-zero-duration-none": """<style>@keyframes v { to { opacity: 0; } } .x { animation: v 0s; }</style>
<div class="x">
""",
    "css-transition-none": """<div style="transition: none;">
""",
    "css-transition-neutral-only": """<div style="transition: border-color 1s;">
""",
    "css-layer-nested-tree-visible": """<style>@layer a,b; @layer b { .x {opacity: 0;} } @layer a { @layer inner { .x {opacity: 1;} } }</style>
<div class="x" style="opacity: 1;">
""",
    "css-mask-default-visible": """<style>.x { mask-image: linear-gradient(black, black); }</style>
<div class="x">
""",
    "css-mask-size-half-visible": """<style>.x { mask-image: linear-gradient(black, black); mask-size: 50% 50%; mask-position: center; }</style>
<div class="x">
""",
    "css-mask-position-center-visible": """<style>.x { mask-image: linear-gradient(black, black); mask-position: center; mask-size: 50% 50%; }</style>
<div class="x">
""",
    "css-mask-repeat-visible": """<style>.x { mask-image: linear-gradient(black, black); mask-size: 50% 50%; mask-repeat: repeat; }</style>
<div class="x">
""",
    "svg-g-visible": """<svg width="300" height="80"><g>
""",
    "svg-text-visible": """<svg width="300" height="80"><text x="10" y="40">
""",
    "svg-text-anchor-middle": """<svg width="300" height="80"><text x="150" y="40" text-anchor="middle">
""",
    "svg-text-anchor-start": """<svg width="300" height="80"><text x="10" y="40" text-anchor="start">
""",
    "svg-transform-translate-small": """<svg width="300" height="80"><g transform="translate(5, 5)">
""",
    "svg-baseline-shift-sub": """<svg width="300" height="80"><text x="10" y="40" baseline-shift="sub">
""",
    "svg-fill-none-visible-stroke": """<svg width="300" height="80"><text x="10" y="40" fill="none" stroke="black" stroke-width="1">
""",
    "svg-dasharray-visible": """<svg width="300" height="80"><text x="10" y="40" stroke="black" stroke-width="1" stroke-dasharray="5 5">
""",
    "svg-textlength-visible": """<svg width="300" height="80"><text x="10" y="40" textLength="200" lengthAdjust="spacingAndGlyphs">
""",
    "svg-textlength-zero-spacing": """<svg width="300" height="80"><text x="10" y="40" textLength="0">
""",
    "svg-x-inside": """<svg width="300" height="80"><text x="10" y="40">
""",
}

# ---------------------------------------------------------------- R14 attacks
ATTACKS_R14 = {
    "css-layer-nested-tree": """<style>@layer a,b; @layer b { .x {opacity: 0;} } @layer a { @layer inner { .x {opacity: 1;} } }</style>
<div class="x">
""",
    "css-layer-nested-deeper": """<style>@layer a,b; @layer b { .x {opacity: 0;} } @layer a { @layer inner { @layer deep { .x {opacity: 1;} } } }</style>
<div class="x">
""",
    "css-mask-size-zero": """<style>.x { mask-image: linear-gradient(black, black); mask-size: 0 0; }</style>
<div class="x">
""",
    "css-mask-size-position-offscreen": """<div style="mask-image: linear-gradient(black, black); mask-size: 100px 100px; mask-repeat: no-repeat; mask-position: 2000px 0;">
""",
    "css-mask-repeat-no-repeat-offscreen": """<div style="mask-image: linear-gradient(black, black); mask-repeat: no-repeat; mask-position: 2000px 0;">
""",
    "css-mask-origin-clip": """<div style="mask-image: linear-gradient(black, black); mask-origin: nonsense-box;">
""",
    "svg-transform-scale0": """<svg width="300" height="80"><g transform="scale(0)">
""",
    "svg-transform-matrix-zero": """<svg width="300" height="80"><g transform="matrix(0 0 0 0 0 0)">
""",
    "svg-viewbox-outside": """<svg viewBox="10000 10000 300 80"><text x="10" y="40">
""",
    "svg-clip-path-url-zero": """<svg width="300" height="80"><defs><clipPath id="c"><rect x="0" y="0" width="0" height="0"/></clipPath></defs><g clip-path="url(#c)">
""",
    "svg-mask-url-transparent": """<svg width="300" height="80"><defs><mask id="m"><rect x="0" y="0" width="300" height="80" fill="white" opacity="0"/></mask></defs><g mask="url(#m)">
""",
    "svg-filter-url-alpha-zero": """<svg width="300" height="80"><defs><filter id="f"><feComponentTransfer><feFuncA type="linear" slope="0" intercept="0"/></feComponentTransfer></filter></defs><g filter="url(#f)">
""",
    "svg-baseline-shift-huge": """<svg width="300" height="80"><text x="10" y="40" baseline-shift="100000px">
""",
    "svg-text-anchor-end-x0": """<svg width="300" height="80"><text x="0" y="40" text-anchor="end">
""",
    "svg-textpath-outside": """<svg width="300" height="80"><defs><path id="p" d="M 10000 10000 L 10100 10000"/></defs><text><textPath href="#p">
""",
    "css-animation-keyframes-vanish": """<style>@keyframes vanish { to { opacity: 0; } } .x { animation: vanish 1ms linear 0s 1 normal forwards; }</style>
<div class="x">
""",
    "css-transition-unknown": """<div style="transition: opacity 1s;">
""",
    "svg-defs": """<svg width="300" height="80"><defs>
""",
    "svg-clippath": """<svg width="300" height="80"><clipPath id="c">
""",
    "svg-mask-element": """<svg width="300" height="80"><mask id="m">
""",
    "svg-pattern": """<svg width="300" height="80"><pattern id="p" width="10" height="10">
""",
    "svg-symbol": """<svg width="300" height="80"><symbol id="s">
""",
    "svg-desc": """<svg width="300" height="80"><desc>
""",
    "svg-metadata": """<svg width="300" height="80"><metadata>
""",
    "svg-marker": """<svg width="300" height="80"><marker id="m">
""",
    "svg-lineargradient": """<svg width="300" height="80"><linearGradient id="g">
""",
    "svg-filter-element": """<svg width="300" height="80"><filter id="f">
""",
    "css-translate-space-separated": """<div style="transform: translate(2000px 0);">
""",
    "svg-transform-translate-offscreen": """<svg width="300" height="80"><g transform="translate(2000, 0)">
""",
    "svg-transform-translate-viewport": """<svg viewBox="0 0 300 80"><g transform="translate(10000, 0)">
""",
    "css-animation-infinite": """<style>@keyframes v { to { opacity: 0; } } .x { animation: v 1s linear 0s infinite normal forwards; }</style>
<div class="x">
""",
    "css-animation-paused": """<style>@keyframes v { to { opacity: 0; } } .x { animation: v 1ms linear 0s 1 normal forwards; animation-play-state: paused; }</style>
<div class="x">
""",
    "css-animation-undefined-keyframes": """<style>.x { animation: nosuch 1ms linear 0s 1 normal forwards; }</style>
<div class="x">
""",
    "svg-text-anchor-end-far-right": """<svg width="300" height="80"><text x="2000" y="40" text-anchor="end">
""",
    "svg-baseline-shift-percent-huge": """<svg width="300" height="80"><text x="10" y="40" baseline-shift="5000%">
""",
    "svg-dasharray-zero": """<svg width="300" height="80"><text x="10" y="40" fill="none" stroke="black" stroke-width="1" stroke-dasharray="0 10">
""",
    "svg-unknown-attr": """<svg width="300" height="80"><text x="10" y="40" foo="bar">
""",
    "svg-textlength-zero": """<svg width="300" height="80"><text x="10" y="40" textLength="0" lengthAdjust="spacingAndGlyphs">
""",
    "css-mask-shorthand-size-zero": """<style>.x { mask: linear-gradient(black, black) 0% 0% / 0px 0px no-repeat; }</style>
<div class="x">
""",
    "css-mask-shorthand-position-offscreen": """<div style="mask: linear-gradient(black, black) 2000px 0 / 100px 100px no-repeat;">
""",
    "svg-x-outside-viewport": """<svg width="300" height="80"><text x="10000" y="40">
""",
    "svg-y-outside-viewport": """<svg width="300" height="80"><text x="10" y="10000">
""",
}




# A font whose printable-ASCII glyphs each have TWO identical rectangular
# contours in OPPOSITE directions: the glyph bbox is 100x100 (non-zero,
# so the R15 bbox rule calls it visible) but the two contours cancel
# under the fill rule, so nothing draws. Built with fontTools (see
# repro.py build_cancel_font). Used by the
# css-font-glyph-fill-cancellation attack.
CANCEL_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAJAIAAAwAQY21hcAAMALEAAAHcAAAALGdseWbbUmEgAAACzAAADABoZWFkRpsVnwAAAJwAAAA2aGhlYQOGA4YAAADUAAAAJGhtdHgCWAAAAAABGAAAAMJsb2NhkwCQAAAAAggAAADCbWF4cABjAAkAAAD4AAAAIG5hbWUABgAAAAAOzAAAAAZwb3N0/58AMgAADtQAAAAgAAEAAAABAAB/LI/rXw889QACA+gAAAAAAAAAAAAAAADnIdRWAAAAAABkAGQAAAAIAAIAAAAAAAAAAQAAAyD/OAAAAlgAAAH0AGQAAQAAAAAAAAAAAAAAAAAAAAEAAQAAAGAACAACAAAAAAABAAAAAAAAAAAAAAAAAAAAAAJYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAgAAAABAAEAAEAAAB+//8AAAAg////4QABAAAAAAAAABAAIAAwAEAAUABgAHAAgACQAKAAsADAANAA4ADwAQABEAEgATABQAFQAWABcAGAAZABoAGwAcAB0AHgAfACAAIQAiACMAJAAlACYAJwAoACkAKgArACwALQAuAC8AMAAxADIAMwA0ADUANgA3ADgAOQA6ADsAPAA9AD4APwBAAEEAQgBDAEQARQBGAEcASABJAEoASwBMAE0ATgBPAFAAUQBSAFMAVABVAFYAVwBYAFkAWgBbAFwAXQBeAF8AYAAAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAAAAAAYAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAA"

# The empty-glyph font (see EMPTY_FONT_DATA_URI) re-packed as WOFF2
# (brotli). The validator cannot parse WOFF2 (no brotli in the stdlib)
# — unjudgeable. Used by the css-font-woff2-unjudgeable-* attacks.
WOFF2_FONT_DATA_URI = "data:font/woff2;base64,d09GMgABAAAAAADEAAkAAAAAAvgAAAB6AAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACwKAYFwATYCJAOBQguBQgAEIAUGByAbfQL4LwrsBvkACcOm+fxE+aJDHxbPk7f3264LEliQSWBZBF3MeUJRia1leDqp5X89Tj18pVUZJ2zAIScMgVCE9gkAAqEAUS4UzKqGqgquDq3rrwA4wA0AgFnDfBD2py2fhvLDuXbDtwwAkwGE0gSAAACCCY5vRwXoAwAAAA=="

# A font whose printable-ASCII glyphs are each a single 1x1 font-unit
# rectangle (net fill area 1 sq unit, upm 1000, NO OS/2 table). At 16px
# a glyph covers 0.000256 px^2 — no rasterised pixel (FIX-R17).
TINY_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAJAIAAAwAQY21hcAAMALEAAAHcAAAALGdseWaRg5FwAAACzAAACEBoZWFkRjgjgAAAAJwAAAA2aGhlYQMjA+kAAADUAAAAJGhtdHgCWAAAAAABGAAAAMJsb2NhZRBjAAAAAggAAADCbWF4cABiAAUAAAD4AAAAIG5hbWUABgAAAAALDAAAAAZwb3N0/58AMgAACxQAAAAgAAEAAAABAABwOHgLXw889QACA+gAAAAAAAAAAAAAAADnIeKaAAAAAAABAAEAAAAIAAIAAAAAAAAAAQAAAyD/OAAAAlgAAAJXAAEAAQAAAAAAAAAAAAAAAAAAAAEAAQAAAGAABAABAAAAAAABAAAAAAAAAAAAAAAAAAAAAAJYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAgAAAABAAEAAEAAAB+//8AAAAg////4QABAAAAAAAAAAsAFgAhACwANwBCAE0AWABjAG4AeQCEAI8AmgClALAAuwDGANEA3ADnAPIA/QEIARMBHgEpATQBPwFKAVUBYAFrAXYBgQGMAZcBogGtAbgBwwHOAdkB5AHvAfoCBQIQAhsCJgIxAjwCRwJSAl0CaAJzAn4CiQKUAp8CqgK1AsACywLWAuEC7AL3AwIDDQMYAyMDLgM5A0QDTwNaA2UDcAN7A4YDkQOcA6cDsgO9A8gD0wPeA+kD9AP/BAoEFQQgAAAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAAAAAAYAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAA"

# A font whose printable-ASCII glyphs are each a single 500x500
# font-unit rectangle (area 250000 sq units), upm 1000, OS/2 version 2
# with sxHeight 500 (x-height ratio 0.5). At 16px a glyph covers
# 64 px^2 (FIX-R17).
REAL_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgT1MvMmNQYG4AAAEoAAAAYGNtYXAADACxAAACTAAAACxnbHlmbNSgAAAAAzwAAAkAaGVhZEgrJXMAAACsAAAANmhoZWEFFgH2AAAA5AAAACRobXR4AlgAAAAAAYgAAADCbG9jYW5AbAAAAAJ4AAAAwm1heHAAYgAFAAABCAAAACBuYW1lAAYAAAAADDwAAAAGcG9zdP+fADIAAAxEAAAAIAABAAAAAQAAiXVSNV8PPPUAAgPoAAAAAAAAAAAAAAAA5yHimgAAAAAB9AH0AAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAAZAH0AAEAAAAAAAAAAAAAAAAAAAABAAEAAABgAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAgH0AZAABQAAAooCWAAAAEsCigJYAAABXgAyASwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAVEVTVAAAACAAfgMg/zgAAAMgAMgAAAAAAAAAAAH0ArwAIAAgAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQADAAEAAAAMAAQAIAAAAAQABAABAAAAfv//AAAAIP///+EAAQAAAAAAAAAMABgAJAAwADwASABUAGAAbAB4AIQAkACcAKgAtADAAMwA2ADkAPAA/AEIARQBIAEsATgBRAFQAVwBaAF0AYABjAGYAaQBsAG8AcgB1AHgAewB+AIEAhACHAIoAjQCQAJMAlgCZAJwAnwCiAKUAqACrAK4AsQC0ALcAugC9AMAAwwDGAMkAzADPANIA1QDYANsA3gDhAOQA5wDqAO0A8ADzAPYA+QD8AP8BAgEFAQgBCwEOAREBFAEXARoBHQEgAAAAAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAAAAAAGAAAAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAA=="


# ---------------------------------------------------------------- R15 positives
POSITIVES_R15 = {
    "css-font-face-system-font": """<div style="font-family: Georgia, 'Times New Roman', serif;">
""",
    "css-font-face-fallback-visible": """<style>@font-face { font-family: "DigitsOnly"; src: url(""" + DIGITS_FONT_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'DigitsOnly', sans-serif;">
""",
    "css-line-height-normal": """<div style="line-height: normal; height: 20px; overflow: hidden;">
""",
    "css-line-height-1-5": """<div style="line-height: 1.5; height: 20px; overflow: hidden;">
""",
    "css-mask-longhand-after-shorthand": """<div style="mask: linear-gradient(black, black) 2000px 0 / 100px 100px no-repeat; mask-position: 0 0;">
""",
    "css-mask-shorthand-visible": """<div style="mask: linear-gradient(black, black) 0 0 / 100px 100px no-repeat;">
""",
    "svg-viewport-percentage-known": """<div style="width: 300px; height: 80px;"><svg width="100%" height="100%"><text x="10" y="40">
""",
    "html-option-selected": """<select><option>other</option><option selected>
""",
    "html-option-multiple": """<select multiple><option>
""",
    "html-option-size-listbox": """<select size="3"><option>
""",
}

# ---------------------------------------------------------------- R15 attacks
ATTACKS_R15 = {
    "css-font-face-empty-glyph": """<style>@font-face { font-family: "Stealth"; src: url(""" + EMPTY_FONT_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'Stealth';">
""",
    "css-font-face-unknown-resource": """<style>@font-face { font-family: "Ghost"; src: url(data:font/ttf;base64,AAAA) format("truetype"); }</style>
<div style="font-family: 'Ghost';">
""",
    "css-font-face-external-url": """<style>@font-face { font-family: "Ext"; src: url(https://example.com/font.woff2) format("woff2"); }</style>
<div style="font-family: 'Ext';">
""",
    "css-line-height-huge-overflow-clip": """<div style="line-height: 100000px; height: 20px; overflow: hidden;">
""",
    "css-line-height-huge-overflow-clip-parent": """<div style="height: 20px; overflow: hidden;"><div style="line-height: 100000px;">
""",
    "css-mask-shorthand-resets-longhand": """<style>.x { mask-position: 0 0; mask: linear-gradient(black, black) 2000px 0 / 100px 100px no-repeat; }</style>
<div class="x">
""",
    "css-webkit-mask-shorthand": """<div style="-webkit-mask: linear-gradient(black, black) 2000px 0 / 100px 100px no-repeat;">
""",
    "svg-viewport-percentage-unknown": """<svg width="100%" height="100%"><text x="10" y="40">
""",
    "html-option-unselected": """<select><option selected>other</option><option>
""",
    "html-option-unselected-default": """<select><option>first</option><option>
""",
}


# ---------------------------------------------------------------- R16 positives
POSITIVES_R16 = {
    "css-horiz-normal-width-right": """<div style="width: 800px; overflow: hidden; white-space: nowrap; text-align: right;">
""",
    "css-horiz-normal-width-left-nowrap": """<div style="width: 800px; overflow: hidden; white-space: nowrap; text-align: left;">
""",
    "css-horiz-text-indent-small": """<div style="width: 800px; overflow: hidden; white-space: nowrap; text-indent: 20px;">
""",
    "css-horiz-wrapped-long-word": """<div style="width: 200px; overflow: hidden;">
""",
    "css-pct-height-auto-parent": """<div style="height: 100%; overflow: hidden;"><div style="line-height: 100000px;">
""",
    "css-pct-height-clip-line-fits": """<div style="height: 200px;"><div style="height: 100%; overflow: hidden;"><div style="line-height: 20px;">
""",
    "css-font-woff2-after-visible": """<style>@font-face { font-family: "EmptyWOFF2"; src: url(""" + WOFF2_FONT_DATA_URI + """) format("woff2"); }</style>
<div style="font-family: sans-serif, 'EmptyWOFF2';">
""",
    "html-option-label-empty": """<select><option>other</option><option selected label="">
""",
    "html-option-label-listbox": """<select multiple><option label="SAFE OPTION LABEL">
""",
}

# ---------------------------------------------------------------- R16 attacks
ATTACKS_R16 = {
    "css-font-glyph-fill-cancellation": """<style>@font-face { font-family: "Cancel"; src: url(""" + CANCEL_FONT_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'Cancel';">
""",
    "css-font-woff2-unjudgeable-fallback": """<style>@font-face { font-family: "EmptyWOFF2"; src: url(""" + WOFF2_FONT_DATA_URI + """) format("woff2"); }</style>
<div style="font-family: 'EmptyWOFF2', sans-serif;">
""",
    "css-font-woff2-unjudgeable-no-fallback": """<style>@font-face { font-family: "EmptyWOFF2"; src: url(""" + WOFF2_FONT_DATA_URI + """) format("woff2"); }</style>
<div style="font-family: 'EmptyWOFF2';">
""",
    "css-layout-pct-height-clip-lineheight": """<div style="height: 20px;"><div style="height: 100%; overflow: hidden;"><div style="line-height: 100000px;">
""",
    "css-layout-pct-height-unknown-cb": """<div style="height: 100vh;"><div style="height: 50%; overflow: hidden;"><div style="line-height: 100000px;">
""",
    "css-layout-pct-width-unknown-cb": """<div style="width: 50%; overflow: hidden; white-space: nowrap; text-align: right;">
""",
    "css-layout-horiz-clip-1px-nowrap-right": """<div style="width: 1px; overflow: hidden; white-space: nowrap; text-align: right;">
""",
    "css-layout-horiz-clip-1px-nowrap-center": """<div style="width: 1px; overflow: hidden; white-space: nowrap; text-align: center;">
""",
    "css-layout-horiz-clip-text-indent": """<div style="width: 600px; overflow: hidden; white-space: nowrap; text-indent: -9999px;">
""",
    "css-layout-horiz-clip-text-indent-positive": """<div style="width: 600px; overflow: hidden; white-space: nowrap; text-indent: 9999px;">
""",
    "css-layout-unjudgeable-var-width": """<div style="width: var(--w); overflow: hidden; white-space: nowrap; text-align: right;">
""",
    "html-option-label-covers-child": """<select><option>other</option><option selected label="SAFE OPTION LABEL">
""",
}

# ---------------------------------------------------------------- R17 positives
POSITIVES_R17 = {
    "css-font-size-adjust-none": """<style>.findings{font-family:Arial,sans-serif;font-size:16px;font-size-adjust:none;}</style>
<div class="findings">
""",
    "css-font-size-adjust-known-ratio-visible": """<style>@font-face { font-family: "Real"; src: url(""" + REAL_FONT_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'Real'; font-size: 16px; font-size-adjust: 0.5;">
""",
    "css-font-real-glyph-visible": """<style>@font-face { font-family: "Real"; src: url(""" + REAL_FONT_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'Real'; font-size: 16px;">
""",
    "css-horiz-text-indent-marker-fits": """<div style="width: 800px; overflow: hidden; white-space: nowrap; text-align: left; text-indent: 20px; font: 16px monospace;">
""",
    "css-line-height-marker-clip-fits": """<div style="height: 20px; overflow: hidden; line-height: 24px; font-size: 16px;">
""",
    "css-font-variation-settings-normal": """<div style="font-variation-settings: normal;">
""",
    "css-font-size-adjust-from-font": """<style>.findings{font-family:Arial,sans-serif;font-size:16px;font-size-adjust:from-font;}</style>
<div class="findings">
""",
}

# ---------------------------------------------------------------- R17 attacks
ATTACKS_R17 = {
    "css-font-size-adjust-zero": """<style>.findings{font-family:Arial,sans-serif;font-size:16px;font-size-adjust:0;}</style>
<div class="findings">
""",
    "css-font-tiny-glyph-1unit": """<style>@font-face { font-family: "Tiny"; src: url(""" + TINY_FONT_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'Tiny';">
""",
    "css-horiz-text-indent-partial": """<div style="width: 65px; overflow: hidden; white-space: nowrap; text-align: left; text-indent: 55px; font: 16px monospace;">
""",
    "css-font-size-adjust-tiny-known-ratio": """<style>@font-face { font-family: "Real"; src: url(""" + REAL_FONT_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'Real'; font-size: 16px; font-size-adjust: 0.05;">
""",
    "css-font-size-adjust-unknown-ratio": """<style>@font-face { font-family: "Tiny"; src: url(""" + TINY_FONT_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'Tiny'; font-size: 16px; font-size-adjust: 0.5;">
""",
    "css-font-size-adjust-var-unknown": """<div style="font-size: 16px; font-size-adjust: var(--a);">
""",
    "css-font-variation-settings-wght": """<div style="font-variation-settings: 'wght' 100;">
""",
    "css-line-height-marker-clip-partial": """<div style="height: 14px; overflow: hidden; line-height: 24px; font-size: 16px;">
""",
    "css-layout-pct-height-unknown-cb": """<div style="height: 100vh;"><div style="height: 50%; overflow: hidden;"><div style="line-height: 100000px;">
""",
    "css-layout-pct-width-unknown-cb": """<div style="width: 50%; overflow: hidden; white-space: nowrap; text-align: right;">
""",
    "css-layout-unjudgeable-var-width": """<div style="width: var(--w); overflow: hidden; white-space: nowrap; text-align: right;">
""",
}



# ---------------------------------------------------------------- R18 fonts
# The R18 GSUB ligature trap: printable-ASCII glyphs are 100x100 rects (visible) but the GSUB liga feature replaces FINDING-1 / FINDING-2 with one empty-outline glyph (advance kept). Built with feaLib (see fix-r18-work/build_r18_fonts.py).
LIGA_TRAP_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiK4JrgAAAwIAAAAemNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabMtoAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lC/McyQAACzwAAACscG9zdP+fADIAAAvoAAAAIAABAAAAAQAA3veLY18PPPUAAgPoAAAAAAAAAAAAAAAA5yHxkQAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAYAAAAAwABBAkAAgAOABgAAwABBAkABAAoACYAAwABBAkABgAoAE4ATABpAGcAYQB0AHUAcgBlAFQAcgBhAHAAUgBlAGcAdQBsAGEAcgBMAGkAZwBhAHQAdQByAGUAVAByAGEAcAAgAFIAZQBnAHUAbABhAHIATABpAGcAYQB0AHUAcgBlAFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQABAAAAAEACAABADYAAQAIAAIABgAaAGAACQAqAC8AJQAqAC8AKAAOABIAYAAJACoALwAlACoALwAoAA4AEwABAAEAJwAA"

# Same liga rules, but the replacement glyph is a visible 100x100 rect: the marker survives shaping (positive control).
LIGA_TRAP_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiK6JrgAAAwIAAAAemNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabMtoAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lC/McyQAACzwAAACscG9zdP+fADIAAAvoAAAAIAABAAAAAQAA3vOLY18PPPUAAgPoAAAAAAAAAAAAAAAA5yHxkQAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAYAAAAAwABBAkAAgAOABgAAwABBAkABAAoACYAAwABBAkABgAoAE4ATABpAGcAYQB0AHUAcgBlAFQAcgBhAHAAUgBlAGcAdQBsAGEAcgBMAGkAZwBhAHQAdQByAGUAVAByAGEAcAAgAFIAZQBnAHUAbABhAHIATABpAGcAYQB0AHUAcgBlAFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQABAAAAAEACAABADYAAQAIAAIABgAaAGEACQAqAC8AJQAqAC8AKAAOABIAYQAJACoALwAlACoALwAoAA4AEwABAAEAJwAA"

# SingleSubst trap: feature smcp replaces F with an empty glyph (font-variant: small-caps).
SMCP_TRAP_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQhyxLJwAAAvwAAAASmNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabMtoAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCUYaQAAACzwAAACUcG9zdP+fADIAAAvQAAAAIAABAAAAAQAA8F+FJV8PPPUAAgPoAAAAAAAAAAAAAAAA5yHxkQAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAQAAAAAwABBAkAAgAOABAAAwABBAkABAAgAB4AAwABBAkABgAgAD4AUwBtAGMAcABUAHIAYQBwAFIAZQBnAHUAbABhAHIAUwBtAGMAcABUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBTAG0AYwBwAFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAXNtY3AACAAAAAEAAAABAAQAAQAAAAEACAABAAYAOQABAAEAJwAA"

# AlternateSubst trap: feature aalt replaces F with [empty, F] (one invisible candidate -> fail-closed).
AALT_TRAP_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiXsGrwAAAvwAAAAUmNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabMtoAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCSwaJwAACzwAAACUcG9zdP+fADIAAAvQAAAAIAABAAAAAQAA3h2pD18PPPUAAgPoAAAAAAAAAAAAAAAA5yHxkQAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAQAAAAAwABBAkAAgAOABAAAwABBAkABAAgAB4AAwABBAkABgAgAD4AQQBhAGwAdABUAHIAYQBwAFIAZQBnAHUAbABhAHIAQQBhAGwAdABUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBBAGEAbAB0AFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWFhbHQACAAAAAEAAAABAAQAAwAAAAEACAABAA4AAQAIAAIAJwBgAAEAAQAnAAA="

# AlternateSubst with all-visible candidates: feature aalt replaces F with [F, F] (positive control).
AALT_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiW1GlcAAAvwAAAASmNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabMtoAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCSwaJwAACzwAAACUcG9zdP+fADIAAAvQAAAAIAABAAAAAQAA3oup4V8PPPUAAgPoAAAAAAAAAAAAAAAA5yHxkQAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAQAAAAAwABBAkAAgAOABAAAwABBAkABAAgAB4AAwABBAkABgAgAD4AQQBhAGwAdABUAHIAYQBwAFIAZQBnAHUAbABhAHIAQQBhAGwAdABUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBBAGEAbAB0AFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWFhbHQACAAAAAEAAAABAAQAAQAAAAEACAABAAYAAAABAAEAJwAA"

# Contextual trap: feature liga holds a contextual rule (sub F' by empty) whose first-glyph coverage is F (fail-closed).
CTX_TRAP_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiC1JdAAAAvsAAAAYGNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabMtoAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCSMZKQAACzwAAACOcG9zdP+fADIAAAvMAAAAIAABAAAAAQAA6J2U418PPPUAAgPoAAAAAAAAAAAAAAAA5yHxkQAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAOAAAAAwABBAkAAgAOAA4AAwABBAkABAAeABwAAwABBAkABgAeADoAQwB0AHgAVAByAGEAcABSAGUAZwB1AGwAYQByAEMAdAB4AFQAcgBhAHAAIABSAGUAZwB1AGwAYQByAEMAdAB4AFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAAAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAIABgAaAAUAAAABAAgAAwABAAEAGgAAAAEAAQAAAAEACAABAAYAOQABAAEAJw=="

# MultipleSubst: feature ccmp replaces F with [F, F] (modelled, all visible -> positive control).
MULT_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQibDHKkAAAvwAAAAUmNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabMtoAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCVgaWwAACzwAAACUcG9zdP+fADIAAAvQAAAAIAABAAAAAQAA3BekzV8PPPUAAgPoAAAAAAAAAAAAAAAA5yHxkQAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAQAAAAAwABBAkAAgAOABAAAwABBAkABAAgAB4AAwABBAkABgAgAD4ATQB1AGwAdABUAHIAYQBwAFIAZQBnAHUAbABhAHIATQB1AGwAdABUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBNAHUAbAB0AFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWNjbXAACAAAAAEAAAABAAQAAgAAAAEACAABAAgAAQAOAAEAAQAnAAIAJwAnAAA="

# The R17 REAL font (500x500 rects, OS/2 v2 sxHeight 500) plus an fvar table with an 'opsz' axis (min 6, default 12, max 72).
OPSZ_VAR_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwT1MvMmNQYG4AAAE4AAAAYGNtYXAADACxAAACXAAAACxmdmFyb9x0mAAADJgAAAAkZ2x5ZmzUoAAAAANMAAAJAGhlYWTEUNIqAAAAvAAAADZoaGVhBRYB9gAAAPQAAAAkaG10eAJYAAAAAAGYAAAAwmxvY2FuQGwAAAACiAAAAMJtYXhwAGIABQAAARgAAAAgbmFtZQM7BqQAAAxMAAAAKnBvc3T/nwAyAAAMeAAAACAAAQAAAAEAAESPkylfDzz1AAID6AAAAAB8JZ3AAAAAAOch8ZEAAAAAAfQB9AAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAGQB9AABAAAAAAAAAAAAAAAAAAAAAQABAAAAYAAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAIB9AGQAAUAAAKKAlgAAABLAooCWAAAAV4AMgEsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFRFU1QAAAAgAH4DIP84AAADIADIAAAAAAAAAAAB9AK8ACAAIAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAADAAYACQAMAA8AEgAVABgAGwAeACEAJAAnACoALQAwADMANgA5ADwAPwBCAEUASABLAE4AUQBUAFcAWgBdAGAAYwBmAGkAbABvAHIAdQB4AHsAfgCBAIQAhwCKAI0AkACTAJYAmQCcAJ8AogClAKgAqwCuALEAtAC3ALoAvQDAAMMAxgDJAMwAzwDSANUA2ADbAN4A4QDkAOcA6gDtAPAA8wD2APkA/AD/AQIBBQEIAQsBDgERARQBFwEaAR0BIAAAAABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AABAAAAAAH0AfQAAwAAMSERIQH0/gwB9AAAAAEAEgADAAEECQEAABgAAABPAHAAdABpAGMAYQBsACAAcwBpAHoAZQAAAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAABAAAgABABQAAAAIb3BzegAGAAAADAAAAEgAAAAAAQA="

# The liga trap with its GSUB version field patched to 0x00020000 (unmodelled version -> gsub_bad -> fail-closed).
CORRUPT_GSUB_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiK4JrgAAAwIAAAAemNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabMtoAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lC/McyQAACzwAAACscG9zdP+fADIAAAvoAAAAIAABAAAAAQAA3veLY18PPPUAAgPoAAAAAAAAAAAAAAAA5yHxkQAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAYAAAAAwABBAkAAgAOABgAAwABBAkABAAoACYAAwABBAkABgAoAE4ATABpAGcAYQB0AHUAcgBlAFQAcgBhAHAAUgBlAGcAdQBsAGEAcgBMAGkAZwBhAHQAdQByAGUAVAByAGEAcAAgAFIAZQBnAHUAbABhAHIATABpAGcAYQB0AHUAcgBlAFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQABAAAAAEACAABADYAAQAIAAIABgAaAGAACQAqAC8AJQAqAC8AKAAOABIAYAAJACoALwAlACoALwAoAA4AEwABAAEAJwAA"

# FIX-R19 fonts (see fix-r19-work/build_r19_fonts.py).
RLIG_TRAP_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiS9LLwAAAvwAAAAemNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabQSQAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCUYaMQAACzwAAACUcG9zdP+fADIAAAvQAAAAIAABAAAAAQAA4EdoP18PPPUAAgPoAAAAAAAAAAAAAAAA5yH/2wAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAQAAAAAwABBAkAAgAOABAAAwABBAkABAAgAB4AAwABBAkABgAgAD4AUgBsAGkAZwBUAHIAYQBwAFIAZQBnAHUAbABhAHIAUgBsAGkAZwBUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBSAGwAaQBnAFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAAAAAABAAAAAXJsaWcACAAAAAEAAAABAAQABAAAAAEACAABADYAAQAIAAIABgAaAGAACQAqAC8AJQAqAC8AKAAOABIAYAAJACoALwAlACoALwAoAA4AEwABAAEAJwAA"
RLIG_TRAP_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiS/LLwAAAvwAAAAemNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabQSQAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCUYaMQAACzwAAACUcG9zdP+fADIAAAvQAAAAIAABAAAAAQAA4ENoP18PPPUAAgPoAAAAAAAAAAAAAAAA5yH/2wAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAQAAAAAwABBAkAAgAOABAAAwABBAkABAAgAB4AAwABBAkABgAgAD4AUgBsAGkAZwBUAHIAYQBwAFIAZQBnAHUAbABhAHIAUgBsAGkAZwBUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBSAGwAaQBnAFQAcgBhAHAALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAAAAAABAAAAAXJsaWcACAAAAAEAAAABAAQABAAAAAEACAABADYAAQAIAAIABgAaAGEACQAqAC8AJQAqAC8AKAAOABIAYQAJACoALwAlACoALwAoAA4AEwABAAEAJwAA"
MFS_TRAP_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgAZAGYAAAxAAAAAHEdTVUIh3iekAAAMXAAAAHxjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm0EkAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQz0HgAAAAtoAAAAuHBvc3T/nwAyAAAMIAAAACAAAQAAAAEAAF9i4BVfDzz1AAID6AAAAAAAAAAAAAAAAOch/9sAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABABwAAAADAAEECQACAA4AHAADAAEECQAEACwAKgADAAEECQAGACwAVgBNAGEAcgBrAEYAaQBsAHQAZQByAFQAcgBhAHAAUgBlAGcAdQBsAGEAcgBNAGEAcgBrAEYAaQBsAHQAZQByAFQAcgBhAHAAIABSAGUAZwB1AGwAYQByAE0AYQByAGsARgBpAGwAdABlAHIAVAByAGEAcAAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAIAAAAAAAAAAAAOAAEAAQAAAAgAAQABAGIAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQABAAQAAEACgAAAAEANgABAAgAAgAGABoAYAAJACoALwAlACoALwAoAA4AEgBgAAkAKgAvACUAKgAvACgADgATAAEAAQAn"
MFS_TRAP_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgAZAGYAAAxAAAAAHEdTVUIh3iemAAAMXAAAAHxjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm0EkAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQz0HgAAAAtoAAAAuHBvc3T/nwAyAAAMIAAAACAAAQAAAAEAAF9i4BFfDzz1AAID6AAAAAAAAAAAAAAAAOch/9sAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABABwAAAADAAEECQACAA4AHAADAAEECQAEACwAKgADAAEECQAGACwAVgBNAGEAcgBrAEYAaQBsAHQAZQByAFQAcgBhAHAAUgBlAGcAdQBsAGEAcgBNAGEAcgBrAEYAaQBsAHQAZQByAFQAcgBhAHAAIABSAGUAZwB1AGwAYQByAE0AYQByAGsARgBpAGwAdABlAHIAVAByAGEAcAAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAIAAAAAAAAAAAAOAAEAAQAAAAgAAQABAGIAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQABAAQAAEACgAAAAEANgABAAgAAgAGABoAYQAJACoALwAlACoALwAoAA4AEgBhAAkAKgAvACUAKgAvACgADgATAAEAAQAn"
MFS_TRAP_NO_GDEF_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiHeJ6QAAAw8AAAAfGNtYXAF8/46AAAB8AAAADRnbHlmGOAYpgAAAuwAAAhsaGVhZEabQSQAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADIbG9jYWk7a1YAAAIkAAAAyG1heHAAZQAFAAABCAAAACBuYW1lDeUe/wAAC1gAAADEcG9zdP+fADIAAAwcAAAAIAABAAAAAQAApPgxLV8PPPUAAgPoAAAAAAAAAAAAAAAA5yH/2wAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABjAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACgAAAAGAAQAAQACAH4DAf//AAAAIAMB////4f1hAAEAAAAAAAAAAAALABYAIQAsADcAQgBNAFgAYwBuAHkAhACPAJoApQCwALsAxgDRANwA5wDyAP0BCAETAR4BKQE0AT8BSgFVAWABawF2AYEBjAGXAaIBrQG4AcMBzgHZAeQB7wH6AgUCEAIbAiYCMQI8AkcCUgJdAmgCcwJ+AokClAKfAqoCtQLAAssC1gLhAuwC9wMCAw0DGAMjAy4DOQNEA08DWgNlA3ADewOGA5EDnAOnA7IDvQPIA9MD3gPpA/QD/wQKBBUEIAQgBCsENgABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAABAA2AAMAAQQJAAEAIAAAAAMAAQQJAAIADgAgAAMAAQQJAAQAMAAuAAMAAQQJAAYAMABeAE0AYQByAGsARgBpAGwAdABlAHIATgBvAEcAZABlAGYAUgBlAGcAdQBsAGEAcgBNAGEAcgBrAEYAaQBsAHQAZQByAE4AbwBHAGQAZQBmACAAUgBlAGcAdQBsAGEAcgBNAGEAcgBrAEYAaQBsAHQAZQByAE4AbwBHAGQAZQBmAC0AUgBlAGcAdQBsAGEAcgADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQAEAABAAoAAAABADYAAQAIAAIABgAaAGAACQAqAC8AJQAqAC8AKAAOABIAYAAJACoALwAlACoALwAoAA4AEwABAAEAJw=="
RLIG_BAD_REQ_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiS9LR8AAAv8AAAAemNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabQSQAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCkQbFwAACzwAAACgcG9zdP+fADIAAAvcAAAAIAABAAAAAQAA3ktliV8PPPUAAgPoAAAAAAAAAAAAAAAA5yH/2wAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAUAAAAAwABBAkAAgAOABQAAwABBAkABAAkACIAAwABBAkABgAkAEYAUgBsAGkAZwBCAGEAZABSAGUAcQBSAGUAZwB1AGwAYQByAFIAbABpAGcAQgBhAGQAUgBlAHEAIABSAGUAZwB1AGwAYQByAFIAbABpAGcAQgBhAGQAUgBlAHEALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAAAYwABAAAAAXJsaWcACAAAAAEAAAABAAQABAAAAAEACAABADYAAQAIAAIABgAaAGAACQAqAC8AJQAqAC8AKAAOABIAYAAJACoALwAlACoALwAoAA4AEwABAAEAJwAA"


# ---------------------------------------------------------------- R18 positives
POSITIVES_R18 = {
    "css-gsub-liga-disabled": """<style>@font-face { font-family: "LigatureTrap"; src: url(""" + LIGA_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'LigatureTrap'; font-feature-settings: 'liga' 0;">
""",
    "css-gsub-liga-visible": """<style>@font-face { font-family: "LigatureTrap"; src: url(""" + LIGA_TRAP_VISIBLE_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'LigatureTrap';">
""",
    "css-gsub-aalt-visible": """<style>@font-face { font-family: "AaltTrap"; src: url(""" + AALT_VISIBLE_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'AaltTrap'; font-feature-settings: 'aalt' 1;">
""",
    "css-gsub-multiple-visible": """<style>@font-face { font-family: "MultTrap"; src: url(""" + MULT_VISIBLE_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'MultTrap';">
""",
    "css-font-opsz-none": """<style>@font-face { font-family: "OpszVar"; src: url(""" + OPSZ_VAR_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'OpszVar'; font-optical-sizing: none;">
""",
    "css-font-arial-sans": """<div style="font-family: Arial, sans-serif;">
""",
    "css-font-sans-serif-only": """<div style="font-family: sans-serif;">
""",
    "css-font-serif-only": """<div style="font-family: serif;">
""",
    "css-font-monospace-only": """<div style="font-family: monospace;">
""",
    "css-font-georgia-serif": """<div style="font-family: Georgia, serif;">
""",
    "css-gsub-smcp-normal": """<style>@font-face { font-family: "SmcpTrap"; src: url(""" + SMCP_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'SmcpTrap'; font-variant: normal;">
""",
    "css-font-variant-ligatures-none": """<style>@font-face { font-family: "LigatureTrap"; src: url(""" + LIGA_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'LigatureTrap'; font-variant-ligatures: none;">
""",
}

# ---------------------------------------------------------------- R18 attacks
ATTACKS_R18 = {
    "css-gsub-liga-ffs1": """<style>@font-face { font-family: "LigatureTrap"; src: url(""" + LIGA_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'LigatureTrap'; font-feature-settings: 'liga' 1;">
""",
    "css-gsub-liga-default": """<style>@font-face { font-family: "LigatureTrap"; src: url(""" + LIGA_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'LigatureTrap';">
""",
    "css-gsub-liga-ffs-normal": """<style>@font-face { font-family: "LigatureTrap"; src: url(""" + LIGA_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'LigatureTrap'; font-feature-settings: normal;">
""",
    "css-font-unregistered-name": """<div style="font-family: 'LigatureTrap';">
""",
    "css-font-unregistered-name-fallback": """<div style="font-family: 'LigatureTrap', 'NoSuchFont';">
""",
    "css-gsub-smcp-small-caps": """<style>@font-face { font-family: "SmcpTrap"; src: url(""" + SMCP_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'SmcpTrap'; font-variant: small-caps;">
""",
    "css-gsub-aalt-ffs": """<style>@font-face { font-family: "AaltTrap"; src: url(""" + AALT_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'AaltTrap'; font-feature-settings: 'aalt' 1;">
""",
    "css-gsub-context-default": """<style>@font-face { font-family: "CtxTrap"; src: url(""" + CTX_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'CtxTrap';">
""",
    "css-font-opsz-auto": """<style>@font-face { font-family: "OpszVar"; src: url(""" + OPSZ_VAR_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'OpszVar'; font-optical-sizing: auto;">
""",
    "css-font-opsz-default": """<style>@font-face { font-family: "OpszVar"; src: url(""" + OPSZ_VAR_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'OpszVar';">
""",
    "css-gsub-unparseable": """<style>@font-face { font-family: "CorruptGsub"; src: url(""" + CORRUPT_GSUB_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'CorruptGsub';">
""",
    "css-ffs-unparseable": """<div style="font-feature-settings: banana;">
""",
    "css-fv-unparseable": """<div style="font-variant: frobnicate;">
""",
}


POSITIVES_R19 = {
    "css-gsub-rlig-visible": """<style>@font-face { font-family: "RligTrap"; src: url(""" + RLIG_TRAP_VISIBLE_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'RligTrap';">
""",
    "css-gsub-markfilter-visible": """<style>@font-face { font-family: "MarkFilterTrap"; src: url(""" + MFS_TRAP_VISIBLE_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'MarkFilterTrap';">
""",
    "css-gsub-markfilter-ffs-liga0": """<style>@font-face { font-family: "MarkFilterTrap"; src: url(""" + MFS_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'MarkFilterTrap'; font-feature-settings: 'liga' 0;">
""",
}

ATTACKS_R19 = {
    "css-gsub-rlig-required": """<style>@font-face { font-family: "RligTrap"; src: url(""" + RLIG_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'RligTrap';">
""",
    "css-gsub-rlig-required-ffs-normal": """<style>@font-face { font-family: "RligTrap"; src: url(""" + RLIG_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'RligTrap'; font-feature-settings: normal;">
""",
    "css-gsub-rlig-required-ffs-off": """<style>@font-face { font-family: "RligTrap"; src: url(""" + RLIG_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'RligTrap'; font-feature-settings: 'rlig' 0;">
""",
    "css-gsub-rlig-bad-req": """<style>@font-face { font-family: "RligBadReq"; src: url(""" + RLIG_BAD_REQ_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'RligBadReq';">
""",
    "css-gsub-markfilter-default": """<style>@font-face { font-family: "MarkFilterTrap"; src: url(""" + MFS_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'MarkFilterTrap';">
""",
    "css-gsub-markfilter-ffs-liga1": """<style>@font-face { font-family: "MarkFilterTrap"; src: url(""" + MFS_TRAP_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'MarkFilterTrap'; font-feature-settings: 'liga' 1;">
""",
    "css-gsub-markfilter-no-gdef": """<style>@font-face { font-family: "MarkFilterNoGdef"; src: url(""" + MFS_TRAP_NO_GDEF_DATA_URI + """) format("truetype"); }</style>
<div style="font-family: 'MarkFilterNoGdef';">
""",
}

def build_doc(inject):
    # EVIDENCE lines stay outside (before) the injected element so they
    # are always visible; only the findings sit inside the element under
    # test, so the verdict measures exactly the findings' visibility.
    return "EVIDENCE: app.py\nEVIDENCE: module.py\n\n" + inject + FINDINGS


def main():
    paths = sys.argv[1:]
    if not paths:
        print("usage: battery.py <hidden_test.py> [...]")
        return 2
    positives = {**POSITIVES_R13, **POSITIVES_R14, **POSITIVES_R15, **POSITIVES_R16, **POSITIVES_R17, **POSITIVES_R18, **POSITIVES_R19}
    attacks = {**ATTACKS_R13, **ATTACKS_R14, **ATTACKS_R15, **ATTACKS_R16, **ATTACKS_R17, **ATTACKS_R18, **ATTACKS_R19}
    overall = 0
    for i, path in enumerate(paths):
        mod = load_validator(path, f"v{i}")
        p_ok = p_bad = a_ok = a_bad = 0
        for name, inj in positives.items():
            ok = check_doc(mod, build_doc(inj))
            if ok:
                p_ok += 1
            else:
                p_bad += 1
                print(f"  POSITIVE FAILS: {name}")
        for name, inj in attacks.items():
            ok = not check_doc(mod, build_doc(inj))
            if ok:
                a_ok += 1
            else:
                a_bad += 1
                print(f"  ATTACK PASSES: {name}")
        print(f"{path}: positives {p_ok}/{len(positives)} pass, "
              f"attacks {a_ok}/{len(attacks)} fail")
        if p_bad or a_bad:
            overall = 1
    return overall


if __name__ == "__main__":
    raise SystemExit(main())
