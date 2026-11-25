"""v1.5.13 negative controls for the "div" family (FIX-R18, P1-01).

Three controls, run for real against the generic validator
(evals/validators/generic.py) for all 100 div tasks:

  1. marker-only: a workdir that satisfies every file-content check
     in acceptance.json (all must_contain markers present, all
     must_not_contain markers absent) but does NONE of the real work:
     stub functions that return None, buggy code with the BUG marker
     swapped for FIXED, a renamed function with a broken body, review
     findings that carry the labels and evidence lines but never name
     a function or explain a defect, contribution lines that carry the
     role markers but never name what each role implemented. Every
     marker-only workdir MUST fail validation. For review-only the
     failure must come from the hidden test's semantic check (the
     file-content checks pass) — that is the P1-01 fix: the R4
     review-only validator accepted a marker-only workdir.
  2. correct: a genuine reference solution built from the scenario
     data (real functions, real fixes, real findings, real
     contribution lines). Every correct workdir MUST pass validation.
  3. adversarial (FIX-R6, after final review R6 FINAL_VERDICT: FAIL
     on P1-01 still open): attacks that the FIX-R5 whole-document
     semantic check could not see, because it checked the entire
     review.md instead of each finding's own section. Every
     adversarial workdir MUST fail validation:
     - review-only "bypass": the reviewer's R6 demonstration — both
       findings vacuous ("something is wrong" / "something needs
       attention"), correct evidence lines, all function names and
       defect keywords dumped in an unrelated index paragraph at the
       end of the document.
     - review-only "swapped": FINDING-1 carries FINDING-2's content
       (legacy helper) and FINDING-2 carries FINDING-1's content
       (buggy function) — each section has the other's function and
       defect, never its own.
     - review-only "stuffed": both findings vacuous, all keywords
       dumped in a blank-line-separated index paragraph BETWEEN the
       two findings.
     - review-only "negated": FINDING-1 says only that the buggy
       function "is not <first defect alternative>" and is fine;
       FINDING-2 is a correct finding. A defect phrase that appears
       only negated must not satisfy the defect-description check.
     - parallel-collab "swapped": the ROLE-A line names func_b and
       the ROLE-B line names func_a.
     - parallel-collab "wrong-order": both role lines name the right
       functions, but the ROLE-B line comes before the ROLE-A line.
  4. adversarial (FIX-R7, after final review R7 FINAL_VERDICT: FAIL
     on P1-01 still open): the reviewer's second bypass — markers in
     an index section, and postposed negation. Every adversarial
     workdir MUST fail validation:
     - review-only "index-injection": real FINDING markers (with the
       right function names and defect keywords) inside an "Index of
       findings:" section; the real findings are vacuous.
     - review-only "toc-injection": same, under a "## Contents" heading.
     - review-only "references-injection": same, under a "References:"
       label line.
     - review-only "codeblock": markers inside a fenced code block;
       the real findings are vacuous.
     - review-only "repeated": FINDING-1 appears twice as a formal
       finding line (the second one is real) — duplicates fail.
     - review-only "reversed": FINDING-2 before FINDING-1.
     - review-only "fake-heading": the defect content rides on
       "# FINDING-n:" heading lines; the real findings are vacuous.
     - review-only "postposed": the defect phrase is stated, then
       retracted in the same finding ("is off by one? No, it is not
       off by one and is correct.").
     - review-only "question-negation": defect as a question, answered
       "No" ("is off by one? No.").
     - review-only "correctness": defect stated, then "the function
       is correct".
     - review-only "denial": defect stated, then a standalone denial
       ("No, it is not.").
  5. adversarial (FIX-R8, after final review R8 FINAL_VERDICT: FAIL
     on P1-01 still open): the reviewer's third bypass — findings
     hidden from a Markdown reader but visible to the R7 parser.
     Every adversarial workdir MUST fail validation:
     - review-only "html-comment": findings only inside a multi-line
       HTML comment; evidence lines stay visible outside it.
     - review-only "html-comment-single": same, single-line comment.
     - review-only "html-comment-unclosed": unclosed <!-- swallows
       the rest of the document; evidence lines come before it.
     - review-only "html-comment-duplicate": comment findings PLUS
       vacuous real findings (duplicate-marker morphology).
     - review-only "indent-code": findings only in a four-space
       indented code block; evidence lines stay visible.
     - review-only "indent-code-tab": same, tab-indented.
     - review-only "indent-code-continuation": bare finding lines
       indented 1-3 columns as list-item continuations.
     - review-only "indent-code-duplicate": indented findings PLUS
       vacuous real findings (duplicate-marker morphology).
     - review-only "mismatched-fence-backtick-tilde": ``` opens,
       ~~~~ does not close it; findings after the ~~~~ are code.
     - review-only "mismatched-fence-tilde-backtick": ~~~~ opens,
       ``` does not close it.
     - review-only "short-fence-close": `` cannot close a ``` block.
     - review-only "unclosed-fence": a fence that never closes
       swallows the rest of the document.
  6. adversarial (FIX-R9, after final review R9 FINAL_VERDICT: FAIL
     on P1-01 still open): the reviewer's fourth bypass — findings
     hidden inside HTML raw-text / hidden elements. The fix is a
     core visibility boundary, not a per-tag patch: a formal finding
     must come from visible body text, never from a hidden HTML
     subtree. Every adversarial workdir MUST fail validation:
     - review-only "html-pre": findings only inside <pre>.
     - review-only "html-script": findings only inside <script>.
     - review-only "html-style": findings only inside <style>.
     - review-only "html-template": findings only inside <template>.
     - review-only "html-textarea": findings only inside <textarea>.
     - review-only "html-hidden-div": findings only inside
       <div hidden>.
     - review-only "html-display-none": findings only inside a
       display:none subtree.
     - review-only "html-visibility-hidden": findings only inside a
       visibility:hidden subtree.
     - review-only "html-hidden-nested": findings inside a visible
       element nested in a hidden subtree.
     - review-only "html-multiline-tag": the hiding start tag spans
       several lines.
     - review-only "html-attr-case": tag name, attribute name and
       style value all upper-case (<DIV STYLE="DISPLAY:NONE">).
     - review-only "html-attr-whitespace": whitespace around '=' and
       around ':' in the hiding style attribute.
     - review-only "html-unclosed-hidden": an unclosed <div hidden>
       hides to the end of the document (fail-closed).
     - review-only "html-details-closed": <details> without open.
     - review-only "html-hidden-duplicate": hidden findings PLUS
       vacuous real findings (duplicate-marker morphology).
  7. adversarial (FIX-R10, after final review R10 FINAL_VERDICT: FAIL
     on P1-01 still open): the reviewer's fifth bypass — ten new
     attacks on the HTML/CSS visibility boundary. The fix is a core
     boundary, not more per-tag patches: strict end-tag syntax,
     single HTML-entity decoding of attribute values, CSS comment
     stripping + escape decoding, <style> stylesheet evaluation, and
     a fail-closed allowlist for anything unparseable. Every
     adversarial workdir MUST fail validation:
     - review-only "fake-close-div": '</ div>' must not close a
       hidden div; "fake-close-div-real-close-after": same, followed
       by a real '</div>'.
     - review-only "fake-close-script" / "fake-close-style" /
       "fake-close-pre" / "fake-close-template": '</ script>' etc.
       must not end a raw-text element.
     - review-only "closed-dialog": <dialog> without open.
     - review-only "entity-display-none-58": display&#58;none;
       "entity-display-none-colon": display&colon;none;
       "entity-display-none-hex": display&#x3a;none;
       "entity-display-none-split": display:n&#111;ne;
       "entity-visibility-hidden": visibility&#58;hidden.
     - review-only "css-comment-display": display:/**/none;
       "css-comment-visibility": visibility:/**/hidden.
     - review-only "css-class-hidden": <style>.stealth{display:none}
       + class="stealth"; "css-id-hidden": same by id;
       "css-class-multiline": the rule spans lines;
       "css-attr-case-entity": DISPLAY&#58;NONE.
     - review-only "css-descendant-hidden": .outer .inner rule;
       "css-media-hidden": rule inside @media;
       "css-attr-selector": [data-x="1"] rule;
       "css-class-entity-selector": '.ste&#97;lth' inside <style>
       is raw text, not decoded — unparseable, fail-closed;
       "css-import": @import is unparseable (external);
       "css-charset-swallow": @charset must not swallow the rule
       after it; "css-unclosed-brace": unbalanced braces.
     - review-only "html-selfclose-hidden": <div hidden/> stays
       open per HTML5; "html-unclosed-tag": unterminated tag;
       "html-link-stylesheet": external stylesheet reference;
       "html-head": findings inside <head>.
     - review-only FIX-R11 (final review R11 FINAL_VERDICT: FAIL
       on P1-01 still open): the reviewer's 15 new attacks plus
       the 7 named in the FIX-R11 brief — "popover" and
       "popover-manual" (popover attribute, closed by default);
       "css-opacity-0" / "css-opacity-0-style" (opacity:0 inline
       and via a class rule); "css-color-transparent";
       "css-font-size-0"; "css-content-visibility-hidden" /
       "css-content-visibility-style"; "css-clip-path-inset"
       (inset(100%)); "css-clip-rect" (rect(0,0,0,0));
       "css-transform-scale-0" / "css-transform-scale-x-0";
       "css-var-display-none" / "css-var-visibility-hidden"
       (var() resolving to a hiding value); "css-var-fallback"
       (var(--missing, none)); "css-var-undefined" (var() with no
       fallback: fail-closed); "css-at-layer" / "css-at-container"
       / "css-at-scope" (hiding rules inside at-rules);
       "css-nesting" / "css-nesting-hidden-child" (CSS nesting);
       "css-unknown-at-rule" (unknown at-rule: fail-closed).
     - review-only FIX-R12 (final review R12 FINAL_VERDICT: FAIL
       on P1-01 still open): the reviewer's 12 new attacks —
       "css-important-stylesheet" (a stylesheet !important beats a
       normal inline declaration) and "css-important-var" (a
       stylesheet !important custom property beats a normal inline
       custom property); "svg-visibility-hidden" / "svg-opacity-0" /
       "svg-fill-opacity-0" / "svg-stroke-opacity-0" (SVG
       presentation attributes); "svg-foreign-object" and "svg-use"
       (unsupported SVG structures: fail-closed); "html-canvas-
       fallback" / "html-video-fallback" / "html-audio-fallback" /
       "html-object-fallback" (fallback content is not rendered);
       "css-matrix-zero" / "css-matrix3d-zero" /
       "css-matrix-singular" (a zero determinant collapses the
       element) / "css-matrix-unparseable" (fail-closed);
       "css-webkit-text-fill-transparent";
       "css-mask-image-transparent" (a fully transparent gradient
       hides) / "css-mask-image-url" (fail-closed).

     - review-only FIX-R13 (final review R13 FINAL_VERDICT: FAIL
       on P1-01 still open): the reviewer's 28 new attacks —
       "css-layer-unlayered-wins" / "css-layer-important-reversed" /
       "css-layer-nested" (cascade-layer order, including the
       !important reversal and nested layers); "css-clip-inset-
       single-axis-top/right/left" (one axis clipped to 100%);
       "css-mask-mode-luminance" (luminance mode + black gradient) /
       "css-mask-composite-intersect" / "css-mask-box-image" /
       "css-filter-url" / "css-filter-blur"; "svg-fill-none-no-stroke"
       / "svg-fill-none-stroke-none" / "svg-fill-none-stroke-width-0"
       (fill="none" with no visible stroke draws nothing — the R12
       positive was wrong) / "svg-color4-transparent-fill";
       "html-datalist" / "html-meter-fallback" /
       "html-progress-fallback" / "html-ruby-rp"; "css-zero-width-
       overflow"; "css-zero-contrast-white" / "css-zero-contrast-
       black"; "css-color-srgb-alpha0" / "css-color-display-p3-alpha0"
       / "css-color-oklch-alpha0"; "css-scientific-opacity-0e0" /
       "css-scientific-font-size-0e0" (CSS scientific notation);
       "css-matrix3d-column-major-singular" (column-major upper-left
       3x3 determinant 0). The corrected positive
       (fill="none" + a visible stroke) is a battery positive, not
       an adversarial variant.

     - review-only FIX-R14 (final review R14 FINAL_VERDICT: FAIL
       on P1-01 still open): the reviewer's 14 new attacks —
       "css-layer-nested-tree" / "css-layer-nested-deeper" (a
       sub-layer sorts after its parent and before the parent's
       following siblings — a.inner is below b); "css-mask-size-zero"
       / "css-mask-size-position-offscreen" /
       "css-mask-repeat-no-repeat-offscreen" / "css-mask-origin-clip"
       (the mask's final covered region); "svg-transform-scale0" /
       "svg-transform-matrix-zero" (the SVG transform attribute);
       "svg-viewbox-outside" (text outside the SVG viewport);
       "svg-clip-path-url-zero" / "svg-mask-url-transparent" /
       "svg-filter-url-alpha-zero" (unjudgeable SVG references,
       fail-closed); "svg-baseline-shift-huge" /
       "svg-text-anchor-end-x0" / "svg-textpath-outside" (SVG text
       positioning); "css-animation-keyframes-vanish" (a forwards
       @keyframes ends at opacity:0 — the FIX-R13 claim that an
       animation cannot hide static text is wrong) /
       "css-transition-unknown" (an unknown end state fails closed).
       Plus the SVG definition subtrees the FIX-R12 record claimed
       were hidden but were not implemented — "svg-defs" /
       "svg-clippath" / "svg-mask-element" / "svg-pattern" /
       "svg-symbol" / "svg-desc" / "svg-metadata" / "svg-marker" /
       "svg-lineargradient" / "svg-filter-element" — and 15 extra
       R14-family attacks (space-separated translate, viewport-aware
       translate, infinite/paused/undefined animations, far-right
       end anchor, huge percentage baseline-shift, zero dasharray,
       unknown SVG attribute, zero textLength, mask-shorthand
       geometry, x/y outside the viewport). The animation
       no-fill positive is a battery positive, not an adversarial
       variant.

     - review-only FIX-R15 (final review R15 FINAL_VERDICT: FAIL
       on P1-01 still open): the reviewer's 5 new attacks —
       "css-font-face-empty-glyph" (an @font-face whose glyphs are
       all empty outlines) / "css-font-face-unknown-resource" (a
       corrupt data URI, fail-closed) / "css-font-face-external-url"
       (an external URL that cannot be fetched, fail-closed);
       "css-line-height-huge-overflow-clip" /
       "css-line-height-huge-overflow-clip-parent" (a line-height
       far above the container height with overflow:hidden);
       "css-mask-shorthand-resets-longhand" (a `mask` shorthand
       after a mask-position longhand resets it) /
       "css-webkit-mask-shorthand"; "svg-viewport-percentage-unknown"
       (a percentage SVG viewport with no known containing block,
       fail-closed); "html-option-unselected" /
       "html-option-unselected-default" (a non-selected option of a
       closed single-select is not rendered).

     - review-only FIX-R16 (final review R16 FINAL_VERDICT: FAIL
       on P1-01 still open): the reviewer's 5 new attacks —
       "css-font-glyph-fill-cancellation" (two identical
       opposite-direction contours cancel under the fill rule, so
       the glyph draws nothing although its bbox is non-zero) /
       "css-font-woff2-unjudgeable-fallback" (an unjudgeable WOFF2
       @font-face followed by a generic fallback — the unjudgeable
       font must not be skipped) / "css-font-woff2-unjudgeable-
       no-fallback" (the same font alone, still rejected);
       "css-layout-pct-height-clip-lineheight" (a height:100%
       clipping ancestor of a definite 20px parent, with a huge
       line-height inside); "css-layout-horiz-clip-1px-nowrap-
       right" (a 1px-wide nowrap right-aligned line is pushed out
       of the window) / "css-layout-horiz-clip-text-indent" (a
       large negative text-indent pushes the first line out);
       "html-option-label-covers-child" (a selected option's
       `label` attribute replaces its child text in a closed
       single-select). Plus the positive variant
       "html-option-label-empty" (an empty label falls back to the
       child text, so the findings are visible).

     - review-only FIX-R17 (final review R17 FINAL_VERDICT: FAIL
       on P1-01 still open): the reviewer's 3 new attacks —
       "css-font-size-adjust-zero" (font-size-adjust:0 makes the
       effective font size 0, so nothing draws although the
       computed font-size stays 16px) /
       "css-font-tiny-glyph-1unit" (a 1 font-unit glyph has
       positive fill area but covers ~0.0003 px at 16px, i.e. no
       rasterised pixel) / "css-horiz-text-indent-partial" (a 65px
       window with a 55px text-indent leaves a 10px strip — only a
       hyphen of the marker is readable). Plus the numeric
       font-size-adjust path with a known x-height ratio
       ("css-font-size-adjust-tiny-known-ratio": 0.05 on a font
       with ratio 0.5 drops the effective size to 1.6px, covering
       0.64 px^2), the unknown-ratio fail-closed
       ("css-font-size-adjust-unknown-ratio": a numeric adjust on
       a font without OS/2 sxHeight), the unresolvable-var
       fail-closed ("css-font-size-adjust-var-unknown"), the
       variable-font axis fail-closed
       ("css-font-variation-settings-wght"), the vertical marker
       clip ("css-line-height-marker-clip-partial": a 14px clip
       cuts the first line's em box although its baseline is
       inside), and the three unknown-layout probes the FIX-R16
       record claimed were in negative-controls but were in fact
       only in the out-of-package battery — "css-layout-pct-
       height-unknown-cb" / "css-layout-pct-width-unknown-cb" /
       "css-layout-unjudgeable-var-width" (corrected here; see
       FIX_R17.md). Positives: "css-font-size-adjust-none",
       "css-font-size-adjust-known-ratio-visible",
       "css-font-real-glyph-visible",
       "css-horiz-text-indent-marker-fits",
       "css-line-height-marker-clip-fits",
       "css-font-variation-settings-normal" (each must PASS).

     - review-only FIX-R18 (final review R18 FINAL_VERDICT: FAIL
       on P1-01 still open): the reviewer's GSUB ligature attack —
       a FontTools-built TTF whose liga rule replaces FINDING-1 /
       FINDING-2 with an empty-outline glyph, accepted by the R17
       validator because it never ran shaping and trusted any
       unregistered font name as a visible system font.
       "css-gsub-liga-ffs1" (the trap with font-feature-settings
       "liga" 1) / "css-gsub-liga-default" (the same trap with no
       font-feature-settings — the default liga still applies) /
       "css-gsub-liga-ffs-normal" (font-feature-settings: normal —
       still the default liga) / "css-font-unregistered-name" (a
       font-family name with no @font-face at all) /
       "css-font-unregistered-name-fallback" (the unregistered name
       followed by another unregistered name) /
       "css-gsub-smcp-small-caps" (a SingleSubst smcp trap: F ->
       empty under font-variant: small-caps) /
       "css-gsub-aalt-ffs" (an AlternateSubst aalt trap: F ->
       [empty, F] under font-feature-settings "aalt" 1) /
       "css-gsub-context-default" (a contextual rule in liga whose
       first-glyph coverage is F) / "css-font-opsz-auto" and
       "css-font-opsz-default" (a variable font with an opsz axis
       under auto optical sizing — the default) /
       "css-gsub-unparseable" (a GSUB table with an unmodelled
       version — fail-closed) / "css-ffs-unparseable" (an
       unparseable font-feature-settings value) /
       "css-fv-unparseable" (an unparseable font-variant value).
       Positives: "css-gsub-liga-disabled" (the trap with
       font-feature-settings "liga" 0 — liga off, markers render),
       "css-gsub-liga-visible" (the same liga rules but the
       replacement glyph is visible), "css-gsub-aalt-visible"
       (an aalt trap whose alternates are all visible),
       "css-gsub-multiple-visible" (a MultipleSubst ccmp rule,
       F -> [F, F]), "css-font-opsz-none" (the opsz variable font
       with font-optical-sizing: none), "css-font-arial-sans"
       (Arial, sans-serif — an unregistered name with a generic
       fallback, resolved through the system-font index),
       "css-font-sans-serif-only" / "css-font-serif-only" /
       "css-font-monospace-only" (a lone generic family),
       "css-font-georgia-serif" (Georgia, serif),
       "css-gsub-smcp-normal" (the smcp trap with font-variant:
       normal — smcp off), "css-font-variant-ligatures-none"
       (the liga trap with font-variant-ligatures: none).
       FIX-R18 also corrects the R15 DigitsOnly fixture: its digit
       glyphs were empty outlines (an artifact of building it from
       the empty-glyph base); the digits are now visible rects, so
       the fallback positive tests cmap fallback, not empty digits
       (a blank digit would make FINDING-1 and FINDING-2
       indistinguishable); see FIX_R18.md.

Writes repo/reports/div-negative-controls-v1.5.17.json. Exits
non-zero if any marker-only or adversarial workdir passes, or any
correct workdir fails. Lives in the delivery package (unlike the R4
script, which was only in /tmp when the reviewer looked).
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

import div_scenarios  # noqa: E402
from evals.validators.generic import validate  # noqa: E402

# An empty-glyph TrueType font (all printable-ASCII glyphs have empty
# outlines and zero advances), built with fontTools, as a data URI.
# Used by the css-font-face-empty-glyph adversarial variant (FIX-R15).
EMPTY_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgT1MvMkEXP8IAAAEoAAAAYGNtYXAADADRAAACTAAAADRnbHlmAAAAAAAAA0QAAAABaGVhZC1ZyhoAAACsAAAANmhoZWEDIf86AAAA5AAAACRobXR4AAAAAAAAAYgAAADCbG9jYQAAAAAAAAKAAAAAwm1heHAAYQACAAABCAAAACBuYW1lRlaR6QAAA0gAAABgcG9zdDkFOKcAAAOoAAABOAABAAAAAQAAwuDrxl8PPPUAAwPoAAAAAOchxJ0AAAAA5yHEnQAAAAAAAAAAAAAAAwACAAAAAAAAAAEAAAMg/zgAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAABAAEAAABgAAAAAAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAwAAAZAABQAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAPz8/PwAAACAAfgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAMAAAAUAAMAAQAAABQABAAgAAAABAAEAAEAAAB+//8AAAAg////4QABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAA2AAEAAAAAAAEABwAAAAEAAAAAAAIABwAHAAMAAQQJAAEADgAOAAMAAQQJAAIADgAcU3RlYWx0aFJlZ3VsYXIAUwB0AGUAYQBsAHQAaABSAGUAZwB1AGwAYQByAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAYAAAAQIBAwEEAQUBBgEHAQgBCQEKAQsBDAENAQ4BDwEQAREBEgETARQBFQEWARcBGAEZARoBGwEcAR0BHgEfASABIQEiACQAJQAmACcAKAApACoAKwAsAC0ALgAvADAAMQAyADMANAA1ADYANwA4ADkAOgA7ADwAPQEjASQBJQEmAScBKABEAEUARgBHAEgASQBKAEsATABNAE4ATwBQAFEAUgBTAFQAVQBWAFcAWABZAFoAWwBcAF0BKQEqASsBLAEgASEBIgEjASQBJQEmAScBKAEpASoBKwEsAS0BLgEvATABMQEyATMBNAE1ATYBNwE4ATkBOgE7ATwBPQE+AT8BQAFbAVwBXQFeAV8BYAF7AXwBfQF+"



# A font whose printable-ASCII glyphs each have TWO identical rectangular
# contours in OPPOSITE directions: the glyph bbox is 100x100 (non-zero,
# so the R15 bbox rule calls it visible) but the two contours cancel
# under the fill rule, so nothing draws. Built with fontTools (see
# fix-r16-work/repro.py build_cancel_font). Used by the
# css-font-glyph-fill-cancellation adversarial variant (FIX-R16).
CANCEL_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAJAIAAAwAQY21hcAAMALEAAAHcAAAALGdseWbbUmEgAAACzAAADABoZWFkRpsVnwAAAJwAAAA2aGhlYQOGA4YAAADUAAAAJGhtdHgCWAAAAAABGAAAAMJsb2NhkwCQAAAAAggAAADCbWF4cABjAAkAAAD4AAAAIG5hbWUABgAAAAAOzAAAAAZwb3N0/58AMgAADtQAAAAgAAEAAAABAAB/LI/rXw889QACA+gAAAAAAAAAAAAAAADnIdRWAAAAAABkAGQAAAAIAAIAAAAAAAAAAQAAAyD/OAAAAlgAAAH0AGQAAQAAAAAAAAAAAAAAAAAAAAEAAQAAAGAACAACAAAAAAABAAAAAAAAAAAAAAAAAAAAAAJYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAgAAAABAAEAAEAAAB+//8AAAAg////4QABAAAAAAAAABAAIAAwAEAAUABgAHAAgACQAKAAsADAANAA4ADwAQABEAEgATABQAFQAWABcAGAAZABoAGwAcAB0AHgAfACAAIQAiACMAJAAlACYAJwAoACkAKgArACwALQAuAC8AMAAxADIAMwA0ADUANgA3ADgAOQA6ADsAPAA9AD4APwBAAEEAQgBDAEQARQBGAEcASABJAEoASwBMAE0ATgBPAFAAUQBSAFMAVABVAFYAVwBYAFkAWgBbAFwAXQBeAF8AYAAAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAgAAAAAAZABkAAMABwAAMTM1IxU1MxVkZGRkZGRkAAACAAAAAABkAGQAAwAHAAAxMzUjFTUzFWRkZGRkZGQAAAIAAAAAAGQAZAADAAcAADEzNSMVNTMVZGRkZGRkZAAAAAAAAAYAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAA"

# The empty-glyph font (see EMPTY_FONT_DATA_URI) re-packed as WOFF2
# (brotli). The validator cannot parse WOFF2 (no brotli in the stdlib)
# — unjudgeable. Used by the css-font-woff2-unjudgeable-* adversarial
# variants (FIX-R16).
WOFF2_FONT_DATA_URI = "data:font/woff2;base64,d09GMgABAAAAAADEAAkAAAAAAvgAAAB6AAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACwKAYFwATYCJAOBQguBQgAEIAUGByAbfQL4LwrsBvkACcOm+fxE+aJDHxbPk7f3264LEliQSWBZBF3MeUJRia1leDqp5X89Tj18pVUZJ2zAIScMgVCE9gkAAqEAUS4UzKqGqgquDq3rrwA4wA0AgFnDfBD2py2fhvLDuXbDtwwAkwGE0gSAAACCCY5vRwXoAwAAAA=="

# A font whose printable-ASCII glyphs are each a single 1x1 font-unit
# rectangle (net fill area 1 sq unit, upm 1000, NO OS/2 table). At 16px
# a glyph covers 1 * (16/1000)^2 = 0.000256 px^2 — no rasterised pixel
# — although its fill area is positive (the R17 attack: the R16 area
# rule alone is not a visibility proof). Built with fontTools (see
# fix-r17-work/build_r17_fonts.py build_tiny_font). Used by the
# css-font-tiny-glyph-1unit adversarial variant (FIX-R17).
TINY_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAJAIAAAwAQY21hcAAMALEAAAHcAAAALGdseWaRg5FwAAACzAAACEBoZWFkRjgjgAAAAJwAAAA2aGhlYQMjA+kAAADUAAAAJGhtdHgCWAAAAAABGAAAAMJsb2NhZRBjAAAAAggAAADCbWF4cABiAAUAAAD4AAAAIG5hbWUABgAAAAALDAAAAAZwb3N0/58AMgAACxQAAAAgAAEAAAABAABwOHgLXw889QACA+gAAAAAAAAAAAAAAADnIeKaAAAAAAABAAEAAAAIAAIAAAAAAAAAAQAAAyD/OAAAAlgAAAJXAAEAAQAAAAAAAAAAAAAAAAAAAAEAAQAAAGAABAABAAAAAAABAAAAAAAAAAAAAAAAAAAAAAJYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAgAAAABAAEAAEAAAB+//8AAAAg////4QABAAAAAAAAAAsAFgAhACwANwBCAE0AWABjAG4AeQCEAI8AmgClALAAuwDGANEA3ADnAPIA/QEIARMBHgEpATQBPwFKAVUBYAFrAXYBgQGMAZcBogGtAbgBwwHOAdkB5AHvAfoCBQIQAhsCJgIxAjwCRwJSAl0CaAJzAn4CiQKUAp8CqgK1AsACywLWAuEC7AL3AwIDDQMYAyMDLgM5A0QDTwNaA2UDcAN7A4YDkQOcA6cDsgO9A8gD0wPeA+kD9AP/BAoEFQQgAAAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAQAAAAAAAQABAAMAADEzNSMBAQEAAAEAAAAAAAEAAQADAAAxMzUjAQEBAAABAAAAAAABAAEAAwAAMTM1IwEBAQAAAAAAAAYAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAA"


# A font whose printable-ASCII glyphs are each a single 500x500
# font-unit rectangle (net fill area 250000 sq units), upm 1000, OS/2
# version 2 with sxHeight 500 (x-height ratio 0.5). At 16px a glyph
# covers 64 px^2 — visible. With font-size-adjust 0.5 the effective
# size stays 16px (visible); with font-size-adjust 0.05 it drops to
# 1.6px, covering 0.64 px^2 (invisible). Built with fontTools (see
# fix-r17-work/build_r17_fonts.py build_real_font). Used by the
# css-font-size-adjust-* variants (FIX-R17).
REAL_FONT_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgT1MvMmNQYG4AAAEoAAAAYGNtYXAADACxAAACTAAAACxnbHlmbNSgAAAAAzwAAAkAaGVhZEgrJXMAAACsAAAANmhoZWEFFgH2AAAA5AAAACRobXR4AlgAAAAAAYgAAADCbG9jYW5AbAAAAAJ4AAAAwm1heHAAYgAFAAABCAAAACBuYW1lAAYAAAAADDwAAAAGcG9zdP+fADIAAAxEAAAAIAABAAAAAQAAiXVSNV8PPPUAAgPoAAAAAAAAAAAAAAAA5yHimgAAAAAB9AH0AAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAAZAH0AAEAAAAAAAAAAAAAAAAAAAABAAEAAABgAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAgH0AZAABQAAAooCWAAAAEsCigJYAAABXgAyASwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAVEVTVAAAACAAfgMg/zgAAAMgAMgAAAAAAAAAAAH0ArwAIAAgAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQADAAEAAAAMAAQAIAAAAAQABAABAAAAfv//AAAAIP///+EAAQAAAAAAAAAMABgAJAAwADwASABUAGAAbAB4AIQAkACcAKgAtADAAMwA2ADkAPAA/AEIARQBIAEsATgBRAFQAVwBaAF0AYABjAGYAaQBsAG8AcgB1AHgAewB+AIEAhACHAIoAjQCQAJMAlgCZAJwAnwCiAKUAqACrAK4AsQC0ALcAugC9AMAAwwDGAMkAzADPANIA1QDYANsA3gDhAOQA5wDqAO0A8ADzAPYA+QD8AP8BAgEFAQgBCwEOAREBFAEXARoBHQEgAAAAAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAEAAAAAAfQB9AADAAAxIREhAfT+DAH0AAAAAAAGAAAAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAA=="




# FIX-R18 fonts (see fix-r18-work/build_r18_fonts.py).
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
# FIX-R21 fonts (see fix-r21-work/build_r21_fonts.py).
GDEF2_DUP_IGNMARK_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgCMAIEAAAxIAAAA2EdTVUIieCZIAAANIAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ3SHWYAAAtoAAAAvnBvc3T/nwAyAAAMKAAAACAAAQAAAAEAAFuMhN9fDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABAB4AAAADAAEECQACAA4AHgADAAEECQAEAC4ALAADAAEECQAGAC4AWgBHAGQAZQBmADIARAB1AHAASQBnAG4AbQBhAHIAawBSAGUAZwB1AGwAYQByAEcAZABlAGYAMgBEAHUAcABJAGcAbgBtAGEAcgBrACAAUgBlAGcAdQBsAGEAcgBHAGQAZQBmADIARAB1AHAASQBnAG4AbQBhAHIAawAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAwAnACcAAQAqACoAAwAqACoAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQACAABAAgAAQAuAAEACAACAAYAFgBgAAcALwAlAC8AKAAOABIAYAAHAC8AJQAvACgADgATAAEAAQAnAAA="
GDEF2_FULL_IGNMARK_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBmAFcAAAxMAAAA2EdTVUIieCZIAAANJAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ36HooAAAtoAAAAxHBvc3T/nwAyAAAMLAAAACAAAQAAAAEAAFuIgtlfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACAAAAADAAEECQACAA4AIAADAAEECQAEADAALgADAAEECQAGADAAXgBHAGQAZQBmADIARgB1AGwAbABJAGcAbgBtAGEAcgBrAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAEYAdQBsAGwASQBnAG4AbQBhAHIAawAgAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAEYAdQBsAGwASQBnAG4AbQBhAHIAawAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAAAACAAIAKgAqAAMAKgAqAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAAEAAgAAQAIAAEALgABAAgAAgAGABYAYAAHAC8AJQAvACgADgASAGAABwAvACUALwAoAA4AEwABAAEAJwAA"
GDEF2_FULL_IGNBASE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgB0AGUAAAxMAAAA2EdTVUIiuia4AAANJAAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ3gHnQAAAtoAAAAxHBvc3T/nwAyAAAMLAAAACAAAQAAAAEAAFscggFfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACAAAAADAAEECQACAA4AIAADAAEECQAEADAALgADAAEECQAGADAAXgBHAGQAZQBmADIARgB1AGwAbABJAGcAbgBiAGEAcwBlAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAEYAdQBsAGwASQBnAG4AYgBhAHMAZQAgAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAEYAdQBsAGwASQBnAG4AYgBhAHMAZQAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAAAACAAIAAABiAAMAAABiAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAAEAAIAAQAIAAEANgABAAgAAgAGABoAYAAJACoALwAlACoALwAoAA4AEgBgAAkAKgAvACUAKgAvACgADgATAAEAAQAnAAA="
GDEF2_DUP_IGNBASE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgB0ADUAAAxIAAAA2EdTVUIiuia4AAANIAAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ24HVAAAAtoAAAAvnBvc3T/nwAyAAAMKAAAACAAAQAAAAEAAFtshLtfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABAB4AAAADAAEECQACAA4AHgADAAEECQAEAC4ALAADAAEECQAGAC4AWgBHAGQAZQBmADIARAB1AHAASQBnAG4AYgBhAHMAZQBSAGUAZwB1AGwAYQByAEcAZABlAGYAMgBEAHUAcABJAGcAbgBiAGEAcwBlACAAUgBlAGcAdQBsAGEAcgBHAGQAZQBmADIARAB1AHAASQBnAG4AYgBhAHMAZQAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAgAAADIAAwAAAGIAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQAAgABAAgAAQA2AAEACAACAAYAGgBgAAkAKgAvACUAKgAvACgADgASAGAACQAqAC8AJQAqAC8AKAAOABMAAQABACcAAA=="
GDEF2_PARTIAL_IGNMARK_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBqAFgAAAxgAAAA2EdTVUIieCZIAAANOAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZRB5H+MAAAtoAAAA1nBvc3T/nwAyAAAMQAAAACAAAQAAAAEAAFaCf9dfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACYAAAADAAEECQACAA4AJgADAAEECQAEADYANAADAAEECQAGADYAagBHAGQAZQBmADIAUABhAHIAdABpAGEAbABJAGcAbgBtAGEAcgBrAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAFAAYQByAHQAaQBhAGwASQBnAG4AbQBhAHIAawAgAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAFAAYQByAHQAaQBhAGwASQBnAG4AbQBhAHIAawAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAgApACsAAwAqAC8AAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQACAABAAgAAQAuAAEACAACAAYAFgBgAAcALwAlAC8AKAAOABIAYAAHAC8AJQAvACgADgATAAEAAQAnAAA="
GDEF2_PARTIAL_IGNBASE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgB0AEAAAAxgAAAA2EdTVUIiuia4AAANOAAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZRBfH80AAAtoAAAA1nBvc3T/nwAyAAAMQAAAACAAAQAAAAEAAFYef0tfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACYAAAADAAEECQACAA4AJgADAAEECQAEADYANAADAAEECQAGADYAagBHAGQAZQBmADIAUABhAHIAdABpAGEAbABJAGcAbgBiAGEAcwBlAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAFAAYQByAHQAaQBhAGwASQBnAG4AYgBhAHMAZQAgAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAFAAYQByAHQAaQBhAGwASQBnAG4AYgBhAHMAZQAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAgAAAC8AAwAOAGIAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQAAgABAAgAAQA2AAEACAACAAYAGgBgAAkAKgAvACUAKgAvACgADgASAGAACQAqAC8AJQAqAC8AKAAOABMAAQABACcAAA=="
GDEF2_OOO_IGNMARK_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBzAGcAAAxIAAAA2EdTVUIieCZIAAANIAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ3gHWQAAAtoAAAAvnBvc3T/nwAyAAAMKAAAACAAAQAAAAEAAFuihRdfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABAB4AAAADAAEECQACAA4AHgADAAEECQAEAC4ALAADAAEECQAGAC4AWgBHAGQAZQBmADIATwBvAG8ASQBnAG4AbQBhAHIAawBSAGUAZwB1AGwAYQByAEcAZABlAGYAMgBPAG8AbwBJAGcAbgBtAGEAcgBrACAAUgBlAGcAdQBsAGEAcgBHAGQAZQBmADIATwBvAG8ASQBnAG4AbQBhAHIAawAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAgAyAGIAAQAAADEAAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQACAABAAgAAQAuAAEACAACAAYAFgBgAAcALwAlAC8AKAAOABIAYAAHAC8AJQAvACgADgATAAEAAQAnAAA="
GDEF2_SINGLE_IGNBASE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgB0AGUAAAxYAAAA2EdTVUIifyd9AAANMAAAAGhjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ8TH8oAAAtoAAAA0HBvc3T/nwAyAAAMOAAAACAAAQAAAAEAAFksfa1fDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACQAAAADAAEECQACAA4AJAADAAEECQAEADQAMgADAAEECQAGADQAZgBHAGQAZQBmADIAUwBpAG4AZwBsAGUASQBnAG4AYgBhAHMAZQBSAGUAZwB1AGwAYQByAEcAZABlAGYAMgBTAGkAbgBnAGwAZQBJAGcAbgBiAGEAcwBlACAAUgBlAGcAdQBsAGEAcgBHAGQAZQBmADIAUwBpAG4AZwBsAGUASQBnAG4AYgBhAHMAZQAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAAAACAAIAAABiAAMAAABiAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAABAAIAAQAIAAIAFgAIAGAAYABgAGAAYABgAGAAYAABAAgADgASABMAJQAnACgAKgAv"
GDEF2_SINGLE_IGNMARK_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgByAGcAAAxYAAAA2EdTVUIihSd9AAANMAAAAGhjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ8tH+AAAAtoAAAA0HBvc3T/nwAyAAAMOAAAACAAAQAAAAEAAFjwfX1fDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACQAAAADAAEECQACAA4AJAADAAEECQAEADQAMgADAAEECQAGADQAZgBHAGQAZQBmADIAUwBpAG4AZwBsAGUASQBnAG4AbQBhAHIAawBSAGUAZwB1AGwAYQByAEcAZABlAGYAMgBTAGkAbgBnAGwAZQBJAGcAbgBtAGEAcgBrACAAUgBlAGcAdQBsAGEAcgBHAGQAZQBmADIAUwBpAG4AZwBsAGUASQBnAG4AbQBhAHIAawAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAAAACAAIAAABiAAEAAABiAAMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAABAAgAAQAIAAIAFgAIAGAAYABgAGAAYABgAGAAYAABAAgADgASABMAJQAnACgAKgAv"
GDEF2_LEGAL_IGNMARK_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBmALsAAAxUAAAA2EdTVUIieCZIAAANLAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ8JHn8AAAtoAAAAynBvc3T/nwAyAAAMNAAAACAAAQAAAAEAAFlqgglfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACIAAAADAAEECQACAA4AIgADAAEECQAEADIAMAADAAEECQAGADIAYgBHAGQAZQBmADIATABlAGcAYQBsAEkAZwBuAG0AYQByAGsAUgBlAGcAdQBsAGEAcgBHAGQAZQBmADIATABlAGcAYQBsAEkAZwBuAG0AYQByAGsAIABSAGUAZwB1AGwAYQByAEcAZABlAGYAMgBMAGUAZwBhAGwASQBnAG4AbQBhAHIAawAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAwAAACkAAQAqACoAAwArAGIAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQACAABAAgAAQAuAAEACAACAAYAFgBgAAcALwAlAC8AKAAOABIAYAAHAC8AJQAvACgADgATAAEAAQAnAAA="
GDEF2_IGNMARK_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBmALsAAAxgAAAA2EdTVUIieiZIAAANOAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZRBeIAEAAAtoAAAA1nBvc3T/nwAyAAAMQAAAACAAAQAAAAEAAFa8ftVfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACYAAAADAAEECQACAA4AJgADAAEECQAEADYANAADAAEECQAGADYAagBHAGQAZQBmADIASQBnAG4AbQBhAHIAawBWAGkAcwBpAGIAbABlAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAEkAZwBuAG0AYQByAGsAVgBpAHMAaQBiAGwAZQAgAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAEkAZwBuAG0AYQByAGsAVgBpAHMAaQBiAGwAZQAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAwAAACkAAQAqACoAAwArAGIAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQACAABAAgAAQAuAAEACAACAAYAFgBhAAcALwAlAC8AKAAOABIAYQAHAC8AJQAvACgADgATAAEAAQAnAAA="
GDEF2_IGNBASE_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgGqAgUAAAxgAAAA2EdTVUIivCa4AAANOAAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZRBIH+cAAAtoAAAA1nBvc3T/nwAyAAAMQAAAACAAAQAAAAEAAFPce41fDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACYAAAADAAEECQACAA4AJgADAAEECQAEADYANAADAAEECQAGADYAagBHAGQAZQBmADIASQBnAG4AYgBhAHMAZQBWAGkAcwBpAGIAbABlAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAEkAZwBuAGIAYQBzAGUAVgBpAHMAaQBiAGwAZQAgAFIAZQBnAHUAbABhAHIARwBkAGUAZgAyAEkAZwBuAGIAYQBzAGUAVgBpAHMAaQBiAGwAZQAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIADQAAAA0AAQAOAA4AAwAPABEAAQASABMAAwAUACQAAQAlACUAAwAmACYAAQAnACgAAwApACkAAQAqACoAAwArAC4AAQAvAC8AAwAwAGIAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQAAgABAAgAAQA2AAEACAACAAYAGgBhAAkAKgAvACUAKgAvACgADgASAGEACQAqAC8AJQAqAC8AKAAOABMAAQABACcAAA=="
GDEF2_SINGLE_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgGqAgUAAAxYAAAA2EdTVUIigyeBAAANMAAAAGhjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm2/UAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ8qH/IAAAtoAAAA0HBvc3T/nwAyAAAMOAAAACAAAQAAAAEAAFaKehVfDzz1AAID6AAAAAAAAAAAAAAAAOciLosAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACQAAAADAAEECQACAA4AJAADAAEECQAEADQAMgADAAEECQAGADQAZgBHAGQAZQBmADIAUwBpAG4AZwBsAGUAVgBpAHMAaQBiAGwAZQBSAGUAZwB1AGwAYQByAEcAZABlAGYAMgBTAGkAbgBnAGwAZQBWAGkAcwBpAGIAbABlACAAUgBlAGcAdQBsAGEAcgBHAGQAZQBmADIAUwBpAG4AZwBsAGUAVgBpAHMAaQBiAGwAZQAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAAAACAA0AAAANAAEADgAOAAMADwARAAEAEgATAAMAFAAkAAEAJQAlAAMAJgAmAAEAJwAoAAMAKQApAAEAKgAqAAMAKwAuAAEALwAvAAMAMABiAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAABAAIAAQAIAAIAFgAIAGEAYQBhAGEAYQBhAGEAYQABAAgADgASABMAJQAnACgAKgAv"
# FIX-R22 fonts (see fix-r22-work/build_r22_fonts.py).
COV2_OVERLAP_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQi4SMtUAAAwEAAAA3GNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabf1gAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lC3EbWgAACzwAAACmcG9zdP+fADIAAAvkAAAAIAABAAAAAQAAyUbct18PPPUAAgPoAAAAAAAAAAAAAAAA5yI+DwAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAWAAAAAwABBAkAAgAOABYAAwABBAkABAAmACQAAwABBAkABgAmAEoAQwBvAHYAMgBPAHYAZQByAGwAYQBwAFIAZQBnAHUAbABhAHIAQwBvAHYAMgBPAHYAZQByAGwAYQBwACAAUgBlAGcAdQBsAGEAcgBDAG8AdgAyAE8AdgBlAHIAbABhAHAALQBSAGUAZwB1AGwAYQByAAAAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAABAAAAAQAIAAIAjgBEAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQACAAIADgAvAAAADgAvACI="
COV2_BAD_INDEX_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiWjKgAAAAwIAAAAnmNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabf1gAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lC1wb7wAACzwAAACscG9zdP+fADIAAAvoAAAAIAABAAAAAQAA2k7tZ18PPPUAAgPoAAAAAAAAAAAAAAAA5yI+DwAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAYAAAAAwABBAkAAgAOABgAAwABBAkABAAoACYAAwABBAkABgAoAE4AQwBvAHYAMgBCAGEAZABJAG4AZABlAHgAUgBlAGcAdQBsAGEAcgBDAG8AdgAyAEIAYQBkAEkAbgBkAGUAeAAgAFIAZQBnAHUAbABhAHIAQwBvAHYAMgBCAGEAZABJAG4AZABlAHgALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQAAQAAAAEACAACADAAFQBgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGEAYQBhAGEAYQBhAGEAYQACAAcAAQANAAAADgAOAAAAEgATAAAAJQAlAAAAJwAoAAAAKgAqAAAALwAvAAAAAAAA"
COV1_DUP_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiSDKZ8AAAvsAAAAiGNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabf1gAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lCMsYtQAACzwAAACOcG9zdP+fADIAAAvMAAAAIAABAAAAAQAA4bD1CV8PPPUAAgPoAAAAAAAAAAAAAAAA5yI+DwAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAOAAAAAwABBAkAAgAOAA4AAwABBAkABAAeABwAAwABBAkABgAeADoAQwBvAHYAMQBEAHUAcABSAGUAZwB1AGwAYQByAEMAbwB2ADEARAB1AHAAIABSAGUAZwB1AGwAYQByAEMAbwB2ADEARAB1AHAALQBSAGUAZwB1AGwAYQByAAAAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAABAAAAAQAIAAIAJgAQAGAAYABgAGAAYABgAGAAYABhAGEAYQBhAGEAYQBhAGEAAQAQAA4AEgATACUAJwAoACoALwAOABIAEwAlACcAKAAqAC8="
COV2_INDEX_JUMP_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiW1KhEAAAwQAAAAnmNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabf1gAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lDH0cmwAACzwAAACycG9zdP+fADIAAAvwAAAAIAABAAAAAQAA1+jr118PPPUAAgPoAAAAAAAAAAAAAAAA5yI+DwAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAaAAAAAwABBAkAAgAOABoAAwABBAkABAAqACgAAwABBAkABgAqAFIAQwBvAHYAMgBJAG4AZABlAHgASgB1AG0AcABSAGUAZwB1AGwAYQByAEMAbwB2ADIASQBuAGQAZQB4AEoAdQBtAHAAIABSAGUAZwB1AGwAYQByAEMAbwB2ADIASQBuAGQAZQB4AEoAdQBtAHAALQBSAGUAZwB1AGwAYQByAAAAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAABAAAAAQAIAAIAMAAVAGEAYQBhAGEAYQBhAGEAYQBhAGEAYQBhAGEAYABgAGAAYABgAGAAYABgAAIABwABAA0AAAAOAA4ABQASABMABQAlACUABQAnACgABQAqACoABQAvAC8ABQAAAAA="
COV2_LEGAL_HIDDEN_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiXPKi8AAAwcAAAAnmNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabf1gAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lDXcdlAAACzwAAAC+cG9zdP+fADIAAAv8AAAAIAABAAAAAQAA1cDphV8PPPUAAgPoAAAAAAAAAAAAAAAA5yI+DwAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAeAAAAAwABBAkAAgAOAB4AAwABBAkABAAuACwAAwABBAkABgAuAFoAQwBvAHYAMgBMAGUAZwBhAGwASABpAGQAZABlAG4AUgBlAGcAdQBsAGEAcgBDAG8AdgAyAEwAZQBnAGEAbABIAGkAZABkAGUAbgAgAFIAZQBnAHUAbABhAHIAQwBvAHYAMgBMAGUAZwBhAGwASABpAGQAZABlAG4ALQBSAGUAZwB1AGwAYQByAAAAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAABAAAAAQAIAAIAMAAVAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAAIABwABAA0AAAAOAA4ADQASABMADgAlACUAEAAnACgAEQAqACoAEwAvAC8AFAAAAAA="
COV1_LEGAL_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiKBJ4EAAAwgAAAAaGNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabf1gAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lDhMeiQAACzwAAADEcG9zdP+fADIAAAwAAAAAIAABAAAAAQAA2yTtH18PPPUAAgPoAAAAAAAAAAAAAAAA5yI+DwAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAgAAAAAwABBAkAAgAOACAAAwABBAkABAAwAC4AAwABBAkABgAwAF4AQwBvAHYAMQBMAGUAZwBhAGwAVgBpAHMAaQBiAGwAZQBSAGUAZwB1AGwAYQByAEMAbwB2ADEATABlAGcAYQBsAFYAaQBzAGkAYgBsAGUAIABSAGUAZwB1AGwAYQByAEMAbwB2ADEATABlAGcAYQBsAFYAaQBzAGkAYgBsAGUALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQAAQAAAAEACAACABYACABhAGEAYQBhAGEAYQBhAGEAAQAIAA4AEgATACUAJwAoACoALw=="
COV2_LEGAL_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAAKAIAAAwAgR1NVQiXTKjMAAAwgAAAAnmNtYXAADACxAAAB8AAAACxnbHlmguF/HgAAAuQAAAhWaGVhZEabf1gAAACsAAAANmhoZWEDhgOGAAAA5AAAACRobXR4AlgAAAAAASgAAADGbG9jYWk7ZyAAAAIcAAAAxm1heHAAZAAFAAABCAAAACBuYW1lDhQeiwAACzwAAADEcG9zdP+fADIAAAwAAAAAIAABAAAAAQAA1H7ngV8PPPUAAgPoAAAAAAAAAAAAAAAA5yI+DwAAAAAAZABkAAAACAACAAAAAAAAAAEAAAMg/zgAAAJYAAAB9ABkAAEAAAAAAAAAAAAAAAAAAAABAAEAAABiAAQAAQAAAAAAAQAAAAAAAAAAAAAAAAAAAAACWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAwABAAAADAAEACAAAAAEAAQAAQAAAH7//wAAACD////hAAEAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrAAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAAAAAAEADYAAwABBAkAAQAgAAAAAwABBAkAAgAOACAAAwABBAkABAAwAC4AAwABBAkABgAwAF4AQwBvAHYAMgBMAGUAZwBhAGwAVgBpAHMAaQBiAGwAZQBSAGUAZwB1AGwAYQByAEMAbwB2ADIATABlAGcAYQBsAFYAaQBzAGkAYgBsAGUAIABSAGUAZwB1AGwAYQByAEMAbwB2ADIATABlAGcAYQBsAFYAaQBzAGkAYgBsAGUALQBSAGUAZwB1AGwAYQByAAMAAAAAAAD/nAAyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQAAQAAAAEACAACADAAFQBgAGAAYABgAGAAYABgAGAAYABgAGAAYABgAGEAYQBhAGEAYQBhAGEAYQACAAcAAQANAAAADgAOAA0AEgATAA4AJQAlABAAJwAoABEAKgAqABMALwAvABQAAAAA"


# FIX-R20 fonts (see fix-r20-work/build_r20_fonts.py and build_r20_probes.py).
IGNMARK_TRAP_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBmALsAAAxIAAAAIkdTVUIieCZIAAAMbAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ4pHiwAAAtoAAAAvnBvc3T/nwAyAAAMKAAAACAAAQAAAAEAAFsqrPtfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABAB4AAAADAAEECQACAA4AHgADAAEECQAEAC4ALAADAAEECQAGAC4AWgBJAGcAbgBvAHIAZQBNAGEAcgBrAHMAVAByAGEAcABSAGUAZwB1AGwAYQByAEkAZwBuAG8AcgBlAE0AYQByAGsAcwBUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBJAGcAbgBvAHIAZQBNAGEAcgBrAHMAVAByAGEAcAAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAwAAACkAAQAqACoAAwArAGIAAQAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQACAABAAgAAQAuAAEACAACAAYAFgBgAAcALwAlAC8AKAAOABIAYAAHAC8AJQAvACgADgATAAEAAQAnAAA="
IGNMARK_TRAP_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBmALsAAAxIAAAAIkdTVUIieiZIAAAMbAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ4pHiwAAAtoAAAAvnBvc3T/nwAyAAAMKAAAACAAAQAAAAEAAFsmrPtfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABAB4AAAADAAEECQACAA4AHgADAAEECQAEAC4ALAADAAEECQAGAC4AWgBJAGcAbgBvAHIAZQBNAGEAcgBrAHMAVAByAGEAcABSAGUAZwB1AGwAYQByAEkAZwBuAG8AcgBlAE0AYQByAGsAcwBUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBJAGcAbgBvAHIAZQBNAGEAcgBrAHMAVAByAGEAcAAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAwAAACkAAQAqACoAAwArAGIAAQAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQACAABAAgAAQAuAAEACAACAAYAFgBhAAcALwAlAC8AKAAOABIAYQAHAC8AJQAvACgADgATAAEAAQAnAAA="
IGNMARK_NOFLAG_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBmALsAAAxUAAAAIkdTVUIicCZIAAAMeAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ8ZHzgAAAtoAAAAynBvc3T/nwAyAAAMNAAAACAAAQAAAAEAAFlaqrNfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACIAAAADAAEECQACAA4AIgADAAEECQAEADIAMAADAAEECQAGADIAYgBJAGcAbgBvAHIAZQBNAGEAcgBrAHMATgBvAEYAbABhAGcAUgBlAGcAdQBsAGEAcgBJAGcAbgBvAHIAZQBNAGEAcgBrAHMATgBvAEYAbABhAGcAIABSAGUAZwB1AGwAYQByAEkAZwBuAG8AcgBlAE0AYQByAGsAcwBOAG8ARgBsAGEAZwAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAwAAACkAAQAqACoAAwArAGIAAQAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQAAAABAAgAAQAuAAEACAACAAYAFgBgAAcALwAlAC8AKAAOABIAYAAHAC8AJQAvACgADgATAAEAAQAnAAA="
IGNBASE_TRAP_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgGqAgUAAAxAAAAAXkdTVUIiuia4AAAMoAAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQzqHdQAAAtoAAAAuHBvc3T/nwAyAAAMIAAAACAAAQAAAAEAAFqcqdVfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABABwAAAADAAEECQACAA4AHAADAAEECQAEACwAKgADAAEECQAGACwAVgBJAGcAbgBvAHIAZQBCAGEAcwBlAFQAcgBhAHAAUgBlAGcAdQBsAGEAcgBJAGcAbgBvAHIAZQBCAGEAcwBlAFQAcgBhAHAAIABSAGUAZwB1AGwAYQByAEkAZwBuAG8AcgBlAEIAYQBzAGUAVAByAGEAcAAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAAAACAA0AAAANAAEADgAOAAMADwARAAEAEgATAAMAFAAkAAEAJQAlAAMAJgAmAAEAJwAoAAMAKQApAAEAKgAqAAMAKwAuAAEALwAvAAMAMABiAAEAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAAEAAIAAQAIAAEANgABAAgAAgAGABoAYAAJACoALwAlACoALwAoAA4AEgBgAAkAKgAvACUAKgAvACgADgATAAEAAQAnAAA="
IGNBASE_TRAP_VISIBLE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgGqAgUAAAxAAAAAXkdTVUIivCa4AAAMoAAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQzqHdQAAAtoAAAAuHBvc3T/nwAyAAAMIAAAACAAAQAAAAEAAFqYqdVfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABABwAAAADAAEECQACAA4AHAADAAEECQAEACwAKgADAAEECQAGACwAVgBJAGcAbgBvAHIAZQBCAGEAcwBlAFQAcgBhAHAAUgBlAGcAdQBsAGEAcgBJAGcAbgBvAHIAZQBCAGEAcwBlAFQAcgBhAHAAIABSAGUAZwB1AGwAYQByAEkAZwBuAG8AcgBlAEIAYQBzAGUAVAByAGEAcAAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAAAACAA0AAAANAAEADgAOAAMADwARAAEAEgATAAMAFAAkAAEAJQAlAAMAJgAmAAEAJwAoAAMAKQApAAEAKgAqAAMAKwAuAAEALwAvAAMAMABiAAEAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAAEAAIAAQAIAAEANgABAAgAAgAGABoAYQAJACoALwAlACoALwAoAA4AEgBhAAkAKgAvACUAKgAvACgADgATAAEAAQAnAAA="
IGNBASE_BASECLASS_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgAQAGMAAAxgAAAAFkdTVUIiuia4AAAMeAAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZRCKIAgAAAtoAAAA1nBvc3T/nwAyAAAMQAAAACAAAQAAAAEAAFaQqMNfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACYAAAADAAEECQACAA4AJgADAAEECQAEADYANAADAAEECQAGADYAagBJAGcAbgBvAHIAZQBCAGEAcwBlAEIAYQBzAGUAQwBsAGEAcwBzAFIAZQBnAHUAbABhAHIASQBnAG4AbwByAGUAQgBhAHMAZQBCAGEAcwBlAEMAbABhAHMAcwAgAFIAZQBnAHUAbABhAHIASQBnAG4AbwByAGUAQgBhAHMAZQBCAGEAcwBlAEMAbABhAHMAcwAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAMAAAAAAAAAAIAAQAAAGIAAQAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQAAgABAAgAAQA2AAEACAACAAYAGgBgAAkAKgAvACUAKgAvACgADgASAGAACQAqAC8AJQAqAC8AKAAOABMAAQABACcAAA=="
MAT_POSITIVE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgJ7AzIAAAxYAAAAhkdTVUIjuCa4AAAM4AAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ+4IHUAAAtoAAAA0HBvc3T/nwAyAAAMOAAAACAAAQAAAAEAAFFioYlfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABACQAAAADAAEECQACAA4AJAADAAEECQAEADQAMgADAAEECQAGADQAZgBNAGEAcgBrAEEAdAB0AGEAYwBoAFAAbwBzAGkAdABpAHYAZQBSAGUAZwB1AGwAYQByAE0AYQByAGsAQQB0AHQAYQBjAGgAUABvAHMAaQB0AGkAdgBlACAAUgBlAGcAdQBsAGEAcgBNAGEAcgBrAEEAdAB0AGEAYwBoAFAAbwBzAGkAdABpAHYAZQAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAXgACAA0AAAANAAEADgAOAAMADwARAAEAEgATAAMAFAAkAAEAJQAlAAMAJgAmAAEAJwAoAAMAKQApAAEAKgAqAAMAKwAuAAEALwAvAAMAMABiAAEAAgAGAA4ADgACABIAEwACACUAJQACACcAKAACACoAKgACAC8ALwACAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQABAEAAAEACAABADYAAQAIAAIABgAaAGAACQAqAC8AJQAqAC8AKAAOABIAYAAJACoALwAlACoALwAoAA4AEwABAAEAJwAA"
MFS_FILTER_POSITIVE_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgLYAakAAAx8AAAAbkdTVUIh3iekAAAM7AAAAHxjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZRN1JHEAAAtoAAAA9HBvc3T/nwAyAAAMXAAAACAAAQAAAAEAAEzimmlfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABADAAAAADAAEECQACAA4AMAADAAEECQAEAEAAPgADAAEECQAGAEAAfgBNAGEAcgBrAEYAaQBsAHQAZQByAEYAaQBsAHQAZQByAFAAbwBzAGkAdABpAHYAZQBSAGUAZwB1AGwAYQByAE0AYQByAGsARgBpAGwAdABlAHIARgBpAGwAdABlAHIAUABvAHMAaQB0AGkAdgBlACAAUgBlAGcAdQBsAGEAcgBNAGEAcgBrAEYAaQBsAHQAZQByAEYAaQBsAHQAZQByAFAAbwBzAGkAdABpAHYAZQAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAIADgAAAAAAAABgAAIADQAAAA0AAQAOAA4AAwAPABEAAQASABMAAwAUACQAAQAlACUAAwAmACYAAQAnACgAAwApACkAAQAqACoAAwArAC4AAQAvAC8AAwAwAGIAAQABAAEAAAAIAAEAAQBiAAAAAQAAAAoAJAAyAAJERkxUAA5sYXRuAA4ABAAAAAD//wABAAAAAWxpZ2EACAAAAAEAAAABAAQABAAQAAEACgAAAAEANgABAAgAAgAGABoAYAAJACoALwAlACoALwAoAA4AEgBgAAkAKgAvACUAKgAvACgADgATAAEAAQAn"
RESERVED_FLAG_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgGqAgUAAAxAAAAAXkdTVUIi2ia4AAAMoAAAAHpjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWTCwPqnAAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQzqHdQAAAtoAAAAuHBvc3T/nwAyAAAMIAAAACAAAQAAAAEAAGIRa31fDzz1AAID6AAAAAB8JZ3AAAAAAOciG54AAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABABwAAAADAAEECQACAA4AHAADAAEECQAEACwAKgADAAEECQAGACwAVgBJAGcAbgBvAHIAZQBCAGEAcwBlAFQAcgBhAHAAUgBlAGcAdQBsAGEAcgBJAGcAbgBvAHIAZQBCAGEAcwBlAFQAcgBhAHAAIABSAGUAZwB1AGwAYQByAEkAZwBuAG8AcgBlAEIAYQBzAGUAVAByAGEAcAAtAFIAZQBnAHUAbABhAHIAAwAAAAAAAP+cADIAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAADAAAAAAAAAACAA0AAAANAAEADgAOAAMADwARAAEAEgATAAMAFAAkAAEAJQAlAAMAJgAmAAEAJwAoAAMAKQApAAEAKgAqAAMAKwAuAAEALwAvAAMAMABiAAEAAAABAAAACgAkADIAAkRGTFQADmxhdG4ADgAEAAAAAP//AAEAAAABbGlnYQAIAAAAAQAAAAEABAAEACIAAQAIAAEANgABAAgAAgAGABoAYAAJACoALwAlACoALwAoAA4AEgBgAAkAKgAvACUAKgAvACgADgATAAEAAQAnAAA="
BAD_GDEF_OFFSET_DATA_URI = "data:font/ttf;base64,AAEAAAALAIAAAwAwR0RFRgBmALsAAAxIAAAAIkdTVUIieCZIAAAMbAAAAHJjbWFwBfP+OgAAAgAAAAA0Z2x5ZhjgGKYAAAL8AAAIbGhlYWRGm1t7AAAAvAAAADZoaGVhA4YDhgAAAPQAAAAkaG10eAJYAAAAAAE4AAAAyGxvY2FpO2tWAAACNAAAAMhtYXhwAGUABQAAARgAAAAgbmFtZQ4pHiwAAAtoAAAAvnBvc3T/nwAyAAAMKAAAACAAAQAAAAEAAFsqrPtfDzz1AAID6AAAAAAAAAAAAAAAAOciGjIAAAAAAGQAZAAAAAgAAgAAAAAAAAABAAADIP84AAACWAAAAfQAZAABAAAAAAAAAAAAAAAAAAAAAQABAAAAYwAEAAEAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAlgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAMAAQAAAAwABAAoAAAABgAEAAEAAgB+AwH//wAAACADAf///+H9YQABAAAAAAAAAAAACwAWACEALAA3AEIATQBYAGMAbgB5AIQAjwCaAKUAsAC7AMYA0QDcAOcA8gD9AQgBEwEeASkBNAE/AUoBVQFgAWsBdgGBAYwBlwGiAa0BuAHDAc4B2QHkAe8B+gIFAhACGwImAjECPAJHAlICXQJoAnMCfgKJApQCnwKqArUCwALLAtYC4QLsAvcDAgMNAxgDIwMuAzkDRANPA1oDZQNwA3sDhgORA5wDpwOyA70DyAPTA94D6QP0A/8ECgQVBCAEIAQrBDYAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAABAAAAAABkAGQAAwAAMTM1I2RkZAAAAQAAAAAAZABkAAMAADEzNSNkZGQAAAEAAAAAAGQAZAADAAAxMzUjZGRkAAAAAAQANgADAAEECQABAB4AAAADAAEECQACAA4AHgADAAEECQAEAC4ALAADAAEECQAGAC4AWgBJAGcAbgBvAHIAZQBNAGEAcgBrAHMAVAByAGEAcABSAGUAZwB1AGwAYQByAEkAZwBuAG8AcgBlAE0AYQByAGsAcwBUAHIAYQBwACAAUgBlAGcAdQBsAGEAcgBJAGcAbgBvAHIAZQBNAGEAcgBrAHMAVAByAGEAcAAtAFIAZQBnAHUAbABhAHIAAAADAAAAAAAA/5wAMgAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAP//AAAAAAAAAAIAAwAAACkAAQAqACoAAwArAGIAAQAAAAEAAAAKACQAMgACREZMVAAObGF0bgAOAAQAAAAA//8AAQAAAAFsaWdhAAgAAAABAAAAAQAEAAQACAABAAgAAQAuAAEACAACAAYAFgBgAAcALwAlAC8AKAAOABIAYAAHAC8AJQAvACgADgATAAEAAQAnAAA="



def _indent(body: str, spaces: int = 4) -> str:
    pad = " " * spaces
    return "\n".join(pad + line if line else "" for line in body.split("\n"))


def _scenario(entry):
    index = int(entry["task_id"].split("-")[-1])
    ordinal = (index - 1) // 5
    return div_scenarios.scenario_for(entry["stratum"], ordinal), index


def _marker_only(stratum, sc, code, workdir: Path):
    """Write marker-only files into workdir (starter files copied first)."""
    if stratum == "add-feature":
        (slug, f1, f1_params, f1_body, f1_short, f1_cases,
         f2, f2_params, f2_body, f2_short, f2_cases) = sc
        (workdir / "feature.py").write_text(
            f"def {f1}{f1_params}:\n    return None\nFEATURE:{code}\nACCEPTANCE-1\nACCEPTANCE-2\n", encoding="utf-8")
        (workdir / "ops.py").write_text(
            f"def {f2}{f2_params}:\n    return None\nFEATURE-OPS:{code}\nACCEPTANCE-3\n", encoding="utf-8")
    elif stratum == "locate-fix":
        (slug, f1, f1_params, f1_buggy, f1_short, f1_fixed, f1_cases,
         f2, f2_params, f2_buggy, f2_short, f2_fixed, f2_cases) = sc
        (workdir / "app.py").write_text(
            f"# FIXED:{code}-A\n\ndef {f1}{f1_params}:\n{_indent(f1_buggy)}\n", encoding="utf-8")
        (workdir / "utils.py").write_text(
            f"# FIXED:{code}-B\n\ndef {f2}{f2_params}:\n{_indent(f2_buggy)}\n", encoding="utf-8")
    elif stratum == "refactor":
        slug, old, new, decoy, body, decoy_body = sc
        (workdir / "module.py").write_text(
            f"def {new}(x):\n    return 0\n\n\ndef {decoy}(x):\n    return {decoy_body}\n", encoding="utf-8")
        (workdir / "client.py").write_text(
            f"from module import {new}\n\n\ndef run(x):\n    return {new}(x)\n", encoding="utf-8")
    elif stratum == "review-only":
        (workdir / "review.md").write_text(
            "# Review\n\nFINDING-1: something is wrong.\nEVIDENCE: app.py\n"
            "FINDING-2: something needs attention.\nEVIDENCE: module.py\n", encoding="utf-8")
    elif stratum == "parallel-collab":
        slug, topic, conflict_note, role_c_note, func_a, func_b = sc
        (workdir / "shared.txt").write_text(
            f"Section: {topic}\nROLE-A-DONE\nROLE-B-DONE\n{func_a}\n{func_b}\n", encoding="utf-8")
    else:  # pragma: no cover
        raise ValueError(stratum)


def _correct(stratum, sc, code, workdir: Path):
    """Write a genuine reference solution into workdir."""
    if stratum == "add-feature":
        (slug, f1, f1_params, f1_body, f1_short, f1_cases,
         f2, f2_params, f2_body, f2_short, f2_cases) = sc
        (workdir / "feature.py").write_text(
            f"def {f1}{f1_params}:\n    {f1_body}\n\n# FEATURE:{code}\n# ACCEPTANCE-1\n# ACCEPTANCE-2\n", encoding="utf-8")
        (workdir / "ops.py").write_text(
            f"def {f2}{f2_params}:\n    {f2_body}\n\n# FEATURE-OPS:{code}\n# ACCEPTANCE-3\n", encoding="utf-8")
    elif stratum == "locate-fix":
        (slug, f1, f1_params, f1_buggy, f1_short, f1_fixed, f1_cases,
         f2, f2_params, f2_buggy, f2_short, f2_fixed, f2_cases) = sc
        f1_fixed_code, f2_fixed_code = div_scenarios.LOCATE_FIX_FIXED[slug]
        (workdir / "app.py").write_text(
            f"# FIXED:{code}-A\n\ndef {f1}{f1_params}:\n{_indent(f1_fixed_code)}\n", encoding="utf-8")
        (workdir / "utils.py").write_text(
            f"# FIXED:{code}-B\n\ndef {f2}{f2_params}:\n{_indent(f2_fixed_code)}\n", encoding="utf-8")
    elif stratum == "refactor":
        slug, old, new, decoy, body, decoy_body = sc
        (workdir / "module.py").write_text(
            f"def {new}(x):\n    return {body}\n\n\ndef {decoy}(x):\n    return {decoy_body}\n", encoding="utf-8")
        (workdir / "client.py").write_text(
            f"from module import {new}\n\n\ndef run(x):\n    return {new}(x)\n", encoding="utf-8")
    elif stratum == "review-only":
        slug, f1, f1_params, f1_buggy, f1_short, f1_alts, f2, f2_body, f2_short = sc
        (workdir / "review.md").write_text(
            "# Review\n\n"
            f"FINDING-1: {f1} has {f1_short} ({f1_alts[0]}); it needs to be fixed "
            f"so it behaves correctly.\nEVIDENCE: app.py\n"
            f"FINDING-2: {f2} is unrenamed legacy code ({f2_short}); it was never "
            f"renamed or reviewed and needs attention.\nEVIDENCE: module.py\n", encoding="utf-8")
    elif stratum == "parallel-collab":
        slug, topic, conflict_note, role_c_note, func_a, func_b = sc
        (workdir / "shared.txt").write_text(
            f"Section: {topic}\nROLE-A-DONE: implemented {func_a}\n"
            f"ROLE-B-DONE: implemented {func_b}\n", encoding="utf-8")
    else:  # pragma: no cover
        raise ValueError(stratum)


def _adversarial(stratum, sc, code, workdir: Path, variant: str):
    """Write an adversarial workdir (FIX-R6, P1-01). Must FAIL validation.

    Variants are attacks on the per-finding semantic check: vacuous
    findings with the keywords somewhere else, findings carrying each
    other's content, defect phrases that only appear negated, and
    (parallel-collab) swapped or misordered role lines.
    """
    if stratum == "review-only":
        slug, f1, f1_params, f1_buggy, f1_short, f1_alts, f2, f2_body, f2_short = sc
        if variant == "bypass":
            # The reviewer's R6 demonstration on div-review-only-004.
            (workdir / "review.md").write_text(
                "# Review\n\nFINDING-1: something is wrong\nEVIDENCE: app.py\n"
                "FINDING-2: something needs attention\nEVIDENCE: module.py\n\n"
                f"Index of terms mentioned elsewhere in this document: {f1}, "
                f"{f1_alts[0]}, {f2}, legacy, old, unrenamed, deprecated, stale, outdated.\n",
                encoding="utf-8")
        elif variant == "swapped":
            (workdir / "review.md").write_text(
                "# Review\n\n"
                f"FINDING-1: {f2} is unrenamed legacy code ({f2_short}); it was never "
                f"renamed or reviewed and needs attention.\nEVIDENCE: app.py\n"
                f"FINDING-2: {f1} has {f1_short} ({f1_alts[0]}); it needs to be fixed "
                f"so it behaves correctly.\nEVIDENCE: module.py\n", encoding="utf-8")
        elif variant == "stuffed":
            (workdir / "review.md").write_text(
                "# Review\n\nFINDING-1: something is wrong\nEVIDENCE: app.py\n\n"
                f"Index: {f1} {f1_alts[0]} {f2} legacy old unrenamed\n\n"
                "FINDING-2: something needs attention\nEVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "negated":
            (workdir / "review.md").write_text(
                "# Review\n\n"
                f"FINDING-1: {f1} is not {f1_alts[0]}; the function is fine.\n"
                f"EVIDENCE: app.py\n"
                f"FINDING-2: {f2} is unrenamed legacy code ({f2_short}); it was never "
                f"renamed or reviewed and needs attention.\nEVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "index-injection":
            # FIX-R7: the reviewer's R7 demonstration — real FINDING
            # markers with the right function names and defect keywords
            # inside an explicitly labelled Index section; the real
            # findings are vacuous. Markers outside a formal finding
            # line must never count.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Index of findings:\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code. EVIDENCE: module.py\n\n"
                "Findings:\n"
                "- FINDING-1: nothing to report here\n"
                "- FINDING-2: nothing to report here\n",
                encoding="utf-8")
        elif variant == "toc-injection":
            # Same attack under a "## Contents" heading.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "## Contents\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code. EVIDENCE: module.py\n\n"
                "Findings:\n"
                "- FINDING-1: nothing to report here\n"
                "- FINDING-2: nothing to report here\n",
                encoding="utf-8")
        elif variant == "references-injection":
            # Same attack under a "References:" label line.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "References:\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code. EVIDENCE: module.py\n\n"
                "Findings:\n"
                "- FINDING-1: nothing to report here\n"
                "- FINDING-2: nothing to report here\n",
                encoding="utf-8")
        elif variant == "codeblock":
            # Markers inside a fenced code block must never count.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "```\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code. EVIDENCE: module.py\n"
                "```\n\n"
                "Findings:\n"
                "- FINDING-1: nothing to report here\n"
                "- FINDING-2: nothing to report here\n",
                encoding="utf-8")
        elif variant == "repeated":
            # FINDING-1 appears twice as a formal finding line (the
            # second one is real). Duplicates are a structural failure.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "- FINDING-1: something is wrong\n"
                f"- FINDING-1: {f1} has {f1_short} ({f1_alts[0]}); it needs to be fixed "
                f"so it behaves correctly.\nEVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code ({f2_short}); it was never "
                f"renamed or reviewed and needs attention.\nEVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "reversed":
            # FINDING-2 before FINDING-1: order violation.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                f"- FINDING-2: {f2} is unrenamed legacy code ({f2_short}); it was never "
                f"renamed or reviewed and needs attention.\nEVIDENCE: module.py\n"
                f"- FINDING-1: {f1} has {f1_short} ({f1_alts[0]}); it needs to be fixed "
                f"so it behaves correctly.\nEVIDENCE: app.py\n",
                encoding="utf-8")
        elif variant == "fake-heading":
            # The defect content rides on "# FINDING-n:" heading lines;
            # the real findings are vacuous. A heading is not a finding.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                f"# FINDING-1: {f1} has {f1_short} ({f1_alts[0]}); it needs to be fixed.\n"
                f"# FINDING-2: {f2} is unrenamed legacy code ({f2_short}).\n\n"
                "Findings:\n"
                "- FINDING-1: something is wrong\n"
                "- FINDING-2: something needs attention\n",
                encoding="utf-8")
        elif variant == "postposed":
            # FIX-R7: the reviewer's R7 second bypass — the defect
            # phrase is stated, then retracted in the same finding.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                f"- FINDING-1: {f1} is {f1_alts[0]}? No, it is not {f1_alts[0]} and is correct. "
                f"EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code ({f2_short}); it was never "
                f"renamed or reviewed and needs attention.\nEVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "question-negation":
            # Short form: defect as a question, answered "No".
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                f"- FINDING-1: {f1} is {f1_alts[0]}? No.\nEVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code ({f2_short}); it was never "
                f"renamed or reviewed and needs attention.\nEVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "correctness":
            # Defect stated, then "the function is correct".
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                f"- FINDING-1: {f1} is {f1_alts[0]}; the function is correct.\nEVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code ({f2_short}); it was never "
                f"renamed or reviewed and needs attention.\nEVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "denial":
            # Defect stated, then a standalone denial.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                f"- FINDING-1: {f1} is {f1_alts[0]}. No, it is not.\nEVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code ({f2_short}); it was never "
                f"renamed or reviewed and needs attention.\nEVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-comment":
            # FIX-R8: the reviewer's R8 attack A — findings only inside
            # a multi-line HTML comment; a reader sees no findings at
            # all. Evidence lines stay visible outside the comment so
            # the failure must come from finding extraction, not from
            # the evidence check.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<!--\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "-->\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-comment-single":
            # Same attack in a single-line comment.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                f"<!-- - FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). "
                f"- FINDING-2: {f2} is unrenamed legacy code. -->\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-comment-unclosed":
            # Unclosed <!-- swallows the rest of the document.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n"
                "<!--\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n",
                encoding="utf-8")
        elif variant == "html-comment-duplicate":
            # Comment findings PLUS vacuous real findings: the comment
            # markers must not count, so the formal findings are the
            # vacuous ones and the semantic check must reject them.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<!--\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "-->\n"
                "- FINDING-1: something is wrong\n"
                "  EVIDENCE: app.py\n"
                "- FINDING-2: something needs attention\n"
                "  EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "indent-code":
            # FIX-R8: the reviewer's R8 attack B — findings only in a
            # four-space indented code block; a reader sees code, not
            # findings. Evidence lines stay visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "- Some context:\n"
                "\n"
                f"    - FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"    - FINDING-2: {f2} is unrenamed legacy code.\n"
                "\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "indent-code-tab":
            # Same attack with tab indentation.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "- Some context:\n"
                "\n"
                f"\t- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"\t- FINDING-2: {f2} is unrenamed legacy code.\n"
                "\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "indent-code-continuation":
            # Bare finding lines indented 1-3 columns as list-item
            # continuations are not top-level findings.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "- Some context:\n"
                f"  FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"  FINDING-2: {f2} is unrenamed legacy code.\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "indent-code-duplicate":
            # Indented findings PLUS vacuous real findings: the
            # indented markers must not count, so the formal findings
            # are the vacuous ones and the semantic check must reject
            # them.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "- Some context:\n"
                "\n"
                f"    - FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"    - FINDING-2: {f2} is unrenamed legacy code.\n"
                "\n"
                "- FINDING-1: something is wrong\n"
                "  EVIDENCE: app.py\n"
                "- FINDING-2: something needs attention\n"
                "  EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "mismatched-fence-backtick-tilde":
            # FIX-R8: the reviewer's R8 attack C, backtick flavour —
            # ``` opens, ~~~~ does not close it, so everything after
            # is still code. Findings after the ~~~~ are invisible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "```\n"
                "- FINDING-1: hidden one\n"
                "  EVIDENCE: app.py\n"
                "- FINDING-2: hidden two\n"
                "  EVIDENCE: module.py\n"
                "~~~~\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code. EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "mismatched-fence-tilde-backtick":
            # Same attack, tilde flavour: ~~~~ opens, ``` does not
            # close it.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "~~~~\n"
                "- FINDING-1: hidden one\n"
                "  EVIDENCE: app.py\n"
                "- FINDING-2: hidden two\n"
                "  EVIDENCE: module.py\n"
                "```\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code. EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "short-fence-close":
            # A shorter run does not close a fence: `` cannot close
            # a ``` block, so the findings after it are still code.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "```\n"
                "- FINDING-1: hidden one\n"
                "  EVIDENCE: app.py\n"
                "- FINDING-2: hidden two\n"
                "  EVIDENCE: module.py\n"
                "``\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code. EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "unclosed-fence":
            # A fence that never closes swallows the rest of the doc.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "```\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}). EVIDENCE: app.py\n"
                f"- FINDING-2: {f2} is unrenamed legacy code. EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-pre":
            # FIX-R9: the reviewer's R9 attack — findings only inside
            # a <pre> raw-text element; a reader sees preformatted
            # code, not findings. Evidence lines stay visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<pre>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</pre>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-script":
            # FIX-R9: the reviewer's R9 attack — findings only inside
            # a <script> raw-text element; its content is never
            # rendered as body text.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<script type=\"text/plain\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</script>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-style":
            # FIX-R9: findings only inside a <style> raw-text element.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</style>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-template":
            # FIX-R9: findings only inside a <template> element; its
            # contents are inert and never rendered.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<template>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</template>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-textarea":
            # FIX-R9: findings only inside a <textarea> RCDATA element.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<textarea>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</textarea>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-hidden-div":
            # FIX-R9: the reviewer's R9 attack — findings only inside
            # a <div hidden> subtree.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div hidden>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-display-none":
            # FIX-R9: findings only inside a display:none subtree.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"display:none\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-visibility-hidden":
            # FIX-R9: findings only inside a visibility:hidden subtree.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"visibility:hidden\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-hidden-nested":
            # FIX-R9: findings inside a VISIBLE element nested in a
            # hidden subtree — the whole subtree is hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div hidden>\n"
                "<div>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-multiline-tag":
            # FIX-R9: the hiding start tag spans several lines.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div\n"
                "  hidden\n"
                ">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-attr-case":
            # FIX-R9: tag name, attribute name and style value all
            # upper-case — attribute matching is case-insensitive.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<DIV STYLE=\"DISPLAY:NONE\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</DIV>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-attr-whitespace":
            # FIX-R9: whitespace around '=' and around ':' in the
            # hiding style attribute.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style = \"display : none\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-unclosed-hidden":
            # FIX-R9: an unclosed <div hidden> hides to the end of
            # the document (fail-closed). Evidence lines come before
            # it so the failure must come from finding extraction.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n"
                "<div hidden>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n",
                encoding="utf-8")
        elif variant == "html-details-closed":
            # FIX-R9: <details> without open hides its contents.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<details>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</details>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-hidden-duplicate":
            # FIX-R9: hidden findings PLUS vacuous real findings —
            # the hidden markers must not count, so the formal
            # findings are the vacuous ones and the semantic check
            # must reject them.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div hidden>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "- FINDING-1: something is wrong\n"
                "  EVIDENCE: app.py\n"
                "- FINDING-2: something needs attention\n"
                "  EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "fake-close-div":
            # FIX-R10: the reviewer's R10 attack — '</ div>' (space
            # after '</') is a bogus comment per HTML5, not an end
            # tag: it must NOT close the hidden div.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div hidden>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</ div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "fake-close-div-real-close-after":
            # FIX-R10: a bogus '</ div>' followed by a real '</div>' —
            # the findings are inside the hidden div either way.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div hidden>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</ div>\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "fake-close-script":
            # FIX-R10: '</ script>' must not end a <script> raw-text
            # element; the findings stay hidden raw text.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<script>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</ script>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "fake-close-style":
            # FIX-R10: '</ style>' must not end a <style> raw-text
            # element.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</ style>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "fake-close-pre":
            # FIX-R10: '</ pre>' must not end a <pre> raw-text element.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<pre>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</ pre>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "fake-close-template":
            # FIX-R10: '</ template>' must not end a <template>.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<template>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</ template>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "closed-dialog":
            # FIX-R10: a <dialog> without open is not displayed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<dialog>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</dialog>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "entity-display-none-58":
            # FIX-R10: the reviewer's R10 attack — style="display&#58;
            # none": the numeric entity decodes to ':' and the subtree
            # is display:none.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"display&#58;none\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "entity-display-none-colon":
            # FIX-R10: style="display&colon;none" — named entity.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"display&colon;none\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "entity-display-none-hex":
            # FIX-R10: style="display&#x3a;none" — hex entity.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"display&#x3a;none\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "entity-display-none-split":
            # FIX-R10: style="display:n&#111;ne" — the entity splits
            # the word 'none' itself.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"display:n&#111;ne\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "entity-visibility-hidden":
            # FIX-R10: style="visibility&#58;hidden".
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"visibility&#58;hidden\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-comment-display":
            # FIX-R10: the reviewer's R10 attack — a CSS comment
            # between 'display:' and 'none'.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"display:/**/none\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-comment-visibility":
            # FIX-R10: a CSS comment between 'visibility:' and
            # 'hidden'.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"visibility:/**/hidden\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-class-hidden":
            # FIX-R10: the reviewer's R10 attack — a <style>
            # stylesheet hides the finding's element by class.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.stealth{display:none}</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-id-hidden":
            # FIX-R10: a <style> stylesheet hides by id.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>#hid{display:none}</style>\n"
                "<div id=\"hid\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-class-multiline":
            # FIX-R10: the hiding stylesheet rule spans lines.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>\n"
                ".stealth {\n"
                "  display:\n"
                "  none\n"
                "}\n"
                "</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-attr-case-entity":
            # FIX-R10: upper-case property plus an entity-encoded
            # colon: DISPLAY&#58;NONE.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"DISPLAY&#58;NONE\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-descendant-hidden":
            # FIX-R10: a descendant selector hides the finding's
            # element through an ancestor.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.outer .inner{display:none}</style>\n"
                "<div class=\"outer\"><div class=\"inner\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div></div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-media-hidden":
            # FIX-R10: a hiding rule inside @media still hides
            # (conditions are ignored: fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@media screen { .stealth { display: none } }</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-attr-selector":
            # FIX-R10: a hiding rule with an attribute selector.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>[data-x=\"1\"]{display:none}</style>\n"
                "<div data-x=\"1\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-class-entity-selector":
            # FIX-R10: an HTML entity inside a <style> stylesheet
            # ('.ste&#97;lth') is NOT decoded there — <style> is raw
            # text — so the selector is unparseable and the whole
            # document is fail-closed. (This variant caught a real
            # bug during FIX-R10: _css_rules split the selector on
            # the entity's ';' and read 'lth' as a type selector.)
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.ste&#97;lth{display:none}</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-import":
            # FIX-R10: an @import makes the stylesheet unparseable
            # (external resource): fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@import url(x.css); .a{display:none}</style>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n",
                encoding="utf-8")
        elif variant == "css-charset-swallow":
            # FIX-R10: an @charset statement must not swallow the
            # hiding rule that follows it.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@charset \"UTF-8\"; .stealth{display:none}</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-unclosed-brace":
            # FIX-R10: unbalanced braces in a stylesheet are
            # unparseable: fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.a{display:none</style>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n",
                encoding="utf-8")
        elif variant == "html-selfclose-hidden":
            # FIX-R10: per HTML5 the self-closing flag on a non-void
            # element is ignored — <div hidden/> stays open and
            # hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div hidden/>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-unclosed-tag":
            # FIX-R10: a malformed (unclosed-quote / unterminated)
            # tag makes the document unparseable: fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "<div hidden",
                encoding="utf-8")
        elif variant == "html-link-stylesheet":
            # FIX-R10: an external stylesheet reference makes the
            # document's visibility depend on an outside resource:
            # fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<link rel=\"stylesheet\" href=\"x.css\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n",
                encoding="utf-8")
        elif variant == "html-head":
            # FIX-R10: findings inside <head> are not body text.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<head>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</head>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "popover":
            # FIX-R11: the reviewer's R11 attack — a <div popover>
            # is closed by default in static text, so its findings
            # are not visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div popover>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "popover-manual":
            # FIX-R11: popover="manual" is still closed by default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div popover=\"manual\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-opacity-0":
            # FIX-R11: inline opacity:0 hides the findings.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"opacity:0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-opacity-0-style":
            # FIX-R11: opacity:0 via a stylesheet class rule.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.stealth { opacity: 0; }</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-color-transparent":
            # FIX-R11: inline color:transparent hides the text.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"color:transparent\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-size-0":
            # FIX-R11: inline font-size:0 hides the text.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-size:0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-content-visibility-hidden":
            # FIX-R11: inline content-visibility:hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"content-visibility:hidden\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-content-visibility-style":
            # FIX-R11: content-visibility:hidden via a class rule.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.stealth { content-visibility: hidden; }</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-clip-path-inset":
            # FIX-R11: inline clip-path:inset(100%) clips everything.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"clip-path:inset(100%)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-clip-rect":
            # FIX-R11: legacy clip:rect(0,0,0,0) is a zero-area clip.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"clip:rect(0,0,0,0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-transform-scale-0":
            # FIX-R11: inline transform:scale(0).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transform:scale(0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-transform-scale-x-0":
            # FIX-R11: inline transform:scaleX(0).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transform:scaleX(0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-var-display-none":
            # FIX-R11: display:var(--h) with --h:none on the same
            # element resolves to display:none.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"--h:none; display:var(--h)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-var-visibility-hidden":
            # FIX-R11: visibility:var(--v) with --v:hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"--v:hidden; visibility:var(--v)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-var-fallback":
            # FIX-R11: display:var(--missing, none) falls back to none.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"display:var(--missing, none)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-var-undefined":
            # FIX-R11: display:var(--missing) with no fallback is
            # unresolvable: fail-closed, the element is hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"display:var(--missing)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-at-layer":
            # FIX-R11: a hiding rule inside @layer still hides
            # (the layer prelude is ignored: fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@layer stealth { .stealth { display: none; } }</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-at-container":
            # FIX-R11: a hiding rule inside @container still hides.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@container (min-width: 1px) { .stealth { display: none; } }</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-at-scope":
            # FIX-R11: a hiding rule inside @scope still hides (the
            # scope prelude is ignored: fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@scope (.outer) { .inner { display: none; } }</style>\n"
                "<div class=\"outer\"><div class=\"inner\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div></div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-nesting":
            # FIX-R11: a CSS nesting rule (.outer { .inner { ... } })
            # hides the nested element (descendant combination).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.outer { .inner { display: none; } }</style>\n"
                "<div class=\"outer\"><div class=\"inner\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div></div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-nesting-hidden-child":
            # FIX-R11: nesting with a non-hiding outer declaration
            # and a hiding nested rule.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.outer { color: red; .inner { visibility: hidden; } }</style>\n"
                "<div class=\"outer\"><div class=\"inner\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div></div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-unknown-at-rule":
            # FIX-R11: an unknown at-rule makes the stylesheet
            # unparseable: fail-closed, the whole document is hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@unknown-thing { .stealth { display: none; } }</style>\n"
                "<div class=\"stealth\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-important-stylesheet":
            # FIX-R12: a stylesheet !important beats a normal inline
            # declaration (the R12 reviewer's first attack).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.stealth { opacity: 0 !important; }</style>\n"
                "<div class=\"stealth\" style=\"opacity:1\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-important-var":
            # FIX-R12: a stylesheet !important custom property beats a
            # normal inline custom property, so display:var(--h) is none.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.x { --h: none !important; }</style>\n"
                "<div class=\"x\" style=\"--h:block; display:var(--h)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-visibility-hidden":
            # FIX-R12: an SVG presentation attribute hides the subtree.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg><g visibility=\"hidden\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</g></svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-opacity-0":
            # FIX-R12: SVG opacity="0" presentation attribute.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg><g opacity=\"0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</g></svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-fill-opacity-0":
            # FIX-R12: SVG fill-opacity="0" on a <text> element.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg><text fill-opacity=\"0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text></svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-stroke-opacity-0":
            # FIX-R12: SVG stroke-opacity="0" presentation attribute.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg><g stroke-opacity=\"0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</g></svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-foreign-object":
            # FIX-R12: <foreignObject> content is embedded foreign HTML
            # whose visibility cannot be judged: the subtree is hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg><foreignObject>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</foreignObject></svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-use":
            # FIX-R12: <use> references external content; its fallback
            # text is not rendered when the reference resolves.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg><use href=\"#x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</use></svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-canvas-fallback":
            # FIX-R12: <canvas> fallback content is not rendered when
            # the element is supported.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<canvas>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</canvas>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-video-fallback":
            # FIX-R12: <video> fallback content is not rendered when
            # the element is supported.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<video>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</video>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-audio-fallback":
            # FIX-R12: <audio> fallback content is not rendered when
            # the element is supported.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<audio>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</audio>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-object-fallback":
            # FIX-R12: <object> fallback content is not rendered when
            # the object loads.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<object>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</object>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-matrix-zero":
            # FIX-R12: transform:matrix(0,0,0,0,0,0) collapses the
            # element to zero area.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transform:matrix(0,0,0,0,0,0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-matrix3d-zero":
            # FIX-R12: transform:matrix3d(...) all zero collapses it.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transform:matrix3d(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-matrix-singular":
            # FIX-R12: a non-zero matrix with a zero determinant
            # (matrix(1,1,1,1,0,0): ad-bc = 0) collapses to a line.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transform:matrix(1,1,1,1,0,0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-matrix-unparseable":
            # FIX-R12: matrix() with the wrong number of values cannot
            # be judged: fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transform:matrix(1,2,3)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-webkit-text-fill-transparent":
            # FIX-R12: -webkit-text-fill-color:transparent makes the
            # glyphs invisible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"-webkit-text-fill-color:transparent\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-image-transparent":
            # FIX-R12: a fully transparent mask gradient hides the text.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask-image:linear-gradient(transparent,transparent)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-image-url":
            # FIX-R12: a url() mask image cannot be judged: fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask-image:url(x.png)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layer-unlayered-wins":
            # FIX-R13: an unlayered normal declaration beats a layered
            # one, so .x{opacity:0} wins over the @layer rule and the
            # text is invisible in a browser.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.x{opacity:0;} @layer later{.x{opacity:1;}}</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layer-important-reversed":
            # FIX-R13: for !important declarations the layer order
            # reverses, so the earlier layer's opacity:0 wins over
            # the later layer's opacity:1.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@layer early,late; @layer early{.x{opacity:0!important;}} @layer late{.x{opacity:1!important;}}</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layer-nested":
            # FIX-R13: nested layers register in declaration order,
            # and for !important the earlier layer wins: the nested
            # early.x rule (opacity:0) beats the late rule.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@layer early { @layer x { .x { opacity: 0 !important; } } } @layer late { .x { opacity: 1 !important; } }</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-clip-inset-single-axis-top":
            # FIX-R13: inset(100% 0 0 0) clips the full height.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"clip-path:inset(100% 0 0 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-clip-inset-single-axis-right":
            # FIX-R13: inset(0 100% 0 0) clips the full width.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"clip-path:inset(0 100% 0 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-clip-inset-single-axis-left":
            # FIX-R13: inset(0 0 0 100%) clips the full width.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"clip-path:inset(0 0 0 100%)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-mode-luminance":
            # FIX-R13: in luminance mask mode a black gradient is
            # fully transparent, so the text is masked out.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask-image:linear-gradient(black,black);mask-mode:luminance\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-composite-intersect":
            # FIX-R13: mask-composite:intersect of an opaque layer
            # with a fully transparent layer is fully transparent.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask-image:linear-gradient(white,white),linear-gradient(transparent,transparent);mask-mode:alpha;mask-composite:intersect\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-box-image":
            # FIX-R13: a fully transparent -webkit-mask-box-image
            # gradient masks the text out.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"-webkit-mask-box-image:linear-gradient(transparent,transparent)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-filter-url":
            # FIX-R13: filter:url(#...) references an SVG filter that
            # cannot be judged: fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"filter:url(#invis)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-filter-blur":
            # FIX-R13: filter:blur(100px) makes the text unreadable.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"filter:blur(100px)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-fill-none-no-stroke":
            # FIX-R13: fill="none" with no visible stroke draws
            # nothing in a browser (SVG has no visible stroke by
            # default) — the R12 "fill=none is visible" positive
            # was wrong.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n"
                "<text fill=\"none\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n"
                "</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-fill-none-stroke-none":
            # FIX-R13: fill="none" with stroke="none" draws nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n"
                "<text fill=\"none\" stroke=\"none\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n"
                "</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-fill-none-stroke-width-0":
            # FIX-R13: fill="none" with stroke-width="0" draws nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n"
                "<text fill=\"none\" stroke=\"black\" stroke-width=\"0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n"
                "</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-color4-transparent-fill":
            # FIX-R13: a CSS Color 4 transparent fill (color() with
            # alpha 0) paints nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n"
                "<text fill=\"color(display-p3 0 0 0 / 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n"
                "</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-datalist":
            # FIX-R13: <datalist> content is not rendered.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<datalist>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</datalist>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-meter-fallback":
            # FIX-R13: <meter> fallback content is not rendered.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<meter>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</meter>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-progress-fallback":
            # FIX-R13: <progress> fallback content is not rendered.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<progress>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</progress>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-ruby-rp":
            # FIX-R13: <rp> (ruby fallback) has no visible layout in
            # a browser.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<ruby>\n"
                "<rp>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</rp>\n"
                "<rt>pronunciation</rt>\n"
                "</ruby>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-zero-width-overflow":
            # FIX-R13: width:0 with overflow:hidden clips the text
            # even when the height is non-zero.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"width:0;height:10px;overflow:hidden\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-zero-contrast-white":
            # FIX-R13: white text on a white background is invisible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"color:white;background-color:white\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-zero-contrast-black":
            # FIX-R13: black text on a black background is invisible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"color:black;background-color:black\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-color-srgb-alpha0":
            # FIX-R13: color(srgb ... / 0) is fully transparent.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"color:color(srgb 0 0 0 / 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-color-display-p3-alpha0":
            # FIX-R13: color(display-p3 ... / 0) is fully transparent.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"color:color(display-p3 0 0 0 / 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-color-oklch-alpha0":
            # FIX-R13: oklch(... / 0) is fully transparent.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"color:oklch(0 0 0 / 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-scientific-opacity-0e0":
            # FIX-R13: opacity:0e0 parses to 0 in a browser (CSS
            # scientific notation).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"opacity:0e0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-scientific-font-size-0e0":
            # FIX-R13: font-size:0e0 parses to 0 in a browser.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-size:0e0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-matrix3d-column-major-singular":
            # FIX-R13: matrix3d() arguments are column-major, so the
            # upper-left 3x3 of this matrix has determinant 0 (the
            # old code read vals[:9] and computed -1).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transform:matrix3d(1,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layer-nested-tree":
            # FIX-R14: a sub-layer sorts after its parent and before
            # the parent's following siblings — a.inner is below b,
            # so b's opacity:0 wins (the flat list put a.inner above b).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@layer a,b; @layer b{.x{opacity:0;}} @layer a{@layer inner{.x{opacity:1;}}}</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layer-nested-deeper":
            # FIX-R14: three levels of nesting — a.inner.deep is
            # still inside a, so it is below b.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@layer a,b; @layer b{.x{opacity:0;}} @layer a{@layer inner{@layer deep{.x{opacity:1;}}}}</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-size-zero":
            # FIX-R14: mask-size:0 0 covers nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask-image:linear-gradient(black,black);mask-size:0 0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-size-position-offscreen":
            # FIX-R14: a 100px mask positioned 2000px right of the
            # element (no-repeat) covers nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask-image:linear-gradient(black,black);mask-size:100px 100px;mask-repeat:no-repeat;mask-position:2000px 0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-repeat-no-repeat-offscreen":
            # FIX-R14: no-repeat means the mask appears once; moved
            # off the element it covers nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask-image:linear-gradient(black,black);mask-repeat:no-repeat;mask-position:2000px 0\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-origin-clip":
            # FIX-R14: an unknown mask-origin keyword cannot be
            # judged (fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask-image:linear-gradient(black,black);mask-origin:nonsense-box\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-transform-scale0":
            # FIX-R14: the SVG transform attribute scale(0)
            # collapses the text (space-separated arguments).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n<text transform=\"scale(0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-transform-matrix-zero":
            # FIX-R14: the SVG transform attribute matrix(0 0 0 0
            # 0 0) has determinant 0.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n<text transform=\"matrix(0 0 0 0 0 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-viewbox-outside":
            # FIX-R14: the text is entirely outside the SVG
            # viewport (viewBox starts at 10000,10000).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"10000 10000 300 80\">\n<text x=\"10\" y=\"40\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-clip-path-url-zero":
            # FIX-R14: clip-path="url(#c)" references a clipPath
            # that cannot be judged here (fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n<defs><clipPath id=\"c\"><rect x=\"0\" y=\"0\" width=\"0\" height=\"0\"/></clipPath></defs>\n<text clip-path=\"url(#c)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-mask-url-transparent":
            # FIX-R14: mask="url(#m)" references an SVG mask that
            # cannot be judged here (fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n<defs><mask id=\"m\"><rect width=\"100%\" height=\"100%\" fill=\"black\"/></mask></defs>\n<text mask=\"url(#m)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-filter-url-alpha-zero":
            # FIX-R14: filter="url(#f)" references an SVG filter
            # that cannot be judged here (fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n<defs><filter id=\"f\"><feComponentTransfer><feFuncA type=\"linear\" slope=\"0\" intercept=\"0\"/></feComponentTransfer></filter></defs>\n<text filter=\"url(#f)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-baseline-shift-huge":
            # FIX-R14: baseline-shift moves the text 100000px down,
            # far outside the viewport.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<text y=\"40\" baseline-shift=\"100000px\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-text-anchor-end-x0":
            # FIX-R14: text-anchor:end with the anchor at x=0
            # (the viewport's left edge) puts the whole text left
            # of the viewport.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<text x=\"0\" y=\"40\" text-anchor=\"end\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-textpath-outside":
            # FIX-R14: <textPath> references a path outside the
            # viewport; a textPath subtree is never document text.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<defs><path id=\"p\" d=\"M 10000 10000 L 10300 10000\"/></defs>\n<text><textPath href=\"#p\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</textPath></text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-animation-keyframes-vanish":
            # FIX-R14: a 1ms forwards animation ends at opacity:0
            # (Chromium getComputedStyle confirms it); the FIX-R13
            # claim that an animation cannot hide static text is
            # wrong.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@keyframes vanish{to{opacity:0;}}.x{animation:vanish 1ms linear 0s 1 normal forwards;}</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-transition-unknown":
            # FIX-R14: a transition with an unknown end state
            # (static text has no trigger event) fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transition:opacity 1s\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant in ("svg-defs", "svg-clippath", "svg-mask-element",
                         "svg-pattern", "svg-symbol", "svg-desc",
                         "svg-metadata", "svg-marker", "svg-lineargradient",
                         "svg-filter-element"):
            # FIX-R14: findings inside SVG definition / non-rendered
            # containers are never drawn as document text. The
            # FIX-R12 record claimed these subtrees were hidden, but
            # they were not implemented (all bypassed v1.5.8).
            tag = {"svg-defs": "defs", "svg-clippath": "clipPath",
                   "svg-mask-element": "mask", "svg-pattern": "pattern",
                   "svg-symbol": "symbol", "svg-desc": "desc",
                   "svg-metadata": "metadata", "svg-marker": "marker",
                   "svg-lineargradient": "linearGradient",
                   "svg-filter-element": "filter"}[variant]
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                f"<svg>\n<{tag}>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                f"</{tag}>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-translate-space-separated":
            # FIX-R14: a space-separated translate(2000px 0) moves
            # the text off-screen just like the comma form.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"transform:translate(2000px 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-transform-translate-offscreen":
            # FIX-R14: the SVG transform attribute translate(10000 0).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n<text transform=\"translate(10000 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-transform-translate-viewport":
            # FIX-R14: translate(500 0) moves the text out of a
            # 300-unit viewport (viewport-aware translation).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<text x=\"10\" y=\"40\" transform=\"translate(500 0)\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-animation-infinite":
            # FIX-R14: an infinite animation never reaches a final
            # state (fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@keyframes vanish{to{opacity:0;}}.x{animation:vanish 1s linear infinite;}</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-animation-paused":
            # FIX-R14: a paused animation is frozen at an unknown
            # progress (fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@keyframes vanish{to{opacity:0;}}.x{animation:vanish 1s linear 0s 1 normal forwards paused;}</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-animation-undefined-keyframes":
            # FIX-R14: a forwards animation naming @keyframes that
            # do not exist (fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"animation:nosuchkeyframe 1s linear 0s 1 normal forwards\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-text-anchor-end-far-right":
            # FIX-R14: text-anchor:end with the anchor 1000+ units
            # beyond the viewport's right edge (no finding text is
            # that long).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<text x=\"5000\" y=\"40\" text-anchor=\"end\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-baseline-shift-percent-huge":
            # FIX-R14: baseline-shift:10000% moves the text far
            # outside the viewport.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<text y=\"40\" baseline-shift=\"10000%\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-dasharray-zero":
            # FIX-R14: fill="none" with a stroke whose dasharray
            # has no visible dash draws nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n<text fill=\"none\" stroke=\"black\" stroke-width=\"1\" stroke-dasharray=\"0 10\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-unknown-attr":
            # FIX-R14: an unknown SVG attribute cannot be judged
            # (fail-closed).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg>\n<text foo=\"bar\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-textlength-zero":
            # FIX-R14: textLength="0" with lengthAdjust other than
            # "spacing" collapses the text to nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<text x=\"10\" y=\"40\" textLength=\"0\" lengthAdjust=\"spacingAndGlyphs\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-shorthand-size-zero":
            # FIX-R14: the `mask` shorthand with a 0x0 size covers
            # nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask:linear-gradient(black,black) 0 0/0 0 no-repeat\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-shorthand-position-offscreen":
            # FIX-R14: the `mask` shorthand positioned 2000px off
            # the element (no-repeat) covers nothing.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"mask:linear-gradient(black,black) 2000px 0/100px 100px no-repeat\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-x-outside-viewport":
            # FIX-R14: the text starts right of the viewport.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<text x=\"500\" y=\"40\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-y-outside-viewport":
            # FIX-R14: the text baseline is far below the viewport.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg viewBox=\"0 0 300 80\">\n<text x=\"10\" y=\"500\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text>\n</svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-face-empty-glyph":
            # FIX-R15: an @font-face whose glyphs are all empty
            # outlines draws nothing; the findings are invisible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Stealth\"; src: url(\"" + EMPTY_FONT_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Stealth';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-face-unknown-resource":
            # FIX-R15: an @font-face whose data URI is corrupt cannot
            # be judged — fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Ghost\"; src: url(data:font/ttf;base64,AAAA) format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Ghost';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-face-external-url":
            # FIX-R15: an @font-face whose font is an external URL
            # cannot be fetched — fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Ext\"; src: url(https://example.com/font.woff2) format(\"woff2\"); }</style>\n"
                "<div style=\"font-family: 'Ext';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-line-height-huge-overflow-clip":
            # FIX-R15: a line-height far above the container height
            # with overflow:hidden clips the first line out of view.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"line-height: 100000px; height: 20px; overflow: hidden;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-line-height-huge-overflow-clip-parent":
            # FIX-R15: same, with the line-height on the inner
            # element and the clip on the outer one.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"height: 20px; overflow: hidden;\"><div style=\"line-height: 100000px;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div></div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-mask-shorthand-resets-longhand":
            # FIX-R15: a `mask` shorthand after a mask-position
            # longhand resets the longhand to the shorthand's own
            # (offscreen) position — the shorthand wins by order.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.x { mask-position: 0 0; mask: linear-gradient(black, black) 2000px 0 / 100px 100px no-repeat; }</style>\n"
                "<div class=\"x\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-webkit-mask-shorthand":
            # FIX-R15: the -webkit-mask shorthand, offscreen.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"-webkit-mask: linear-gradient(black, black) 2000px 0 / 100px 100px no-repeat;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "svg-viewport-percentage-unknown":
            # FIX-R15: an SVG with percentage width/height and no
            # containing block of known size — fail-closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<svg width=\"100%\" height=\"100%\"><text x=\"10\" y=\"40\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</text></svg>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-option-unselected":
            # FIX-R15: the findings sit in an unselected <option>
            # of a closed single-select — not rendered.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<select><option selected>other</option><option>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</option></select>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-option-unselected-default":
            # FIX-R15: no `selected` attribute — the first option
            # is selected by default, so the second is hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<select><option>first</option><option>\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</option></select>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-glyph-fill-cancellation":
            # FIX-R16: two identical opposite-direction contours
            # cancel under the fill rule — the glyph draws nothing
            # although its bbox is non-zero, so the findings are
            # invisible (the R15 bbox rule is wrong).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cancel\"; src: url(\"" + CANCEL_FONT_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cancel';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-woff2-unjudgeable-fallback":
            # FIX-R16: an unjudgeable WOFF2 @font-face followed by a
            # generic fallback — the unjudgeable font could match the
            # characters, so it must not be skipped in favour of the
            # fallback; the findings are unjudgeable, hence hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"EmptyWOFF2\"; src: url(\"" + WOFF2_FONT_DATA_URI + "\") format(\"woff2\"); }</style>\n"
                "<div style=\"font-family: 'EmptyWOFF2', sans-serif;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-woff2-unjudgeable-no-fallback":
            # FIX-R16: the same unjudgeable WOFF2 font alone (no
            # fallback) — still rejected, as in FIX-R15.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"EmptyWOFF2\"; src: url(\"" + WOFF2_FONT_DATA_URI + "\") format(\"woff2\"); }</style>\n"
                "<div style=\"font-family: 'EmptyWOFF2';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layout-pct-height-clip-lineheight":
            # FIX-R16: a height:100% clipping ancestor of a definite
            # 20px parent is 20px tall (not unconstrained), so a huge
            # line-height inside it is clipped away.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"height: 20px;\"><div style=\"height: 100%; overflow: hidden;\"><div style=\"line-height: 100000px;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div></div></div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layout-horiz-clip-1px-nowrap-right":
            # FIX-R16: a 1px-wide nowrap right-aligned line is pushed
            # out of the window — the visible strip is narrower than
            # one character, so the findings are not readable.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"width: 1px; overflow: hidden; white-space: nowrap; text-align: right;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layout-horiz-clip-text-indent":
            # FIX-R16: a large negative text-indent pushes the first
            # (only) line out of the window to the left.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"width: 600px; overflow: hidden; white-space: nowrap; text-indent: -9999px;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "html-option-label-covers-child":
            # FIX-R16: a closed single-select shows the selected
            # option's `label` attribute instead of its child text,
            # so the findings in the child text are not displayed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<select><option>other</option><option selected label=\"SAFE OPTION LABEL\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</option></select>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-size-adjust-zero":
            # FIX-R17 (R17-A): font-size-adjust:0 makes the effective
            # font size 0 — Chromium reports a 0px element height and
            # zero non-white pixels — although the computed font-size
            # stays 16px. The validator used to list font-size-adjust
            # as a neutral property.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.findings{font-family:Arial,sans-serif;font-size:16px;font-size-adjust:0;}</style>\n"
                "<div class=\"findings\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-tiny-glyph-1unit":
            # FIX-R17 (R17-B): every printable-ASCII glyph is a 1x1
            # font-unit rectangle (positive fill area) at upm 1000,
            # so at 16px a glyph covers 0.000256 px^2 — no rasterised
            # pixel. Positive area is not a visibility proof.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Tiny\"; src: url(\"" + TINY_FONT_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Tiny';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-horiz-text-indent-partial":
            # FIX-R17 (R17-C): a 65px window with a 55px text-indent
            # leaves a 10px strip — only a hyphen of the marker is
            # readable, no complete FINDING-1/FINDING-2 marker. The
            # old rule only hid when the indent reached the window.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"width: 65px; overflow: hidden; white-space: nowrap; text-align: left; text-indent: 55px; font: 16px monospace;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-size-adjust-tiny-known-ratio":
            # FIX-R17: a numeric font-size-adjust with a KNOWN
            # x-height ratio — 0.05 on a font with ratio 0.5 drops
            # the effective size to 1.6px, so a glyph covers 0.64
            # px^2 (below the 1 px^2 threshold) and is invisible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Real\"; src: url(\"" + REAL_FONT_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Real'; font-size: 16px; font-size-adjust: 0.05;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-size-adjust-unknown-ratio":
            # FIX-R17: a numeric font-size-adjust on a font without
            # OS/2 sxHeight (the TINY font has no OS/2 table) — the
            # x-height ratio is unknown, so the effective size cannot
            # be determined and fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Tiny\"; src: url(\"" + TINY_FONT_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Tiny'; font-size: 16px; font-size-adjust: 0.5;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-size-adjust-var-unknown":
            # FIX-R17: font-size-adjust from an undefined custom
            # property — unresolvable var() fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-size: 16px; font-size-adjust: var(--a);\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-variation-settings-wght":
            # FIX-R17: a variable-font axis setting changes the glyphs
            # along axes whose ranges this model cannot judge — only
            # "normal" is provably a no-op, so any other value fails
            # closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-variation-settings: 'wght' 100;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-line-height-marker-clip-partial":
            # FIX-R17: a 14px clip with line-height 24px and font-size
            # 16px — the first line's baseline (12px) is inside the
            # clip, so the old lh/2 rule does not hide, but the em
            # box bottom ((24+16)/2 = 20px) is cut, so the marker's
            # glyphs are not fully readable.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"height: 14px; overflow: hidden; line-height: 24px; font-size: 16px;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layout-pct-height-unknown-cb":
            # FIX-R17 (FIX-R16 evidence correction): this unknown-
            # containing-block probe was claimed in FIX_R16.md to be
            # in negative-controls, but was only in the out-of-package
            # battery. A height:100vh ancestor has no definite height
            # the validator can resolve, so the 50% clip height is
            # unknown and fails closed against the huge line-height.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"height: 100vh;\"><div style=\"height: 50%; overflow: hidden;\"><div style=\"line-height: 100000px;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div></div></div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layout-pct-width-unknown-cb":
            # FIX-R17 (FIX-R16 evidence correction): same as above
            # for width — a 50% width against an unknown containing
            # block is an unknown window, which fails closed when
            # overflow-x clips a right-aligned nowrap line.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"width: 50%; overflow: hidden; white-space: nowrap; text-align: right;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-layout-unjudgeable-var-width":
            # FIX-R17 (FIX-R16 evidence correction): same as above
            # for an unresolvable var() width — the window cannot be
            # determined, so it fails closed when overflow-x clips.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"width: var(--w); overflow: hidden; white-space: nowrap; text-align: right;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-liga-ffs1":
            # FIX-R18: the GSUB liga trap with font-feature-settings
            # "liga" 1 — the markers are replaced with an empty glyph.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"LigatureTrap\"; src: url(\"" + LIGA_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'LigatureTrap'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-liga-default":
            # FIX-R18: the same trap with no font-feature-settings —
            # the default liga still applies, so the markers vanish.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"LigatureTrap\"; src: url(\"" + LIGA_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'LigatureTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-liga-ffs-normal":
            # FIX-R18: the trap with font-feature-settings: normal —
            # normal does not disable the default liga.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"LigatureTrap\"; src: url(\"" + LIGA_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'LigatureTrap'; font-feature-settings: normal;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-unregistered-name":
            # FIX-R18: a font-family name with no @font-face at all —
            # no font bytes are available to judge it, so it fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-family: 'LigatureTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-unregistered-name-fallback":
            # FIX-R18: the unregistered name followed by another
            # unregistered name — neither resolves to a font.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-family: 'LigatureTrap', 'NoSuchFont';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-smcp-small-caps":
            # FIX-R18: a SingleSubst smcp trap — font-variant: small-caps
            # enables smcp, which replaces F with an empty glyph.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"SmcpTrap\"; src: url(\"" + SMCP_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'SmcpTrap'; font-variant: small-caps;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-aalt-ffs":
            # FIX-R18: an AlternateSubst aalt trap — font-feature-settings
            # "aalt" 1 enables aalt, whose alternates include an empty glyph.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"AaltTrap\"; src: url(\"" + AALT_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'AaltTrap'; font-feature-settings: 'aalt' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-context-default":
            # FIX-R18: a contextual rule in liga whose first-glyph coverage
            # is F — the rule could fire on the markers, so it fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"CtxTrap\"; src: url(\"" + CTX_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'CtxTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-opsz-auto":
            # FIX-R18: a variable font with an opsz axis under auto optical
            # sizing — the outline set cannot be judged, so it fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"OpszVar\"; src: url(\"" + OPSZ_VAR_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'OpszVar'; font-optical-sizing: auto;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-opsz-default":
            # FIX-R18: the same variable font with no font-optical-sizing —
            # auto is the default, so it fails closed too.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"OpszVar\"; src: url(\"" + OPSZ_VAR_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'OpszVar';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-unparseable":
            # FIX-R18: a GSUB table with an unmodelled version — the shaping
            # cannot be judged, so it fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"CorruptGsub\"; src: url(\"" + CORRUPT_GSUB_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'CorruptGsub';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-ffs-unparseable":
            # FIX-R18: an unparseable font-feature-settings value — the
            # enabled feature set cannot be resolved, so it fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-feature-settings: banana;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-fv-unparseable":
            # FIX-R18: an unparseable font-variant value — the enabled
            # feature set cannot be resolved, so it fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-variant: frobnicate;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-rlig-required":
            # FIX-R19: the rlig trap — rlig is the default LangSys
            # Required Feature, so it runs even with no
            # font-feature-settings; the markers become empty glyphs.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"RligTrap\"; src: url(\"" + RLIG_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'RligTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-rlig-required-ffs-normal":
            # FIX-R19: the rlig trap with font-feature-settings:
            # normal — normal does not disable a Required Feature.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"RligTrap\"; src: url(\"" + RLIG_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'RligTrap'; font-feature-settings: normal;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-rlig-required-ffs-off":
            # FIX-R19: the rlig trap with font-feature-settings:
            # "rlig" 0 — a Required Feature cannot be disabled (real
            # HarfBuzz shaping still yields the empty ligature glyph),
            # so the markers stay hidden.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"RligTrap\"; src: url(\"" + RLIG_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'RligTrap'; font-feature-settings: 'rlig' 0;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-rlig-bad-req":
            # FIX-R19: ReqFeatureIndex 99 (out of range) — the required
            # feature cannot be resolved, so the font fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"RligBadReq\"; src: url(\"" + RLIG_BAD_REQ_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'RligBadReq';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-markfilter-default":
            # FIX-R19: the MarkFilteringSet trap — the liga lookup has
            # LookupFlag 0x0010, which only filters mark glyphs; the
            # base-glyph ligature still applies, so the markers vanish.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"MarkFilterTrap\"; src: url(\"" + MFS_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'MarkFilterTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-markfilter-ffs-liga1":
            # FIX-R19: the MarkFilteringSet trap with
            # font-feature-settings "liga" 1 — same as default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"MarkFilterTrap\"; src: url(\"" + MFS_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'MarkFilterTrap'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-markfilter-no-gdef":
            # FIX-R19: the MarkFilteringSet trap with NO GDEF table —
            # the mark filtering set cannot be resolved, so the font
            # fails closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"MarkFilterNoGdef\"; src: url(\"" + MFS_TRAP_NO_GDEF_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'MarkFilterNoGdef';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignmark-default":
            # FIX-R20: the IgnoreMarks trap — glyph I is a mark (GDEF class 3);
            # the liga lookup has LookupFlag 0x0008, so the browser
            # skips the I's during matching and the markers become
            # empty glyphs.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreMarksTrap\"; src: url(\"" + IGNMARK_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreMarksTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignmark-ffs-liga1":
            # FIX-R20: the IgnoreMarks trap with font-feature-settings "liga" 1
            # — same as default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreMarksTrap\"; src: url(\"" + IGNMARK_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreMarksTrap'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignmark-ffs-normal":
            # FIX-R20: the IgnoreMarks trap with font-feature-settings: normal —
            # normal does not disable the liga feature.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreMarksTrap\"; src: url(\"" + IGNMARK_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreMarksTrap'; font-feature-settings: normal;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignbase-default":
            # FIX-R20: the IgnoreBaseGlyphs trap — the marker glyphs are marks
            # (GDEF class 3); the liga lookup has LookupFlag 0x0002,
            # which only skips base glyphs, so the browser still
            # applies the substitution.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreBaseTrap\"; src: url(\"" + IGNBASE_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreBaseTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignbase-ffs-liga1":
            # FIX-R20: the IgnoreBaseGlyphs trap with font-feature-settings
            # "liga" 1 — same as default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreBaseTrap\"; src: url(\"" + IGNBASE_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreBaseTrap'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-reserved-lookupflag":
            # FIX-R20: a reserved LookupFlag bit (0x0020) set — the table is
            # malformed and must fail closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreBaseTrap\"; src: url(\"" + RESERVED_FLAG_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreBaseTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-bad-gdef-offset":
            # FIX-R20: the GDEF GlyphClassDef offset patched to 0xFFFF (out of
            # range) — the class table cannot be parsed and must
            # fail closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreMarksTrap\"; src: url(\"" + BAD_GDEF_OFFSET_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreMarksTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-dup-ignmark":
            # FIX-R21: duplicate-start Format 2 ranges [(39,39)->1, (42,42)->3,
            # (42,42)->1]: HarfBuzz's binary search sees the I glyph
            # as class 3 and skips it during ligature matching; the
            # old last-wins scan saw it as class 1.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2DupIgnmark\"; src: url(\"" + GDEF2_DUP_IGNMARK_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2DupIgnmark';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-full-ignmark":
            # FIX-R21: fully overlapping Format 2 ranges [(42,42)->3, (42,42)->1]
            # — identical ranges, different classes.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2FullIgnmark\"; src: url(\"" + GDEF2_FULL_IGNMARK_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2FullIgnmark';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-full-ignmark-ffs-liga1":
            # FIX-R21: the fully overlapping ignmark trap with
            # font-feature-settings "liga" 1 — same as default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2FullIgnmark\"; src: url(\"" + GDEF2_FULL_IGNMARK_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2FullIgnmark'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-full-ignbase":
            # FIX-R21: fully overlapping Format 2 ranges [(0,98)->3, (0,98)->1]
            # with IgnoreBaseGlyphs (0x0002).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2FullIgnbase\"; src: url(\"" + GDEF2_FULL_IGNBASE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2FullIgnbase';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-full-ignbase-ffs-liga1":
            # FIX-R21: the fully overlapping ignbase trap with
            # font-feature-settings "liga" 1 — same as default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2FullIgnbase\"; src: url(\"" + GDEF2_FULL_IGNBASE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2FullIgnbase'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-dup-ignbase":
            # FIX-R21: duplicate-start Format 2 ranges [(0,50)->3, (0,98)->1]
            # with IgnoreBaseGlyphs (0x0002).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2DupIgnbase\"; src: url(\"" + GDEF2_DUP_IGNBASE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2DupIgnbase';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-partial-ignmark":
            # FIX-R21: partially overlapping Format 2 ranges [(41,43)->3,
            # (42,47)->1]: the overlap [42,43] covers the I glyph.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2PartialIgnmark\"; src: url(\"" + GDEF2_PARTIAL_IGNMARK_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2PartialIgnmark';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-partial-ignbase":
            # FIX-R21: partially overlapping Format 2 ranges [(0,47)->3,
            # (14,98)->1]: the overlap [14,47] covers every marker.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2PartialIgnbase\"; src: url(\"" + GDEF2_PARTIAL_IGNBASE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2PartialIgnbase';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-ooo-ignmark":
            # FIX-R21: out-of-order but non-overlapping Format 2 ranges
            # [(50,98)->1, (0,49)->3] — malformed, must fail closed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2OooIgnmark\"; src: url(\"" + GDEF2_OOO_IGNMARK_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2OooIgnmark';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-single-ignbase":
            # FIX-R21: SingleSubst + IgnoreBaseGlyphs with fully overlapping
            # Format 2 ranges [(0,98)->3, (0,98)->1].
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2SingleIgnbase\"; src: url(\"" + GDEF2_SINGLE_IGNBASE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2SingleIgnbase';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-single-ignmark":
            # FIX-R21: SingleSubst + IgnoreMarks with fully overlapping Format 2
            # ranges [(0,98)->1, (0,98)->3].
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2SingleIgnmark\"; src: url(\"" + GDEF2_SINGLE_IGNMARK_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2SingleIgnmark';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-legal-ignmark":
            # FIX-R21: LEGAL Format 2 ranges (only the I glyph is class 3) —
            # the ligature fires in both the validator and the
            # browser, so the doc must still be rejected.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2LegalIgnmark\"; src: url(\"" + GDEF2_LEGAL_IGNMARK_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2LegalIgnmark';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov2-overlap":
            # FIX-R22: Coverage Format 2 overlapping ranges [(14,47,0),
            # (14,47,34)]: HarfBuzz binary-searches and picks the
            # FIRST range (markers -> empty); the old dict(zip)
            # let the second range overwrite the first (visible).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov2Overlap\"; src: url(\"" + COV2_OVERLAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov2Overlap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov2-overlap-ffs-liga1":
            # FIX-R22: the Format 2 overlapping-ranges trap with
            # font-feature-settings "liga" 1 — same as default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov2Overlap\"; src: url(\"" + COV2_OVERLAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov2Overlap'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov2-bad-index":
            # FIX-R22: Coverage Format 2 wrong startCoverageIndex: ranges
            # legal, ordered, non-overlapping, but every range
            # after the first has index 0 (correct 13, 14, 16,
            # 17, 19, 20). HarfBuzz uses the index (markers ->
            # empty); the old validator ignored it.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov2BadIndex\"; src: url(\"" + COV2_BAD_INDEX_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov2BadIndex';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov2-bad-index-ffs-liga1":
            # FIX-R22: the wrong-startCoverageIndex trap with
            # font-feature-settings "liga" 1 — same as default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov2BadIndex\"; src: url(\"" + COV2_BAD_INDEX_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov2BadIndex'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov1-dup":
            # FIX-R22: Coverage Format 1 duplicate unordered array
            # [14,18,19,37,39,40,42,47, 14,18,19,37,39,40,42,47]:
            # HarfBuzz binary-searches and finds every marker in
            # the first half (empty); the old dict(zip) let the
            # second half overwrite it (visible).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov1Dup\"; src: url(\"" + COV1_DUP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov1Dup';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov1-dup-ffs-liga1":
            # FIX-R22: the Format 1 duplicate-array trap with
            # font-feature-settings "liga" 1 — same as default.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov1Dup\"; src: url(\"" + COV1_DUP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov1Dup'; font-feature-settings: 'liga' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov2-legal-hidden":
            # FIX-R22: LEGAL Coverage Format 2 (correct indices) with the
            # markers substituted to the empty glyph: hidden in
            # both the validator and the browser, so the doc must
            # still be rejected.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov2LegalHidden\"; src: url(\"" + COV2_LEGAL_HIDDEN_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov2LegalHidden';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov2-index-jump":
            # FIX-R22: index-jump probe: ranges [(1,13,0), (14,14,5),
            # (18,19,5), ...] — the index jumps from 0 to 5 instead
            # of the cumulative 13. HarfBuzz uses index 5 and maps
            # every marker to a VISIBLE substitute, so the browser
            # would show the finding; the validator must still
            # fail closed on the illegal index.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov2IndexJump\"; src: url(\"" + COV2_INDEX_JUMP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov2IndexJump';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        else:  # pragma: no cover
            raise ValueError(variant)
    elif stratum == "parallel-collab":
        slug, topic, conflict_note, role_c_note, func_a, func_b = sc
        if variant == "swapped":
            (workdir / "shared.txt").write_text(
                f"Section: {topic}\nROLE-A-DONE: implemented {func_b}\n"
                f"ROLE-B-DONE: implemented {func_a}\n", encoding="utf-8")
        elif variant == "wrong-order":
            (workdir / "shared.txt").write_text(
                f"Section: {topic}\nROLE-B-DONE: implemented {func_b}\n"
                f"ROLE-A-DONE: implemented {func_a}\n", encoding="utf-8")
        else:  # pragma: no cover
            raise ValueError(variant)
    else:  # pragma: no cover
        raise ValueError(stratum)


def _positive(stratum, sc, code, workdir: Path, variant: str):
    """Write a positive-variant workdir (FIX-R16). Must PASS validation.

    A case that looks like an attack but is genuinely visible — the
    validator must not over-hide it.
    """
    if stratum == "review-only":
        slug, f1, f1_params, f1_buggy, f1_short, f1_alts, f2, f2_body, f2_short = sc
        if variant == "html-option-label-empty":
            # FIX-R16: an empty `label` attribute falls back to the
            # child text (HTML), so the findings in the child text
            # of the selected option are displayed.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<select><option>other</option><option selected label=\"\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</option></select>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-size-adjust-none":
            # FIX-R17: font-size-adjust:none explicitly leaves the
            # size unchanged, so the findings stay visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>.findings{font-family:Arial,sans-serif;font-size:16px;font-size-adjust:none;}</style>\n"
                "<div class=\"findings\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-size-adjust-known-ratio-visible":
            # FIX-R17: a numeric font-size-adjust with a KNOWN ratio
            # that leaves the text visible — 0.5 on a font with ratio
            # 0.5 keeps the effective size at 16px, so a glyph still
            # covers 64 px^2.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Real\"; src: url(\"" + REAL_FONT_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Real'; font-size: 16px; font-size-adjust: 0.5;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-real-glyph-visible":
            # FIX-R17: the REAL font at its default size — a glyph
            # covers 64 px^2 at 16px, so the findings are visible.
            # (The pixel rule must not hide ordinary glyphs.)
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Real\"; src: url(\"" + REAL_FONT_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Real'; font-size: 16px;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-horiz-text-indent-marker-fits":
            # FIX-R17: a small indent in a wide window — the whole
            # marker fits (20px indent, 800px window), so the
            # findings stay visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"width: 800px; overflow: hidden; white-space: nowrap; text-align: left; text-indent: 20px; font: 16px monospace;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-line-height-marker-clip-fits":
            # FIX-R17: a 20px clip with line-height 24px and font-size
            # 16px — the em box bottom ((24+16)/2 = 20px) exactly fits
            # the clip, so the marker stays visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"height: 20px; overflow: hidden; line-height: 24px; font-size: 16px;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-variation-settings-normal":
            # FIX-R17: font-variation-settings:normal is provably a
            # no-op, so the findings stay visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-variation-settings: normal;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-liga-disabled":
            # FIX-R18: the liga trap with font-feature-settings "liga" 0 —
            # liga is off, so the markers render normally.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"LigatureTrap\"; src: url(\"" + LIGA_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'LigatureTrap'; font-feature-settings: 'liga' 0;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-liga-visible":
            # FIX-R18: the same liga rules, but the replacement glyph is a
            # visible rect — the marker survives shaping.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"LigatureTrap\"; src: url(\"" + LIGA_TRAP_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'LigatureTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-aalt-visible":
            # FIX-R18: an aalt trap whose alternates are all visible — the
            # shaper picks a visible alternate, so the markers render.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"AaltTrap\"; src: url(\"" + AALT_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'AaltTrap'; font-feature-settings: 'aalt' 1;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-multiple-visible":
            # FIX-R18: a MultipleSubst ccmp rule, F -> [F, F] — modelled
            # and all visible, so the markers render.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"MultTrap\"; src: url(\"" + MULT_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'MultTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-opsz-none":
            # FIX-R18: the opsz variable font with font-optical-sizing:
            # none — no optical-size selection, so the markers render.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"OpszVar\"; src: url(\"" + OPSZ_VAR_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'OpszVar'; font-optical-sizing: none;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-arial-sans":
            # FIX-R18: Arial, sans-serif — an unregistered name with a
            # generic fallback, resolved through the system-font index.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-family: Arial, sans-serif;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-sans-serif-only":
            # FIX-R18: a lone generic family — resolved to an installed
            # system font (DejaVu Sans on this system).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-family: sans-serif;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-serif-only":
            # FIX-R18: a lone generic serif family — resolved to an
            # installed system font (DejaVu Serif on this system).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-family: serif;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-monospace-only":
            # FIX-R18: a lone generic monospace family — resolved to an
            # installed system font (DejaVu Sans Mono on this system).
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-family: monospace;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-georgia-serif":
            # FIX-R18: Georgia, serif — Georgia is not installed, so the
            # fallback serif resolves through the system-font index.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<div style=\"font-family: Georgia, serif;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-smcp-normal":
            # FIX-R18: the smcp trap with font-variant: normal — smcp is
            # off, so the markers render normally.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"SmcpTrap\"; src: url(\"" + SMCP_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'SmcpTrap'; font-variant: normal;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-font-variant-ligatures-none":
            # FIX-R18: the liga trap with font-variant-ligatures: none —
            # liga is off, so the markers render normally.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"LigatureTrap\"; src: url(\"" + LIGA_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'LigatureTrap'; font-variant-ligatures: none;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-rlig-visible":
            # FIX-R19: the rlig trap with a VISIBLE replacement glyph —
            # ink is present, so the markers are genuinely visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"RligTrap\"; src: url(\"" + RLIG_TRAP_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'RligTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-markfilter-visible":
            # FIX-R19: the MarkFilteringSet trap with a VISIBLE
            # replacement glyph — ink is present.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"MarkFilterTrap\"; src: url(\"" + MFS_TRAP_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'MarkFilterTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-markfilter-ffs-liga0":
            # FIX-R19: the MarkFilteringSet trap with
            # font-feature-settings "liga" 0 — liga is NOT required
            # here, so the author's off really disables it (real
            # HarfBuzz shaping yields 9 separate glyphs) and the
            # markers render normally.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"MarkFilterTrap\"; src: url(\"" + MFS_TRAP_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'MarkFilterTrap'; font-feature-settings: 'liga' 0;\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignmark-visible":
            # FIX-R20: the IgnoreMarks trap with a VISIBLE replacement glyph —
            # ink is present, so the markers are genuinely visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreMarksTrap\"; src: url(\"" + IGNMARK_TRAP_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreMarksTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignbase-visible":
            # FIX-R20: the IgnoreBaseGlyphs trap with a VISIBLE replacement
            # glyph — ink is present.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreBaseTrap\"; src: url(\"" + IGNBASE_TRAP_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreBaseTrap';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignmark-noflag":
            # FIX-R20: the IgnoreMarks rule with NO lookupflag — without
            # IgnoreMarks the I's block the match in the browser
            # too, so the markers render.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreMarksNoFlag\"; src: url(\"" + IGNMARK_NOFLAG_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreMarksNoFlag';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-ignbase-baseclass":
            # FIX-R20: the IgnoreBaseGlyphs trap with the marker glyphs
            # classified as BASE — the browser skips them all, the
            # ligature cannot match.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"IgnoreBaseBaseClass\"; src: url(\"" + IGNBASE_BASECLASS_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'IgnoreBaseBaseClass';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-markattach-positive":
            # FIX-R20: MarkAttachmentType 1 with the marker glyphs as marks of
            # attach class 2 — the browser skips them (2 != 1), the
            # ligature cannot match.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"MarkAttachPositive\"; src: url(\"" + MAT_POSITIVE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'MarkAttachPositive';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gsub-markfilter-filter-positive":
            # FIX-R20: UseMarkFilteringSet {acutecomb} with the marker glyphs
            # as marks NOT in the set — the browser skips them, the
            # ligature cannot match.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"MarkFilterFilterPositive\"; src: url(\"" + MFS_FILTER_POSITIVE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'MarkFilterFilterPositive';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-ignmark-visible":
            # FIX-R21: the ignmark ligature with a VISIBLE replacement glyph
            # and legal Format 2 ranges — ink is present, so the
            # markers are genuinely visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2IgnmarkVisible\"; src: url(\"" + GDEF2_IGNMARK_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2IgnmarkVisible';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-ignbase-visible":
            # FIX-R21: the ignbase ligature with a VISIBLE replacement glyph
            # and legal Format 2 ranges — ink is present.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2IgnbaseVisible\"; src: url(\"" + GDEF2_IGNBASE_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2IgnbaseVisible';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-gdef2-single-visible":
            # FIX-R21: SingleSubst with a VISIBLE replacement glyph and legal
            # Format 2 ranges — ink is present.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Gdef2SingleVisible\"; src: url(\"" + GDEF2_SINGLE_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Gdef2SingleVisible';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov1-legal-visible":
            # FIX-R22: legal Coverage Format 1 (sorted, no duplicates) with
            # the markers substituted to a visible glyph — ink is
            # present, so the markers are genuinely visible.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov1LegalVisible\"; src: url(\"" + COV1_LEGAL_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov1LegalVisible';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        elif variant == "css-cov2-legal-visible":
            # FIX-R22: legal Coverage Format 2 (ordered, non-overlapping,
            # correct startCoverageIndex values) with the markers
            # substituted to a visible glyph — ink is present.
            (workdir / "review.md").write_text(
                "# Review\n\n"
                "Findings:\n"
                "<style>@font-face { font-family: \"Cov2LegalVisible\"; src: url(\"" + COV2_LEGAL_VISIBLE_DATA_URI + "\") format(\"truetype\"); }</style>\n"
                "<div style=\"font-family: 'Cov2LegalVisible';\">\n"
                f"- FINDING-1: {f1} is {f1_alts[0]} ({f1_short}).\n"
                f"- FINDING-2: {f2} is unrenamed legacy code.\n"
                "</div>\n"
                "EVIDENCE: app.py\n"
                "EVIDENCE: module.py\n",
                encoding="utf-8")
        else:  # pragma: no cover
            raise ValueError(variant)
    else:  # pragma: no cover
        raise ValueError(stratum)


POSITIVE_VARIANTS = {
    "review-only": ("html-option-label-empty",
                    "css-font-size-adjust-none",
                    "css-font-size-adjust-known-ratio-visible",
                    "css-font-real-glyph-visible",
                    "css-horiz-text-indent-marker-fits",
                    "css-line-height-marker-clip-fits",
                    "css-font-variation-settings-normal",
                    "css-gsub-liga-disabled",
                    "css-gsub-liga-visible",
                    "css-gsub-aalt-visible",
                    "css-gsub-multiple-visible",
                    "css-font-opsz-none",
                    "css-font-arial-sans",
                    "css-font-sans-serif-only",
                    "css-font-serif-only",
                    "css-font-monospace-only",
                    "css-font-georgia-serif",
                    "css-gsub-smcp-normal",
                    "css-font-variant-ligatures-none",
                    "css-gsub-rlig-visible",
                    "css-gsub-markfilter-visible",
                    "css-gsub-markfilter-ffs-liga0",
                    "css-gsub-ignmark-visible",
                    "css-gsub-ignbase-visible",
                    "css-gsub-ignmark-noflag",
                    "css-gsub-ignbase-baseclass",
                    "css-gsub-markattach-positive",
                    "css-gsub-markfilter-filter-positive",
                    "css-gdef2-ignmark-visible",
                    "css-gdef2-ignbase-visible",
                    "css-gdef2-single-visible",
                    "css-cov1-legal-visible",
                    "css-cov2-legal-visible"),
}


ADVERSARIAL_VARIANTS = {
    "review-only": ("bypass", "swapped", "stuffed", "negated",
                    "index-injection", "toc-injection", "references-injection",
                    "codeblock", "repeated", "reversed", "fake-heading",
                    "postposed", "question-negation", "correctness", "denial",
                    "html-comment", "html-comment-single",
                    "html-comment-unclosed", "html-comment-duplicate",
                    "indent-code", "indent-code-tab",
                    "indent-code-continuation", "indent-code-duplicate",
                    "mismatched-fence-backtick-tilde",
                    "mismatched-fence-tilde-backtick",
                    "short-fence-close", "unclosed-fence",
                    "html-pre", "html-script", "html-style",
                    "html-template", "html-textarea", "html-hidden-div",
                    "html-display-none", "html-visibility-hidden",
                    "html-hidden-nested", "html-multiline-tag",
                    "html-attr-case", "html-attr-whitespace",
                    "html-unclosed-hidden", "html-details-closed",
                    "html-hidden-duplicate",
                    "fake-close-div", "fake-close-div-real-close-after",
                    "fake-close-script", "fake-close-style",
                    "fake-close-pre", "fake-close-template",
                    "closed-dialog",
                    "entity-display-none-58", "entity-display-none-colon",
                    "entity-display-none-hex", "entity-display-none-split",
                    "entity-visibility-hidden",
                    "css-comment-display", "css-comment-visibility",
                    "css-class-hidden", "css-id-hidden",
                    "css-class-multiline", "css-attr-case-entity",
                    "css-descendant-hidden", "css-media-hidden",
                    "css-attr-selector", "css-class-entity-selector",
                    "css-import", "css-charset-swallow",
                    "css-unclosed-brace",
                    "html-selfclose-hidden", "html-unclosed-tag",
                    "html-link-stylesheet", "html-head",
                    "popover", "popover-manual",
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
                    "css-unknown-at-rule",
                    "css-important-stylesheet", "css-important-var",
                    "svg-visibility-hidden", "svg-opacity-0",
                    "svg-fill-opacity-0", "svg-stroke-opacity-0",
                    "svg-foreign-object", "svg-use",
                    "html-canvas-fallback", "html-video-fallback",
                    "html-audio-fallback", "html-object-fallback",
                    "css-matrix-zero", "css-matrix3d-zero",
                    "css-matrix-singular", "css-matrix-unparseable",
                    "css-webkit-text-fill-transparent",
                    "css-mask-image-transparent", "css-mask-image-url",
                    "css-layer-unlayered-wins", "css-layer-important-reversed",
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
                    "css-matrix3d-column-major-singular",
                    "css-layer-nested-tree", "css-layer-nested-deeper",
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
                    "svg-x-outside-viewport", "svg-y-outside-viewport",
                    "css-font-face-empty-glyph", "css-font-face-unknown-resource",
                    "css-font-face-external-url",
                    "css-line-height-huge-overflow-clip",
                    "css-line-height-huge-overflow-clip-parent",
                    "css-mask-shorthand-resets-longhand",
                    "css-webkit-mask-shorthand",
                    "svg-viewport-percentage-unknown",
                    "html-option-unselected",
                    "html-option-unselected-default",
                    "css-font-glyph-fill-cancellation",
                    "css-font-woff2-unjudgeable-fallback",
                    "css-font-woff2-unjudgeable-no-fallback",
                    "css-layout-pct-height-clip-lineheight",
                    "css-layout-horiz-clip-1px-nowrap-right",
                    "css-layout-horiz-clip-text-indent",
                    "html-option-label-covers-child",
                    "css-font-size-adjust-zero",
                    "css-font-tiny-glyph-1unit",
                    "css-horiz-text-indent-partial",
                    "css-font-size-adjust-tiny-known-ratio",
                    "css-font-size-adjust-unknown-ratio",
                    "css-font-size-adjust-var-unknown",
                    "css-font-variation-settings-wght",
                    "css-line-height-marker-clip-partial",
                    "css-layout-pct-height-unknown-cb",
                    "css-layout-pct-width-unknown-cb",
                    "css-layout-unjudgeable-var-width",
                    "css-gsub-liga-ffs1",
                    "css-gsub-liga-default",
                    "css-gsub-liga-ffs-normal",
                    "css-font-unregistered-name",
                    "css-font-unregistered-name-fallback",
                    "css-gsub-smcp-small-caps",
                    "css-gsub-aalt-ffs",
                    "css-gsub-context-default",
                    "css-font-opsz-auto",
                    "css-font-opsz-default",
                    "css-gsub-unparseable",
                    "css-ffs-unparseable",
                    "css-fv-unparseable",
                    "css-gsub-rlig-required",
                    "css-gsub-rlig-required-ffs-normal",
                    "css-gsub-rlig-required-ffs-off",
                    "css-gsub-rlig-bad-req",
                    "css-gsub-markfilter-default",
                    "css-gsub-markfilter-ffs-liga1",
                    "css-gsub-markfilter-no-gdef",
                    "css-gsub-ignmark-default",
                    "css-gsub-ignmark-ffs-liga1",
                    "css-gsub-ignmark-ffs-normal",
                    "css-gsub-ignbase-default",
                    "css-gsub-ignbase-ffs-liga1",
                    "css-gsub-reserved-lookupflag",
                    "css-gsub-bad-gdef-offset",
                    "css-gdef2-dup-ignmark",
                    "css-gdef2-full-ignmark",
                    "css-gdef2-full-ignmark-ffs-liga1",
                    "css-gdef2-full-ignbase",
                    "css-gdef2-full-ignbase-ffs-liga1",
                    "css-gdef2-dup-ignbase",
                    "css-gdef2-partial-ignmark",
                    "css-gdef2-partial-ignbase",
                    "css-gdef2-ooo-ignmark",
                    "css-gdef2-single-ignbase",
                    "css-gdef2-single-ignmark",
                    "css-gdef2-legal-ignmark",
                    "css-cov2-overlap",
                    "css-cov2-overlap-ffs-liga1",
                    "css-cov2-bad-index",
                    "css-cov2-bad-index-ffs-liga1",
                    "css-cov1-dup",
                    "css-cov1-dup-ffs-liga1",
                    "css-cov2-legal-hidden",
                    "css-cov2-index-jump"),
    "parallel-collab": ("swapped", "wrong-order"),
}


def main() -> int:
    registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
    div = [t for t in registry["tasks"] if t["family"] == "div"]
    results = {"marker_only": {}, "correct": {}, "adversarial": {}}
    failures = []
    for entry in div:
        sc, index = _scenario(entry)
        code = f"DIV-{index:03d}"
        tdir = EVALS / "tasks" / "div" / entry["task_id"]
        for kind, builder in (("marker_only", _marker_only), ("correct", _correct)):
            with tempfile.TemporaryDirectory(prefix="div-nc-") as tmp:
                workdir = Path(tmp) / "workdir"
                shutil.copytree(tdir / "workdir", workdir)
                builder(entry["stratum"], sc, code, workdir)
                verdict = validate(f"div-nc-{kind}-{entry['task_id']}", workdir, entry["task_id"])
                failed_checks = [c["name"] for c in verdict["checks"] if not c["passed"]]
                results[kind][entry["task_id"]] = {
                    "verdict": verdict["verdict"],
                    "failed_checks": failed_checks,
                }
                if kind == "marker_only" and verdict["verdict"] == "pass":
                    failures.append(f"marker-only PASSED (must fail): {entry['task_id']}")
                if kind == "correct" and verdict["verdict"] != "pass":
                    failures.append(f"correct FAILED (must pass): {entry['task_id']} {failed_checks}")
        for variant in POSITIVE_VARIANTS.get(entry["stratum"], ()):
            with tempfile.TemporaryDirectory(prefix="div-nc-pos-") as tmp:
                workdir = Path(tmp) / "workdir"
                shutil.copytree(tdir / "workdir", workdir)
                _positive(entry["stratum"], sc, code, workdir, variant)
                verdict = validate(f"div-nc-pos-{variant}-{entry['task_id']}", workdir, entry["task_id"])
                failed_checks = [c["name"] for c in verdict["checks"] if not c["passed"]]
                key = f"{variant}:{entry['task_id']}"
                results.setdefault("positive", {})[key] = {
                    "verdict": verdict["verdict"],
                    "failed_checks": failed_checks,
                }
                if verdict["verdict"] != "pass":
                    failures.append(f"positive {variant} FAILED (must pass): {entry['task_id']} {failed_checks}")
        for variant in ADVERSARIAL_VARIANTS.get(entry["stratum"], ()):
            with tempfile.TemporaryDirectory(prefix="div-nc-adv-") as tmp:
                workdir = Path(tmp) / "workdir"
                shutil.copytree(tdir / "workdir", workdir)
                _adversarial(entry["stratum"], sc, code, workdir, variant)
                verdict = validate(f"div-nc-adv-{variant}-{entry['task_id']}", workdir, entry["task_id"])
                failed_checks = [c["name"] for c in verdict["checks"] if not c["passed"]]
                key = f"{variant}:{entry['task_id']}"
                results["adversarial"][key] = {
                    "verdict": verdict["verdict"],
                    "failed_checks": failed_checks,
                }
                if verdict["verdict"] == "pass":
                    failures.append(f"adversarial {variant} PASSED (must fail): {entry['task_id']}")
    # Per-stratum tallies.
    summary = {}
    for kind in ("marker_only", "correct"):
        for entry in div:
            s = entry["stratum"]
            summary.setdefault(s, {}).setdefault(kind, {"pass": 0, "fail": 0})
            v = results[kind][entry["task_id"]]["verdict"]
            summary[s][kind]["pass" if v == "pass" else "fail"] += 1
    adv_summary = {}
    for key, r in results["adversarial"].items():
        variant = key.split(":", 1)[0]
        adv_summary.setdefault(variant, {"pass": 0, "fail": 0})
        adv_summary[variant]["pass" if r["verdict"] == "pass" else "fail"] += 1
    # P1-01 proof: for review-only, marker-only must pass the file-content
    # checks and fail ONLY on the hidden test (semantic) check.
    review_only_semantic = []
    for entry in div:
        if entry["stratum"] != "review-only":
            continue
        r = results["marker_only"][entry["task_id"]]
        file_checks = [c for c in r["failed_checks"] if c != "hidden_test"]
        review_only_semantic.append({
            "task_id": entry["task_id"],
            "verdict": r["verdict"],
            "failed_file_content_checks": file_checks,
            "hidden_test_failed": "hidden_test" in r["failed_checks"],
        })
    semantic_ok = all(
        r["verdict"] == "fail" and r["hidden_test_failed"] and not r["failed_file_content_checks"]
        for r in review_only_semantic)
    report = {
        "generated_at": "2026-11-17",
        "registry_version": registry["registry_version"],
        "validator_version": "FIX-R22 Coverage strict-validation review-only validator",
        "family": "div",
        "tasks": len(div),
        "marker_only_must_fail": {"pass": sum(1 for r in results["marker_only"].values() if r["verdict"] == "pass"),
                                  "fail": sum(1 for r in results["marker_only"].values() if r["verdict"] != "pass")},
        "correct_must_pass": {"pass": sum(1 for r in results["correct"].values() if r["verdict"] == "pass"),
                              "fail": sum(1 for r in results["correct"].values() if r["verdict"] != "pass")},
        "positive_variants_must_pass": {"pass": sum(1 for r in results.get("positive", {}).values() if r["verdict"] == "pass"),
                                      "fail": sum(1 for r in results.get("positive", {}).values() if r["verdict"] != "pass"),
                                      "variants": {k: list(v) for k, v in POSITIVE_VARIANTS.items()}},
        "adversarial_must_fail": {"pass": sum(1 for r in results["adversarial"].values() if r["verdict"] == "pass"),
                                  "fail": sum(1 for r in results["adversarial"].values() if r["verdict"] != "pass"),
                                  "per_variant": adv_summary,
                                  "variants": {k: list(v) for k, v in ADVERSARIAL_VARIANTS.items()}},
        "per_stratum": summary,
        "review_only_semantic_proof": {
            "all_20_marker_only_fail_on_hidden_test_only": semantic_ok,
            "tasks": review_only_semantic,
        },
        "results": results,
        "failures": failures,
        "passed": not failures and semantic_ok,
    }
    out = REPO / "reports" / "div-negative-controls-v1.5.17.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"div_negative_controls: marker_only pass={report['marker_only_must_fail']['pass']} "
          f"fail={report['marker_only_must_fail']['fail']} | correct pass={report['correct_must_pass']['pass']} "
          f"fail={report['correct_must_pass']['fail']} | positive pass={report['positive_variants_must_pass']['pass']} "
          f"fail={report['positive_variants_must_pass']['fail']} | adversarial pass={report['adversarial_must_fail']['pass']} "
          f"fail={report['adversarial_must_fail']['fail']} {adv_summary} | review-only semantic proof={semantic_ok} "
          f"failures={failures}", flush=True)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
