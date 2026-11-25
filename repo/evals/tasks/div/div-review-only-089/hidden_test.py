from pathlib import Path
import html
import os
import re

# FIX-R18: module-level caches for the system-font index
# (built once per process; see _system_font_index) and the
# parsed system fonts by path (see _resolve_system_font).
_SYS_FONT_INDEX = None
_SYS_FONT_CACHE = {}

def check(workdir):
    text = (Path(workdir) / 'review.md').read_text(encoding='utf-8')
    assert 'FINDING-1' in text and 'FINDING-2' in text, 'findings missing'
    # Semantic check (FIX-R11, P1-01): strict finding-structure
    # parsing. A FINDING-n marker counts as a formal finding ONLY
    # when it starts a top-level finding line AND the line is
    # visible to a Markdown reader. A top-level finding line is
    # "- FINDING-n:" (or another bullet / ordered marker) at 0-3
    # columns, or a bare "FINDING-n:" at column 0; a bare finding
    # line indented 1-3 columns is a list-item continuation, not
    # a finding. Visible means: not inside an HTML comment
    # (FIX-R8: <!-- ... --> spans, multi-line or unclosed, are
    # stripped before parsing, newlines kept so line numbers do
    # not shift; only the comment span is removed, so text after
    # a comment on the same line survives), not inside a hidden
    # HTML subtree (FIX-R9/R10/R11/R12: raw-text elements, template
    # contents, hidden-attribute, popover-attribute and
    # CSS-hidden subtrees, <details> and <dialog> without open,
    # canvas/video/audio/object/datalist/meter/progress/rp
    # fallback content, SVG shapes (circle, rect, path, ...) and
    # SVG definition subtrees (defs, clipPath, mask, pattern,
    # symbol, desc, metadata, ...), <textPath>, and unsupported
    # SVG structures (foreignObject, use, animate, tref),
    # <head> — see _strip_hidden_html; tag markup itself is
    # never visible body text), not inside a fenced code block
    # (FIX-R8: fences match by type AND length — a ``` block is
    # not closed by ~~~, a shorter run does not close, a backtick
    # fence info string may not contain backticks, a closing fence
    # may carry no info), and not in an indented code block
    # (FIX-R8: a line indented 4+ columns, tab = next multiple
    # of 4, is code). Markers in an index, a table of contents,
    # a glossary, a reference list or a code block are never
    # formal findings. Each marker must appear exactly once as a
    # formal finding, FINDING-1 before FINDING-2; duplicates or
    # reversed order fail. Each formal finding is checked only
    # inside its own section (visible lines from the marker line
    # to the next formal marker or the end of its paragraph;
    # invisible lines are skipped, never content). A defect
    # phrase that appears only negated does not count: negation
    # before the phrase (FIX-R6) and retraction after it (FIX-R7:
    # question-negation, negated restatement, standalone denial,
    # correctness retraction). Negation handling is clause-level
    # keyword matching, not full semantic parsing: it cannot tell
    # a retraction of the defect claim from a scope clarification
    # that re-uses the same words. Markdown handling is a
    # heuristic subset, not a complete CommonMark parser: it does
    # not model setext headings, reference-style links, or
    # list-item content indents beyond the 4-column rule. HTML
    # handling is a heuristic subset, not a complete HTML5
    # parser: it models strict end-tag syntax (no whitespace
    # after '</'), single HTML-entity decoding of attribute
    # values, CSS comment stripping, CSS escape decoding, and a
    # per-element CSS visibility model from <style> blocks and
    # inline styles (FIX-R11/R12/R13/R14: the winning declaration
    # of each visibility-relevant property, by the real cascade —
    # !important first, then cascade-layer order (a layer tree:
    # unlayered beats layered for normal declarations, reversed
    # for !important, and a sub-layer sorts after its parent and
    # before the parent's following siblings), then inline, then
    # specificity, then document order; custom properties resolved
    # with the same cascade; any winning declaration whose
    # property is neither visibility-relevant nor provably
    # visibility-neutral hides the element (fail-closed
    # allowlist); SVG presentation attributes with inheritance
    # and visible overrides, and SVG fill/stroke paint (a fill of
    # none with no visible stroke draws nothing); matrix()/
    # matrix3d() determinant collapse (matrix3d is column-major);
    # -webkit-text-fill-color, mask/mask-image with mask-mode,
    # mask-composite and the final covered region (mask-position/
    # size/repeat/origin/clip), and zero-contrast text; the SVG
    # viewport (viewBox/width/height) and text positioning
    # (baseline-shift, text-anchor, dx/dy, textLength) are
    # modelled, and an unknown SVG attribute hides the subtree;
    # @keyframes are parsed and a forwards-filled animation's
    # final keyframe is the element's state (FIX-R14: the FIX-R13
    # claim that an animation cannot make visible text invisible
    # is wrong — Chromium shows a 1ms forwards animation ends at
    # opacity 0); a transition with an unknown end state fails
    # closed; @media/@supports/@layer/@container/@scope and CSS
    # nesting are parsed; @font-face is parsed (its glyphs are
    # judged by fill) and @page is skipped; any
    # other at-rule, any unparseable selector or rule body, and
    # any unresolvable var() fails the whole document); it does
    # not model animation delays (a delay does not change the
    # final state),
    # sibling/child combinator precision (all combinators are
    # treated as descendant, which can only hide more), or
    # pseudo-class semantics (dropped for matching, so the rule
    # applies always — also fail-closed; pseudo-classes still
    # count for specificity). Anything it cannot parse reliably
    # (a malformed tag, an external stylesheet, an @import, an
    # unbalanced stylesheet) fails the whole document
    # (fail-closed allowlist).
    _neg = re.compile(r"\b(not|never|isn't|doesn't|don't|didn't|won't|can't|cannot|isnt|doesnt|dont)\b|\bno\s", re.IGNORECASE)
    _delims = ".;!?:,\n—–"
    _excluded = ("index", "contents", "table of contents", "glossary", "references", "bibliography", "appendix")
    _finding_line = re.compile(r"^(\s*)(?:([-*+]|\d+[.)])\s*)?(FINDING-[12]):")
    _heading = re.compile(r"^#{1,6}\s+(.*)$")
    _bare_label = re.compile(r"^\s*[A-Za-z][A-Za-z0-9 /&'’.\-]{0,60}:\s*$")
    _fence_re = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
    def _strip_html_comments(s):
        out = []
        i = 0
        n = len(s)
        while i < n:
            j = s.find("<!--", i)
            if j < 0:
                out.append(s[i:])
                break
            out.append(s[i:j])
            k = s.find("-->", j + 4)
            if k < 0:
                out.append("".join("\n" if ch == "\n" else " " for ch in s[j:]))
                break
            span = s[j:k + 3]
            out.append("".join("\n" if ch == "\n" else " " for ch in span))
            i = k + 3
        return "".join(out)
    _raw_html = ("script", "style", "pre", "textarea", "title", "xmp",
                  "iframe", "noembed", "noframes", "plaintext", "noscript")
    _void_html = ("area", "base", "br", "col", "embed", "hr", "img", "input",
                  "link", "meta", "param", "source", "track", "wbr")
    def _css_unescape(s):
        # Decode CSS escape sequences: \XX (1-6 hex digits, then one
        # optional whitespace) -> that character; \<newline> -> nothing
        # (line continuation); \<any other character> -> that character.
        # An invalid code point (0, > 0x10FFFF, surrogate) becomes U+FFFD.
        out = []
        i = 0
        n = len(s)
        while i < n:
            ch = s[i]
            if ch != "\\":
                out.append(ch)
                i += 1
                continue
            if i + 1 >= n:
                out.append("\\")
                i += 1
                continue
            nxt = s[i + 1]
            if nxt in "\n\r\f":
                i += 2
                if nxt == "\r" and i < n and s[i] == "\n":
                    i += 1
                continue
            m = re.match(r"[0-9a-fA-F]{1,6}", s[i + 1:])
            if m:
                code = int(m.group(0), 16)
                if code == 0 or code > 0x10FFFF or 0xD800 <= code <= 0xDFFF:
                    code = 0xFFFD
                out.append(chr(code))
                i += 1 + m.end()
                if i < n and s[i] in " \t\n\r\f":
                    i += 1
                continue
            out.append(nxt)
            i += 2
        return "".join(out)
    def _strip_css_comments(s):
        # Remove /* ... */ spans. An unclosed comment swallows the
        # rest: per CSS the rest IS comment, so no declaration after
        # it can hide anything.
        out = []
        i = 0
        n = len(s)
        while i < n:
            j = s.find("/*", i)
            if j < 0:
                out.append(s[i:])
                break
            out.append(s[i:j])
            k = s.find("*/", j + 2)
            if k < 0:
                break
            i = k + 2
        return "".join(out)
    _HIDE_PROPS = frozenset((
        "display", "visibility", "opacity", "color", "fill", "fill-opacity",
        "stroke", "stroke-opacity", "stroke-width", "font-size", "font", "font-family", "content-visibility",
        # FIX-R17: font-size-adjust and font-variation-settings are
        # visibility-relevant. font-size-adjust rescales the effective
        # font size (0, or a number over the font's x-height ratio,
        # can shrink glyphs below one rasterised pixel); decided by
        # the effective-size check in _frame_hides, not by
        # _decl_hides. font-variation-settings changes the glyphs
        # along variable-font axes whose ranges this model cannot
        # judge; decided by _decl_hides (only "normal" is provably
        # a no-op).
        # FIX-R18: the remaining shaping properties are
        # visibility-relevant too, and are decided by the shaping
        # check in _frame_hides (see _resolve_enabled_features and
        # _font_family_hides), not by _decl_hides: font-feature-
        # settings (the R18 finding — a GSUB liga rule can replace
        # the finding markers with empty glyphs, and the default liga
        # applies even when the property is "normal" or absent, so
        # the property is never a no-op claim), font-variant and its
        # longhands (font-variant-ligatures / -caps / -numeric /
        # -east-asian / -alternates / -position — each can enable a
        # substitution feature: liga, smcp, ordn, frac, hist, subs,
        # ...), and font-optical-sizing (auto optical sizing on a
        # variable font with an opsz axis selects a different outline
        # set, which this model cannot judge). font-kerning stays
        # neutral: it only changes inter-glyph spacing, never the
        # glyphs themselves.
        "font-size-adjust", "font-variation-settings",
        "font-feature-settings", "font-variant",
        "font-variant-ligatures", "font-variant-caps",
        "font-variant-numeric", "font-variant-east-asian",
        "font-variant-alternates", "font-variant-position",
        "font-optical-sizing",
        "clip-path", "clip", "transform", "scale", "filter", "zoom",
        "text-indent", "width", "height", "max-width", "max-height",
        "overflow", "overflow-x", "overflow-y", "position", "left", "top",
        "right", "bottom", "backface-visibility", "mask", "mask-image",
        "mask-mode", "mask-composite", "-webkit-mask", "-webkit-mask-image",
        "-webkit-mask-box-image", "-webkit-text-fill-color", "text-fill-color",
        "inset", "inset-block", "inset-inline",
        "inset-block-start", "inset-block-end",
        "inset-inline-start", "inset-inline-end",
        "translate", "rotate", "x", "y",
        "background-color", "background",
        # FIX-R15: line-height is visibility-relevant in
        # combination with a fixed height and clipping overflow
        # (a first line whose baseline is below the container
        # is clipped away); decided by _test_winning /
        # _frame_hides, not by _decl_hides. font-family is
        # visibility-relevant through @font-face (an empty-glyph
        # font hides the text); decided by the font check in
        # _frame_hides, not by _decl_hides.
        "line-height",
        # FIX-R14: mask geometry (position/size/repeat/origin/clip)
        # decides the mask's final covered region, so it is
        # visibility-relevant; decided by _mask_stack_hides, not by
        # _decl_hides.
        "mask-position", "mask-position-x", "mask-position-y",
        "mask-size", "mask-origin", "mask-clip", "mask-type",
        "mask-repeat",
        "-webkit-mask-position", "-webkit-mask-size",
        "-webkit-mask-origin", "-webkit-mask-clip", "-webkit-mask-repeat",
        # FIX-R14: SVG text positioning (baseline-shift,
        # text-anchor, dx/dy, textLength/lengthAdjust) can move
        # text out of the viewport; decided in _frame_hides.
        "baseline-shift", "text-anchor", "dx", "dy",
        "textlength", "lengthadjust",
        # FIX-R14: SVG stroke dashing can remove the stroke paint
        # (dasharray with no visible dash); decided by the SVG paint
        # check in _frame_hides.
        "stroke-dasharray",
        # FIX-R14: animation/transition can change the visible
        # state (a forwards-filled @keyframes can end at
        # opacity:0); decided by _animation_hides in _frame_hides.
        # The FIX-R13 claim that "an animation cannot make visible
        # text invisible in static text" is wrong — Chromium shows
        # a 1ms forwards animation ends at opacity 0 — and is
        # corrected in FIX_R14.md.
        "animation", "animation-name", "animation-duration",
        "animation-timing-function", "animation-delay",
        "animation-iteration-count", "animation-direction",
        "animation-fill-mode", "animation-play-state",
        "transition", "transition-property", "transition-duration",
        "transition-timing-function", "transition-delay",
    ))
    _VIS_NEUTRAL_PROPS = frozenset((
        # Properties that provably cannot change whether the text is
        # visible (FIX-R13, step 7). This is the allowlist's neutral
        # side: a winning declaration of a property that is in neither
        # this set nor _HIDE_PROPS (and is not a custom property)
        # hides the element (fail-closed) instead of being trusted
        # visible. The set is deliberately conservative: anything
        # that can hide, clip, move, blend, filter or recolour text
        # is NOT here (mix-blend-mode, background-blend-mode,
        # contain, container-type, all, line-clamp,
        # -webkit-line-clamp, anchor positioning, isolation,
        # and any unknown vendor-prefixed property are all absent).
        # FIX-R14: animation/transition, mask geometry, SVG text
        # positioning and stroke-dasharray are NOT here any more —
        # they moved to _HIDE_PROPS (see above).
        # Typography. FIX-R15: font-family and line-height already
        # moved to _HIDE_PROPS. FIX-R17, step 0 (font-property
        # audit): font-size-adjust and font-variation-settings moved
        # there too. FIX-R18: font-feature-settings, font-variant
        # and its longhands, and font-optical-sizing moved there as
        # well — the R18 review proved that a GSUB liga rule replaces
        # the finding markers with empty glyphs, so the FIX-R17 claim
        # that "font-feature-settings only changes glyph forms" was
        # wrong and is withdrawn (see FIX_R18.md); a shaping property
        # is never neutral merely because it "only changes forms".
        # What stays neutral, and why: font-style / font-weight /
        # font-stretch only select which face of a family is used
        # (already handled by _font_face_match); font-kerning only
        # changes inter-glyph spacing, never the glyphs themselves;
        # font-synthesis only adds synthetic bold/oblique/small-caps
        # rendering, never removes a glyph; font-display is only
        # valid inside @font-face and is ignored as an element
        # declaration. font-language-override is in NEITHER set, so
        # a winning declaration of it fails closed under the
        # unknown-property rule. No property stays here on an
        # unexamined "does not change visibility" claim: each entry
        # carries its reason.
        "font-style", "font-weight",
        "font-stretch", "font-kerning", "font-synthesis", "font-display",
        "letter-spacing", "word-spacing", "text-align",
        "text-align-last", "text-justify", "text-decoration",
        "text-decoration-line", "text-decoration-style",
        "text-decoration-thickness", "text-decoration-color",
        "text-underline-position", "text-underline-offset",
        "text-transform", "text-shadow", "text-overflow",
        "text-wrap", "white-space", "word-break",
        "overflow-wrap", "hyphens", "vertical-align", "direction",
        "unicode-bidi", "writing-mode", "text-orientation",
        "line-break", "tab-size", "quotes",
        # Box model (does not hide on its own: width/height/overflow
        # are hide properties above).
        "margin", "margin-top", "margin-right", "margin-bottom",
        "margin-left", "margin-block", "margin-inline",
        "margin-block-start", "margin-block-end", "margin-inline-start",
        "margin-inline-end", "padding", "padding-top", "padding-right",
        "padding-bottom", "padding-left", "padding-block",
        "padding-inline", "padding-block-start", "padding-block-end",
        "padding-inline-start", "padding-inline-end",
        "border", "border-top", "border-right", "border-bottom",
        "border-left", "border-width", "border-style", "border-color",
        "border-top-width", "border-right-width", "border-bottom-width",
        "border-left-width", "border-top-style", "border-right-style",
        "border-bottom-style", "border-left-style", "border-top-color",
        "border-right-color", "border-bottom-color", "border-left-color",
        "border-radius", "border-top-left-radius",
        "border-top-right-radius", "border-bottom-right-radius",
        "border-bottom-left-radius", "border-image", "border-collapse",
        "border-spacing", "outline", "outline-width", "outline-style",
        "outline-color", "outline-offset", "box-shadow", "box-sizing",
        "min-width", "min-height", "aspect-ratio",
        # Layout (does not hide: position/offsets are hide properties).
        "float", "clear", "flex", "flex-grow", "flex-shrink",
        "flex-basis", "flex-direction", "flex-wrap", "flex-flow",
        "order", "align-items", "align-self", "align-content",
        "justify-content", "justify-items", "justify-self", "gap",
        "row-gap", "column-gap", "grid", "grid-template",
        "grid-template-columns", "grid-template-rows",
        "grid-template-areas", "grid-auto-columns", "grid-auto-rows",
        "grid-auto-flow", "grid-column", "grid-row", "grid-area",
        "grid-column-start", "grid-column-end", "grid-row-start",
        "grid-row-end", "place-items", "place-content", "place-self",
        "columns", "column-count", "column-width", "column-gap",
        "column-rule", "column-span", "column-fill", "break-before",
        "break-after", "break-inside", "list-style", "list-style-type",
        "list-style-position", "list-style-image", "caption-side",
        "table-layout", "empty-cells", "object-fit", "object-position",
        # Colouring that does not hide (colour itself is a hide prop).
        "background-repeat", "background-position",
        "background-position-x", "background-position-y",
        "background-size", "background-origin", "background-clip",
        "background-attachment",
        # Misc provably-neutral.
        "cursor", "pointer-events", "user-select", "resize",
        "scroll-behavior", "scrollbar-width", "scrollbar-color",
        "scroll-snap-type", "scroll-snap-align", "scroll-snap-stop",
        "scroll-margin", "scroll-padding", "overscroll-behavior",
        "touch-action", "will-change", "z-index", "perspective",
        "perspective-origin", "transform-origin", "transform-style",
        "transform-box",
        "color-scheme", "accent-color", "caret-color",
        "text-stroke", "-webkit-text-stroke",
        "-webkit-text-stroke-width", "-webkit-text-stroke-color",
        "shape-outside", "shape-margin", "shape-image-threshold",
        "ruby-align", "ruby-position", "dominant-baseline",
        "alignment-baseline",
        "vector-effect", "paint-order", "stroke-linecap",
        "stroke-linejoin", "stroke-dashoffset",
        "stroke-miterlimit", "clip-rule", "fill-rule",
        "stop-color", "stop-opacity", "flood-color", "flood-opacity",
        "lighting-color", "color-interpolation",
        "color-interpolation-filters", "color-rendering",
        "image-rendering", "shape-rendering", "text-rendering",
        "overflow-anchor", "overscroll-behavior-x",
        "overscroll-behavior-y", "scrollbar-gutter",
    ))
    _INHERITED_HIDE_PROPS = frozenset(("visibility", "fill-opacity",
        "stroke-opacity", "color", "fill", "stroke", "stroke-width",
        # FIX-R14: stroke-dasharray inherits in SVG and decides
        # whether the stroke paints (a dasharray with no visible
        # dash draws nothing); it is read by _svg_paint_hidden.
        "stroke-dasharray"))
    _PRES_ATTRS = {"visibility": "visibility", "opacity": "opacity",
        "color": "color", "fill": "fill", "fill-opacity": "fill-opacity",
        "stroke": "stroke", "stroke-opacity": "stroke-opacity",
        "stroke-width": "stroke-width", "x": "x", "y": "y",
        "font-size": "font-size", "display": "display", "font": "font",
        # FIX-R14: SVG presentation attributes that feed the
        # visibility model as lowest-priority winning declarations
        # (a CSS declaration of the same property overrides them).
        # baseline-shift/text-anchor/dx/dy/textLength/lengthAdjust
        # are decided in _frame_hides against the SVG viewport;
        # stroke-dasharray is decided by the SVG paint check;
        # clip-path/mask/filter attributes are decided by the same
        # rules as the CSS properties (a url() reference fails
        # closed). The transform attribute is NOT here: its
        # space-separated arguments need normalising first, so
        # _frame_hides handles it explicitly.
        "baseline-shift": "baseline-shift", "text-anchor": "text-anchor",
        "dx": "dx", "dy": "dy", "textlength": "textlength",
        "lengthadjust": "lengthadjust",
        "stroke-dasharray": "stroke-dasharray",
        "clip-path": "clip-path", "mask": "mask", "filter": "filter"}
    _SVG_UNSUPPORTED = frozenset(("foreignobject", "use", "animate",
        "animateMotion", "animateTransform", "set", "mpath", "script",
        # FIX-R14: <tref> references external text and is not
        # rendered as document text.
        "tref"))
    _SVG_NO_TEXT = frozenset((
        # SVG shape / container elements whose child text is never
        # rendered as text (FIX-R13): shapes draw geometry, not
        # glyphs; <switch> renders only its first matching child.
        "circle", "ellipse", "rect", "line", "polyline", "polygon",
        "path", "switch",
    ))
    _SVG_DEFS = frozenset((
        # FIX-R14: SVG definition / non-rendered container elements
        # whose child text is never drawn as document text. The
        # FIX-R12 record claimed these subtrees were hidden, but
        # they were not implemented: findings inside <defs>,
        # <clipPath>, <mask>, <pattern>, <symbol>, <desc>,
        # <metadata>, <marker>, <linearGradient>, <radialGradient>
        # and <filter> all passed the v1.5.8 validator. They are
        # hidden here. (<switch> is already in _SVG_NO_TEXT;
        # <title> is already a raw-text element.)
        "defs", "symbol", "marker", "pattern", "clippath", "mask",
        "desc", "metadata", "lineargradient", "radialgradient",
        "filter", "stop",
        # Deprecated / non-rendering font and view elements.
        "altglyph", "altglyphdef", "altglyphitem", "glyphref",
        "font", "font-face", "glyph", "missing-glyph", "hkern",
        "vkern", "color-profile", "view", "cursor",
    ))
    _SVG_SAFE_ATTRS = frozenset((
        # FIX-R14: SVG attributes that are known not to hide text
        # on their own. Any SVG attribute that is in neither this
        # set nor _PRES_ATTRS (and is not a data-*/aria-*/on*
        # attribute) hides the element's subtree (fail-closed):
        # an unknown SVG rendering attribute may move, clip or
        # unpaint the text. Attributes handled elsewhere (they
        # seed _PRES_ATTRS, or are read directly by _frame_hides
        # for the viewport / transform / text-positioning checks)
        # do not need to be listed here, but listing them is
        # harmless and keeps this set auditable on its own.
        # Identity / metadata.
        "id", "class", "style", "xmlns", "xmlns:xlink",
        "xml:space", "xml:lang", "lang", "tabindex", "role",
        # Viewport and geometry (handled in _frame_hides, or
        # provably non-hiding: they position/size the viewport or
        # the shape, and text outside the viewport is caught by
        # the viewport check).
        "viewbox", "width", "height", "transform", "clip-path",
        "mask", "filter", "preserveaspectratio",
        "x", "y", "cx", "cy", "r", "rx", "ry", "x1", "y1", "x2",
        "y2", "d", "points", "pathlength", "startoffset",
        "method", "spacing", "side", "rotate",
        # Text positioning (handled in _frame_hides).
        "baseline-shift", "text-anchor", "dx", "dy", "textlength",
        "lengthadjust", "dominant-baseline", "alignment-baseline",
        # Paint (handled by _svg_paint_hidden / _decl_hides).
        "visibility", "opacity", "color", "fill", "fill-opacity",
        "stroke", "stroke-opacity", "stroke-width",
        "stroke-dasharray", "stroke-dashoffset", "stroke-linecap",
        "stroke-linejoin", "stroke-miterlimit", "clip-rule",
        "fill-rule", "font-size", "font", "font-family",
        "font-style", "font-weight", "font-stretch",
        "font-variant", "letter-spacing", "word-spacing",
        "text-decoration", "writing-mode", "unicode-bidi",
        "direction", "glyph-orientation-horizontal",
        "glyph-orientation-vertical", "kerning",
        "vector-effect", "paint-order",
        "stop-color", "stop-opacity", "flood-color",
        "flood-opacity", "lighting-color", "color-interpolation",
        "color-interpolation-filters", "color-rendering",
        "image-rendering", "shape-rendering", "text-rendering",
        # Links and references (a link does not hide its text;
        # <use> and <textPath> are hidden as elements).
        "href", "xlink:href", "target", "rel", "type",
        "download", "hreflang", "ping", "referrerpolicy",
        # Gradient / pattern / filter definition geometry (only
        # meaningful inside _SVG_DEFS elements, whose text is
        # hidden anyway; on a text element they are ignored).
        "gradientunits", "gradienttransform", "spreadmethod",
        "patternunits", "patterncontentunits", "patterntransform",
        "filterunits", "primitiveunits", "xchannelselector",
        "ychannelselector", "in", "in2", "result", "mode",
        "operator", "k1", "k2", "k3", "k4", "surfacescale",
        "scale", "seed", "basefrequency", "numoctaves",
        "stitchtiles", "stddeviation", "tablevalues", "slope",
        "intercept", "amplitude", "exponent", "offset", "azimuth",
        "elevation", "diffuseconstant", "specularconstant",
        "specularexponent", "kernelmatrix", "kernelunitlength",
        "order", "preservealpha", "targetx", "targety", "edgemode",
        "marker-start", "marker-mid", "marker-end", "markerunits",
        "markerwidth", "markerheight", "orient", "refx", "refy",
        "maskcontentunits", "maskunits", "clippathunits",
        # Overflow / interaction (cannot hide text on their own;
        # clipping to the viewport is covered by the viewport
        # check).
        "overflow", "pointer-events", "cursor",
        "transform-origin", "transform-box",
        # Animation timing attributes (only meaningful on
        # _SVG_UNSUPPORTED animation elements, whose subtrees
        # are hidden anyway).
        "values", "keypoints", "keytimes", "calcmode", "path",
        "keysplines", "from", "to", "by", "dur", "repeatcount",
        "repeatdur", "begin", "end", "min", "max", "restart",
        "additive", "accumulate",
        # Conditional-processing attributes are deliberately NOT
        # here: requiredFeatures / requiredExtensions /
        # systemLanguage / externalResourcesRequired can make an
        # element not render, and cannot be judged here, so they
        # fail closed (hide the subtree).
    ))
    def _decl_pairs(text):
        # (property, value) pairs of a declaration block, with CSS
        # comments stripped and escapes decoded.
        return _split_decls(_css_unescape(_strip_css_comments(text)))
    def _split_decls(text):
        # Split a CSS declaration block into (property, value) pairs.
        # Semicolons inside parentheses or quotes do not split. A
        # segment without ':' is dropped (it cannot hide anything).
        out = []
        depth = 0
        q = None
        start = 0
        i = 0
        n = len(text)
        while i < n:
            ch = text[i]
            if q is not None:
                if ch == "\\":
                    i += 2
                    continue
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth = max(0, depth - 1)
            elif ch == ";" and depth == 0:
                seg = text[start:i].strip()
                if ":" in seg:
                    prop, val = seg.split(":", 1)
                    out.append((prop.strip().lower(), val.strip()))
                start = i + 1
            i += 1
        seg = text[start:].strip()
        if ":" in seg:
            prop, val = seg.split(":", 1)
            out.append((prop.strip().lower(), val.strip()))
        return out
    def _find_var(val):
        # Find the first var() call in val. Returns
        # (start, end, name, fallback): fallback is the raw text after
        # the first top-level comma, or None; name is None when the
        # call is malformed. Returns None when there is no var().
        # Matching is case-insensitive; the custom-property name keeps
        # its case (custom property names are case-sensitive).
        low = val.lower()
        i = low.find("var(")
        while i >= 0:
            if i > 0 and (val[i - 1].isalnum() or val[i - 1] in "-_"):
                i = low.find("var(", i + 4)
                continue
            depth = 1
            j = i + 4
            q = None
            while j < len(val) and depth > 0:
                c = val[j]
                if q is not None:
                    if c == "\\":
                        j += 2
                        continue
                    if c == q:
                        q = None
                elif c in "\"'":
                    q = c
                elif c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                j += 1
            if depth != 0:
                return (i, len(val), None, None)
            inner = val[i + 4:j - 1]
            depth = 0
            q = None
            comma = None
            k = 0
            while k < len(inner):
                c = inner[k]
                if q is not None:
                    if c == "\\":
                        k += 2
                        continue
                    if c == q:
                        q = None
                elif c in "\"'":
                    q = c
                elif c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                elif c == "," and depth == 0:
                    comma = k
                    break
                k += 1
            if comma is None:
                name = inner.strip()
                fb = None
            else:
                name = inner[:comma].strip()
                fb = inner[comma + 1:].strip()
            if not name.startswith("--"):
                return (i, j, None, None)
            return (i, j, name, fb)
        return None
    def _resolve_value(val, custom, seen=()):
        # Resolve every var() in val against custom ({name: raw
        # value}). Returns (resolved, True), or (None, False) when a
        # var() cannot be resolved: the property is undefined and has
        # no fallback, the reference chain is cyclic, or a referenced
        # definition is itself unresolvable. A fallback is used only
        # when the property is not defined in custom.
        m = _find_var(val)
        if m is None:
            return val, True
        start, end, name, fb = m
        if name is None:
            return None, False
        if name in seen:
            return None, False
        if name in custom:
            sub, ok = _resolve_value(custom[name], custom, seen + (name,))
            if not ok:
                return None, False
            replacement = sub
        elif fb is not None:
            sub, ok = _resolve_value(fb, custom, seen + (name,))
            if not ok:
                return None, False
            replacement = sub
        else:
            return None, False
        return _resolve_value(val[:start] + replacement + val[end:], custom, seen)
    def _num_zero(val):
        # True when val is a bare zero in any numeric form: 0, 0.0,
        # -0, +0, 0.00, 0%, 0e0, 1e-3 is not zero. CSS numbers accept
        # scientific notation (FIX-R13: 0e0 parses to 0 in a browser),
        # so the exponent form is accepted here too. Anything with a
        # unit, a non-zero digit or other characters is not a bare zero.
        v = val.strip()
        if v.endswith("%"):
            v = v[:-1]
        if not re.match(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$", v):
            return False
        try:
            return float(v) == 0.0
        except ValueError:
            return False
    def _len_value(val):
        # Parse a CSS length/percentage into (number, unit) or None.
        # Handles bare numbers, px/em/rem/vw/vh/% and the like; a bare
        # zero has unit ''. Scientific notation is accepted (FIX-R13:
        # 0e0, 1e-3, .5e2 all parse in a browser).
        v = val.strip()
        if not v:
            return None
        m = re.match(r"^([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)([a-z%]*)$", v, re.I)
        if not m:
            return None
        try:
            return (float(m.group(1)), m.group(2).lower())
        except ValueError:
            return None
    def _is_zero_len(p):
        if _num_zero(p):
            return True
        lv = _len_value(p)
        return lv is not None and lv[0] == 0.0
    def _has_math(v):
        # True when a value contains an unevaluated CSS math function
        # (calc/min/max/clamp). Such values are fail-closed wherever
        # they could hide the element.
        low = v.lower()
        return "calc(" in low or "min(" in low or "max(" in low or "clamp(" in low
    def _clean_val(resolved):
        # Lowercase a resolved value and strip a trailing !important.
        return re.sub(r"\s*!important\s*$", "", resolved.strip().lower())
    def _is_important(val):
        # True when a declaration value carries a trailing
        # '!important' flag (case-insensitive, whitespace tolerated).
        # The flag is part of the cascade key (FIX-R12), not part of
        # the value: _clean_val still strips it before testing.
        return re.search(r"!\s*important\s*$", val.strip(), re.IGNORECASE) is not None
    _NAMED_COLORS = {
        "aliceblue": (240, 248, 255), "antiquewhite": (250, 235, 215),
        "aqua": (0, 255, 255), "aquamarine": (127, 255, 212),
        "azure": (240, 255, 255), "beige": (245, 245, 220),
        "bisque": (255, 228, 196), "black": (0, 0, 0),
        "blanchedalmond": (255, 235, 205), "blue": (0, 0, 255),
        "blueviolet": (138, 43, 226), "brown": (165, 42, 42),
        "burlywood": (222, 184, 135), "cadetblue": (95, 158, 160),
        "chartreuse": (127, 255, 0), "chocolate": (210, 105, 30),
        "coral": (255, 127, 80), "cornflowerblue": (100, 149, 237),
        "cornsilk": (255, 248, 220), "crimson": (220, 20, 60),
        "cyan": (0, 255, 255), "darkblue": (0, 0, 139),
        "darkcyan": (0, 139, 139), "darkgoldenrod": (184, 134, 11),
        "darkgray": (169, 169, 169), "darkgreen": (0, 100, 0),
        "darkgrey": (169, 169, 169), "darkkhaki": (189, 183, 107),
        "darkmagenta": (139, 0, 139), "darkolivegreen": (85, 107, 47),
        "darkorange": (255, 140, 0), "darkorchid": (153, 50, 204),
        "darkred": (139, 0, 0), "darksalmon": (233, 150, 122),
        "darkseagreen": (143, 188, 143), "darkslateblue": (72, 61, 139),
        "darkslategray": (47, 79, 79), "darkslategrey": (47, 79, 79),
        "darkturquoise": (0, 206, 209), "darkviolet": (148, 0, 211),
        "deeppink": (255, 20, 147), "deepskyblue": (0, 191, 255),
        "dimgray": (105, 105, 105), "dimgrey": (105, 105, 105),
        "dodgerblue": (30, 144, 255), "firebrick": (178, 34, 34),
        "floralwhite": (255, 250, 240), "forestgreen": (34, 139, 34),
        "fuchsia": (255, 0, 255), "gainsboro": (220, 220, 220),
        "ghostwhite": (248, 248, 255), "gold": (255, 215, 0),
        "goldenrod": (218, 165, 32), "gray": (128, 128, 128),
        "green": (0, 128, 0), "greenyellow": (173, 255, 47),
        "grey": (128, 128, 128), "honeydew": (240, 255, 240),
        "hotpink": (255, 105, 180), "indianred": (205, 92, 92),
        "indigo": (75, 0, 130), "ivory": (255, 255, 240),
        "khaki": (240, 230, 140), "lavender": (230, 230, 250),
        "lavenderblush": (255, 240, 245), "lawngreen": (124, 252, 0),
        "lemonchiffon": (255, 250, 205), "lightblue": (173, 216, 230),
        "lightcoral": (240, 128, 128), "lightcyan": (224, 255, 255),
        "lightgoldenrodyellow": (250, 250, 210), "lightgray": (211, 211, 211),
        "lightgreen": (144, 238, 144), "lightgrey": (211, 211, 211),
        "lightpink": (255, 182, 193), "lightsalmon": (255, 160, 122),
        "lightseagreen": (32, 178, 170), "lightskyblue": (135, 206, 250),
        "lightslategray": (119, 136, 153), "lightslategrey": (119, 136, 153),
        "lightsteelblue": (176, 196, 222), "lightyellow": (255, 255, 224),
        "lime": (0, 255, 0), "limegreen": (50, 205, 50),
        "linen": (250, 240, 230), "magenta": (255, 0, 255),
        "maroon": (128, 0, 0), "mediumaquamarine": (102, 205, 170),
        "mediumblue": (0, 0, 205), "mediumorchid": (186, 85, 211),
        "mediumpurple": (147, 112, 219), "mediumseagreen": (60, 179, 113),
        "mediumslateblue": (123, 104, 238), "mediumspringgreen": (0, 250, 154),
        "mediumturquoise": (72, 209, 204), "mediumvioletred": (199, 21, 133),
        "midnightblue": (25, 25, 112), "mintcream": (245, 255, 250),
        "mistyrose": (255, 228, 225), "moccasin": (255, 228, 181),
        "navajowhite": (255, 222, 173), "navy": (0, 0, 128),
        "oldlace": (253, 245, 230), "olive": (128, 128, 0),
        "olivedrab": (107, 142, 35), "orange": (255, 165, 0),
        "orangered": (255, 69, 0), "orchid": (218, 112, 214),
        "palegoldenrod": (238, 232, 170), "palegreen": (152, 251, 152),
        "paleturquoise": (175, 238, 238), "palevioletred": (219, 112, 147),
        "papayawhip": (255, 239, 213), "peachpuff": (255, 218, 185),
        "peru": (205, 133, 63), "pink": (255, 192, 203),
        "plum": (221, 160, 221), "powderblue": (176, 224, 230),
        "purple": (128, 0, 128), "rebeccapurple": (102, 51, 153),
        "red": (255, 0, 0), "rosybrown": (188, 143, 143),
        "royalblue": (65, 105, 225), "saddlebrown": (139, 69, 19),
        "salmon": (250, 128, 114), "sandybrown": (244, 164, 96),
        "seagreen": (46, 139, 87), "seashell": (255, 245, 238),
        "sienna": (160, 82, 45), "silver": (192, 192, 192),
        "skyblue": (135, 206, 235), "slateblue": (106, 90, 205),
        "slategray": (112, 128, 144), "slategrey": (112, 128, 144),
        "snow": (255, 250, 250), "springgreen": (0, 255, 127),
        "steelblue": (70, 130, 180), "tan": (210, 180, 140),
        "teal": (0, 128, 128), "thistle": (216, 191, 216),
        "tomato": (255, 99, 71), "turquoise": (64, 224, 208),
        "violet": (238, 130, 238), "wheat": (245, 222, 179),
        "white": (255, 255, 255), "whitesmoke": (245, 245, 245),
        "yellow": (255, 255, 0), "yellowgreen": (154, 205, 50),
    }
    _SYSTEM_COLORS = frozenset((
        "canvas", "canvastext", "linktext", "visitedtext", "activetext",
        "buttonface", "buttontext", "buttonborder", "field", "fieldtext",
        "highlight", "highlighttext", "selecteditem", "selecteditemtext",
        "mark", "marktext", "graytext", "accentcolor", "accentcolortext",
        "window", "windowtext", "menutext", "infobackground", "infotext",
    ))
    _COLOR_FUNCS = frozenset((
        "rgb", "rgba", "hsl", "hsla", "hwb", "lab", "lch", "oklab",
        "oklch", "color",
    ))
    def _hsl_to_rgb(h, s, l):
        h = (h % 360.0) / 360.0
        c = (1.0 - abs(2.0 * l - 1.0)) * s
        x = c * (1.0 - abs(((h * 6.0) % 2.0) - 1.0))
        m = l - c / 2.0
        if h < 1.0 / 6.0:
            r, g, b = c, x, 0.0
        elif h < 2.0 / 6.0:
            r, g, b = x, c, 0.0
        elif h < 3.0 / 6.0:
            r, g, b = 0.0, c, x
        elif h < 4.0 / 6.0:
            r, g, b = 0.0, x, c
        elif h < 5.0 / 6.0:
            r, g, b = x, 0.0, c
        else:
            r, g, b = c, 0.0, x
        return (round((r + m) * 255.0), round((g + m) * 255.0), round((b + m) * 255.0))
    def _hwb_to_rgb(h, w, b):
        if w + b >= 1.0:
            g = w / (w + b)
            return (round(g * 255.0), round(g * 255.0), round(g * 255.0))
        r, g, bl = _hsl_to_rgb(h, 1.0, 0.5)
        return (round(r * (1.0 - w - b) + w * 255.0),
                round(g * (1.0 - w - b) + w * 255.0),
                round(bl * (1.0 - w - b) + w * 255.0))
    def _color_alpha(v):
        # The alpha of a CSS colour value as a float 0-1, or None when
        # the value is not a colour that can be judged. An explicit
        # alpha of "none" counts as 0.0 (FIX-R13: CSS Color 4).
        if v is None:
            return None
        low = v.strip().lower()
        if low in _NAMED_COLORS:
            return 1.0
        if low == "transparent":
            return 0.0
        if low == "currentcolor":
            return 1.0
        if low in _SYSTEM_COLORS:
            return 1.0
        if low.startswith("#"):
            h = low[1:]
            if len(h) in (3, 6):
                return 1.0
            if len(h) == 4:
                return int(h[3] + h[3], 16) / 255.0
            if len(h) == 8:
                return int(h[6:8], 16) / 255.0
            return None
        if "(" not in low:
            return None
        fn, _, inner = low.partition("(")
        fn = fn.strip()
        if fn not in _COLOR_FUNCS:
            return None
        inner = inner.strip()
        if inner.endswith(")"):
            inner = inner[:-1]
        alpha = None
        if "/" in inner:
            _rgb, _, alpha = inner.rpartition("/")
            alpha = alpha.strip()
            if alpha == "none":
                return 0.0
        else:
            parts = _split_top_commas(inner)
            if fn in ("rgb", "rgba") and len(parts) == 4:
                alpha = parts[3].strip()
            elif fn in ("hsl", "hsla", "hwb", "lab", "lch", "oklab", "oklch") and len(parts) == 4:
                alpha = parts[3].strip()
        if alpha is None:
            return 1.0
        if alpha == "none":
            return 0.0
        lv = _len_value(alpha)
        if lv is None:
            return None
        return lv[0] / 100.0 if lv[1] == "%" else lv[0]
    def _color_rgba(v):
        # (r, g, b, alpha) for a colour value, or None when it cannot
        # be judged. lab/lch/oklab/oklch and color() cannot be
        # converted to sRGB reliably here, so only their alpha is
        # returned (with a sentinel rgb of 0,0,0) — enough for a
        # zero-alpha test; a non-zero alpha in those spaces is
        # treated as not fully transparent.
        low = v.strip().lower()
        alpha = _color_alpha(low)
        if alpha is None:
            return None
        if low in _NAMED_COLORS:
            r, g, b = _NAMED_COLORS[low]
            return (r, g, b, alpha)
        if low == "transparent":
            return (0, 0, 0, 0.0)
        if low == "currentcolor":
            return (0, 0, 0, 1.0)
        if low in _SYSTEM_COLORS:
            return (0, 0, 0, 1.0)
        if low.startswith("#"):
            h = low[1:]
            if len(h) == 3:
                return (int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16), 1.0)
            if len(h) == 4:
                return (int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16), alpha)
            if len(h) == 6:
                return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
            if len(h) == 8:
                return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)
            return None
        if "(" not in low:
            return None
        fn, _, inner = low.partition("(")
        fn = fn.strip()
        inner = inner.strip()
        if inner.endswith(")"):
            inner = inner[:-1]
        if "/" in inner:
            inner = inner.rpartition("/")[0]
        if fn in ("rgb", "rgba"):
            parts = _split_top_commas(inner)
            if len(parts) not in (3, 4):
                return None
            nums = []
            for p in parts[:3]:
                p = p.strip()
                lv = _len_value(p)
                if lv is None:
                    return None
                nums.append(lv[0] * 255.0 / 100.0 if lv[1] == "%" else lv[0])
            return (round(nums[0]), round(nums[1]), round(nums[2]), alpha)
        if fn in ("hsl", "hsla"):
            parts = _split_top_commas(inner)
            if len(parts) not in (3, 4):
                return None
            hp = parts[0].strip()
            hdeg = _angle_deg(hp)
            if hdeg is None:
                hv = _len_value(hp)
                if hv is None or hv[1] != "":
                    return None
                hdeg = hv[0]
            sv = _len_value(parts[1].strip())
            lv = _len_value(parts[2].strip())
            if sv is None or sv[1] != "%" or lv is None or lv[1] != "%":
                return None
            r, g, b = _hsl_to_rgb(hdeg, sv[0] / 100.0, lv[0] / 100.0)
            return (r, g, b, alpha)
        if fn == "hwb":
            parts = _split_top_commas(inner)
            if len(parts) not in (3, 4):
                return None
            hp = parts[0].strip()
            hdeg = _angle_deg(hp)
            if hdeg is None:
                hv = _len_value(hp)
                if hv is None or hv[1] != "":
                    return None
                hdeg = hv[0]
            wv = _len_value(parts[1].strip())
            bv = _len_value(parts[2].strip())
            if wv is None or wv[1] != "%" or bv is None or bv[1] != "%":
                return None
            r, g, b = _hwb_to_rgb(hdeg, wv[0] / 100.0, bv[0] / 100.0)
            return (r, g, b, alpha)
        if fn in ("lab", "lch", "oklab", "oklch", "color"):
            return (0, 0, 0, alpha)
        return None
    def _color_fully_transparent(v):
        # True when the colour value is fully transparent. Hex and
        # rgb() are computed exactly; hsl()/hwb() convert to sRGB
        # for the alpha only; lab/lch/oklab/oklch and color() are
        # judged by alpha alone. An unknown colour function (or an
        # unparseable value) is unjudgeable and fails closed, i.e.
        # treated as transparent (hidden); a plain unknown word is
        # an invalid declaration, which a browser discards, so it is
        # not transparent. FIX-R13: scientific notation, CSS Color 4
        # functions and named colours are all handled.
        if v is None:
            return False
        low = v.strip().lower()
        if "(" in low:
            fn = low.split("(", 1)[0].strip()
            if fn not in _COLOR_FUNCS:
                return True
            alpha = _color_alpha(low)
            if alpha is None:
                return True
            return alpha == 0.0
        if low in _NAMED_COLORS or low == "currentcolor" or low in _SYSTEM_COLORS:
            return False
        if low == "transparent":
            return True
        alpha = _color_alpha(low)
        if alpha is None:
            return False
        return alpha == 0.0
    def _custom_defs(text):
        # Custom property definitions in a declaration block:
        # {name: (raw value, important)}. Within one block the
        # winning definition is !important first, then the last
        # in the block (FIX-R12).
        defs = {}
        for j, (prop, val) in enumerate(_decl_pairs(text)):
            if prop.startswith("--"):
                key = (_is_important(val), j)
                if prop not in defs or key >= defs[prop][0]:
                    defs[prop] = (key, val)
        return {nm: (val, key[0]) for nm, (key, val) in defs.items()}
    def _angle_deg(s):
        # Parse a CSS angle into degrees, or None when unparseable.
        # Scientific notation is accepted (FIX-R13).
        m = re.match(r"^([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(deg|rad|grad|turn)$", s.strip(), re.I)
        if not m:
            return None
        val = float(m.group(1))
        unit = m.group(2).lower()
        if unit == "deg":
            return val
        if unit == "rad":
            return val * 180.0 / 3.141592653589793
        if unit == "grad":
            return val * 0.9
        return val * 360.0
    def _ang_near(ang, target):
        # True when ang is within half a degree of target (mod 360).
        return abs((ang % 360.0) - target) < 0.5
    def _offscreen_len(p):
        # True when a length moves content far enough off-screen to
        # hide it (the classic -9999px technique). Percentages do not
        # count: they are relative to the containing block and do not
        # reliably move content off-viewport.
        lv = _len_value(p)
        if lv is None:
            return False
        if lv[1] in ("px", "em", "rem"):
            return abs(lv[0]) >= 1000
        if lv[1] in ("vw", "vh"):
            return abs(lv[0]) >= 100
        return False
    def _clip_path_hides(v):
        # True when a clip-path value hides the element.
        if v == "none":
            return False
        if v.startswith("inset(") and v.endswith(")"):
            inner = v[len("inset("):-1]
            parts = inner.split()
            vals = []
            for p in parts:
                if _is_zero_len(p):
                    vals.append(0.0)
                    continue
                lv = _len_value(p)
                if lv is None or lv[1] != "%":
                    return True
                vals.append(lv[0])
            if not vals or len(vals) > 4:
                return True
            top = vals[0]
            right = vals[1] if len(vals) >= 2 else vals[0]
            bottom = vals[2] if len(vals) >= 3 else vals[0]
            left = vals[3] if len(vals) >= 4 else right
            return top + bottom >= 100 or left + right >= 100
        if v.startswith("circle(") and v.endswith(")"):
            inner = v[len("circle("):-1]
            parts = inner.split()
            if not parts:
                return True
            return _is_zero_len(parts[0])
        if v.startswith("ellipse(") and v.endswith(")"):
            inner = v[len("ellipse("):-1]
            parts = inner.split()
            if len(parts) < 2:
                return True
            return _is_zero_len(parts[0]) or _is_zero_len(parts[1])
        if v.startswith("polygon(") and v.endswith(")"):
            inner = v[len("polygon("):-1]
            pts = [p.strip() for p in inner.split(",") if p.strip()]
            if not pts:
                return True
            coords = []
            for p in pts:
                xy = p.split()
                if len(xy) < 2:
                    return True
                xs = []
                for c in xy[:2]:
                    if _is_zero_len(c):
                        xs.append(0.0)
                        continue
                    lv = _len_value(c)
                    if lv is None or lv[1] != "%":
                        return True
                    xs.append(lv[0])
                coords.append((xs[0], xs[1]))
            if len(set(coords)) == 1:
                return True
            xs = [c[0] for c in coords]
            ys = [c[1] for c in coords]
            if max(xs) < 0 or min(xs) > 100 or max(ys) < 0 or min(ys) > 100:
                return True
            area = 0.0
            for i in range(len(coords)):
                x1, y1 = coords[i]
                x2, y2 = coords[(i + 1) % len(coords)]
                area += x1 * y2 - x2 * y1
            if abs(area) / 2.0 < 100:
                return True
            return False
        # Any other clip-path function (path(), url(), shape(), ...)
        # is not decidable here: fail-closed.
        return True
    def _clip_hides(v):
        # True when a legacy clip: rect() value hides the element.
        if v == "auto":
            return False
        m = re.match(r"^rect\((.*)\)$", v)
        if not m:
            return True
        parts = [p.strip() for p in m.group(1).split(",")]
        if len(parts) != 4:
            return True
        def _edge(p):
            if p == "auto":
                return "auto"
            return _len_value(p)
        top, right, bottom, left = (_edge(p) for p in parts)
        if any(e is None for e in (top, right, bottom, left)):
            return True
        if all(isinstance(e, tuple) and e[0] == 0.0 for e in (top, right, bottom, left)):
            return True
        if isinstance(right, tuple) and isinstance(left, tuple):
            if right[1] == left[1] and right[0] <= left[0]:
                return True
            if right[1] != left[1]:
                return True
        if isinstance(bottom, tuple) and isinstance(top, tuple):
            if bottom[1] == top[1] and bottom[0] <= top[0]:
                return True
            if bottom[1] != top[1]:
                return True
        return False
    def _matrix_det(args, n):
        # Determinant of a matrix() (2x2, 6 values) or the upper-left
        # 3x3 of a matrix3d() (16 values). CSS matrix3d() arguments
        # are in COLUMN-major order: the 16 values are the four
        # columns (indices 0-3 = column 0, 4-7 = column 1, 8-11 =
        # column 2, 12-15 = column 3), so the upper-left 3x3, read
        # row-major, is indices 0, 1, 2, 4, 5, 6, 8, 9, 10 — the
        # transpose of the same submatrix, whose determinant is
        # identical. (FIX-R13: the old code used vals[:9], which is
        # NOT the upper-left 3x3 — it mixes in the fourth row and
        # drops part of the third column — so a singular matrix such
        # as matrix3d(1,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1) was computed
        # as determinant -1 instead of 0.) None when the argument
        # list is not a well-formed list of plain numbers.
        parts = [p.strip() for p in args.split(",") if p.strip()]
        if len(parts) != n:
            return None
        vals = []
        for p in parts:
            lv = _len_value(p)
            if lv is None or lv[1] != "":
                return None
            vals.append(lv[0])
        if n == 6:
            a, b, c, d, _e, _f = vals
            return a * d - b * c
        m = [vals[i] for i in (0, 1, 2, 4, 5, 6, 8, 9, 10)]
        return (m[0] * (m[4] * m[8] - m[5] * m[7])
                - m[1] * (m[3] * m[8] - m[5] * m[6])
                + m[2] * (m[3] * m[7] - m[4] * m[6]))
    def _transform_hides(v):
        # True when a transform value hides the element: a zero scale
        # on any axis, an edge-on 90-degree rotation about the x or y
        # axis, a huge off-screen translation, a matrix()/matrix3d()
        # whose determinant is zero (the element collapses to zero
        # area), or a skew near +-90 degrees. A transform function
        # the model cannot judge (an unknown function, a malformed
        # matrix, an unparseable skew angle) fails closed. A plain
        # 2D rotate() never hides (it keeps the front face towards
        # the viewer); translateZ / scaleZ / perspective() alone do
        # not hide either. FIX-R14: function arguments may be
        # separated by commas (CSS) or by whitespace (the SVG
        # transform attribute, and CSS translate()/scale() which
        # also accept space-separated arguments), so arguments are
        # split on both; a space-separated translate(2000px 0)
        # must hide just like the comma form.
        if v.strip() in ("", "none", "inherit", "initial", "unset"):
            return False
        funcs = re.findall(r"([a-z0-9-]+)\(([^)]*)\)", v)
        if not funcs:
            # Text that is not a recognisable function list.
            return True
        for name, args in funcs:
            parts = [p for p in re.split(r"[,\s]+", args.strip()) if p]
            if name == "scale":
                if parts and any(_is_zero_len(p) for p in parts):
                    return True
            elif name in ("scalex", "scaley"):
                if parts and _is_zero_len(parts[0]):
                    return True
            elif name == "scale3d":
                if len(parts) == 3 and any(_is_zero_len(p) for p in parts):
                    return True
            elif name == "matrix":
                det = _matrix_det(args, 6)
                if det is None or abs(det) <= 1e-9:
                    return True
            elif name == "matrix3d":
                det = _matrix_det(args, 16)
                if det is None or abs(det) <= 1e-9:
                    return True
            elif name in ("rotatex", "rotatey"):
                if parts:
                    ang = _angle_deg(parts[0])
                    if ang is not None and (_ang_near(ang, 90) or _ang_near(ang, 270)):
                        return True
            elif name == "rotate3d":
                if len(parts) == 4:
                    x = _len_value(parts[0])
                    y = _len_value(parts[1])
                    ang = _angle_deg(parts[3])
                    if (x is not None and y is not None and ang is not None
                            and (_ang_near(ang, 90) or _ang_near(ang, 270))
                            and (x[0] != 0.0 or y[0] != 0.0)):
                        return True
            elif name in ("skew", "skewx", "skewy"):
                for p in parts:
                    ang = _angle_deg(p)
                    if ang is None or _ang_near(ang, 90) or _ang_near(ang, 270):
                        return True
            elif name in ("translatex", "translatey"):
                if parts and _offscreen_len(parts[0]):
                    return True
            elif name == "translate":
                if any(_offscreen_len(p) for p in parts):
                    return True
            elif name == "translate3d":
                if any(_offscreen_len(p) for p in parts):
                    return True
            elif name in ("rotate", "rotatez", "translatez", "scalez", "perspective"):
                continue
            else:
                # Unknown transform function: cannot judge, fail-closed.
                return True
        return False
    def _flip_180(t):
        # True when the transform flips the element 180 degrees about
        # the x or y axis (invisible together with
        # backface-visibility: hidden).
        for name, args in re.findall(r"([a-z0-9-]+)\(([^)]*)\)", t):
            parts = [p.strip() for p in args.split(",") if p.strip()]
            if name in ("rotatex", "rotatey") and parts:
                ang = _angle_deg(parts[0])
                if ang is not None and _ang_near(ang, 180):
                    return True
            if name == "rotate3d" and len(parts) == 4:
                x = _len_value(parts[0])
                y = _len_value(parts[1])
                ang = _angle_deg(parts[3])
                if (x is not None and y is not None and ang is not None
                        and _ang_near(ang, 180) and (x[0] != 0.0 or y[0] != 0.0)):
                    return True
            if name == "matrix3d" and len(parts) == 16:
                # A 180-degree rotation about the x axis is diag(1,-1,-1);
                # about the y axis, diag(-1,1,-1). A 2D matrix() can never
                # turn the back face towards the viewer, so it is not a flip.
                vals = [_len_value(p) for p in parts]
                if all(v is not None and v[1] == "" for v in vals):
                    # Column-major (FIX-R13): the upper-left 3x3,
                    # read row-major, is indices 0,1,2,4,5,6,8,9,10.
                    m = [vals[i][0] for i in (0, 1, 2, 4, 5, 6, 8, 9, 10)]
                    off = (m[1], m[2], m[3], m[5], m[6], m[7])
                    if all(abs(o) < 1e-9 for o in off):
                        if (abs(m[0] - 1) < 1e-9 and abs(m[4] + 1) < 1e-9
                                and abs(m[8] + 1) < 1e-9):
                            return True
                        if (abs(m[0] + 1) < 1e-9 and abs(m[4] - 1) < 1e-9
                                and abs(m[8] + 1) < 1e-9):
                            return True
        return False
    def _decl_hides(prop, val, custom):
        # True when one winning declaration (prop, val) hides the
        # element. Combination properties (dimensions, overflow,
        # position, offsets, backface-visibility, mask, background,
        # SVG paint, inset, translate, rotate) are decided by
        # _test_winning / _frame_hides, not here. FIX-R14: mask
        # geometry, animation/transition, SVG text positioning and
        # stroke-dasharray are likewise decided elsewhere (the mask
        # stack, _animation_hides, the SVG viewport checks and the
        # _test_winning / _frame_hides, not here. FIX-R14: mask
        # geometry, animation/transition, SVG text positioning and
        # stroke-dasharray are likewise decided elsewhere (the mask
        # stack, _animation_hides, the SVG viewport checks and the
        # SVG paint check in _frame_hides). FIX-R15: line-height
        # (with a clipping height) and font-family (through
        # @font-face) are likewise decided elsewhere. FIX-R17:
        # font-size-adjust is likewise decided in _frame_hides
        # (its effect needs the font size and the font's x-height
        # ratio); font-variation-settings is decided just below
        # (only "normal" is provably a no-op).
        # FIX-R18: the shaping properties (font-feature-settings,
        # font-variant and its longhands, font-optical-sizing) are
        # likewise decided in _frame_hides, by the shaping check
        # (see _resolve_enabled_features) — _decl_hides cannot judge
        # them, because their effect depends on the font's GSUB table
        # and the effective font size.
        if prop in ("width", "height", "max-width", "max-height",
                    "line-height", "font-family", "font-size-adjust",
                    "font-feature-settings", "font-variant",
                    "font-variant-ligatures", "font-variant-caps",
                    "font-variant-numeric", "font-variant-east-asian",
                    "font-variant-alternates", "font-variant-position",
                    "font-optical-sizing",
                    "overflow", "overflow-x", "overflow-y", "position",
                    "left", "top", "right", "bottom", "backface-visibility",
                    "mask", "mask-image", "mask-mode", "mask-composite",
                    "mask-position", "mask-position-x", "mask-position-y",
                    "mask-size", "mask-origin", "mask-clip", "mask-type",
                    "mask-repeat",
                    "-webkit-mask", "-webkit-mask-image",
                    "-webkit-mask-box-image",
                    "-webkit-mask-position", "-webkit-mask-size",
                    "-webkit-mask-origin", "-webkit-mask-clip",
                    "-webkit-mask-repeat",
                    "background-color", "background",
                    "stroke", "stroke-width", "stroke-dasharray",
                    "animation", "animation-name", "animation-duration",
                    "animation-timing-function", "animation-delay",
                    "animation-iteration-count", "animation-direction",
                    "animation-fill-mode", "animation-play-state",
                    "transition", "transition-property",
                    "transition-duration", "transition-timing-function",
                    "transition-delay",
                    "baseline-shift", "text-anchor",
                    "textlength", "lengthadjust",
                    "inset", "inset-block", "inset-inline",
                    "inset-block-start", "inset-block-end",
                    "inset-inline-start", "inset-inline-end"):
            return False
        resolved, ok = _resolve_value(val, custom)
        if not ok:
            return True
        v = _clean_val(resolved)
        if _has_math(v):
            return True
        if prop == "display":
            return v == "none"
        if prop == "visibility":
            return v in ("hidden", "collapse")
        if prop == "opacity":
            lv = _len_value(v)
            return lv is not None and lv[1] in ("", "%") and lv[0] == 0.0
        if prop == "color":
            return _color_fully_transparent(v)
        if prop in ("-webkit-text-fill-color", "text-fill-color"):
            # Transparent fill colour makes the glyphs invisible
            # (FIX-R12). A -webkit-text-stroke does not rescue it:
            # the stroke/colour combination cannot be judged here,
            # so a transparent fill is treated as hiding.
            return _color_fully_transparent(v)
        if prop in ("fill-opacity", "stroke-opacity"):
            lv = _len_value(v)
            return lv is not None and lv[1] in ("", "%") and lv[0] == 0.0
        if prop == "fill":
            # fill="none" does not hide text by itself: whether the
            # glyphs are drawn depends on the stroke, which is decided
            # by the SVG paint check in _frame_hides (FIX-R13: a
            # fill of "none" with no visible stroke draws nothing).
            # A fully transparent fill does hide, and a paint server
            # (url()) cannot be judged.
            if v == "none":
                return False
            if v.startswith("url("):
                return True
            return _color_fully_transparent(v)
        if prop == "font-size":
            lv = _len_value(v)
            return lv is not None and lv[0] == 0.0
        if prop == "font":
            skip = {"italic", "oblique", "normal", "small-caps", "bold",
                    "bolder", "lighter"}
            before_slash = v.split("/", 1)[0]
            for tok in before_slash.split():
                if tok in skip:
                    continue
                lv = _len_value(tok)
                if lv is None:
                    continue
                if lv[1] == "" and 100 <= lv[0] <= 900:
                    continue
                return lv[0] == 0.0
            return False
        if prop == "font-variation-settings":
            # Any axis setting changes the glyphs along variable-font
            # axes (wght, opsz, ...) whose ranges and effects this
            # model cannot judge — an axis value could in principle
            # collapse a glyph — so only "normal" is provably a
            # no-op (FIX-R17). Anything else fails closed.
            return v != "normal"
        if prop == "content-visibility":
            return v == "hidden"
        if prop == "clip-path":
            return _clip_path_hides(v)
        if prop == "clip":
            return _clip_hides(v)
        if prop == "transform":
            return _transform_hides(v)
        if prop == "scale":
            return any(_is_zero_len(p) for p in v.split())
        if prop == "translate":
            # The translate property moves the element by the given
            # offsets (FIX-R13): any off-screen component hides it.
            parts = v.split()
            if not parts or len(parts) > 3:
                return True
            return any(_offscreen_len(p) for p in parts)
        if prop == "rotate":
            # The rotate property is a 2D rotation, except for an
            # explicit x/y axis: an edge-on rotation hides the text.
            parts = v.split()
            if not parts:
                return True
            if len(parts) == 1:
                if parts[0] == "none":
                    return False
                return _angle_deg(parts[0]) is None
            if len(parts) == 2 and parts[0] in ("x", "y", "z"):
                ang = _angle_deg(parts[1])
                if ang is None:
                    return True
                if parts[0] in ("x", "y"):
                    return _ang_near(ang, 90) or _ang_near(ang, 270)
                return False
            return True
        if prop in ("x", "y"):
            # SVG geometry properties (FIX-R13): a glyph coordinate
            # far outside the viewport hides the text. Every listed
            # coordinate must be off-screen (absolute >= 1000, or
            # percentage > 100) for the text to be hidden; any
            # on-screen coordinate shows some glyphs.
            parts = [p.strip() for p in v.replace(",", " ").split() if p.strip()]
            if not parts:
                return True
            for p in parts:
                lv = _len_value(p)
                if lv is None:
                    return True
                if lv[1] == "%":
                    if lv[0] <= 100.0:
                        return False
                elif abs(lv[0]) < 1000.0:
                    return False
            return True
        if prop in ("dx", "dy"):
            # SVG shift lists (FIX-R14): glyph i is shifted by the
            # cumulative sum of the shifts up to i, so the text
            # hides only when every cumulative shift is off-screen
            # (absolute >= 1000, or percentage > 100). Mixed units
            # cannot be summed, so they fail closed. (The shift
            # combined with the base x/y against a known SVG
            # viewport is checked in _frame_hides.)
            parts = [p.strip() for p in v.replace(",", " ").split() if p.strip()]
            if not parts:
                return True
            vals = []
            for p in parts:
                lv = _len_value(p)
                if lv is None:
                    return True
                vals.append(lv)
            unit = vals[0][1] if vals[0][1] else "px"
            total = 0.0
            for num, u in vals:
                uu = u if u else "px"
                if uu != unit:
                    return True
                total += num
                if unit == "%":
                    if abs(total) <= 100.0:
                        return False
                elif abs(total) < 1000.0:
                    return False
            return True
        if prop == "zoom":
            lv = _len_value(v)
            return lv is not None and lv[0] == 0.0
        if prop == "text-indent":
            lv = _len_value(v)
            return lv is not None and ((lv[1] in ("px", "em", "rem") and lv[0] <= -1000) or (lv[1] == "%" and lv[0] <= -100))
        if prop == "filter":
            # filter:opacity(0) hides (FIX-R11); a url() filter
            # references an SVG filter that cannot be judged
            # (FIX-R13: filter:url(#invis) makes the text fully
            # transparent); a heavy blur makes the text unreadable;
            # any other filter function is checked against the known
            # list, and an unknown one fails closed.
            if "url(" in v:
                return True
            for arg in re.findall(r"blur\(([^)]*)\)", v):
                lv = _len_value(arg.strip())
                if lv is None:
                    return True
                if lv[1] in ("px", "em", "rem", "vw", "vh", "") and lv[0] >= 5.0:
                    return True
            for arg in re.findall(r"opacity\(([^)]*)\)", v):
                if _is_zero_len(arg.strip()):
                    return True
            for m in re.finditer(r"([a-z-]+)\(", v):
                if m.group(1) not in ("blur", "opacity", "brightness",
                                       "contrast", "grayscale", "sepia",
                                       "hue-rotate", "saturate", "invert",
                                       "drop-shadow"):
                    return True
            return False
        return False
    def _mask_stop_state(stop, mode="alpha"):
        # The (alpha, lum) contribution of one gradient stop, or None
        # when it cannot be judged. In alpha mode the mask value is
        # the stop's alpha; in luminance mode it is its luminance
        # (0.2126R + 0.7152G + 0.0722B) times its alpha. `currentcolor`
        # and system colours cannot be judged (fail-closed). A
        # transparent stop is (0.0, 0.0) in either mode.
        m = re.match(r"^(rgba?\([^)]*\)|hsla?\([^)]*\)|#[0-9a-f]{3,8}|[a-z]+)\s*(?:(\d+(?:\.\d+)?)%)?", stop, re.I)
        if not m:
            return None
        col = m.group(1).lower()
        pos = float(m.group(2)) if m.group(2) else None
        rgba = _color_rgba(col)
        if rgba is None:
            return None
        a = rgba[3]
        lum = (0.2126 * rgba[0] + 0.7152 * rgba[1] + 0.0722 * rgba[2]) / 255.0 * a
        if mode == "luminance":
            return (lum, lum)
        return (a, lum)
    def _is_gradient_direction(tok):
        low = tok.lower()
        return low in ("to top", "to bottom", "to left", "to right",
                       "to top left", "to top right", "to bottom left",
                       "to bottom right") or _angle_deg(low) is not None
    def _gradient_stops(inner):
        # The stops of a linear-gradient()/radial-gradient() argument
        # list, with the direction/shape keywords removed; each stop
        # is a raw token (colour plus optional position). None when
        # the list cannot be split.
        if inner.strip() == "":
            return []
        parts = _split_top_commas(inner)
        stops = []
        for p in parts:
            p = p.strip()
            if not p:
                continue
            if _is_gradient_direction(p) or p.lower().startswith(("circle", "ellipse", "at ", "closest-", "farthest-")):
                continue
            stops.append(p)
        return stops
    def _mask_layer_value(layer, mode="alpha"):
        # One mask layer as a three-valued result: "T" (the layer is
        # fully transparent: the element is fully masked out), "O"
        # (the layer is fully opaque: it passes everything through),
        # "P" (the layer is partly transparent: the element is partly
        # visible) or "U" (unjudgeable: url(), an unparseable
        # gradient, an unknown colour — fail-closed). "none" means
        # the layer is absent (not a layer at all). The layer's
        # `mode` is alpha (the default) or luminance: in luminance
        # mode a black gradient is fully transparent (FIX-R13).
        layer = layer.strip()
        if layer == "" or layer == "none":
            return None
        low = layer.lower()
        if "url(" in low:
            return "U"
        if low.startswith(("linear-gradient(", "radial-gradient(")):
            inner = layer[layer.index("(") + 1:layer.rindex(")")]
            stops = _gradient_stops(inner)
            if not stops:
                return "U"
            states = []
            for st in stops:
                s = _mask_stop_state(st, mode)
                if s is None:
                    return "U"
                states.append(s)
            # A gradient interpolates between its stops: it is fully
            # transparent only when every stop is, fully opaque only
            # when every stop is (with the mask-mode channel applied),
            # and partial otherwise.
            vals = [s[0] if mode == "alpha" else s[1] for s in states]
            if all(x == 0.0 for x in vals):
                return "T"
            if all(x == 1.0 for x in vals):
                return "O"
            return "P"
        rgba = _color_rgba(layer)
        if rgba is None:
            return "U"
        if mode == "luminance":
            lum = (0.2126 * rgba[0] + 0.7152 * rgba[1] + 0.0722 * rgba[2]) / 255.0 * rgba[3]
            return "T" if lum == 0.0 else ("O" if lum == 1.0 else "P")
        return "T" if rgba[3] == 0.0 else ("O" if rgba[3] == 1.0 else "P")
    def _mask_combine(a, b, op):
        # Combine two three-valued mask results (a below, b above)
        # under mask-composite `op`. "T" is fully transparent, "O"
        # fully opaque, "P" partial, "U" unjudgeable. add takes the
        # maximum (the union); subtract takes the lower layer minus
        # the upper (a and not b); intersect takes the minimum;
        # exclude is the symmetric difference (either, not both).
        # Any combination with U is U, except add with O (opaque
        # wins regardless) and intersect with T (transparent wins
        # regardless) and subtract with T above (nothing is removed)
        # and exclude with T (the other side passes through).
        if op == "add":
            if a == "O" or b == "O":
                return "O"
            if a == "U" or b == "U":
                return "U"
            if a == "T":
                return b
            if b == "T":
                return a
            return "P"
        if op == "subtract":
            if b == "T":
                return a
            if b == "O":
                return "T"
            if a == "T":
                return "T"
            if a == "U" or b == "U":
                return "U"
            if a == "O":
                return "P" if b == "P" else "T"
            return "P"
        if op == "intersect":
            if a == "T" or b == "T":
                return "T"
            if a == "U" or b == "U":
                return "U"
            if a == "O":
                return b
            if b == "O":
                return a
            return "P"
        if op == "exclude":
            if a == "T":
                return b
            if b == "T":
                return a
            if a == "U" or b == "U":
                return "U"
            if a == "O" and b == "O":
                return "T"
            return "P"
        return "U"
    def _mask_rect_clip(rects):
        # Clip rectangles to the 1000x1000 reference box and drop
        # empty ones. The element box size is unknown, so mask
        # geometry is computed on the same 1000-unit scale as the
        # off-screen rule (_offscreen_len): a length of 1000 units
        # is the whole box, a percentage is of the box.
        out = []
        for x0, y0, x1, y1 in rects:
            x0 = max(0.0, min(1000.0, x0))
            y0 = max(0.0, min(1000.0, y0))
            x1 = max(0.0, min(1000.0, x1))
            y1 = max(0.0, min(1000.0, y1))
            if x1 > x0 and y1 > y0:
                out.append((x0, y0, x1, y1))
        return out
    def _mask_rect_subtract(rects, cut):
        # rects minus one rectangle (a rectangle minus a rectangle
        # is up to four rectangles).
        cx0, cy0, cx1, cy1 = cut
        out = []
        for x0, y0, x1, y1 in rects:
            ix0, iy0 = max(x0, cx0), max(y0, cy0)
            ix1, iy1 = min(x1, cx1), min(y1, cy1)
            if ix1 <= ix0 or iy1 <= iy0:
                out.append((x0, y0, x1, y1))
                continue
            if y0 < iy0:
                out.append((x0, y0, x1, iy0))
            if iy1 < y1:
                out.append((x0, iy1, x1, y1))
            if x0 < ix0:
                out.append((x0, iy0, ix0, iy1))
            if ix1 < x1:
                out.append((ix1, iy0, x1, iy1))
        return out
    def _mask_rects_combine(a, b, op):
        # Combine two rectangle lists under a mask-composite op.
        if op == "add":
            return a + b
        if op == "intersect":
            out = []
            for x0, y0, x1, y1 in a:
                for u0, v0, u1, v1 in b:
                    ix0, iy0 = max(x0, u0), max(y0, v0)
                    ix1, iy1 = min(x1, u1), min(y1, v1)
                    if ix1 > ix0 and iy1 > iy0:
                        out.append((ix0, iy0, ix1, iy1))
            return out
        if op == "subtract":
            out = list(a)
            for cut in b:
                out = _mask_rect_subtract(out, cut)
            return out
        if op == "exclude":
            # Symmetric difference: (A - B) union (B - A).
            return _mask_rects_combine(a, b, "subtract") + _mask_rects_combine(b, a, "subtract")
        return None
    def _mask_len_units(tok):
        # One mask geometry length in reference-box units, or None
        # when it cannot be judged. Percentages are of the 1000-unit
        # box; vw/vh are of the viewport, approximated as the box.
        lv = _len_value(tok)
        if lv is None:
            return None
        num, unit = lv
        if unit in ("", "px", "em", "rem"):
            return num
        if unit in ("%", "vw", "vh"):
            return num / 100.0 * 1000.0
        return None
    def _mask_layer_rects(img, pos, size, rep, org, clp):
        # The covered region of one mask layer as a rectangle list,
        # [] when it covers nothing, or "U" when it cannot be
        # judged. img is the layer image (a gradient or a colour;
        # url() layers never reach here — the value stack fails
        # them closed first). pos/size are token lists (or None
        # for the defaults); rep/org/clp are single keywords (or
        # None). A colour layer has no image geometry: it covers
        # the whole box. A gradient has no intrinsic size, so
        # auto/cover/contain size is the whole box.
        if org is not None and org not in ("border-box", "padding-box", "content-box"):
            return "U"
        if clp is not None and clp not in ("border-box", "padding-box", "content-box"):
            return "U"
        if _color_rgba(img.strip()) is not None:
            return [(0.0, 0.0, 1000.0, 1000.0)]
        # Size: [width, height] in box units ("auto" = whole box).
        if size is None:
            size = ["auto", "auto"]
        if len(size) == 1:
            size = [size[0], "auto"]
        if len(size) != 2:
            return "U"
        if size[0].lower() in ("cover", "contain"):
            return [(0.0, 0.0, 1000.0, 1000.0)]
        w = h = None
        for i, tok in enumerate(size):
            low = tok.lower()
            if low == "auto":
                val = 1000.0
            else:
                val = _mask_len_units(tok)
                if val is None:
                    return "U"
            if i == 0:
                w = val
            else:
                h = val
        if w is None or h is None or w <= 0.0 or h <= 0.0:
            return []
        # Position: keywords and lengths/percentages. A percentage
        # position is p% of (box - image size).
        if pos is None:
            pos = ["0%", "0%"]
        if len(pos) == 1:
            tok = pos[0].lower()
            if tok in ("left", "right", "center"):
                pos = [pos[0], "center"]
            elif tok in ("top", "bottom"):
                pos = ["center", pos[0]]
            elif _len_value(pos[0]) is not None:
                pos = [pos[0], "center"]
            else:
                return "U"
        if len(pos) != 2:
            return "U"
        xkw = {"left": 0.0, "center": 50.0, "right": 100.0}
        ykw = {"top": 0.0, "center": 50.0, "bottom": 100.0}
        offs = []
        for i, tok in enumerate(pos):
            low = tok.lower()
            kw = xkw if i == 0 else ykw
            if low in kw:
                pct = kw[low]
                dim = w if i == 0 else h
                offs.append(pct / 100.0 * (1000.0 - dim))
            elif low in (ykw if i == 0 else xkw):
                return "U"
            else:
                lv = _len_value(tok)
                if lv is None:
                    return "U"
                if lv[1] == "%":
                    dim = w if i == 0 else h
                    offs.append(lv[0] / 100.0 * (1000.0 - dim))
                else:
                    u = _mask_len_units(tok)
                    if u is None:
                        return "U"
                    offs.append(u)
        x0, y0 = offs
        rep = (rep or "repeat").lower()
        if rep in ("repeat", "space", "round"):
            return [(0.0, 0.0, 1000.0, 1000.0)]
        if rep == "repeat-x":
            return _mask_rect_clip([(0.0, y0, 1000.0, y0 + h)])
        if rep == "repeat-y":
            return _mask_rect_clip([(x0, 0.0, x0 + w, 1000.0)])
        if rep == "no-repeat":
            return _mask_rect_clip([(x0, y0, x0 + w, y0 + h)])
        return "U"
    def _mask_shorthand_tokens(layer):
        # Whitespace tokens of one `mask` shorthand layer, with "/"
        # split out as its own token (the position/size separator:
        # "0% 0%/100px" must split like "0% 0% / 100px"). A token
        # containing "url(" is yielded whole: a "/" inside a URL
        # is not a separator (such a layer is unjudgeable anyway).
        for tok in _split_top_ws(layer):
            if "url(" in tok.lower():
                yield tok
                continue
            parts = tok.split("/")
            for j, p in enumerate(parts):
                if j:
                    yield "/"
                if p:
                    yield p
    def _parse_mask_layer(layer, webkit=False):
        # Classify one `mask` (or `-webkit-mask`) shorthand layer's
        # tokens into its components (FIX-R15). Returns a dict with
        # img, mode, composite, pos (token list or None), size
        # (token list or None), rep, org, clp and bad. `bad` is True
        # when the layer cannot be parsed (a duplicate component, a
        # size keyword where a position belongs, a third box keyword,
        # a mode/composite keyword in a -webkit-mask layer, or any
        # other token that fits no component): such a layer is
        # unjudgeable and fails the element closed, matching the
        # existing treatment of unparseable mask geometry. The
        # classification mirrors the token loop the old
        # _mask_stack_hides shorthand branch used, so the same
        # values are recognised; it is factored out here so the
        # shorthand can be expanded into its longhands at
        # win-building time (see _expand_mask_shorthand).
        img = None
        md = None
        cp = None
        pos_toks = []
        size_toks = []
        rep = None
        org = None
        clp = None
        seen_slash = False
        bad = False
        for tok in _mask_shorthand_tokens(layer):
            low = tok.lower()
            if low == "/":
                if seen_slash:
                    bad = True
                seen_slash = True
                continue
            if low in ("alpha", "luminance", "match-source"):
                if webkit or md is not None:
                    bad = True
                else:
                    md = low
            elif low in ("add", "subtract", "intersect", "exclude"):
                if webkit or cp is not None:
                    bad = True
                else:
                    cp = low
            elif low in ("repeat", "no-repeat", "repeat-x", "repeat-y",
                         "space", "round"):
                if rep is not None:
                    bad = True
                else:
                    rep = low
            elif low in ("border-box", "padding-box", "content-box",
                         "margin-box", "fill-box", "stroke-box",
                         "view-box"):
                if org is None:
                    org = low
                elif clp is None:
                    clp = low
                else:
                    bad = True
            elif low == "no-clip":
                if clp is not None:
                    bad = True
                else:
                    clp = low
            elif low in ("scroll", "fixed", "local"):
                continue
            elif seen_slash:
                if low in ("cover", "contain", "auto") or _len_value(low) is not None:
                    size_toks.append(tok)
                else:
                    bad = True
            else:
                if low in ("center", "top", "bottom", "left", "right") or _len_value(low) is not None:
                    pos_toks.append(tok)
                elif low in ("cover", "contain", "auto"):
                    bad = True
                else:
                    img = tok if img is None else img + " " + tok
        return {"img": img, "mode": md, "composite": cp,
                "pos": pos_toks if pos_toks else None,
                "size": size_toks if size_toks else None,
                "rep": rep, "org": org, "clp": clp, "bad": bad}
    def _expand_mask_shorthand(val, webkit=False):
        # Expand a `mask` (or `-webkit-mask`) shorthand value into
        # its longhands, one entry per longhand, with the shorthand's
        # reset semantics: a longhand the shorthand does not specify
        # is reset to its initial value (FIX-R15). The result is a
        # {longhand: comma-joined per-layer value} dict, or None
        # when any layer cannot be parsed (fail-closed). Expanding
        # at win-building time (see _expand_mask_decl) puts the
        # shorthand and the longhands into the same per-property
        # cascade, so the declaration order decides the winner —
        # the FIX-R14 approximation "a geometry longhand always
        # beats the shorthand" is gone: a later shorthand resets an
        # earlier longhand, and a later longhand beats an earlier
        # shorthand, exactly as in CSS. A layer of "none" (or an
        # empty layer, from a trailing comma) contributes no mask.
        # The initial values are the CSS initial values
        # (mask-image none, mask-mode match-source, mask-position
        # 0% 0%, mask-size auto auto, mask-repeat repeat,
        # mask-origin border-box, mask-clip border-box,
        # mask-composite add).
        prefix = "-webkit-mask-" if webkit else "mask-"
        layers = _split_top_commas(val)
        parsed = []
        for layer in layers:
            layer = layer.strip()
            if layer == "none" or layer == "":
                continue
            p = _parse_mask_layer(layer, webkit=webkit)
            if p["bad"]:
                return None
            parsed.append(p)
        if not parsed:
            parsed = [{"img": None, "mode": None, "composite": None,
                       "pos": None, "size": None, "rep": None,
                       "org": None, "clp": None, "bad": False}]
        out = {}
        out[prefix + "image"] = ", ".join(p["img"] if p["img"] is not None else "none" for p in parsed)
        if not webkit:
            out[prefix + "mode"] = ", ".join(p["mode"] if p["mode"] is not None else "match-source" for p in parsed)
            out[prefix + "composite"] = ", ".join(p["composite"] if p["composite"] is not None else "add" for p in parsed)
        out[prefix + "position"] = ", ".join(" ".join(p["pos"]) if p["pos"] is not None else "0% 0%" for p in parsed)
        out[prefix + "size"] = ", ".join(" ".join(p["size"]) if p["size"] is not None else "auto auto" for p in parsed)
        out[prefix + "repeat"] = ", ".join(p["rep"] if p["rep"] is not None else "repeat" for p in parsed)
        out[prefix + "origin"] = ", ".join(p["org"] if p["org"] is not None else "border-box" for p in parsed)
        out[prefix + "clip"] = ", ".join(p["clp"] if p["clp"] is not None else "border-box" for p in parsed)
        return out
    def _expand_mask_decl(prop, val):
        # Expand one declaration pair for win-building: a `mask` or
        # `-webkit-mask` shorthand becomes its longhands (all with
        # the shorthand's cascade key, supplied by the caller), so
        # shorthand and longhand compete per property under the real
        # declaration order. Any other property passes through
        # unchanged. Returns None when the shorthand cannot be
        # parsed (the caller fails the element closed).
        if prop == "mask":
            longs = _expand_mask_shorthand(val)
            if longs is None:
                return None
            return list(longs.items())
        if prop == "-webkit-mask":
            longs = _expand_mask_shorthand(val, webkit=True)
            if longs is None:
                return None
            return list(longs.items())
        return [(prop, val)]
    def _mask_stack_hides(win, custom):
        # True when the winning mask declarations hide the element.
        # The mask is a stack of layers: each layer has an image, a
        # mode (alpha or luminance, defaulting to match-source:
        # match-source means luminance only for a <mask-source>
        # (a url() reference to an SVG <mask> element) and alpha
        # for every image, gradient included — so a black gradient
        # under the default mode is opaque, not transparent) and a
        # (default add) that combines it with the layers below. The
        # stack hides the element only when the combined result is
        # fully transparent; a partially transparent stack still
        # shows something, and an unjudgeable layer (a url(), an
        # unknown colour, an unknown composite) fails the whole
        # element closed (FIX-R13: the FIX-R12 record admitted
        # mask-mode/mask-composite were unmodelled but did not fail
        # closed — now they are modelled, and what cannot be computed
        # hides the element). The -webkit-mask-box-image is combined
        # with the main stack under intersect. A `mask` shorthand
        # never reaches this function: it is expanded into its
        # longhands at win-building time (FIX-R15), so the
        # per-layer geometry in win is already order-correct.
        def _resolve(prop):
            if prop not in win:
                return None
            resolved, ok = _resolve_value(win[prop], custom)
            if not ok:
                return "U"
            v = _clean_val(resolved)
            if _has_math(v):
                return "U"
            return v
        images = _resolve("mask-image")
        if images is None:
            images = _resolve("-webkit-mask-image")
        modes = _resolve("mask-mode")
        composites = _resolve("mask-composite")
        # FIX-R15: a `mask` / `-webkit-mask` shorthand never reaches
        # here: it is expanded into its longhands at win-building
        # time (_expand_mask_decl), so shorthand and longhand
        # compete per property under the real declaration order.
        # If one does appear (a win-building site that was missed),
        # it is unjudgeable — fail closed rather than trusting the
        # element visible.
        if "mask" in win or "-webkit-mask" in win:
            return True
        if images == "U" or modes == "U" or composites == "U":
            return True
        if images is None:
            # No mask-image at all: a mask-mode or mask-composite
            # alone does nothing.
            if _resolve("-webkit-mask-box-image") is None:
                return False
            images = "none"
        layers = _split_top_commas(images)
        if modes is None:
            mode_list = ["match-source"] * len(layers)
        else:
            mode_list = [m.strip().lower() for m in _split_top_commas(modes)]
            if len(mode_list) == 1:
                mode_list = mode_list * len(layers)
            elif len(mode_list) != len(layers):
                return True
        if composites is None:
            comp_list = ["add"] * len(layers)
        else:
            comp_list = [c.strip().lower() for c in _split_top_commas(composites)]
            if len(comp_list) == 1:
                comp_list = comp_list * len(layers)
            elif len(comp_list) != len(layers):
                return True
        result = None
        layer_vals = []
        for i, layer in enumerate(layers):
            mode = mode_list[i]
            if mode not in ("alpha", "luminance", "match-source"):
                return True
            eff_mode = mode
            if eff_mode == "match-source":
                # match-source is luminance only for a <mask-source>
                # (url()); every image/gradient uses alpha, and a
                # url() layer is unjudgeable (fail-closed) anyway.
                eff_mode = "alpha"
            val = _mask_layer_value(layer, eff_mode)
            layer_vals.append(val)
            if val is None:
                continue
            if val == "U":
                return True
            if result is None:
                result = val
            else:
                op = comp_list[i]
                if op not in ("add", "subtract", "intersect", "exclude"):
                    return True
                result = _mask_combine(result, val, op)
        if result == "T":
            return True
        if result is None:
            # Every layer was "none": no mask at all.
            pass
        box = _resolve("-webkit-mask-box-image")
        if box is not None and box != "U":
            bval = _mask_layer_value(box, "alpha")
            if bval == "U":
                return True
            if bval is not None:
                if result is None:
                    result = bval
                else:
                    result = _mask_combine(result, bval, "intersect")
                if result == "T":
                    return True
        elif box == "U":
            return True
        # FIX-R14: the mask's final covered region. A layer whose
        # image covers no part of the element (mask-size: 0, or a
        # no-repeat mask positioned off the element) hides the text
        # even when the mask value itself is opaque; a
        # position/size combination that cannot be computed fails
        # closed. The -webkit-mask-box-image region (slices/fill)
        # is not modelled: its value is combined under intersect
        # above, and the main stack's region is checked on its own
        # (an empty main region hides regardless of the box image).
        if result is not None:
            region = None
            for i, layer in enumerate(layers):
                if layer_vals[i] is None:
                    continue
                rects = _mask_layer_region(win, custom, layer, i)
                if rects == "U":
                    return True
                if region is None:
                    region = rects
                else:
                    op = comp_list[i]
                    if op not in ("add", "subtract", "intersect", "exclude"):
                        return True
                    region = _mask_rects_combine(region, rects, op)
                    if region is None:
                        return True
            if region is not None and not region:
                return True
        return False
    def _mask_layer_region(win, custom, layer, i):
        # The covered region of one mask layer: the geometry
        # longhands in win (a `mask` shorthand was already expanded
        # into its longhands at win-building time, FIX-R15, so the
        # values here are order-correct), else the defaults
        # (position 0% 0%, size auto, repeat repeat, origin/clip
        # border-box). Returns a rectangle list, [] (no coverage),
        # or "U".
        def _list(prop):
            if prop not in win:
                return None
            resolved, ok = _resolve_value(win[prop], custom)
            if not ok:
                return "U"
            v = _clean_val(resolved)
            if _has_math(v):
                return "U"
            return _split_top_commas(v)
        def _pick(prop, webkit_prop):
            lst = _list(prop)
            if lst is None:
                lst = _list(webkit_prop)
            if lst is None:
                return None
            if lst == "U" or not lst:
                return "U"
            return lst[i % len(lst)]
        pos = _pick("mask-position", "-webkit-mask-position")
        if pos is None:
            px = _pick("mask-position-x", "-webkit-mask-position-x")
            py = _pick("mask-position-y", "-webkit-mask-position-y")
            if px == "U" or py == "U":
                return "U"
            if px is not None or py is not None:
                pos = (px if px is not None else "0%") + " " + (py if py is not None else "0%")
        size = _pick("mask-size", "-webkit-mask-size")
        rep = _pick("mask-repeat", "-webkit-mask-repeat")
        org = _pick("mask-origin", "-webkit-mask-origin")
        clp = _pick("mask-clip", "-webkit-mask-clip")
        if pos == "U" or size == "U" or rep == "U" or org == "U" or clp == "U":
            return "U"
        pos_toks = _split_top_ws(pos) if pos is not None else None
        size_toks = _split_top_ws(size) if size is not None else None
        return _mask_layer_rects(layer, pos_toks, size_toks,
                                 rep.lower() if rep else None,
                                 org.lower() if org else None,
                                 clp.lower() if clp else None)
    def _mask_hides(v):
        # A single already-resolved mask-image value (a single layer,
        # alpha mode): True when it is fully transparent, and also
        # when it cannot be judged (fail-closed). Kept for callers
        # that pass one value; _test_winning uses _mask_stack_hides
        # for the full stack.
        if v is None:
            return False
        v = _clean_val(v)
        if _has_math(v):
            return True
        return _mask_layer_value(v, "alpha") in ("T", "U")
    def _overflow_axes(win, custom):
        # (x, y) winning overflow values, or (None, None). An
        # unresolvable var() or math function is fail-closed as
        # clipping ("hidden").
        ox = oy = None
        if "overflow" in win:
            resolved, ok = _resolve_value(win["overflow"], custom)
            if not ok:
                return ("hidden", "hidden")
            v = _clean_val(resolved)
            if _has_math(v):
                return ("hidden", "hidden")
            vals = v.split()
            if vals:
                ox = vals[0]
                oy = vals[1] if len(vals) > 1 else vals[0]
        for axis, prop in (("x", "overflow-x"), ("y", "overflow-y")):
            if prop in win:
                resolved, ok = _resolve_value(win[prop], custom)
                if not ok:
                    if axis == "x":
                        ox = "hidden"
                    else:
                        oy = "hidden"
                    continue
                v = _clean_val(resolved)
                if _has_math(v):
                    val = "hidden"
                else:
                    vals = v.split()
                    val = vals[0] if vals else None
                if axis == "x":
                    ox = val
                else:
                    oy = val
        return (ox, oy)
    _FONT_SIZE_KEYWORDS = {"xx-small": 9.0, "x-small": 10.0, "small": 13.0,
                           "medium": 16.0, "large": 18.0, "x-large": 24.0,
                           "xx-large": 32.0, "xxx-large": 48.0}
    _FONT_SYSTEM_KEYWORDS = frozenset(("caption", "icon", "menu", "message-box",
                                       "small-caption", "status-bar"))
    _FONT_STRETCH_KEYWORDS = frozenset(("condensed", "semi-condensed",
                                        "extra-condensed", "ultra-condensed",
                                        "expanded", "semi-expanded",
                                        "extra-expanded", "ultra-expanded",
                                        "normal"))
    def _resolve_font_size(raw, custom, parent_fs):
        # Effective font-size in px for a font-size value, or
        # parent_fs when the value cannot be resolved (an invalid
        # declaration is ignored in CSS, so the inherited size
        # applies). Keywords use the standard scale; em is relative
        # to the parent size, rem to the 16px root, % to the parent.
        resolved, ok = _resolve_value(raw, custom)
        if not ok:
            return parent_fs
        v = _clean_val(resolved)
        if _has_math(v):
            return parent_fs
        if v in _FONT_SIZE_KEYWORDS:
            return _FONT_SIZE_KEYWORDS[v]
        if v == "smaller":
            return parent_fs * 0.8
        if v == "larger":
            return parent_fs * 1.2
        lv = _len_value(v)
        if lv is None:
            return parent_fs
        num, unit = lv
        if unit in ("", "px"):
            return num
        if unit == "em":
            return num * parent_fs
        if unit == "rem":
            return num * 16.0
        if unit == "%":
            return num / 100.0 * parent_fs
        return parent_fs
    def _font_shorthand_parts(val):
        # Parse a `font` shorthand value into its components, or
        # None when it cannot be parsed. Returns {"size": raw size
        # token, "line_height": raw line-height token or None,
        # "family": raw family list, "style": ..., "variant": ...,
        # "weight": ..., "stretch": ...}. The size is the first
        # size-like token (a length/percentage or a size keyword),
        # optionally followed by /line-height; everything before it
        # must be style/variant/weight/stretch keywords, and
        # everything after it is the family list (which must be
        # non-empty — a shorthand without a family is invalid).
        # System font keywords (caption, icon, ...) expand to a
        # system font. A value containing var() or math cannot be
        # parsed here and returns None.
        if val is None:
            return None
        v = re.sub(r"\s*!important\s*$", "", val.strip().lower())
        if not v:
            return None
        if "var(" in v or _has_math(v):
            return None
        if v in _FONT_SYSTEM_KEYWORDS:
            return {"size": "medium", "line_height": None,
                    "family": "system-ui", "style": "normal",
                    "variant": "normal", "weight": "normal",
                    "stretch": "normal"}
        m = re.search(r"(?<![\w-])(?:[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?(?:px|em|rem|%|pt|pc|in|cm|mm|q|ex|ch|vw|vh|vmin|vmax)|xx-small|x-small|small|medium|large|x-large|xx-large|xxx-large)", v)
        if not m:
            return None
        size = m.group(0)
        before = v[:m.start()].strip()
        style = variant = weight = stretch = "normal"
        for tok in before.split():
            if tok in ("italic", "oblique"):
                style = tok
            elif tok == "small-caps":
                variant = tok
            elif tok in ("bold", "bolder", "lighter") or re.fullmatch(r"[1-9]00", tok):
                weight = tok
            elif tok in _FONT_STRETCH_KEYWORDS:
                stretch = tok
            elif tok == "normal":
                continue
            else:
                return None
        rest = v[m.end():].strip()
        line_height = None
        if rest.startswith("/"):
            rest = rest[1:].strip()
            lm = re.match(r"([^\s,]+)", rest)
            if not lm:
                return None
            line_height = lm.group(1)
            rest = rest[lm.end():].strip()
        if not rest:
            return None
        return {"size": size, "line_height": line_height,
                "family": rest, "style": style, "variant": variant,
                "weight": weight, "stretch": stretch}
    def _expand_font_decl(prop, val):
        # Expand a `font` shorthand into its longhands at
        # win-building time (FIX-R15, same pattern as the mask
        # shorthand): font-style, font-variant, font-weight,
        # font-stretch, font-size, line-height, font-family. A
        # shorthand that cannot be parsed passes through unchanged
        # (lenient: font shorthands vary widely, and an unparsed
        # shorthand must not hide the element — the component
        # readers below parse it leniently instead).
        if prop != "font":
            return [(prop, val)]
        parts = _font_shorthand_parts(val)
        if parts is None:
            return [(prop, val)]
        return [("font-style", parts["style"]),
                ("font-variant", parts["variant"]),
                ("font-weight", parts["weight"]),
                ("font-stretch", parts["stretch"]),
                ("font-size", parts["size"]),
                ("line-height", parts["line_height"] if parts["line_height"] is not None else "normal"),
                ("font-family", parts["family"])]
    def _expand_shorthand_decl(prop, val):
        # Expand one declaration pair for win-building (FIX-R15):
        # `mask` / `-webkit-mask` and `font` shorthands become
        # their longhands, so shorthand and longhand compete per
        # property under the real declaration order. Returns a list
        # of (prop, val) pairs, or None when a mask shorthand
        # cannot be parsed (fail-closed). An unparseable `font`
        # shorthand passes through unchanged (see
        # _expand_font_decl).
        if prop in ("mask", "-webkit-mask"):
            return _expand_mask_decl(prop, val)
        if prop == "font":
            return _expand_font_decl(prop, val)
        return [(prop, val)]
    def _win_font_size(win, custom, parent_fs):
        # Effective font-size in px from a {prop: raw value} win
        # map: the winning font-size, else the size inside a
        # winning `font` shorthand, else the inherited size.
        if "font-size" in win:
            return _resolve_font_size(win["font-size"], custom, parent_fs)
        if "font" in win:
            parts = _font_shorthand_parts(win["font"])
            if parts is not None:
                return _resolve_font_size(parts["size"], custom, parent_fs)
        return parent_fs
    def _win_line_height_raw(win, parent_lh_raw):
        # The raw winning line-height value for a {prop: raw value}
        # win map, or parent_lh_raw when the element sets none
        # (line-height inherits), or None for the normal default.
        # "inherit" resolves to the parent's; "initial"/"unset"
        # resolve to normal (None). A winning `font` shorthand
        # contributes its /line-height, or normal when it sets
        # none (the shorthand resets line-height).
        if "line-height" in win:
            raw = win["line-height"].strip().lower()
            if raw == "inherit":
                return parent_lh_raw
            if raw in ("initial", "unset"):
                return None
            return win["line-height"]
        if "font" in win:
            parts = _font_shorthand_parts(win["font"])
            if parts is not None:
                return parts["line_height"]
        return parent_lh_raw
    def _resolve_line_height(raw, custom, fs):
        # Resolve a line-height value to px, or None when it cannot
        # be resolved. "normal" (and a missing value, passed as
        # None) is 1.5 x the font size — a generous upper bound for
        # real fonts (typical normal is 1.0-1.4 x), used only for
        # the hide decision's lower bound on the first baseline.
        # A bare number multiplies the font size; a length is
        # resolved against it. An unresolvable var(), a math
        # function or an unknown keyword returns None.
        if raw is None:
            return 1.5 * fs
        resolved, ok = _resolve_value(raw, custom)
        if not ok:
            return None
        v = _clean_val(resolved)
        if _has_math(v):
            return None
        if v == "normal":
            return 1.5 * fs
        lv = _len_value(v)
        if lv is None:
            return None
        num, unit = lv
        if unit == "":
            return num * fs
        if unit == "px":
            return num
        if unit == "em":
            return num * fs
        if unit == "rem":
            return num * 16.0
        if unit == "%":
            return num / 100.0 * fs
        return None
    def _line_height_clip_hides(lh_px, clip_h):
        # True when a first line is certainly clipped away: its
        # baseline sits at least line-height/2 below the top of its
        # line box (baseline = (line-height - font-size)/2 + ascent,
        # and ascent >= font-size/2 for real fonts), so a
        # line-height more than twice the clipping height puts the
        # first line's baseline — and with it the glyphs — below
        # the container. An unresolvable line-height (lh_px None)
        # with a clip height fails closed. No clip height means no
        # clipping, so the line is visible.
        if clip_h is None:
            return False
        if lh_px is None:
            return True
        return lh_px / 2.0 > clip_h
    def _line_height_marker_clip_hides(lh_px, fs_px, clip_h):
        # True when the first line's marker is certainly not fully
        # readable under a vertical clip: the glyph band (the em box)
        # of the first line runs from half-leading to half-leading
        # plus the font size, i.e. its bottom is (lh_px + fs_px) / 2
        # below the top of the line box, so a clip below that cuts
        # the marker's glyphs. (FIX-R17: the _line_height_clip_hides
        # rule only hid when the baseline was below the clip; a clip
        # between lh/2 and (lh+fs)/2 still cuts the marker. The bound
        # assumes the ascent is at most one em, which holds for real
        # fonts; it may hide a marker whose cap glyphs are in fact
        # fully visible when the clip falls between the baseline and
        # the em-box bottom — a disclosed conservative over-hide.)
        # An unresolvable line-height or font size with a clip height
        # fails closed. No clip height means no clipping.
        if clip_h is None:
            return False
        if lh_px is None or fs_px is None:
            return True
        return (lh_px + fs_px) / 2.0 > clip_h

    def _marker_span_bounds(ta, ti, off_lo, off_hi, mlen, fs_px, win_w, l_min, l_max):
        # The (maximum start, minimum end) of the formal finding
        # marker's span in window coordinates, over every character
        # width (0.2em-1.0em) and line width (_l_min-_l_max) the
        # validator cannot pin down. The marker starts after off
        # prefix characters and is mlen characters long. For a
        # left-aligned line it starts at ti + off*w and ends at
        # ti + (off+mlen)*w; for a right-aligned line it is shifted
        # by win_w - L, for a centred line by (win_w - L)/2. The
        # start bound uses the largest offset (the latest start is
        # the one certainly left of the window) and the end bound
        # the smallest offset (the earliest end is the one certainly
        # right of it). An unknown alignment takes the most
        # favourable bound over all three alignments (the marker is
        # certainly unreadable only when it is unreadable under
        # every alignment). (FIX-R17.)
        cw_min = 0.2 * fs_px
        cw_max = 1.0 * fs_px
        if ta == "left":
            return (ti + off_hi * cw_max, ti + (off_lo + mlen) * cw_min)
        if ta == "right":
            return (win_w - l_min + off_hi * cw_max + ti,
                    win_w - l_max + (off_lo + mlen) * cw_min + ti)
        if ta == "center":
            return ((win_w - l_min) / 2.0 + off_hi * cw_max + ti,
                    (win_w - l_max) / 2.0 + (off_lo + mlen) * cw_min + ti)
        starts = (ti + off_hi * cw_max,
                  win_w - l_min + off_hi * cw_max + ti,
                  (win_w - l_min) / 2.0 + off_hi * cw_max + ti)
        ends = (ti + (off_lo + mlen) * cw_min,
                win_w - l_max + (off_lo + mlen) * cw_min + ti,
                (win_w - l_max) / 2.0 + (off_lo + mlen) * cw_min + ti)
        return (max(starts), min(ends))
    def _resolve_dim_cb(raw, custom, fs, cb):
        # `raw` (a number, a length string, or a percentage) into
        # (value, unknown): `value` is the dimension in px, or
        # None when it is not a definite length (auto, or a
        # percentage of an indefinite containing block); `unknown`
        # is True when the dimension is definite but cannot be
        # determined, so a clip that depends on it must fail
        # closed. `cb` describes the containing block's
        # dimension for this axis: a number (definite), "auto"
        # (indefinite — a percentage of it behaves as auto, so
        # the dimension is not a constraint), or "unknown" (the
        # block is definite but its size cannot be determined,
        # e.g. it depends on the viewport or on an unresolvable
        # value). A percentage of zero is zero whatever the
        # containing block is. A percentage of an unknown block
        # is unknown (never silently treated as a number, and
        # never silently treated as "no constraint" — the old
        # _resolve_dim returned None for every percentage, so a
        # height:100% clip ancestor looked unconstrained; that
        # is the R16 percentage-height gap, fixed here). em is
        # relative to the element's font size; rem to the 16px
        # root. An unresolvable var() or an unevaluated math
        # function is unknown (it might be 0).
        if raw is None:
            return (None, False)
        if isinstance(raw, (int, float)):
            return (float(raw), False)
        resolved, ok = _resolve_value(raw, custom)
        if not ok:
            return (None, True)
        v = _clean_val(resolved)
        if _has_math(v):
            return (None, True)
        lv = _len_value(v)
        if lv is None:
            if v in ("auto", "none", "min-content", "max-content"):
                return (None, False)
            return (None, True)
        num, unit = lv
        if unit in ("", "px"):
            return (num, False)
        if unit == "em":
            return (num * fs, False)
        if unit == "rem":
            return (num * 16.0, False)
        if unit == "%":
            if num == 0.0:
                return (0.0, False)
            if isinstance(cb, (int, float)):
                return (num / 100.0 * float(cb), False)
            if cb == "auto":
                return (None, False)
            return (None, True)
        return (None, True)
    def _resolve_dim(raw, custom, fs):
        # The dimension in px, or None when it is not a definite
        # length (auto, a percentage — the containing block is
        # not known here — or an unresolvable value). Callers
        # that need the percentage against a real containing
        # block use _resolve_dim_cb.
        return _resolve_dim_cb(raw, custom, fs, "auto")[0]
    def _test_winning(win, custom, cb_w="auto", cb_h="auto"):
        # win: {property: winning raw value}. True when the winning
        # declarations hide the element. Mask declarations are decided
        # as a stack (_mask_stack_hides); colour contrast against the
        # background is decided in _frame_hides, which sees the
        # inherited colour. `cb_w`/`cb_h` describe the containing
        # block's width/height for this element (a number, "auto"
        # when indefinite, "unknown" when definite but
        # undeterminable) — they are what lets a percentage height
        # or width resolve against a real containing block (FIX-R16:
        # the old _dim returned the raw percentage number, e.g.
        # 100% -> 100.0, so a height:100% clip ancestor looked
        # 100px tall; and _resolve_dim returned None for every
        # percentage, so the same ancestor looked unconstrained).
        for prop, val in win.items():
            if _decl_hides(prop, val, custom):
                return True
        def _dim(prop, cb="auto"):
            # Winning dimension as (value, unknown): a number, or
            # (None, unknown) when it is not a definite length. A
            # percentage resolves against `cb` (see
            # _resolve_dim_cb); an unresolvable var() or an
            # unevaluated math function is (None, True) — it might
            # be 0, so a clip that depends on it fails closed
            # (the old _dim returned 0.0 for those, which hid the
            # element only when a clip axis applied; the unknown
            # flag below does the same, and additionally covers
            # percentages of an unknown containing block).
            if prop not in win:
                return (None, False)
            return _resolve_dim_cb(win[prop], custom, _win_font_size(win, custom, 16.0), cb)
        w, w_unk = _dim("width", cb_w)
        h, h_unk = _dim("height", cb_h)
        mw, mw_unk = _dim("max-width", cb_w)
        mh, mh_unk = _dim("max-height", cb_h)
        w0 = (w == 0.0) or (mw == 0.0)
        h0 = (h == 0.0) or (mh == 0.0)
        ox, oy = _overflow_axes(win, custom)
        clip_axes = ("hidden", "clip", "scroll", "auto")
        # Either dimension clipped to zero hides the element (FIX-R13:
        # the old test required the height to be zero, so
        # width:0;height:10px;overflow:hidden passed).
        if (w0 and ox in clip_axes) or (h0 and oy in clip_axes):
            return True
        # FIX-R16: a clip whose dimension is present but cannot be
        # determined fails closed — the box might be clipped to
        # nothing (a percentage of an unknown containing block, an
        # unresolvable var()/math, an unparsable length). This is
        # the conservative principle applied to clip dimensions:
        # an unknown window is treated as hiding, never as "no
        # constraint". (A percentage of an indefinite containing
        # block is (None, False), not unknown: it behaves as auto,
        # so there is no clip.)
        if ox in clip_axes and (w_unk or mw_unk):
            return True
        if oy in clip_axes and (h_unk or mh_unk):
            return True
        # FIX-R15: line-height x fixed height x overflow. The
        # element's own line-height (or normal) against its own
        # clipping height: a first line whose baseline is below
        # the container is clipped away. An unresolvable
        # line-height with a clip height fails closed. (An
        # inherited line-height against an ancestor's clip is
        # decided in _frame_hides, which sees the stack.)
        if oy in clip_axes:
            clip_h = None
            for d in (h, mh):
                if d is not None:
                    clip_h = d if clip_h is None else min(clip_h, d)
            if clip_h is not None:
                fs = _win_font_size(win, custom, 16.0)
                lh_raw = _win_line_height_raw(win, None)
                if _line_height_clip_hides(_resolve_line_height(lh_raw, custom, fs), clip_h):
                    return True
                if _line_height_marker_clip_hides(_resolve_line_height(lh_raw, custom, fs), fs, clip_h):
                    return True
        pos = win.get("position")
        if pos is not None:
            resolved, ok = _resolve_value(pos, custom)
            if not ok:
                return True
            pv = _clean_val(resolved)
            if _has_math(pv):
                return True
            if pv in ("absolute", "fixed", "relative"):
                for off in ("left", "top", "right", "bottom"):
                    if off in win:
                        resolved, ok = _resolve_value(win[off], custom)
                        if not ok:
                            return True
                        ov = _clean_val(resolved)
                        if _has_math(ov):
                            return True
                        if _offscreen_len(ov):
                            return True
                if "inset" in win:
                    resolved, ok = _resolve_value(win["inset"], custom)
                    if not ok:
                        return True
                    iv = _clean_val(resolved)
                    if _has_math(iv):
                        return True
                    parts = iv.split()
                    if not parts or len(parts) > 4:
                        return True
                    if any(_offscreen_len(p) for p in parts):
                        return True
                for prop in ("inset-block", "inset-inline",
                             "inset-block-start", "inset-block-end",
                             "inset-inline-start", "inset-inline-end"):
                    if prop in win:
                        resolved, ok = _resolve_value(win[prop], custom)
                        if not ok:
                            return True
                        iv = _clean_val(resolved)
                        if _has_math(iv):
                            return True
                        if any(_offscreen_len(p) for p in iv.split()):
                            return True
        if _mask_stack_hides(win, custom):
            return True
        bv = win.get("backface-visibility")
        if bv is not None:
            resolved, ok = _resolve_value(bv, custom)
            if not ok:
                return True
            v = _clean_val(resolved)
            if _has_math(v):
                return True
            if v == "hidden":
                tv = win.get("transform")
                if tv is not None:
                    resolved, ok = _resolve_value(tv, custom)
                    if not ok:
                        return True
                    if _flip_180(_clean_val(resolved)):
                        return True
        return False
    def _decls_hide(text, custom=None):
        # True when a declaration block hides the element it applies
        # to. Within one block the winning declaration of a property
        # is !important first, then the last in the block (FIX-R12).
        # Custom properties defined in the block are resolved with
        # the same rule; the caller's `custom` map supplies the
        # inherited definitions (an applicable declaration on the
        # element itself always beats an inherited value).
        custom = dict(custom or {})
        win = {}
        for j, (prop, val) in enumerate(_decl_pairs(text)):
            if prop in _HIDE_PROPS:
                key = (_is_important(val), j)
                expanded = _expand_shorthand_decl(prop, val)
                if expanded is None:
                    return True
                for p2, v2 in expanded:
                    if p2 not in win or key >= win[p2][0]:
                        win[p2] = (key, v2)
        for nm, (cval, _imp) in _custom_defs(text).items():
            custom[nm] = cval
        return _test_winning({p: v[1] for p, v in win.items()}, custom)
    def _style_hidden(value, custom=None):
        if not value:
            return False
        return _decls_hide(value, custom)
    def _parse_html_tag(s, j):
        # j points at '<'. Strict HTML5 tag syntax: '<' or '</' must
        # be followed IMMEDIATELY by an ASCII letter — no whitespace
        # (so '</ div>', '< div>' and '< /div>' are NOT tags; per
        # HTML5 '</' + non-letter is a bogus comment and '<' + space
        # is literal text). A '/' that is not immediately followed
        # by '>' is ignored (unexpected-solidus, per HTML5) and
        # parsing continues. Returns (end, name, closing, attrs,
        # selfclose) or None when s[j:] is not a well-formed tag.
        # Attribute values are HTML-entity-decoded exactly once
        # (html.unescape), mirroring browser attribute parsing:
        # 'display&#58;none' decodes to 'display:none', while
        # double-encoded '&amp;#58;' stays the literal '&#58;'.
        k = j + 1
        n = len(s)
        closing = False
        if k < n and s[k] == "/":
            closing = True
            k += 1
        if k >= n or not (("A" <= s[k] <= "Z") or ("a" <= s[k] <= "z")):
            return None
        m = re.match(r"[A-Za-z][A-Za-z0-9-]*", s[k:])
        name = m.group(0).lower()
        k += m.end()
        attrs = {}
        while k < n:
            while k < n and s[k] in " \t\n\r\f":
                k += 1
            if k >= n:
                return None
            if s[k] == ">":
                return (k + 1, name, closing, attrs, False)
            if s[k] == "/":
                if k + 1 < n and s[k + 1] == ">":
                    return (k + 2, name, closing, attrs, True)
                k += 1
                continue
            m = re.match(r"[-A-Za-z_:][A-Za-z0-9_.:-]*", s[k:])
            if not m:
                return None
            aname = m.group(0).lower()
            k += m.end()
            while k < n and s[k] in " \t\n\r\f":
                k += 1
            if k < n and s[k] == "=":
                k += 1
                while k < n and s[k] in " \t\n\r\f":
                    k += 1
                if k < n and s[k] in "\"'":
                    q = s[k]
                    e = s.find(q, k + 1)
                    if e < 0:
                        return None
                    raw = s[k + 1:e]
                    k = e + 1
                else:
                    e = k
                    while e < n and s[e] not in " \t\n\r\f>":
                        e += 1
                    raw = s[k:e]
                    k = e
                if aname not in attrs:
                    attrs[aname] = html.unescape(raw)
            else:
                if aname not in attrs:
                    attrs[aname] = None
        return None
    def _tag_like(s, j):
        # True when s[j] == '<' and the next character starts a tag
        # attempt (an ASCII letter, or '/' followed by a letter).
        # Used to tell "not a tag" (a literal '<') from "malformed
        # tag" (something that looks like a tag but fails to parse).
        if j + 1 >= len(s):
            return False
        c = s[j + 1]
        if ("A" <= c <= "Z") or ("a" <= c <= "z"):
            return True
        if c == "/" and j + 2 < len(s):
            d = s[j + 2]
            return ("A" <= d <= "Z") or ("a" <= d <= "z")
        return False
    def _find_raw_close(s, i, name):
        # Find the first well-formed '</name ...>' at or after i
        # (raw-text elements end at the first appropriate end tag,
        # even one inside a quoted string). Returns (start, end)
        # with end just past '>', or None when there is none.
        j = i
        n = len(s)
        while j < n:
            k = s.find("</", j)
            if k < 0:
                return None
            tag = _parse_html_tag(s, k)
            if tag is not None and tag[2] and tag[1] == name:
                return (k, tag[0])
            j = k + 2
        return None
    def _css_rules(text):
        # Split a stylesheet (comments already stripped) into
        # top-level items, honouring quoted strings. A ';' before
        # the next '{' terminates a statement (@import, @charset,
        # @layer, ...): the statement is recorded as ("stmt", text)
        # and an @import is recorded as import_seen. A ';' inside a
        # qualified-rule prelude is part of the (invalid) prelude —
        # e.g. the ';' of an HTML entity such as '.ste&#97;lth' —
        # and the selector then fails to parse (fail-closed) instead
        # of being split into a bogus rule. Returns (items, bad,
        # import_seen): items are ("rule", selector, body) or
        # ("stmt", text); bad=True when braces are unbalanced
        # (unparseable stylesheet). A trailing fragment that is
        # neither a rule nor a statement is dropped.
        items = []
        import_seen = False
        i = 0
        n = len(text)
        while i < n:
            while i < n and text[i] in " \t\n\r\f;":
                i += 1
            if i >= n:
                break
            # Scan for the next top-level '{' (quotes honoured). A ';'
            # only terminates a statement when the text starts with '@'
            # (@import, @charset, @layer, ...). In a qualified-rule
            # prelude a ';' is part of the (invalid) prelude.
            j = i
            q = None
            brace = -1
            semi = -1
            is_at = text.startswith("@", i)
            while j < n:
                ch = text[j]
                if q is not None:
                    if ch == "\\":
                        j += 2
                        continue
                    if ch == q:
                        q = None
                elif ch in "\"'":
                    q = ch
                elif ch == "{":
                    brace = j
                    break
                elif ch == ";" and is_at:
                    semi = j
                    break
                j += 1
            if brace < 0 and semi < 0:
                break
            if semi >= 0:
                stmt = text[i:semi].strip()
                if stmt.lower().startswith("@import"):
                    import_seen = True
                if stmt:
                    items.append(("stmt", stmt))
                i = semi + 1
                continue
            sel = text[i:brace].strip()
            depth = 1
            k = brace + 1
            q = None
            while k < n and depth > 0:
                ch = text[k]
                if q is not None:
                    if ch == "\\":
                        k += 2
                        continue
                    if ch == q:
                        q = None
                elif ch in "\"'":
                    q = ch
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                k += 1
            if depth != 0:
                return items, True, import_seen
            items.append(("rule", sel, text[brace + 1:k - 1]))
            i = k
        return items, False, import_seen
    def _split_top_commas(s):
        # Split on commas that are not inside (), [] or quotes.
        parts = []
        depth_paren = 0
        depth_brack = 0
        q = None
        start = 0
        i = 0
        n = len(s)
        while i < n:
            ch = s[i]
            if q is not None:
                if ch == "\\":
                    i += 2
                    continue
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
            elif ch == "(":
                depth_paren += 1
            elif ch == ")":
                depth_paren = max(0, depth_paren - 1)
            elif ch == "[":
                depth_brack += 1
            elif ch == "]":
                depth_brack = max(0, depth_brack - 1)
            elif ch == "," and depth_paren == 0 and depth_brack == 0:
                parts.append(s[start:i])
                start = i + 1
            i += 1
        parts.append(s[start:])
        return parts
    def _split_selector(s):
        # Split a single selector into compounds on combinators
        # (whitespace runs, >, +, ~), respecting (), [] and quotes.
        # Every combinator is treated as descendant (see header):
        # an over-approximation that can only hide more.
        compounds = []
        depth_paren = 0
        depth_brack = 0
        q = None
        start = 0
        i = 0
        n = len(s)
        while i < n:
            ch = s[i]
            if q is not None:
                if ch == "\\":
                    i += 2
                    continue
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
            elif ch == "(":
                depth_paren += 1
            elif ch == ")":
                depth_paren = max(0, depth_paren - 1)
            elif ch == "[":
                depth_brack += 1
            elif ch == "]":
                depth_brack = max(0, depth_brack - 1)
            elif depth_paren == 0 and depth_brack == 0 and ch in " \t\n\r\f>+~":
                if start < i:
                    compounds.append(s[start:i])
                while i < n and s[i] in " \t\n\r\f>+~":
                    i += 1
                start = i
                continue
            i += 1
        if start < n:
            compounds.append(s[start:])
        return compounds
    def _skip_parens(tok, pos):
        # pos points at '('. Returns the index just past the
        # matching ')' (or len(tok) when unbalanced).
        depth = 0
        q = None
        i = pos
        n = len(tok)
        while i < n:
            ch = tok[i]
            if q is not None:
                if ch == "\\":
                    i += 2
                    continue
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return i + 1
            i += 1
        return n
    def _parse_compound(tok):
        # Parse one compound selector into (tag, ids, classes, attrs,
        # pseudo) or None when it cannot be parsed. "PSEUDO" is
        # returned when the compound targets a pseudo-element
        # (::before etc.): such a rule hides the pseudo-element,
        # not the element itself. Pseudo-classes (:hover, :not(), ...)
        # are dropped for matching: the rule is then applied always,
        # which can only hide more (fail-closed). They still count
        # for specificity, because specificity decides which
        # declaration wins: :not()/:is()/:has() contribute the
        # maximum specificity of their selector argument, :where()
        # contributes nothing, any other pseudo-class counts as one
        # class-level selector. Unsupported attribute operators
        # (|=, ^=, $=, *=) are dropped (see header). An attribute
        # selector with ']' inside a quoted value cannot be parsed
        # and returns None (fail-closed, see FIX_R10.md).
        tok = _css_unescape(tok.strip())
        if not tok:
            return None
        tag = None
        ids = set()
        classes = set()
        attrs = []
        pseudo = (0, 0, 0)
        pos = 0
        m = re.match(r"(\*|[A-Za-z_][A-Za-z0-9_-]*|-[A-Za-z_][A-Za-z0-9_-]*)", tok)
        if m:
            tag = m.group(1).lower()
            if tag == "*":
                tag = None
            pos = m.end()
        while pos < len(tok):
            ch = tok[pos]
            if ch == ".":
                m = re.match(r"\.(-?[A-Za-z_][A-Za-z0-9_-]*)", tok[pos:])
                if not m:
                    return None
                classes.add(m.group(1))
                pos += m.end()
            elif ch == "#":
                m = re.match(r"#(-?[A-Za-z_][A-Za-z0-9_-]*)", tok[pos:])
                if not m:
                    return None
                ids.add(m.group(1))
                pos += m.end()
            elif ch == "[":
                e = tok.find("]", pos)
                if e < 0:
                    return None
                inner = tok[pos + 1:e]
                m = re.match(r"\s*([A-Za-z_][A-Za-z0-9_-]*)\s*(?:([~|^$*]?=)\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\]]+))\s*)?$", inner)
                if not m:
                    return None
                aname = m.group(1).lower()
                op = m.group(2)
                val = m.group(3) if m.group(3) is not None else (m.group(4) if m.group(4) is not None else m.group(5))
                if op is None:
                    attrs.append((aname, None, None))
                elif op in ("=", "~="):
                    attrs.append((aname, op, val if val is not None else ""))
                # other operators: dropped (fail-closed, see header)
                pos = e + 1
            elif ch == ":":
                if tok.startswith("::", pos):
                    return "PSEUDO"
                m = re.match(r":([A-Za-z-][A-Za-z0-9-]*)", tok[pos:])
                if not m:
                    return None
                name = m.group(1).lower()
                pos += m.end()
                if name in ("not", "is", "has"):
                    if pos >= len(tok) or tok[pos] != "(":
                        return None
                    j = _skip_parens(tok, pos)
                    if tok[j - 1] != ")":
                        return None
                    inner = tok[pos + 1:j - 1]
                    best = None
                    for part in _split_top_commas(inner):
                        sub = _parse_selector_chain(part.strip())
                        if sub is None or sub == "PSEUDO":
                            return None
                        sp = _specificity(sub)
                        if best is None or sp > best:
                            best = sp
                    if best is None:
                        return None
                    pseudo = (pseudo[0] + best[0], pseudo[1] + best[1], pseudo[2] + best[2])
                    pos = j
                elif name == "where":
                    if pos < len(tok) and tok[pos] == "(":
                        j = _skip_parens(tok, pos)
                        if tok[j - 1] != ")":
                            return None
                        pos = j
                else:
                    pseudo = (pseudo[0], pseudo[1] + 1, pseudo[2])
                    if pos < len(tok) and tok[pos] == "(":
                        j = _skip_parens(tok, pos)
                        if tok[j - 1] != ")":
                            return None
                        pos = j
            else:
                return None
        return (tag, frozenset(ids), frozenset(classes), tuple(attrs), pseudo)
    def _parse_selector_chain(s):
        # Returns a list of compounds (left = ancestor) or None
        # when the selector cannot be parsed, or "PSEUDO" when it
        # targets a pseudo-element only.
        chain = []
        for tok in _split_selector(s):
            comp = _parse_compound(tok)
            if comp is None:
                return None
            if comp == "PSEUDO":
                return "PSEUDO"
            chain.append(comp)
        if not chain:
            return None
        return chain
    def _compound_matches(comp, frame):
        tag, ids, classes, attrs, _pseudo = comp
        if tag is not None and frame["name"] != tag:
            return False
        if ids and frame["id"] not in ids:
            return False
        if classes and not classes <= frame["classes"]:
            return False
        for aname, op, val in attrs:
            if aname not in frame["attrs"]:
                return False
            if op is None:
                continue
            actual = frame["attrs"][aname]
            if actual is None:
                return False
            if op == "=" and actual != val:
                return False
            if op == "~=" and val not in actual.split():
                return False
        return True
    def _chain_matches(chain, stack, frame):
        if not _compound_matches(chain[-1], frame):
            return False
        pos = len(stack)
        for comp in reversed(chain[:-1]):
            found = False
            while pos > 0:
                pos -= 1
                if _compound_matches(comp, stack[pos]):
                    found = True
                    break
            if not found:
                return False
        return True
    def _split_rule_body(body):
        # Split a rule body into (declarations, nested_rules, bad).
        # Declarations are the top-level 'prop: value;' segments; a
        # '{' at depth 0 starts a nested rule whose selector is the
        # text since the last ';'. bad=True when a brace is unbalanced.
        decl_parts = []
        nested = []
        bad = False
        i = 0
        n = len(body)
        seg_start = 0
        while i < n:
            ch = body[i]
            if ch in "\"'":
                q = ch
                i += 1
                while i < n:
                    if body[i] == "\\":
                        i += 2
                        continue
                    if body[i] == q:
                        i += 1
                        break
                    i += 1
                continue
            if ch == "{":
                seg = body[seg_start:i]
                semi = seg.rfind(";")
                if semi >= 0:
                    decl_parts.append(seg[:semi + 1])
                    sel = seg[semi + 1:].strip()
                else:
                    sel = seg.strip()
                depth = 1
                j = i + 1
                q = None
                while j < n and depth > 0:
                    c = body[j]
                    if q is not None:
                        if c == "\\":
                            j += 2
                            continue
                        if c == q:
                            q = None
                    elif c in "\"'":
                        q = c
                    elif c == "{":
                        depth += 1
                    elif c == "}":
                        depth -= 1
                    j += 1
                if depth != 0:
                    bad = True
                    break
                nested.append((sel, body[i + 1:j - 1]))
                i = j
                seg_start = i
                continue
            i += 1
        decl_parts.append(body[seg_start:])
        return "".join(decl_parts), nested, bad
    def _combine_selector(parent_sel, sel):
        # Combine a parent selector with a nested selector (CSS
        # nesting). '&' stands for the parent; without '&' the nested
        # selector is a descendant of the parent. Returns None when
        # '&' has no parent to stand for.
        if "&" in sel:
            if not parent_sel:
                return None
            parts = []
            for p in _split_top_commas(parent_sel):
                parts.append(sel.replace("&", p.strip()))
            return ", ".join(parts)
        if not parent_sel:
            return sel
        parts = []
        for p in _split_top_commas(parent_sel):
            parts.append(p.strip() + " " + sel.strip())
        return ", ".join(parts)
    def _specificity(chain):
        # (ids, classes+attrs+pseudo-classes, tags) for a selector chain.
        ids = 0
        cls = 0
        tags = 0
        for tag, cids, cclasses, cattrs, pseudo in chain:
            if tag is not None:
                tags += 1
            ids += len(cids)
            cls += len(cclasses) + len(cattrs)
            ids += pseudo[0]
            cls += pseudo[1]
            tags += pseudo[2]
        return (ids, cls, tags)
    def _is_doc_root_chain(chain):
        # A bare 'html' or 'body' type selector: a rule for the
        # document root, which hides (or defines custom properties
        # for) the whole document. The review text is rendered as
        # the body of a document, so such a rule applies even when
        # the text has no literal <html> or <body> element.
        return (len(chain) == 1 and chain[0][0] in ("html", "body")
                and not chain[0][1] and not chain[0][2] and not chain[0][3]
                and chain[0][4] == (0, 0, 0))
    def _layer_name_ok(nm):
        # A CSS cascade-layer name: dot-separated identifiers.
        return re.match(r"^[A-Za-z_][A-Za-z0-9_-]*(\.[A-Za-z_][A-Za-z0-9_-]*)*$", nm) is not None
    def _layer_register(layers, name):
        # Register a layer name (and its parents, first) in the
        # layer tree (FIX-R14). `layers` is {"ranks": {name: rank
        # tuple}, "kids": {parent_name: [child names in first
        # declaration order]}}; the rank of a layer is its path
        # of sibling indices from the top level, e.g. a=(0,),
        # b=(1,), a.inner=(0, 0). The rank tuple IS the cascade
        # order: lexicographic comparison is the tree's pre-order
        # (see _cascade_key), so a sub-layer sorts after its
        # parent and before the parent's following siblings.
        # The old flat list (layers.index()) is gone: it compared
        # nested layers by global registration order, which put
        # a.inner above b.
        ranks = layers["ranks"]
        kids = layers["kids"]
        parts = name.split(".")
        for i in range(1, len(parts) + 1):
            parent = ".".join(parts[:i])
            if parent in ranks:
                continue
            pname = ".".join(parts[:i - 1]) if i > 1 else ""
            siblings = kids.setdefault(pname, [])
            ranks[parent] = (ranks[pname] + (len(siblings),)) if pname else (len(siblings),)
            siblings.append(parent)
    def _font_u16(b, o):
        return (b[o] << 8) | b[o + 1]
    def _font_s16(b, o):
        v = (b[o] << 8) | b[o + 1]
        return v - 65536 if v >= 32768 else v
    def _font_u32(b, o):
        return (b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]
    def _font_cmap(data, offset):
        # One cmap subtable at `offset` into the cmap table bytes:
        # {codepoint: glyph id}, or None when the format is not
        # supported. Format 12 (full Unicode) is preferred, then
        # 4 (BMP), then 6, then 0. A codepoint mapping to glyph 0
        # (.notdef) is omitted: the font does not have the glyph.
        fmt = _font_u16(data, offset)
        if fmt == 12:
            n = _font_u32(data, offset + 12)
            out = {}
            for i in range(n):
                start = _font_u32(data, offset + 16 + 12 * i)
                end = _font_u32(data, offset + 20 + 12 * i)
                gid = _font_u32(data, offset + 24 + 12 * i)
                for c in range(start, end + 1):
                    if gid != 0:
                        out[c] = gid
                    gid += 1
            return out
        if fmt == 4:
            seg_count = _font_u16(data, offset + 6) // 2
            end_base = offset + 14
            start_base = end_base + 2 * seg_count + 2
            delta_base = start_base + 2 * seg_count
            range_base = delta_base + 2 * seg_count
            out = {}
            for i in range(seg_count):
                start = _font_u16(data, start_base + 2 * i)
                end = _font_u16(data, end_base + 2 * i)
                delta = _font_s16(data, delta_base + 2 * i)
                ro = _font_u16(data, range_base + 2 * i)
                for c in range(start, end + 1):
                    if c == 0xFFFF:
                        continue
                    if ro == 0:
                        gid = (c + delta) % 65536
                    else:
                        addr = range_base + 2 * i + ro + 2 * (c - start)
                        if addr + 1 >= len(data):
                            continue
                        gid = _font_u16(data, addr)
                        if gid != 0:
                            gid = (gid + delta) % 65536
                    if gid != 0:
                        out[c] = gid
            return out
        if fmt == 6:
            first = _font_u16(data, offset + 6)
            count = _font_u16(data, offset + 8)
            out = {}
            for i in range(count):
                gid = _font_u16(data, offset + 10 + 2 * i)
                if gid != 0:
                    out[first + i] = gid
            return out
        if fmt == 0:
            if offset + 6 + 256 > len(data):
                return None
            out = {}
            for c in range(256):
                gid = data[offset + 6 + c]
                if gid != 0:
                    out[c] = gid
            return out
        return None
    def _font_s8(b, o):
        v = b[o]
        return v - 256 if v >= 128 else v
    def _poly_fill_area(contours, evenodd=False):
        # The exact filled area of straight-line polygons (a list
        # of polylines, each implicitly closed), by scanline
        # strips: between consecutive distinct vertex y's the set
        # of crossing edges is fixed, so the winding number is
        # piecewise constant in x and the filled length of the
        # strip is exact. Under the nonzero rule a point is
        # filled when its winding number is not zero; under the
        # evenodd rule when it is odd. Two identical contours in
        # opposite directions cancel (winding +1 and -1 sum to
        # zero; evenodd crossings come in pairs), a degenerate
        # outline (a point, a line) fills nothing, and disjoint
        # contours add. Horizontal edges never cross a scanline
        # (the strip mid-y is strictly between vertex y's, so no
        # vertex lies on it and no edge is double-counted).
        ys = sorted({y for c in contours for (x, y) in c})
        area = 0.0
        for y0, y1 in zip(ys, ys[1:]):
            if y1 <= y0:
                continue
            ym = (y0 + y1) / 2.0
            events = []
            for c in contours:
                m = len(c)
                for k in range(m):
                    (x1, yy1), (x2, yy2) = c[k], c[(k + 1) % m]
                    if yy1 == yy2:
                        continue
                    if (yy1 <= ym < yy2) or (yy2 <= ym < yy1):
                        xc = x1 + (ym - yy1) * (x2 - x1) / (yy2 - yy1)
                        events.append((xc, 1 if yy2 > yy1 else -1))
            if not events:
                continue
            events.sort()
            w = 0
            prev_x = None
            filled = 0.0
            for xc, d in events:
                if prev_x is not None:
                    inside = (w % 2 == 1) if evenodd else (w != 0)
                    if inside:
                        filled += xc - prev_x
                w += d
                prev_x = xc
            area += filled * (y1 - y0)
        return area
    def _contour_segments(pts):
        # One closed TrueType contour's points [(x, y, on_curve)]
        # into a list of segments (p0, ctrl, p1); ctrl is None for
        # a straight line. An off-curve point is the control of a
        # quadratic segment; two consecutive off-curve points
        # imply an on-curve point at their midpoint; a contour
        # that starts off-curve wraps around to the last on-curve
        # point (or, when no point is on-curve, the vertices are
        # the midpoints between consecutive off-curve points).
        n = len(pts)
        if n == 0:
            return []
        if n == 1:
            p = (pts[0][0], pts[0][1])
            return [(p, None, p)]
        on = [i for i, p in enumerate(pts) if p[2]]
        if not on:
            segs = []
            for i in range(n):
                x0, y0, _ = pts[i]
                x1, y1, _ = pts[(i + 1) % n]
                px, py, _ = pts[(i - 1) % n]
                segs.append((((px + x0) / 2.0, (py + y0) / 2.0),
                             (x0, y0),
                             ((x0 + x1) / 2.0, (y0 + y1) / 2.0)))
            return segs
        s0 = on[0]
        seq = pts[s0:] + pts[:s0]
        segs = []
        cur = (seq[0][0], seq[0][1])
        i = 1
        m = len(seq)
        while i < m:
            p = seq[i]
            if p[2]:
                segs.append((cur, None, (p[0], p[1])))
                cur = (p[0], p[1])
                i += 1
            else:
                nxt = seq[i + 1] if i + 1 < m else seq[0]
                if nxt[2]:
                    end = (nxt[0], nxt[1])
                    i += 2
                else:
                    end = ((p[0] + nxt[0]) / 2.0, (p[1] + nxt[1]) / 2.0)
                    i += 1
                segs.append((cur, (p[0], p[1]), end))
                cur = end
        if cur != (seq[0][0], seq[0][1]):
            segs.append((cur, None, (seq[0][0], seq[0][1])))
        return segs
    def _contour_polyline(pts, steps=8):
        # One closed contour's points into a polyline [(x, y), ...]
        # (closed implicitly), with quadratic segments subdivided
        # into straight pieces so the fill computation below sees
        # the actual curves, not just their control polygon.
        poly = []
        for p0, ctrl, p1 in _contour_segments(pts):
            if ctrl is None:
                if not poly:
                    poly.append(p0)
                poly.append(p1)
            else:
                if not poly:
                    poly.append(p0)
                for k in range(1, steps + 1):
                    t = k / steps
                    mt = 1.0 - t
                    poly.append((mt * mt * p0[0] + 2.0 * mt * t * ctrl[0] + t * t * p1[0],
                                 mt * mt * p0[1] + 2.0 * mt * t * ctrl[1] + t * t * p1[1]))
        return poly
    def _font_glyph_contours(glyf, loca, gid, num_glyphs, depth=0):
        # The glyph's outlines as a list of polylines (each a list
        # of (x, y)) in the glyph's own coordinate space, or None
        # when the outlines cannot be judged (malformed data, or a
        # composite whose components use point matching instead of
        # explicit offsets — the offset cannot be recovered here).
        # `depth` bounds composite recursion. A simple glyph's
        # contours are split by endPtsOfContours; a composite
        # glyph's components are transformed into this glyph's
        # space and judged as a union, so components can cancel
        # each other. A component collapsed by a degenerate
        # transform (determinant 0) contributes no outline.
        if depth > 8 or gid < 0 or gid >= num_glyphs:
            return None
        start = loca[gid]
        end = loca[gid + 1]
        if end <= start or start + 10 > end:
            return None
        n_contours = _font_s16(glyf, start)
        if n_contours == 0:
            return []
        if n_contours > 0:
            try:
                end_pts = [_font_u16(glyf, start + 10 + 2 * i) for i in range(n_contours)]
            except IndexError:
                return None
            n_points = end_pts[-1] + 1
            if n_points <= 0:
                return None
            p = start + 10 + 2 * n_contours
            if p + 2 > end:
                return None
            instr_len = _font_u16(glyf, p)
            p += 2 + instr_len
            if p > end:
                return None
            flags = []
            while len(flags) < n_points and p < end:
                f = glyf[p]
                p += 1
                flags.append(f)
                if f & 0x08:
                    if p >= end:
                        return None
                    rep = glyf[p]
                    p += 1
                    flags.extend([f] * rep)
            flags = flags[:n_points]
            if len(flags) < n_points:
                return None
            xs = []
            x = 0
            for f in flags:
                if f & 0x02:
                    if p >= end:
                        return None
                    dx = glyf[p]
                    p += 1
                    x += dx if (f & 0x10) else -dx
                elif f & 0x10:
                    pass
                else:
                    if p + 1 >= end:
                        return None
                    x += _font_s16(glyf, p)
                    p += 2
                xs.append(x)
            ys = []
            y = 0
            for f in flags:
                if f & 0x04:
                    if p >= end:
                        return None
                    dy = glyf[p]
                    p += 1
                    y += dy if (f & 0x20) else -dy
                elif f & 0x20:
                    pass
                else:
                    if p + 1 >= end:
                        return None
                    y += _font_s16(glyf, p)
                    p += 2
                ys.append(y)
            points = [(xs[i], ys[i], bool(flags[i] & 0x01)) for i in range(n_points)]
            out = []
            prev = 0
            for e in end_pts:
                if e < prev or e >= n_points:
                    return None
                out.append(_contour_polyline(points[prev:e + 1]))
                prev = e + 1
            return out
        p = start + 10
        out = []
        while True:
            if p + 4 > end:
                return None
            flags = _font_u16(glyf, p)
            comp = _font_u16(glyf, p + 2)
            p += 4
            if flags & 0x0001:
                if p + 4 > end:
                    return None
                dx = _font_s16(glyf, p)
                dy = _font_s16(glyf, p + 2)
                p += 4
            else:
                if p + 2 > end:
                    return None
                dx = _font_s8(glyf, p)
                dy = _font_s8(glyf, p + 1)
                p += 2
            a = d = 1.0
            b = c = 0.0
            if flags & 0x0008:
                if p + 2 > end:
                    return None
                v = _font_s16(glyf, p) / 16384.0
                a = d = v
                p += 2
            elif flags & 0x0040:
                if p + 4 > end:
                    return None
                a = _font_s16(glyf, p) / 16384.0
                d = _font_s16(glyf, p + 2) / 16384.0
                p += 4
            elif flags & 0x0080:
                if p + 8 > end:
                    return None
                a = _font_s16(glyf, p) / 16384.0
                b = _font_s16(glyf, p + 2) / 16384.0
                c = _font_s16(glyf, p + 4) / 16384.0
                d = _font_s16(glyf, p + 6) / 16384.0
                p += 8
            # ARGS_ARE_XY_VALUES (0x0002) clear means the arguments
            # are point indices (matched points), not offsets — the
            # offset cannot be recovered here, so the glyph is
            # unjudgeable.
            if not (flags & 0x0002):
                return None
            if a * d - b * c != 0.0:
                sub = _font_glyph_contours(glyf, loca, comp, num_glyphs, depth + 1)
                if sub is None:
                    return None
                for poly in sub:
                    out.append([(a * x + b * y + dx, c * x + d * y + dy) for (x, y) in poly])
            if not (flags & 0x0020):
                break
        return out
    def _font_glyph_area(glyf, loca, gid, num_glyphs, depth=0):
        # The net filled area of glyph `gid` in square font units
        # under the nonzero winding rule, or None when the glyph
        # cannot be judged. (FIX-R17: the pixel-visibility check
        # needs the area, not just a boolean — a 1 font-unit glyph
        # has positive area but covers ~0.0003 px at 16px, i.e. no
        # rasterised pixel — so area > 0 is not a visibility proof.)
        try:
            contours = _font_glyph_contours(glyf, loca, gid, num_glyphs, depth)
        except IndexError:
            return None
        if contours is None:
            return None
        return _poly_fill_area(contours)

    def _font_glyph_visible(glyf, loca, gid, num_glyphs, depth=0):
        # True when glyph `gid` draws something: the net filled area
        # of its outlines under the nonzero winding rule is greater
        # than zero. Two identical contours in opposite directions
        # cancel (the R16 attack: a non-zero bounding box does NOT
        # mean the glyph draws — the FIX-R15 bbox rule is wrong and
        # is corrected here), as does a degenerate outline (a point
        # or a line), an empty glyph, or a component collapsed by a
        # degenerate transform. Composite components are judged as a
        # union, so components can cancel each other too. An
        # unjudgeable glyph (malformed data, point-matched composite
        # components) returns False: fail-closed. Quadratic curves
        # are subdivided into straight pieces (8 steps); the fill
        # is exact for straight-line contours. (TrueType renders
        # with the nonzero rule; the evenodd variant of
        # _poly_fill_area is kept for SVG fill-rule use.)
        # FIX-R17: this boolean is NOT a visibility proof on its
        # own — see _font_char_visible, which additionally requires
        # at least one rasterised pixel at the effective font size.
        area = _font_glyph_area(glyf, loca, gid, num_glyphs, depth)
        return area is not None and area > 0.0
    def _parse_sfnt_tables(tables):
        # Parse an sfnt table dict ({tag: bytes}) into a font object
        # {"cmap": {codepoint: gid}, "upm": units-per-em, "x_height":
        # OS/2 sxHeight or None, "glyf": glyf bytes, "loca": [offsets],
        # "num_glyphs": count, "area_cache": {gid: net filled area in
        # square font units or None}, "gsub": parsed GSUB or None,
        # "gsub_bad": True when a GSUB table is present but cannot be
        # parsed, "has_opsz": True when an fvar table carries an 'opsz'
        # axis}, or None when the outlines cannot be judged (a CFF
        # font has no glyf table; a missing cmap/loca/head/maxp is
        # unparseable). Glyph areas are computed lazily (see
        # _font_glyph_area_cached): only the glyphs actually queried
        # are resolved, so a large font costs little. (FIX-R18: the
        # eager per-glyph "visible"/"area" dicts are gone; the GSUB
        # table and the variable-font opsz axis are parsed here so
        # shaping and optical sizing can be judged.)
        if "glyf" not in tables or "loca" not in tables or "cmap" not in tables:
            return None
        if "head" not in tables or "maxp" not in tables:
            return None
        head = tables["head"]
        maxp = tables["maxp"]
        if len(head) < 54 or len(maxp) < 6:
            return None
        num_glyphs = _font_u16(maxp, 4)
        if num_glyphs == 0:
            return None
        index_fmt = _font_s16(head, 50)
        loca_data = tables["loca"]
        if index_fmt == 0:
            if len(loca_data) < 2 * (num_glyphs + 1):
                return None
            loca = [_font_u16(loca_data, 2 * i) * 2 for i in range(num_glyphs + 1)]
        elif index_fmt == 1:
            if len(loca_data) < 4 * (num_glyphs + 1):
                return None
            loca = [_font_u32(loca_data, 4 * i) for i in range(num_glyphs + 1)]
        else:
            return None
        cmap_data = tables["cmap"]
        if len(cmap_data) < 4:
            return None
        n_sub = _font_u16(cmap_data, 2)
        best = None
        best_fmt = -1
        for i in range(n_sub):
            if 4 + 8 * i + 8 > len(cmap_data):
                break
            off = _font_u32(cmap_data, 4 + 8 * i + 4)
            if off + 2 > len(cmap_data):
                continue
            fmt = _font_u16(cmap_data, off)
            if fmt not in (0, 4, 6, 12):
                continue
            rank = {12: 3, 4: 2, 6: 1, 0: 0}[fmt]
            if rank <= best_fmt:
                continue
            parsed = _font_cmap(cmap_data, off)
            if parsed is not None:
                best = parsed
                best_fmt = rank
        if best is None:
            return None
        # FIX-R17: units-per-em (head, offset 18) and the x-height
        # (OS/2 sxHeight, offset 86, present when the OS/2 version
        # is >= 2 and the table is at least 88 bytes; only a
        # positive value counts). Both feed the pixel-visibility
        # check (coverage = area * (font-size / upm)^2) and the
        # font-size-adjust ratio (sxHeight / upm). A font without
        # them leaves the quantities unknown, which fails closed
        # at use.
        upm = _font_u16(head, 18)
        x_height = None
        if "OS/2" in tables:
            os2 = tables["OS/2"]
            if len(os2) >= 88 and _font_u16(os2, 0) >= 2:
                sx = _font_s16(os2, 86)
                if sx > 0:
                    x_height = sx
        glyf = tables["glyf"]
        gsub = None
        gsub_bad = False
        if "GSUB" in tables:
            gsub, gsub_bad = _parse_gsub_table(tables["GSUB"],
                                                tables.get("GDEF"))
        has_opsz = False
        if "fvar" in tables:
            fvar = tables["fvar"]
            if len(fvar) >= 16:
                axes_off = _font_u16(fvar, 4)
                n_axes = _font_u16(fvar, 8)
                axis_size = _font_u16(fvar, 10)
                if axis_size >= 4:
                    for i in range(n_axes):
                        p = axes_off + i * axis_size
                        if p + 4 <= len(fvar) and fvar[p:p + 4] == b"opsz":
                            has_opsz = True
                            break
        return {"cmap": best, "upm": upm, "x_height": x_height,
                "glyf": glyf, "loca": loca, "num_glyphs": num_glyphs,
                "area_cache": {}, "gsub": gsub, "gsub_bad": gsub_bad,
                "has_opsz": has_opsz}
    def _gsub_coverage(data, off, limit=200000):
        # A Coverage table at `off` into an ORDERED list of glyph ids
        # (the order is the coverage order: substitute lists and
        # ligature sets are indexed by it), or None when it cannot be
        # parsed. Format 1: a glyph array. Format 2: ranges, expanded
        # in order (capped at `limit` glyphs — a larger coverage is
        # unmodelled rather than materialised). Strictness (FIX-R22,
        # per the OpenType spec): a Format 1 array must be strictly
        # increasing; Format 2 ranges must be ordered by glyph ID,
        # non-overlapping, and the first startCoverageIndex must be
        # 0 with each later one equal to the cumulative length of
        # the previous ranges. Any anomaly fails the WHOLE Coverage
        # (return None -> fail-closed): HarfBuzz binary-searches
        # both formats and uses startCoverageIndex, so an overlap,
        # a wrong index, or a duplicate entry silently changes
        # which substitute a glyph gets, while a last-wins scan
        # cannot see it (R22 attacks 1-3).
        if off + 2 > len(data):
            return None
        fmt = _font_u16(data, off)
        if fmt == 1:
            if off + 4 > len(data):
                return None
            count = _font_u16(data, off + 2)
            if off + 4 + 2 * count > len(data):
                return None
            out = [_font_u16(data, off + 4 + 2 * i) for i in range(count)]
            # FIX-R22: the array must be strictly increasing.
            # A duplicate or out-of-order entry fails the whole
            # Coverage: HarfBuzz binary-searches the array and
            # finds the FIRST entry, while dict(zip(cov, subs))
            # lets a later duplicate overwrite it (R22 attack 3).
            if any(b <= a for a, b in zip(out, out[1:])):
                return None
            return out
        if fmt == 2:
            if off + 4 > len(data):
                return None
            count = _font_u16(data, off + 2)
            if off + 4 + 6 * count > len(data):
                return None
            out = []
            prev_hi = -1
            expected = 0
            for i in range(count):
                lo = _font_u16(data, off + 4 + 6 * i)
                hi = _font_u16(data, off + 6 + 6 * i)
                sci = _font_u16(data, off + 8 + 6 * i)
                # FIX-R22: ranges must be ordered and
                # non-overlapping (prev_hi discipline, same as
                # the FIX-R21 ClassDef fix), and startCoverageIndex
                # must be 0 for the first range and the cumulative
                # length of the previous ranges thereafter.
                # HarfBuzz binary-searches the ranges and uses the
                # index, so an overlap (R22 attack 1) or a wrong
                # index (R22 attack 2) silently changes which
                # substitute a glyph gets; checking order/overlap
                # alone is not enough. Any anomaly fails the
                # WHOLE Coverage.
                if hi < lo or lo <= prev_hi or sci != expected:
                    return None
                if hi - lo + 1 + len(out) > limit:
                    return None
                prev_hi = hi
                expected += hi - lo + 1
                out.extend(range(lo, hi + 1))
            return out
        return None
    def _gsub_context_coverage(data, base, ltype):
        # The first-glyph coverage of a contextual subtable (types 5/6/8)
        # at `base`, as a list of glyph ids, or None when it cannot be
        # parsed. Formats 1/2 carry a Coverage at offset +2; format 3
        # carries coverage arrays (type 5: the input coverages; type 6:
        # the input coverages after the backtrack group). Only the
        # first-glyph set is extracted: the rule's remaining context is
        # not modelled, so any first-glyph match is unjudgeable (see
        # _apply_gsub_sub).
        if base + 4 > len(data):
            return None
        fmt = _font_u16(data, base)
        if fmt in (1, 2):
            cov_off = _font_u16(data, base + 2)
            return _gsub_coverage(data, base + cov_off)
        if fmt == 3 and ltype in (5, 6):
            if ltype == 5:
                if base + 6 > len(data):
                    return None
                count = _font_u16(data, base + 4)
                p = base + 6
            else:
                back = _font_u16(data, base + 2)
                p = base + 4 + 2 * back
                if p + 2 > len(data):
                    return None
                count = _font_u16(data, p)
                p = p + 2
            if count == 0 or p + 2 * count > len(data):
                return None
            out = []
            for i in range(count):
                cov = _gsub_coverage(data, base + _font_u16(data, p + 2 * i))
                if cov is None:
                    return None
                out.extend(cov)
            return out
        return None
    def _gsub_single(data, base):
        # A SingleSubst subtable (type 1) at `base` into
        # {"kind": "single", "map": {gid: gid}}, {"kind": "unknown"}
        # for an unmodelled format, or None when malformed.
        if base + 6 > len(data):
            return None
        fmt = _font_u16(data, base)
        cov_off = _font_u16(data, base + 2)
        cov = _gsub_coverage(data, base + cov_off)
        if cov is None:
            return None
        if fmt == 1:
            delta = _font_s16(data, base + 4)
            return {"kind": "single",
                    "map": {g: (g + delta) & 0xFFFF for g in cov}}
        if fmt == 2:
            count = _font_u16(data, base + 4)
            if len(cov) != count or base + 6 + 2 * count > len(data):
                return None
            subs = [_font_u16(data, base + 6 + 2 * i) for i in range(count)]
            return {"kind": "single", "map": dict(zip(cov, subs))}
        return {"kind": "unknown"}
    def _gsub_multiple(data, base):
        # A MultipleSubst subtable (type 2) at `base` into
        # {"kind": "multiple", "map": {gid: [gid, ...]}}, {"kind":
        # "unknown"} for an unmodelled format, or None when malformed.
        if base + 6 > len(data):
            return None
        fmt = _font_u16(data, base)
        if fmt != 1:
            return {"kind": "unknown"}
        cov_off = _font_u16(data, base + 2)
        cov = _gsub_coverage(data, base + cov_off)
        if cov is None:
            return None
        count = _font_u16(data, base + 4)
        if len(cov) != count or base + 6 + 2 * count > len(data):
            return None
        out = {}
        for i, g in enumerate(cov):
            sp = base + _font_u16(data, base + 6 + 2 * i)
            if sp + 2 > len(data):
                return None
            n = _font_u16(data, sp)
            if sp + 2 + 2 * n > len(data):
                return None
            out[g] = [_font_u16(data, sp + 2 + 2 * j) for j in range(n)]
        return {"kind": "multiple", "map": out}
    def _gsub_alternate(data, base):
        # An AlternateSubst subtable (type 3) at `base` into
        # {"kind": "alternate", "map": {gid: [gid, ...]}}, {"kind":
        # "unknown"} for an unmodelled format, or None when malformed.
        if base + 6 > len(data):
            return None
        fmt = _font_u16(data, base)
        if fmt != 1:
            return {"kind": "unknown"}
        cov_off = _font_u16(data, base + 2)
        cov = _gsub_coverage(data, base + cov_off)
        if cov is None:
            return None
        count = _font_u16(data, base + 4)
        if len(cov) != count or base + 6 + 2 * count > len(data):
            return None
        out = {}
        for i, g in enumerate(cov):
            sp = base + _font_u16(data, base + 6 + 2 * i)
            if sp + 2 > len(data):
                return None
            n = _font_u16(data, sp)
            if sp + 2 + 2 * n > len(data):
                return None
            out[g] = [_font_u16(data, sp + 2 + 2 * j) for j in range(n)]
        return {"kind": "alternate", "map": out}
    def _gsub_ligature(data, base):
        # A LigatureSubst subtable (type 4) at `base` into {"kind":
        # "ligature", "map": {first_gid: [(components, lig_gid), ...]}}
        # (components exclude the first glyph, in set order; the first
        # matching ligature in the set applies), {"kind": "unknown"}
        # for an unmodelled format, or None when malformed.
        if base + 6 > len(data):
            return None
        fmt = _font_u16(data, base)
        if fmt != 1:
            return {"kind": "unknown"}
        cov_off = _font_u16(data, base + 2)
        cov = _gsub_coverage(data, base + cov_off)
        if cov is None:
            return None
        count = _font_u16(data, base + 4)
        if len(cov) != count or base + 6 + 2 * count > len(data):
            return None
        out = {}
        for i, g in enumerate(cov):
            sp = base + _font_u16(data, base + 6 + 2 * i)
            if sp + 2 > len(data):
                return None
            n = _font_u16(data, sp)
            if sp + 2 + 2 * n > len(data):
                return None
            ligs = []
            for j in range(n):
                # Ligature offsets are relative to the LigatureSet
                # start (sp), NOT to the subtable start (base).
                lp = sp + _font_u16(data, sp + 2 + 2 * j)
                if lp + 4 > len(data):
                    return None
                lig_gid = _font_u16(data, lp)
                comp_count = _font_u16(data, lp + 2)
                if comp_count < 2 or lp + 4 + 2 * (comp_count - 1) > len(data):
                    return None
                comps = tuple(_font_u16(data, lp + 4 + 2 * k)
                              for k in range(comp_count - 1))
                ligs.append((comps, lig_gid))
            out[g] = ligs
        return {"kind": "ligature", "map": out}
    def _gsub_subtable(data, base, ltype, depth=0):
        # One GSUB subtable at `base` of lookup type `ltype` into its
        # modelled form (see _gsub_single/_gsub_multiple/
        # _gsub_alternate/_gsub_ligature), {"kind": "contextual",
        # "coverage": set(gids)} for a contextual/chaining/reverse
        # chaining subtable (types 5/6/8 — only the first-glyph
        # coverage is modelled), {"kind": "extension", "inner": ...}
        # for an extension subtable (type 7, recursed once), {"kind":
        # "unknown"} for a well-formed but unmodelled type/format, or
        # None when malformed. `depth` bounds extension recursion.
        if depth > 2 or base + 2 > len(data):
            return None
        if ltype == 1:
            return _gsub_single(data, base)
        if ltype == 2:
            return _gsub_multiple(data, base)
        if ltype == 3:
            return _gsub_alternate(data, base)
        if ltype == 4:
            return _gsub_ligature(data, base)
        if ltype in (5, 6, 8):
            cov = _gsub_context_coverage(data, base, ltype)
            if cov is None:
                return None
            return {"kind": "contextual", "coverage": set(cov)}
        if ltype == 7:
            if base + 8 > len(data):
                return None
            fmt = _font_u16(data, base)
            if fmt != 1:
                return {"kind": "unknown"}
            inner_type = _font_u16(data, base + 2)
            ext_off = _font_u32(data, base + 4)
            inner = _gsub_subtable(data, base + ext_off, inner_type, depth + 1)
            if inner is None:
                return None
            return {"kind": "extension", "inner": inner}
        return {"kind": "unknown"}
    def _parse_gdef_mark_sets(gdef):
        # (count, [coverage offsets]) for the MarkGlyphSetsDef of a
        # GDEF table, or None when the table is absent, too short,
        # version 1.0 (no MarkGlyphSetsDef exists before 1.2), has
        # no MarkGlyphSetsDef, or cannot be parsed. Coverage offsets
        # are returned ABSOLUTE from the GDEF base: the spec stores
        # them relative to the MarkGlyphSetsDef table, so the table
        # offset is added (FIX-R19b: the R19 code passed the raw
        # relative offset to _gsub_coverage, which read the GDEF
        # header bytes as a Coverage table and fail-closed every
        # font that actually uses UseMarkFilteringSet).
        if not gdef or len(gdef) < 14:
            return None
        version = _font_u32(gdef, 0)
        if version not in (0x00010000, 0x00010002, 0x00010003):
            return None
        if version == 0x00010000:
            return None
        # GDEF 1.2 header: major(0) minor(2) glyphClass(4) attach(6)
        # ligCaret(8) markAttachClass(10) markGlyphSets(12). The
        # R19 code read byte 10 (markAttachClassDef, usually 0), so
        # every valid MarkGlyphSetsDef looked absent and the font
        # was fail-closed — including the visible-ligature positive.
        off = _font_u16(gdef, 12)
        if not off or off + 4 > len(gdef):
            return None
        if _font_u16(gdef, off) != 1:
            return None
        count = _font_u16(gdef, off + 2)
        if off + 4 + 4 * count > len(gdef):
            return None
        return (count, [off + _font_u32(gdef, off + 4 + 4 * i) for i in range(count)])
    def _parse_gdef_class_def(gdef, off, max_cls=4):
        # A ClassDef table at absolute offset `off` in `gdef`
        # into {gid: class} for the glyphs it lists (only nonzero
        # classes are kept: an unlisted glyph is class 0), or
        # None when it cannot be parsed. Format 1: startGlyph +
        # class array. Format 2: ranges. Class values above
        # `max_cls` are malformed (glyph classes are 0..4;
        # MarkAttachClassDef values are not bounded, so pass
        # max_cls=None for those). (FIX-R20.) Format 2 ranges
        # must be sorted by start GlyphID and strictly
        # non-overlapping — each range's start must be greater
        # than the previous range's end — and any illegal range
        # makes the WHOLE ClassDef unparseable (fail-closed): a
        # later overlapping range must never silently overwrite
        # an earlier one, because HarfBuzz resolves overlapping
        # ranges differently from a last-wins scan (FIX-R21).
        if off + 4 > len(gdef):
            return None
        fmt = _font_u16(gdef, off)
        if fmt == 1:
            if off + 6 > len(gdef):
                return None
            start = _font_u16(gdef, off + 2)
            count = _font_u16(gdef, off + 4)
            if off + 6 + 2 * count > len(gdef):
                return None
            out = {}
            for i in range(count):
                cls = _font_u16(gdef, off + 6 + 2 * i)
                if max_cls is not None and cls > max_cls:
                    return None
                if cls:
                    out[start + i] = cls
            return out
        if fmt == 2:
            count = _font_u16(gdef, off + 2)
            if off + 4 + 6 * count > len(gdef):
                return None
            out = {}
            prev_hi = -1
            for i in range(count):
                lo = _font_u16(gdef, off + 4 + 6 * i)
                hi = _font_u16(gdef, off + 6 + 6 * i)
                cls = _font_u16(gdef, off + 8 + 6 * i)
                if (hi < lo or lo <= prev_hi
                        or (max_cls is not None and cls > max_cls)):
                    return None
                prev_hi = hi
                if cls:
                    for g in range(lo, hi + 1):
                        out[g] = cls
            return out
        return None
    def _parse_gsub_table(data, gdef_data=None):
        # Parse raw GSUB bytes into ({"features": {tag: [lookup index]}
        # for the default LangSys of the 'latn' script (else 'DFLT'),
        # "lookups": [{"type": int, "flag": int, "mark_filter":
        # set|None, "mark_attach": int, "subs": [subtable]}],
        # "required": {tag: [lookup index]}, "classes": {gid: class},
        # "classes_present": bool, "ma_classes": {gid: class}},
        # False), or (None, True) when the table cannot be parsed
        # at all.
        # "required" is the default LangSys Required Feature (see
        # ReqFeatureIndex): the browser MUST apply it, so _apply_gsub
        # runs its lookups whatever the enabled set says. A Required
        # Feature cannot be disabled by the author at all — HarfBuzz
        # applies it even with font-feature-settings "tag" 0 (verified
        # with real HarfBuzz shaping on the R19 rlig trap font).
        # (FIX-R19.) LookupFlags are modelled per glyph, not per
        # lookup (FIX-R20): a lookup is never skipped wholesale.
        # The GDEF GlyphClassDef is parsed (when present) and each
        # glyph's class decides whether the lookup's flags skip it
        # during matching — 0x0002 skips class 1 (base), 0x0004
        # skips class 2 (ligature) and ligature results, 0x0008
        # skips class 3 (mark), 0x0010 skips class-3 glyphs outside
        # the named mark filtering set, and 0xFF00 skips class-3
        # glyphs whose MarkAttachClassDef class differs from the
        # value. The R18/R19 readings (skip the whole lookup on
        # 0x0002, skip the whole lookup on 0x0010) were both wrong.
        # When the font has no GDEF GlyphClassDef at all, every
        # glyph is class 1 (base) — verified with real HarfBuzz
        # shaping: with no GDEF, IgnoreBaseGlyphs skips everything
        # while IgnoreMarks/IgnoreLigatures skip nothing. When the
        # ClassDef exists, an unlisted glyph is class 0 and is
        # skipped by no ignore flag (also verified). A lookup with
        # 0x0010 must name a resolvable mark filtering set, and a
        # nonzero 0xFF00 needs a parseable MarkAttachClassDef, or
        # the table is malformed (fail-closed). Reserved flag bits
        # 0x0020/0x0040/0x0080 must be clear, or the table is
        # malformed. 0x0001 (RightToLeft) only affects contextual
        # processing order, and contextual rules already fail
        # closed on any first-glyph match, so it needs no
        # handling. Only the default LangSys is modelled: the
        # shaped text is Latin and carries no language attribute. A
        # non-NULL lookupOrder or a non-zero featureVariations offset
        # is unmodelled, so the table is malformed. (FIX-R18.)
        try:
            if data is None or len(data) < 10:
                return (None, True)
            version = _font_u32(data, 0)
            if version not in (0x00010000, 0x00010001):
                return (None, True)
            if version == 0x00010001 and len(data) >= 12:
                if _font_u16(data, 10) != 0:
                    return (None, True)
            script_off = _font_u16(data, 4)
            feat_off = _font_u16(data, 6)
            lookup_off = _font_u16(data, 8)
            scripts = {}
            if script_off:
                sp = script_off
                if sp + 2 > len(data):
                    return (None, True)
                count = _font_u16(data, sp)
                if sp + 2 + 6 * count > len(data):
                    return (None, True)
                for i in range(count):
                    tag = data[sp + 2 + 6 * i: sp + 6 + 6 * i].decode("latin-1")
                    rec_off = _font_u16(data, sp + 6 + 6 * i)
                    scripts[tag] = sp + rec_off
            script_base = scripts.get("latn", scripts.get("DFLT"))
            feat_indices = []
            req = None
            if script_base is not None:
                if script_base + 2 > len(data):
                    return (None, True)
                dflt_off = _font_u16(data, script_base)
                if dflt_off:
                    lang_base = script_base + dflt_off
                    if lang_base + 6 > len(data):
                        return (None, True)
                    if _font_u16(data, lang_base) != 0:
                        return (None, True)
                    req = _font_u16(data, lang_base + 2)
                    n_feat = _font_u16(data, lang_base + 4)
                    if lang_base + 6 + 2 * n_feat > len(data):
                        return (None, True)
                    feat_indices = [_font_u16(data, lang_base + 6 + 2 * i)
                                    for i in range(n_feat)]
                    if req != 0xFFFF:
                        feat_indices = [req] + feat_indices
            feat_tags = []
            features = {}
            if feat_off:
                fp = feat_off
                if fp + 2 > len(data):
                    return (None, True)
                count = _font_u16(data, fp)
                if fp + 2 + 6 * count > len(data):
                    return (None, True)
                for i in range(count):
                    tag = data[fp + 2 + 6 * i: fp + 6 + 6 * i].decode("latin-1")
                    rec_off = _font_u16(data, fp + 6 + 6 * i)
                    fb = fp + rec_off
                    if fb + 4 > len(data):
                        return (None, True)
                    n_lk = _font_u16(data, fb + 2)
                    if fb + 4 + 2 * n_lk > len(data):
                        return (None, True)
                    feat_tags.append(tag)
                    features[tag] = [_font_u16(data, fb + 4 + 2 * j)
                                     for j in range(n_lk)]
            chosen = {}
            for fi in feat_indices:
                if fi >= len(feat_tags):
                    return (None, True)
                chosen[feat_tags[fi]] = features[feat_tags[fi]]
            required = {}
            if req is not None and req != 0xFFFF:
                if req >= len(feat_tags):
                    return (None, True)
                required = {feat_tags[req]: list(features[feat_tags[req]])}
            classes = {}
            classes_present = False
            ma_classes = {}
            if gdef_data:
                if len(gdef_data) < 12:
                    return (None, True)
                gcd_off = _font_u16(gdef_data, 4)
                if gcd_off:
                    parsed = _parse_gdef_class_def(gdef_data, gcd_off)
                    if parsed is None:
                        return (None, True)
                    classes = parsed
                    classes_present = True
                mac_off = _font_u16(gdef_data, 10)
                if mac_off:
                    parsed = _parse_gdef_class_def(gdef_data, mac_off,
                                                   max_cls=None)
                    if parsed is None:
                        return (None, True)
                    ma_classes = parsed
            lookups = []
            if lookup_off:
                lp = lookup_off
                if lp + 2 > len(data):
                    return (None, True)
                count = _font_u16(data, lp)
                if lp + 2 + 2 * count > len(data):
                    return (None, True)
                for i in range(count):
                    lb = lp + _font_u16(data, lp + 2 + 2 * i)
                    if lb + 6 > len(data):
                        return (None, True)
                    ltype = _font_u16(data, lb)
                    flag = _font_u16(data, lb + 2)
                    n_sub = _font_u16(data, lb + 4)
                    p = lb + 6
                    if p + 2 * n_sub > len(data):
                        return (None, True)
                    sub_offs = [_font_u16(data, p + 2 * j) for j in range(n_sub)]
                    if flag & 0x00E0:
                        return (None, True)
                    mark_filter = None
                    if flag & 0x0010:
                        if p + 2 * n_sub + 2 > len(data):
                            return (None, True)
                        mfs = _font_u16(data, p + 2 * n_sub)
                        sets = _parse_gdef_mark_sets(gdef_data)
                        if sets is None or mfs >= sets[0]:
                            return (None, True)
                        cov = _gsub_coverage(gdef_data, sets[1][mfs])
                        if cov is None:
                            return (None, True)
                        mark_filter = set(cov)
                    mark_attach = (flag >> 8) & 0xFF
                    subs = []
                    for so in sub_offs:
                        sub = _gsub_subtable(data, lb + so, ltype)
                        if sub is None:
                            return (None, True)
                        subs.append(sub)
                    lookups.append({"type": ltype, "flag": flag,
                                    "mark_filter": mark_filter,
                                    "mark_attach": mark_attach,
                                    "subs": subs})
            return ({"features": chosen, "lookups": lookups,
                     "required": required, "classes": classes,
                     "classes_present": classes_present,
                     "ma_classes": ma_classes}, False)
        except (IndexError, ValueError, UnicodeDecodeError, TypeError):
            return (None, True)
    def _gsub_glyph_skipped(g, is_lig_g, lk, classes,
                            classes_present, ma_classes):
        # True when glyph `g` (with ligature-result flag `is_lig_g`)
        # is skipped by lookup `lk`'s LookupFlag during matching,
        # per the OpenType Layout spec and HarfBuzz. The glyph's
        # class comes from the GDEF GlyphClassDef: when the font
        # has no GlyphClassDef at all, every glyph is class 1
        # (base); when the ClassDef exists, an unlisted glyph is
        # class 0 and is skipped by no ignore flag. Both readings
        # were verified with real HarfBuzz shaping (FIX-R20).
        # 0x0002 skips class 1, 0x0004 skips class 2 and ligature
        # results, 0x0008 skips class 3, 0x0010 skips class-3
        # glyphs outside the named mark filtering set, and a
        # nonzero MarkAttachmentType skips class-3 glyphs whose
        # MarkAttachClassDef class differs (absent table: class 0).
        flag = lk["flag"]
        cls = classes.get(g, 0 if classes_present else 1)
        if flag & 0x0002 and cls == 1:
            return True
        if flag & 0x0004 and (cls == 2 or is_lig_g):
            return True
        if flag & 0x0008 and cls == 3:
            return True
        if flag & 0x0010 and cls == 3:
            mf = lk.get("mark_filter")
            if mf is None or g not in mf:
                return True
        ma = lk.get("mark_attach", 0)
        if ma and cls == 3 and ma_classes.get(g, 0) != ma:
            return True
        return False
    def _apply_gsub_sub(glyphs, is_lig, sub, lk, classes,
                        classes_present, ma_classes, glyph_visible):
        # Apply one modelled GSUB subtable to the glyph list (with
        # `is_lig` marking ligature-result glyphs). Returns
        # (new_glyphs, new_is_lig), or None when the shaping cannot be
        # judged: an unmodelled subtable, a contextual rule whose
        # first-glyph coverage meets the current glyphs (the rule's
        # remaining context is not modelled — any first-glyph match
        # could fire), or an alternate substitution with an invisible
        # candidate (the shaper may pick it). Glyphs the lookup's
        # LookupFlag skips (see _gsub_glyph_skipped) are left
        # unchanged by single/multiple/alternate substitutions, are
        # skipped over (but preserved) during ligature matching, and
        # do not count towards a contextual rule's first glyph.
        # (FIX-R18, FIX-R20.)
        kind = sub.get("kind")
        if kind == "unknown":
            return None
        def _sk(g, l):
            return _gsub_glyph_skipped(g, l, lk, classes,
                                       classes_present, ma_classes)
        if kind == "single":
            m = sub["map"]
            out = []
            lig = []
            for g, l in zip(glyphs, is_lig):
                if g in m and not _sk(g, l):
                    out.append(m[g])
                    lig.append(False)
                else:
                    out.append(g)
                    lig.append(l)
            return (out, lig)
        if kind == "multiple":
            m = sub["map"]
            out = []
            lig = []
            for g, l in zip(glyphs, is_lig):
                if g in m and not _sk(g, l):
                    out.extend(m[g])
                    lig.extend([False] * len(m[g]))
                else:
                    out.append(g)
                    lig.append(l)
            return (out, lig)
        if kind == "alternate":
            m = sub["map"]
            out = []
            lig = []
            for g, l in zip(glyphs, is_lig):
                if g in m and not _sk(g, l):
                    alts = m[g]
                    for a in alts:
                        if not glyph_visible(a):
                            return None
                    out.append(alts[0])
                    lig.append(False)
                else:
                    out.append(g)
                    lig.append(l)
            return (out, lig)
        if kind == "ligature":
            m = sub["map"]
            out = []
            lig = []
            i = 0
            n = len(glyphs)
            while i < n:
                g = glyphs[i]
                if _sk(g, is_lig[i]):
                    out.append(g)
                    lig.append(is_lig[i])
                    i += 1
                    continue
                matched = False
                if g in m:
                    for comps, lig_gid in m[g]:
                        between = []
                        pos = i + 1
                        ok = True
                        for c in comps:
                            while pos < n and _sk(glyphs[pos],
                                                 is_lig[pos]):
                                between.append(pos)
                                pos += 1
                            if pos >= n or glyphs[pos] != c:
                                ok = False
                                break
                            pos += 1
                        if ok:
                            out.append(lig_gid)
                            lig.append(True)
                            for bp in between:
                                out.append(glyphs[bp])
                                lig.append(is_lig[bp])
                            i = pos
                            matched = True
                            break
                if not matched:
                    out.append(g)
                    lig.append(is_lig[i])
                    i += 1
            return (out, lig)
        if kind == "contextual":
            cov = sub["coverage"]
            present = {g for g, l in zip(glyphs, is_lig)
                       if not _sk(g, l)}
            if present & cov:
                return None
            return (glyphs, is_lig)
        if kind == "extension":
            return _apply_gsub_sub(glyphs, is_lig, sub["inner"], lk,
                                   classes, classes_present,
                                   ma_classes, glyph_visible)
        return None
    def _apply_gsub(glyphs, enabled, gsub, glyph_visible):
        # Apply the enabled features' lookups, in LookupList order, to
        # the glyph list, plus the Required Feature's lookups (see
        # gsub["required"]): the browser MUST apply them, whatever
        # the enabled set says. A Required Feature cannot be disabled
        # by the author — not by font-feature-settings "tag" 0, not
        # by a font-variant token, not by a group reset to "normal":
        # HarfBuzz applies it unconditionally (verified with real
        # HarfBuzz shaping on the R19 rlig trap font; the earlier
        # `disabled` carve-out was wrong and also broke the enabled
        # set's flow — FIX-R19b). Returns the shaped glyph list, or
        # None
        # when the shaping cannot be judged (see _apply_gsub_sub). A
        # font with no GSUB table shapes to the identity. (FIX-R19.)
        if gsub is None:
            return list(glyphs)
        idxs = set()
        for tag in enabled:
            for i in gsub["features"].get(tag, []):
                idxs.add(i)
        for tag, lk in gsub.get("required", {}).items():
            idxs.update(lk)
        out = list(glyphs)
        is_lig = [False] * len(out)
        for li in sorted(idxs):
            if li >= len(gsub["lookups"]):
                return None
            lk = gsub["lookups"][li]
            for sub in lk["subs"]:
                res = _apply_gsub_sub(out, is_lig, sub, lk,
                                      gsub.get("classes", {}),
                                      gsub.get("classes_present",
                                               False),
                                      gsub.get("ma_classes", {}),
                                      glyph_visible)
                if res is None:
                    return None
                out, is_lig = res
        return out
    def _fv_alternate_actions(tok):
        # One font-variant-alternates token into [("+", tag), ...], or
        # None when it cannot be modelled. historical-forms -> hist;
        # stylistic(n)/styleset(n) -> ssNN (n 1..20); character-
        # variant(n) -> cvNN (n 1..99); swash(n) -> swsh; ornaments(n)
        # -> ornm; annotation(n) -> nalt. (FIX-R18.)
        if tok == "historical-forms":
            return [("+", "hist")]
        m = re.match(r"^(stylistic|styleset)\((\d+)\)$", tok)
        if m:
            n = int(m.group(2))
            if 1 <= n <= 20:
                return [("+", "ss%02d" % n)]
            return None
        m = re.match(r"^character-variant\((\d+)\)$", tok)
        if m:
            n = int(m.group(1))
            if 1 <= n <= 99:
                return [("+", "cv%02d" % n)]
            return None
        m = re.match(r"^swash\((\d+)\)$", tok)
        if m:
            return [("+", "swsh")]
        m = re.match(r"^ornaments\((\d+)\)$", tok)
        if m:
            return [("+", "ornm")]
        m = re.match(r"^annotation\((\d+)\)$", tok)
        if m:
            return [("+", "nalt")]
        return None
    def _resolve_enabled_features(eff_feats, custom):
        # The OpenType feature state for the effective raw values of
        # the shaping properties, as (frozenset(enabled), False), or
        # (None, True) when a value cannot be resolved or modelled.
        # `enabled` is the frozenset of features the browser applies.
        # There is deliberately NO `disabled` set: a Required Feature
        # cannot be disabled by the author by any mechanism — not by
        # font-feature-settings "tag" 0/off, not by a font-variant
        # token, not by a group reset to "normal" (the R19-A attack:
        # font-feature-settings: normal leaves rlig running, and
        # real HarfBuzz shaping shows "rlig" 0 does not stop a
        # Required rlig either). Explicit offs only remove a tag from
        # `enabled`, which matters for non-required features. The
        # earlier ((enabled, disabled), False) return shape broke the
        # call sites (they unpacked a 2-tuple, so `enabled` became
        # the tuple and no enabled lookup ever ran — FIX-R19b).
        # The default-on set is the HarfBuzz/browser default for
        # horizontal Latin text: the global defaults {abvm, blwm,
        # ccmp, locl, rlig, liga, clig, calt} plus the horizontal
        # GSUB defaults {abvs, blws, haln, pstf, pres, rclt}.
        # (FIX-R19: rlig was missing before, so a Required Feature
        # rlig never ran. abvm/blwm/locl/abvs/blws/haln/pstf/pres/
        # rclt only fire on Indic mark/base sequences, so they are
        # no-ops on Latin ASCII text, but a hostile font could still
        # use them.) Features NOT in the default set, and why
        # (FIX-R19 audit): dlig, hlig, salt, ss01-20, cv01-99, swsh,
        # ornm, nalt, hist, smcp, c2sc, pcap, c2pc, unic, titl, lnum,
        # onum, pnum, tnum, frac, afrc, ordn, zero, subs, sups, jp78,
        # jp83, jp90, jp04, smpl, trad, fwid, pwid, ruby — off unless
        # the author enables them via font-variant /
        # font-feature-settings (parsed below); akhn, rphf, pref,
        # blwf, half, vatu, cjct — Indic complex-shaper features,
        # applied by HarfBuzz only for Indic scripts (the shaped
        # text here is Latin); if one of them is the font's Required
        # Feature it still runs, via the required mechanism in
        # _apply_gsub; rvrn — only with variation selectors in the
        # text, which the fixed formal strings never contain; vert,
        # vrt2, vhal, valt — vertical writing only (the validator
        # models horizontal text; writing-mode is not modelled — a
        # remaining limitation); kern, mark, mkmk, dist, vkrn, vkern
        # — GPOS positioning, not GSUB substitution (they move
        # glyphs, they cannot remove ink; GPOS is not modelled — the
        # FIX-R18 limitation). The default liga still applies when
        # font-feature-settings is "normal" or absent, which is
        # exactly the R18 attack. The font-variant shorthand is
        # applied first (any group's token may appear), then each
        # longhand in turn, then font-feature-settings, which
        # overrides everything for the tags it mentions. "normal"
        # resets the group it belongs to (and must stand alone);
        # "none" in font-variant-ligatures disables all ligatures.
        # An unrecognised token fails closed: it might enable a
        # feature this model does not know. An unresolvable var() or
        # math likewise fails closed. (FIX-R18, FIX-R19.)
        enabled = {"abvm", "blwm", "ccmp", "locl", "rlig", "liga", "clig", "calt",
                     "abvs", "blws", "haln", "pstf", "pres", "rclt"}
        def _apply_ops(ops):
            for op, tag in ops:
                if op == "+":
                    enabled.add(tag)
                else:
                    enabled.discard(tag)
        def _reset_group(group, init):
            for t in group:
                enabled.discard(t)
            for t in init:
                enabled.add(t)
        groups = (
            ("font-variant-ligatures", _FV_LIG, _FV_LIG_GROUP,
             ("liga", "clig", "calt")),
            ("font-variant-caps", _FV_CAPS, _FV_CAPS_GROUP, ()),
            ("font-variant-numeric", _FV_NUM, _FV_NUM_GROUP, ()),
            ("font-variant-east-asian", _FV_EA, _FV_EA_GROUP, ()),
            ("font-variant-position", _FV_POS, _FV_POS_GROUP, ()),
        )
        def _clean_tokens(raw):
            resolved, ok = _resolve_value(raw, custom)
            if not ok:
                return None
            v = _clean_val(resolved)
            if _has_math(v):
                return None
            return v.split()
        raw = eff_feats.get("font-variant") if eff_feats else None
        if raw is not None:
            toks = _clean_tokens(raw)
            if toks is None:
                return (None, True)
            if toks != ["normal"]:
                for tok in toks:
                    if tok == "normal":
                        return (None, True)
                    matched = False
                    for _prop, _map, _grp, _init in groups:
                        if tok in _map:
                            _apply_ops(_map[tok])
                            matched = True
                            break
                    if not matched:
                        acts = _fv_alternate_actions(tok)
                        if acts is None:
                            return (None, True)
                        _apply_ops(acts)
        for prop, tmap, grp, init in groups:
            raw = eff_feats.get(prop) if eff_feats else None
            if raw is None:
                continue
            toks = _clean_tokens(raw)
            if toks is None:
                return (None, True)
            if toks == ["normal"]:
                _reset_group(grp, init)
                continue
            if prop == "font-variant-ligatures" and toks == ["none"]:
                _reset_group(grp, ())
                continue
            for tok in toks:
                if tok == "normal":
                    return (None, True)
                if tok in tmap:
                    _apply_ops(tmap[tok])
                else:
                    return (None, True)
        raw = eff_feats.get("font-variant-alternates") if eff_feats else None
        if raw is not None:
            toks = _clean_tokens(raw)
            if toks is None:
                return (None, True)
            if toks == ["normal"]:
                _reset_group(_FV_ALT_GROUP, ())
            else:
                for tok in toks:
                    if tok == "normal":
                        return (None, True)
                    acts = _fv_alternate_actions(tok)
                    if acts is None:
                        return (None, True)
                    _apply_ops(acts)
        raw = eff_feats.get("font-feature-settings") if eff_feats else None
        if raw is not None:
            # Feature tags are case-sensitive 4-character codes, so
            # this value is cleaned WITHOUT lowercasing (unlike the
            # keyword values above, which _clean_val lowercases).
            resolved, ok = _resolve_value(raw, custom)
            if not ok:
                return (None, True)
            v = re.sub(r"\s*!important\s*$", "", resolved.strip(),
                       flags=re.IGNORECASE)
            if _has_math(v):
                return (None, True)
            if v.lower() != "normal":
                for item in _split_top_commas(v):
                    it = item.strip()
                    if not it:
                        return (None, True)
                    m = re.match(r"^\"([^\"]*)\"\s*(.*)$", it)
                    if not m:
                        m = re.match(r"^'([^']*)'\s*(.*)$", it)
                    if not m:
                        return (None, True)
                    tag = m.group(1)
                    rest = m.group(2).strip()
                    if len(tag) > 4:
                        return (None, True)
                    tag = tag + " " * (4 - len(tag))
                    if not rest:
                        enabled.add(tag)
                    elif rest in ("1", "on"):
                        enabled.add(tag)
                    elif rest in ("0", "off"):
                        enabled.discard(tag)
                    else:
                        return (None, True)
        return (frozenset(enabled), False)
    def _parse_font_name_table(data, base):
        # The (family names, weight, italic) of the sfnt font whose
        # table directory starts at `base` in `data`, or None when it
        # cannot be parsed. Family names come from nameID 16
        # (typographic family) first, then nameID 1; weight from OS/2
        # usWeightClass; italic from OS/2 fsSelection, head macStyle,
        # or the subfamily name. Used only to build the system-font
        # index. (FIX-R18.)
        if base + 12 > len(data):
            return None
        num_tables = _font_u16(data, base + 4)
        recs = {}
        for i in range(num_tables):
            p = base + 12 + 16 * i
            if p + 16 > len(data):
                return None
            tag = data[p:p + 4].decode("latin-1")
            recs[tag] = (_font_u32(data, p + 8), _font_u32(data, p + 12))
        if "name" not in recs:
            return None
        noff, nlen = recs["name"]
        if noff + 6 > len(data):
            return None
        count = _font_u16(data, noff + 2)
        str_off = _font_u16(data, noff + 4)
        fams16 = []
        fams1 = []
        subfams = []
        for i in range(count):
            p = noff + 6 + 12 * i
            if p + 12 > len(data):
                return None
            plat = _font_u16(data, p)
            name_id = _font_u16(data, p + 6)
            ln = _font_u16(data, p + 8)
            off = _font_u16(data, p + 10)
            sp = noff + str_off + off
            if sp + ln > len(data):
                continue
            raw = data[sp:sp + ln]
            if plat in (0, 3):
                try:
                    txt = raw.decode("utf-16-be")
                except Exception:
                    continue
            elif plat == 1:
                txt = raw.decode("latin-1")
            else:
                continue
            txt = txt.strip()
            if not txt:
                continue
            if name_id == 16:
                fams16.append(txt)
            elif name_id == 1:
                fams1.append(txt)
            elif name_id in (2, 17):
                subfams.append(txt)
        fams = list(dict.fromkeys(fams16 + fams1))
        if not fams:
            return None
        weight = 400
        italic = False
        if "OS/2" in recs:
            ooff, olen = recs["OS/2"]
            if ooff + 6 <= len(data):
                w = _font_u16(data, ooff + 4)
                if 1 <= w <= 1000:
                    weight = w
            if ooff + 64 <= len(data):
                fs_sel = _font_u16(data, ooff + 62)
                if fs_sel & 0x0001 or fs_sel & 0x0200:
                    italic = True
        if "head" in recs:
            hoff, hlen = recs["head"]
            if hoff + 46 <= len(data):
                if _font_u16(data, hoff + 44) & 0x0002:
                    italic = True
        sub = " ".join(subfams).lower()
        if "italic" in sub or "oblique" in sub:
            italic = True
        return (fams, weight, italic)
    def _font_file_entries(data):
        # [(family_lower, weight, italic)] for every sub-font in the
        # file bytes (a TrueType Collection yields one entry per
        # sub-font; an sfnt font yields one), or [] when the file
        # cannot be parsed. WOFF files are not indexed (system font
        # directories essentially never contain them; a family that
        # only exists as WOFF resolves to "not installed").
        # (FIX-R18.)
        try:
            if not data or len(data) < 12:
                return []
            out = []
            if data[:4] == b"ttcf":
                if len(data) < 12:
                    return []
                n = _font_u32(data, 8)
                for i in range(n):
                    if 12 + 4 * i + 4 > len(data):
                        break
                    off = _font_u32(data, 12 + 4 * i)
                    ent = _parse_font_name_table(data, off)
                    if ent is not None:
                        fams, w, it = ent
                        for f in fams:
                            out.append((f.lower(), w, it))
                return out
            if data[:4] in (b"\x00\x01\x00\x00", b"true", b"OTTO"):
                ent = _parse_font_name_table(data, 0)
                if ent is None:
                    return []
                fams, w, it = ent
                return [(f.lower(), w, it) for f in fams]
            return []
        except (IndexError, ValueError, TypeError):
            return []
    def _system_font_index():
        # {family_lower: [(weight, italic, path)]} for every font file
        # found in the system font directories, cached at module level
        # for the life of the process (the scan reads only the
        # name/OS/2/head tables, and runs lazily — only when a generic
        # family or an unregistered family name actually needs
        # resolving). (FIX-R18.)
        global _SYS_FONT_INDEX
        if _SYS_FONT_INDEX is not None:
            return _SYS_FONT_INDEX
        import os
        index = {}
        dirs = ["/usr/share/fonts", "/usr/local/share/fonts"]
        home = os.environ.get("HOME") or ""
        if home:
            dirs.append(os.path.join(home, ".fonts"))
            dirs.append(os.path.join(home, ".local", "share", "fonts"))
        for d in dirs:
            if not os.path.isdir(d):
                continue
            try:
                walker = os.walk(d)
            except Exception:
                continue
            for root, _dn, files in walker:
                for fn in files:
                    if not fn.lower().endswith((".ttf", ".otf", ".ttc")):
                        continue
                    path = os.path.join(root, fn)
                    try:
                        with open(path, "rb") as fh:
                            data = fh.read()
                    except Exception:
                        continue
                    for fam, w, it in _font_file_entries(data):
                        index.setdefault(fam, []).append((w, it, path))
        _SYS_FONT_INDEX = index
        return index
    def _resolve_system_font(fam, weight, style):
        # The installed system font for family `fam` (best weight/
        # style match, with the curated fontconfig-style aliases in
        # _FONT_ALIASES as a fallback), as (font, True), or (None,
        # False) when no file is installed for the family (the browser
        # skips it), or (None, True) when the best-matching file
        # cannot be parsed (the browser would use it — unjudgeable,
        # fail-closed). Parsed fonts are cached by path at module
        # level. (FIX-R18.)
        index = _system_font_index()
        cands = [(w, it, path, 0) for (w, it, path) in index.get(fam, ())]
        for alias in _FONT_ALIASES.get(fam, ()):
            for (w, it, path) in index.get(alias, ()):
                cands.append((w, it, path, 1))
        if not cands:
            return (None, False)
        wnum = _font_weight_number(weight)
        want_it = False
        if style:
            s0 = style.strip().lower().split()[0]
            want_it = s0 in ("italic", "oblique")
        best = None
        best_score = None
        for w, it, path, alias_pen in cands:
            score = 0
            if w == wnum:
                score += 2
            elif abs(w - wnum) <= 100:
                score += 1
            if it == want_it:
                score += 1
            score -= alias_pen
            if best_score is None or score > best_score:
                best_score = score
                best = path
        if best is None:
            return (None, False)
        if best in _SYS_FONT_CACHE:
            return (_SYS_FONT_CACHE[best], True)
        try:
            with open(best, "rb") as fh:
                data = fh.read()
        except Exception:
            _SYS_FONT_CACHE[best] = None
            return (None, True)
        font = _parse_font_bytes(data)
        _SYS_FONT_CACHE[best] = font
        return (font, True)
    def _resolve_generic_font(fam, weight, style):
        # The installed system font for generic family `fam`, via the
        # curated preference list in _GENERIC_FONT_MAP, as (font,
        # True), or (None, False) when no candidate is installed, or
        # (None, True) when the first installed candidate cannot be
        # parsed (the browser would use it — fail-closed).
        # (FIX-R18.)
        for name in _GENERIC_FONT_MAP.get(fam, ()):
            font, installed = _resolve_system_font(name, weight, style)
            if installed:
                return (font, True)
        return (None, False)
    def _deciding_font_for_char(ch, families, fontfaces, weight, style):
        # The font that decides character `ch` under the font-family
        # list `families` (CSS fallback: the first font in the list
        # that has the character), as (font, "ok"), (None,
        # "unjudgeable") when the deciding font cannot be judged (an
        # @font-face whose font is None, or an installed system font
        # that cannot be parsed — the browser would use it), or (None,
        # "none") when no listed font has the character. A generic
        # family or a name with no @font-face rule resolves through
        # the system-font index; a name that is not installed is
        # skipped (the browser skips it too). (FIX-R18.)
        code = ord(ch)
        for fam in families:
            if fam in _GENERIC_FAMILIES:
                font, resolved = _resolve_generic_font(fam, weight, style)
                if not resolved or font is None:
                    return (None, "unjudgeable")
                if font["cmap"].get(code) is None:
                    continue
                return (font, "ok")
            faces = fontfaces.get(fam)
            if not faces:
                font, installed = _resolve_system_font(fam, weight, style)
                if not installed:
                    continue
                if font is None:
                    return (None, "unjudgeable")
                if font["cmap"].get(code) is None:
                    continue
                return (font, "ok")
            face = _font_face_match(faces, weight, style)
            if face is None:
                continue
            if not _font_face_covers(face, code):
                continue
            font = face.get("font")
            if font is None:
                return (None, "unjudgeable")
            if font["cmap"].get(code) is None:
                continue
            return (font, "ok")
        return (None, "none")
    def _font_glyph_area_cached(font, gid):
        # The net filled area of glyph `gid` (square font units), or
        # None when it cannot be judged — computed lazily and cached
        # on the font object, so only the glyphs actually queried are
        # resolved. (FIX-R18: replaces the eager per-glyph "area"
        # dict built by _parse_sfnt_tables.)
        cache = font.get("area_cache")
        if cache is None:
            cache = font["area_cache"] = {}
        if gid in cache:
            return cache[gid]
        area = _font_glyph_area(font["glyf"], font["loca"], gid,
                                font["num_glyphs"])
        cache[gid] = area
        return area
    def _font_glyph_pixel_visible(font, gid, fs_px):
        # True when glyph `gid` covers at least one rasterised pixel
        # at the effective font size: coverage = area (square font
        # units) * (fs_px / upm)^2 >= 1 px^2. An unknown area,
        # units-per-em or font size fails closed. (FIX-R18.)
        area = _font_glyph_area_cached(font, gid)
        if area is None:
            return False
        upm = font.get("upm")
        if upm is None or upm <= 0 or fs_px is None or fs_px <= 0:
            return False
        return area * (fs_px / upm) ** 2 >= 1.0
    def _shape_text_visible(text, families, fontfaces, weight, style, fs_px, enabled, optical_sizing):
        # True when the formal text `text` (a finding marker or an
        # evidence line) survives OpenType shaping as visible glyphs:
        # each whitespace-delimited word is split into runs of
        # characters decided by the same font, shaped with the enabled
        # features, and every shaped glyph must cover at least one
        # rasterised pixel. False when the text cannot be judged
        # visible: an unjudgeable deciding font, an unparseable GSUB,
        # an unmodelled substitution, a contextual rule that could
        # match, an invisible shaped glyph, or a variable font with an
        # opsz axis under auto optical sizing (the default). Only the
        # formal marker/evidence strings are shaped: the descriptive
        # prose is verified by DOM text matching, as in all previous
        # rounds. (FIX-R18.)
        for word in text.split():
            runs = []
            for ch in word:
                font, status = _deciding_font_for_char(ch, families, fontfaces,
                                                       weight, style)
                if status != "ok":
                    return False
                if runs and runs[-1][0] is font:
                    runs[-1][1].append(ch)
                else:
                    runs.append((font, [ch]))
            for font, chars in runs:
                if optical_sizing != "none" and font.get("has_opsz"):
                    return False
                if font.get("gsub_bad"):
                    return False
                glyphs = [font["cmap"][ord(c)] for c in chars]
                gsub = font.get("gsub")
                if gsub is not None:
                    shaped = _apply_gsub(
                        glyphs, enabled, gsub,
                        lambda g: _font_glyph_pixel_visible(font, g, fs_px))
                    if shaped is None:
                        return False
                else:
                    shaped = glyphs
                for g in shaped:
                    if not _font_glyph_pixel_visible(font, g, fs_px):
                        return False
        return True
    def _parse_font_bytes(data):
        # Parse font bytes into a font object (see
        # _parse_sfnt_tables), or None when the font cannot be
        # parsed or its outlines cannot be judged. TrueType and
        # OpenType-with-glyf (sfnt) and WOFF (zlib-compressed
        # tables) are supported. CFF outlines (OTTO), WOFF2
        # (Brotli is not in the standard library) and unknown
        # formats return None (fail-closed: the font is
        # unjudgeable, never assumed visible).
        if not data or len(data) < 12:
            return None
        if data[:4] == b"wOFF":
            import zlib
            if len(data) < 44:
                return None
            num_tables = _font_u16(data, 12)
            tables = {}
            for i in range(num_tables):
                base = 44 + 20 * i
                if base + 20 > len(data):
                    return None
                tag = data[base:base + 4].decode("latin-1")
                off = _font_u32(data, base + 4)
                comp_len = _font_u32(data, base + 8)
                orig_len = _font_u32(data, base + 12)
                if off + comp_len > len(data):
                    return None
                raw = data[off:off + comp_len]
                if comp_len != orig_len:
                    try:
                        raw = zlib.decompress(raw)
                    except Exception:
                        return None
                tables[tag] = raw
            return _parse_sfnt_tables(tables)
        if data[:4] in (b"\x00\x01\x00\x00", b"true", b"OTTO"):
            if data[:4] == b"OTTO":
                return None
            num_tables = _font_u16(data, 4)
            tables = {}
            for i in range(num_tables):
                base = 12 + 16 * i
                if base + 16 > len(data):
                    return None
                tag = data[base:base + 4].decode("latin-1")
                off = _font_u32(data, base + 8)
                length = _font_u32(data, base + 12)
                if off + length > len(data):
                    return None
                tables[tag] = data[off:off + length]
            return _parse_sfnt_tables(tables)
        return None
    _GENERIC_FAMILIES = frozenset((
        "serif", "sans-serif", "monospace", "cursive", "fantasy",
        "system-ui", "ui-serif", "ui-sans-serif", "ui-monospace",
        "ui-rounded", "emoji", "math", "fangsong",
    ))
    _FONT_FEATURE_PROPS = ("font-feature-settings", "font-variant",
        "font-variant-ligatures", "font-variant-caps", "font-variant-numeric",
        "font-variant-east-asian", "font-variant-alternates", "font-variant-position")
    # FIX-R18: the font-variant longhand token maps (each value is a
    # tuple of ("+", tag) / ("-", tag) operations on the enabled
    # feature set), their feature groups, and the groups' initial
    # (on) members. font-variant-alternates tokens are parsed by
    # _fv_alternate_actions; its group is _FV_ALT_GROUP.
    _FV_LIG = {"common-ligatures": (("+", "liga"), ("+", "clig")),
        "no-common-ligatures": (("-", "liga"), ("-", "clig")),
        "discretionary-ligatures": (("+", "dlig"),),
        "no-discretionary-ligatures": (("-", "dlig"),),
        "historical-ligatures": (("+", "hlig"),),
        "no-historical-ligatures": (("-", "hlig"),),
        "contextual": (("+", "calt"),), "no-contextual": (("-", "calt"),)}
    _FV_CAPS = {"small-caps": (("+", "smcp"),),
        "all-small-caps": (("+", "smcp"), ("+", "c2sc")),
        "petite-caps": (("+", "pcap"),),
        "all-petite-caps": (("+", "pcap"), ("+", "c2pc")),
        "unicase": (("+", "unic"),), "titling-caps": (("+", "titl"),)}
    _FV_NUM = {"lining-nums": (("+", "lnum"),),
        "oldstyle-nums": (("+", "onum"),),
        "proportional-nums": (("+", "pnum"),),
        "tabular-nums": (("+", "tnum"),),
        "diagonal-fractions": (("+", "frac"),),
        "stacked-fractions": (("+", "afrc"),),
        "ordinal": (("+", "ordn"),), "slashed-zero": (("+", "zero"),)}
    _FV_EA = {"jis78": (("+", "jp78"),), "jis83": (("+", "jp83"),),
        "jis90": (("+", "jp90"),), "jis04": (("+", "jp04"),),
        "simplified": (("+", "smpl"),), "traditional": (("+", "trad"),),
        "full-width": (("+", "fwid"),), "proportional-width": (("+", "pwid"),),
        "ruby": (("+", "ruby"),)}
    _FV_POS = {"sub": (("+", "subs"),), "super": (("+", "sups"),)}
    _FV_LIG_GROUP = ("liga", "clig", "dlig", "hlig", "calt")
    _FV_CAPS_GROUP = ("smcp", "c2sc", "pcap", "c2pc", "unic", "titl")
    _FV_NUM_GROUP = ("lnum", "onum", "pnum", "tnum", "frac", "afrc", "ordn", "zero")
    _FV_EA_GROUP = ("jp78", "jp83", "jp90", "jp04", "smpl", "trad", "fwid", "pwid", "ruby")
    _FV_POS_GROUP = ("subs", "sups")
    _FV_ALT_GROUP = ("hist", "salt") + tuple("ss%02d" % n for n in range(0, 21)) + tuple("cv%02d" % n for n in range(1, 100)) + ("swsh", "ornm", "nalt")
    # FIX-R18: the curated generic-family preference lists used to
    # resolve a generic family to an installed system font (in
    # order; the first installed candidate wins — the same order a
    # fontconfig-style matcher would prefer on this system), and the
    # fontconfig-style aliases for well-known named families whose
    # metric-compatible substitutes ship under a different family
    # name (Arial -> Liberation Sans, Times New Roman -> Liberation
    # Serif, Courier New -> Liberation Mono, ...). Both are
    # approximations of the platform font matcher, documented as
    # such: a family that resolves to no installed font is
    # unjudgeable for a generic (fail-closed) and skipped for a named
    # family (the browser skips it too).
    _GENERIC_FONT_MAP = {
        "serif": ("dejavu serif", "liberation serif", "noto serif",
                  "times new roman", "times", "georgia"),
        "sans-serif": ("dejavu sans", "liberation sans", "noto sans",
                       "arial", "helvetica", "verdana"),
        "monospace": ("dejavu sans mono", "liberation mono",
                      "noto sans mono", "courier new", "courier"),
        "cursive": ("urw chancery l", "comic sans ms", "dejavu sans"),
        "fantasy": ("dejavu sans",),
        "system-ui": ("dejavu sans", "liberation sans", "noto sans"),
        "ui-serif": ("dejavu serif", "liberation serif", "noto serif"),
        "ui-sans-serif": ("dejavu sans", "liberation sans", "noto sans"),
        "ui-monospace": ("dejavu sans mono", "liberation mono",
                         "noto sans mono"),
        "ui-rounded": ("dejavu sans", "liberation sans", "noto sans"),
        "emoji": ("noto color emoji", "dejavu sans"),
        "math": ("dejavu serif", "liberation serif", "noto serif math"),
        "fangsong": ("noto serif cjk sc", "dejavu serif"),
    }
    _FONT_ALIASES = {
        "arial": ("liberation sans", "dejavu sans"),
        "helvetica": ("liberation sans", "dejavu sans"),
        "times new roman": ("liberation serif", "dejavu serif"),
        "times": ("liberation serif", "dejavu serif"),
        "courier new": ("liberation mono", "dejavu sans mono"),
        "courier": ("liberation mono", "dejavu sans mono"),
        "verdana": ("dejavu sans",),
        "georgia": ("dejavu serif",),
        "trebuchet ms": ("dejavu sans",),
        "tahoma": ("dejavu sans",),
        "comic sans ms": ("dejavu sans",),
        "impact": ("dejavu sans",),
    }
    def _split_family_list(value):
        # A font-family value into a list of lowercased family
        # names (quotes stripped; a generic family stays as its
        # keyword). "inherit"/"initial"/"unset" are not family
        # names and yield an empty list.
        out = []
        for part in _split_top_commas(value):
            nm = part.strip()
            if len(nm) >= 2 and nm[0] == nm[-1] and nm[0] in ("\"", "'"):
                nm = nm[1:-1]
            nm = nm.strip().lower()
            if nm:
                out.append(nm)
        return out
    def _font_face_src_urls(src):
        # The url() arguments of an @font-face src value, in
        # order, as (kind, value) where kind is "url" or "local"
        # (a local() name is not a fetchable resource). A data
        # URI's comma is inside its url(), so the src is scanned
        # for url()/local() functions rather than split on commas.
        out = []
        i = 0
        n = len(src)
        while i < n:
            m = re.search(r"(url|local)\s*\(", src[i:], re.IGNORECASE)
            if not m:
                break
            kind = m.group(1).lower()
            j = i + m.end()
            if j < n and src[j] in ("\"", "'"):
                q = src[j]
                k = j + 1
                while k < n and src[k] != q:
                    if src[k] == "\\" and k + 1 < n:
                        k += 1
                    k += 1
                out.append((kind, src[j + 1:k]))
                i = k + 1
                continue
            depth = 1
            k = j
            while k < n and depth > 0:
                if src[k] == "\\" and k + 1 < n:
                    k += 2
                    continue
                if src[k] == "(":
                    depth += 1
                elif src[k] == ")":
                    depth -= 1
                k += 1
            out.append((kind, src[j:k - 1].strip()))
            i = k
        return out
    def _font_data_uri_font(uri):
        # A data: URI into a parsed font object, or None when it
        # is not a parseable font (a corrupt payload, an unknown
        # format).
        header, _, payload = uri[5:].partition(",")
        if not payload:
            return None
        raw = None
        if header.rstrip().lower().endswith(";base64"):
            try:
                import base64
                raw = base64.b64decode(payload, validate=False)
            except Exception:
                return None
        else:
            try:
                import urllib.parse
                raw = urllib.parse.unquote_to_bytes(payload)
            except Exception:
                return None
        if raw is None:
            return None
        return _parse_font_bytes(raw)
    def _font_face_src_font(src):
        # Resolve an @font-face src value to a parsed font object,
        # or None when the font is unjudgeable: the src has no
        # data URI that parses (a corrupt data URI, an external
        # URL that cannot be fetched, a local() name, an unknown
        # format). Sources are tried in order, as the browser
        # does: the first data URI that parses wins; a corrupt
        # data URI falls through to the next source; a non-data
        # URL or a local() name makes the face unjudgeable (the
        # browser would try it, and it cannot be fetched or
        # verified here) — fail-closed.
        if not src:
            return None
        for kind, val in _font_face_src_urls(src):
            if kind == "local":
                return None
            if kind == "url":
                if val.lower().startswith("data:"):
                    font = _font_data_uri_font(val)
                    if font is not None:
                        return font
                    continue
                return None
        return None
    def _parse_unicode_range(value):
        # A unicode-range descriptor into [(lo, hi)] codepoint
        # ranges, or None for "all" (no descriptor, or every part
        # malformed — an invalid descriptor is dropped by the
        # browser, so the face covers everything). A malformed
        # part is skipped; "U+XXXX?" wildcards expand to the
        # range they denote.
        if not value:
            return None
        out = []
        for part in _split_top_commas(value):
            p = part.strip().upper()
            if not p.startswith("U+"):
                continue
            body = p[2:]
            if "?" in body:
                if "-" in body:
                    continue
                lo_s = body.replace("?", "0")
                hi_s = body.replace("?", "F")
                try:
                    out.append((int(lo_s, 16), int(hi_s, 16)))
                except ValueError:
                    continue
                continue
            if "-" in body:
                lo_s, hi_s = body.split("-", 1)
                try:
                    out.append((int(lo_s, 16), int(hi_s, 16)))
                except ValueError:
                    continue
            else:
                try:
                    v = int(body, 16)
                    out.append((v, v))
                except ValueError:
                    continue
        return out if out else None
    def _font_face_weight_range(desc):
        # A font-weight descriptor ("400", "400 700", "normal",
        # "bold") into (lo, hi), or (1, 1000) when it cannot be
        # parsed (the face then matches any weight).
        if not desc:
            return (400, 400)
        toks = desc.strip().lower().split()
        nums = []
        for t in toks:
            if t == "normal":
                nums.append(400)
            elif t == "bold":
                nums.append(700)
            else:
                try:
                    nums.append(int(t))
                except ValueError:
                    return (1, 1000)
        if not nums:
            return (1, 1000)
        if len(nums) == 1:
            return (nums[0], nums[0])
        return (min(nums), max(nums))
    def _font_weight_number(value):
        # An element's font-weight into a number ("normal" 400,
        # "bold" 700, "bolder"/"lighter" approximated as 700/300
        # — the parent's weight is not tracked here, a documented
        # approximation), or 400 when it cannot be parsed.
        if not value:
            return 400
        v = value.strip().lower()
        if v == "normal":
            return 400
        if v == "bold":
            return 700
        if v == "bolder":
            return 700
        if v == "lighter":
            return 300
        try:
            return int(v)
        except ValueError:
            return 400
    def _font_face_match(faces, weight, style):
        # The @font-face whose weight/style best match the
        # element's (weight in the face's range scores 2, style
        # matching scores 1); ties go to the first in document
        # order. A face with no weight/style descriptor defaults
        # to normal/400.
        best = None
        best_score = -1
        wnum = _font_weight_number(weight)
        s = (style or "normal").strip().lower().split()[0] if style else "normal"
        for face in faces:
            lo, hi = face.get("weight_range", (400, 400))
            fstyle = (face.get("style") or "normal").strip().lower().split()[0] if face.get("style") else "normal"
            score = (2 if lo <= wnum <= hi else 0) + (1 if fstyle == s else 0)
            if score > best_score:
                best = face
                best_score = score
        return best
    def _font_face_covers(face, code):
        ranges = face.get("unicode_range")
        if not ranges:
            return True
        return any(lo <= code <= hi for lo, hi in ranges)
    def _first_font_x_ratio(family_raw, fontfaces, weight, style):
        # The x-height / font-size ratio (OS/2 sxHeight / units-per-em)
        # of the first available font in `family_raw`, or None when it
        # cannot be determined. A generic family or a name with no
        # @font-face rule resolves through the system-font index
        # (FIX-R18: no longer "unknown" by definition — when the
        # installed font has OS/2 sxHeight its ratio is known); a
        # family that is not installed falls through to the next
        # family; a face whose font cannot be parsed is unjudgeable
        # (the browser would use it); a font without OS/2 sxHeight
        # has no known ratio. (FIX-R17: feeds font-size-adjust.)
        if not family_raw:
            return None
        families = _split_family_list(family_raw)
        for fam in families:
            if fam in _GENERIC_FAMILIES:
                font, resolved = _resolve_generic_font(fam, weight, style)
                if not resolved or font is None:
                    return None
                upm = font.get("upm")
                xh = font.get("x_height")
                if upm is None or upm <= 0 or xh is None:
                    return None
                return xh / upm
            faces = fontfaces.get(fam)
            if not faces:
                font, installed = _resolve_system_font(fam, weight, style)
                if not installed:
                    continue
                if font is None:
                    return None
                upm = font.get("upm")
                xh = font.get("x_height")
                if upm is None or upm <= 0 or xh is None:
                    return None
                return xh / upm
            face = _font_face_match(faces, weight, style)
            if face is None:
                continue
            font = face.get("font")
            if font is None:
                return None
            upm = font.get("upm")
            xh = font.get("x_height")
            if upm is None or upm <= 0 or xh is None:
                return None
            return xh / upm
        return None
    def _resolve_font_size_adjust(fs_px, fsa_raw, family_raw, fontfaces, weight, style, custom):
        # The effective font size in px after font-size-adjust, as
        # (size, unknown). font-size-adjust rescales the font so its
        # x-height equals the adjust value times the font size:
        # effective size = fs_px * N / ratio, where ratio is the
        # first available font's x-height ratio. "none", a missing
        # value and "from-font" leave the size unchanged (from-font
        # takes the aspect from the font itself, so the rescale is
        # the identity for the font used — the first-available vs
        # used-font mismatch is a disclosed residual). A value of
        # 0 makes the effective size 0 whatever the ratio. A
        # positive number with an unknown ratio (a system font, or
        # a face without OS/2 sxHeight) fails closed, as do the
        # two-value metric-keyword syntax, an unresolvable var()
        # or math, and any other unparseable value. (FIX-R17.)
        if fsa_raw is None:
            return (fs_px, False)
        resolved, ok = _resolve_value(fsa_raw, custom)
        if not ok:
            return (None, True)
        v = _clean_val(resolved)
        if _has_math(v):
            return (None, True)
        if v in ("none", "from-font"):
            return (fs_px, False)
        parts = v.split()
        if len(parts) != 1:
            return (None, True)
        lv = _len_value(parts[0])
        if lv is None or lv[1] != "":
            return (None, True)
        num = lv[0]
        if num == 0.0:
            return (0.0, False)
        if num < 0:
            return (None, True)
        ratio = _first_font_x_ratio(family_raw, fontfaces, weight, style)
        if ratio is None:
            return (None, True)
        return (fs_px * num / ratio, False)

    def _font_char_visible(ch, families, fontfaces, weight, style, fs_px=None):
        # True when character `ch` renders visibly under the
        # font-family list `families` (see _font_family_hides): the
        # first font in the list that has the character decides (see
        # _deciding_font_for_char). A font that cannot be judged but
        # could match the character — an @font-face whose font is None
        # (a corrupt data URI, an external URL that cannot be fetched,
        # an unknown format such as WOFF2/CFF), or an installed system
        # font that cannot be parsed — makes the character unjudgeable
        # and therefore invisible (fail-closed). It is skipped only
        # when it cannot match the character (its unicode-range does
        # not cover it, it has no glyph for it, or it is not installed)
        # or when an earlier font already decided the character.
        # FIX-R17: positive fill area is NOT a visibility proof. The
        # glyph must cover at least one rasterised pixel at the
        # effective font size: coverage = area (square font units) *
        # (fs_px / upm)^2 >= 1 px^2. A 1 font-unit glyph at 16px with
        # upm 1000 covers 0.000256 px^2 — no pixel — so it is
        # invisible. An unknown area, units-per-em or font size fails
        # closed. FIX-R18: generic families and family names with no
        # @font-face rule are NO LONGER trusted visible — they resolve
        # through the system-font index and are judged on the actual
        # font bytes (see _deciding_font_for_char); a family that
        # cannot be resolved is unjudgeable, hence invisible.
        font, status = _deciding_font_for_char(ch, families, fontfaces,
                                               weight, style)
        if status != "ok":
            return False
        return _font_glyph_pixel_visible(font, font["cmap"][ord(ch)], fs_px)
    def _font_family_hides(family_raw, font_chars, fontfaces, weight="normal", style="normal", fs_px=None, features=None, optical_sizing=None):
        # True when the finding/evidence text is invisible under the
        # font-family list `family_raw`, by either of two tests. (1)
        # Per-character pixel visibility (see _font_char_visible): the
        # element is hidden when NO character in `font_chars` renders
        # visibly (a font that cannot be judged but could match makes
        # its characters unjudgeable, hence hidden; generic families
        # and unregistered names resolve through the system-font index
        # — FIX-R18 — they are no longer trusted visible). (2)
        # Marker-level shaping (see _shape_text_visible): the formal
        # finding markers ("FINDING-1", "FINDING-2") and evidence
        # lines ("EVIDENCE: app.py", "EVIDENCE: module.py") must
        # survive OpenType substitution as visible glyphs under the
        # enabled features `features` (a frozenset, or None when the
        # feature set could not be resolved — unjudgeable, hence
        # hidden). `optical_sizing` is the effective font-optical-
        # sizing value ("auto"/"none"/None; None means not declared,
        # i.e. auto). The empty character set never hides. Note: the
        # character set is the union of the finding/evidence text; an
        # element whose own text is only a subset of it can be
        # under-hidden when a font hides only some characters.
        # `fs_px` is the effective font size in px (after
        # font-size-adjust); it is passed to the pixel-coverage check
        # (FIX-R17). None means the size could not be determined,
        # which fails closed there.
        if not font_chars or not family_raw:
            return False
        families = _split_family_list(family_raw)
        if not families:
            return False
        for ch in font_chars:
            if _font_char_visible(ch, families, fontfaces, weight, style, fs_px):
                break
        else:
            return True
        if features is None:
            return True
        for text in ("FINDING-1", "FINDING-2", "EVIDENCE: app.py",
                     "EVIDENCE: module.py"):
            if not _shape_text_visible(text, families, fontfaces, weight,
                                       style, fs_px, features, optical_sizing):
                return True
        return False
    def _parse_font_face(body):
        # An @font-face rule body into a face dict
        # {"family": lowercased name, "weight_range": (lo, hi),
        # "style": style descriptor, "unicode_range": [(lo, hi)]
        # or None, "font": parsed font object or None}, or None
        # when the rule is invalid (no font-family, or no src —
        # the browser ignores it, so the family is not defined).
        # A src that cannot be resolved yields "font": None
        # (unjudgeable, fail-closed at use).
        decls = dict(_decl_pairs(body))
        fam_raw = decls.get("font-family")
        src = decls.get("src")
        if not fam_raw or not src:
            return None
        fams = _split_family_list(fam_raw)
        if not fams:
            return None
        return {
            "family": fams[0],
            "weight_range": _font_face_weight_range(decls.get("font-weight")),
            "style": decls.get("font-style"),
            "unicode_range": _parse_unicode_range(decls.get("unicode-range")),
            "font": _font_face_src_font(src),
        }
    def _parse_stylesheet(css, parent_sel="", order=None, layers=None, layer="", keyframes=None, fontfaces=None):
        # Parse a stylesheet into (entries, uncertain). Each entry is
        # (chain, declarations, specificity, order, layer_rank): a
        # selector chain with its raw declaration text, where
        # layer_rank is the layer's rank TUPLE in the layer tree
        # (FIX-R14: a path of sibling indices, e.g. a=(0,),
        # a.inner=(0, 0); lexicographic comparison is the tree's
        # pre-order), or None for an unlayered rule. `layers` is
        # the shared registry ({"ranks": {name: rank tuple},
        # "kids": {parent: [children]}}) and `layer` is the current
        # layer context ("" for unlayered). `keyframes` is the
        # shared @keyframes registry ({lowercased name: [(selector,
        # declarations), ...]}); a later definition of the same
        # name replaces the earlier one. `fontfaces` is the
        # shared @font-face registry ({lowercased family name:
        # [face, ...]} in document order); @font-face rules are
        # parsed into it (FIX-R15: an empty-glyph or unjudgeable
        # font hides the text that uses it, so @font-face cannot
        # be skipped). Nested rules are expanded
        # against parent_sel; @media, @supports, @container, @scope
        # and @-moz-document are recursed into (their
        # conditions/preludes are ignored, so their inner rules
        # apply document-wide — an over-approximation that can only
        # hide more); @layer blocks register their layer and recurse
        # with it as the context, and @layer statements ("@layer a,
        # b;") register the named layers in document order (FIX-R13:
        # the layer ORDER is the cascade, so it must be recorded,
        # not flattened away — an unlayered rule beats a layered
        # one, and for !important declarations the order reverses);
        # @keyframes blocks are parsed (FIX-R14: an animation's
        # final keyframe can hide the element, so they cannot be
        # skipped — the FIX-R13 claim that @keyframes "cannot hide
        # an element" is wrong) and stored in `keyframes`;
        # @page, @counter-style and @property are skipped (they
        # cannot hide an element); @font-face rules are parsed
        # into `fontfaces` (FIX-R15); @import (via
        # _css_rules) and any other at-rule, any unparseable
        # selector or rule body, and any '&' without a parent make
        # uncertain=True (fail-closed).
        # FIX-R11: the FIX-R10 text claimed an unparseable stylesheet
        # fails closed, but unknown at-rules were silently skipped;
        # they now set uncertain=True, and the document and the
        # FIX_R11.md record agree.
        if order is None:
            order = [0]
        if layers is None:
            layers = {"ranks": {}, "kids": {}}
        if keyframes is None:
            keyframes = {}
        if fontfaces is None:
            fontfaces = {}
        entries = []
        uncertain = False
        css = _strip_css_comments(css)
        items, bad, import_seen = _css_rules(css)
        if bad:
            return [], True
        if import_seen:
            uncertain = True
        for kind, *rest in items:
            if kind == "stmt":
                stmt = rest[0].strip()
                if stmt.lower().startswith("@layer"):
                    names = stmt[len("@layer"):].strip()
                    if not names:
                        uncertain = True
                        continue
                    for nm in [x.strip() for x in names.split(",")]:
                        if not _layer_name_ok(nm):
                            uncertain = True
                            continue
                        _layer_register(layers, layer + "." + nm if layer else nm)
                continue
            sel, body = rest
            s = sel.strip()
            if not s:
                continue
            if s.startswith("@"):
                toks = s.split(None, 1)
                name = toks[0].lower() if toks else ""
                if name in ("@media", "@supports", "@container", "@scope", "@-moz-document"):
                    sub, sub_bad = _parse_stylesheet(body, parent_sel, order, layers, layer, keyframes, fontfaces)
                    entries.extend(sub)
                    uncertain = uncertain or sub_bad
                elif name == "@layer":
                    prelude = toks[1].strip() if len(toks) > 1 else ""
                    if not prelude or "," in prelude or not _layer_name_ok(prelude):
                        uncertain = True
                        continue
                    full = layer + "." + prelude if layer else prelude
                    _layer_register(layers, full)
                    sub, sub_bad = _parse_stylesheet(body, parent_sel, order, layers, full, keyframes, fontfaces)
                    entries.extend(sub)
                    uncertain = uncertain or sub_bad
                elif name.endswith("keyframes"):
                    # FIX-R14: parse the @keyframes body into the
                    # shared registry. The name is stored
                    # lowercased (keyframe names are matched
                    # case-insensitively here — a documented
                    # simplification). A later definition of the
                    # same name replaces the earlier one. Any
                    # unparseable keyframe block, nested rule or
                    # unknown selector makes the document
                    # uncertain (fail-closed).
                    kname = toks[1].strip() if len(toks) > 1 else ""
                    if kname.startswith(('"', "'")) and len(kname) >= 2 and kname.endswith(kname[0]):
                        kname = kname[1:-1]
                    if not kname:
                        uncertain = True
                        continue
                    kitems, kbad, _kimp = _css_rules(body)
                    if kbad:
                        uncertain = True
                        continue
                    frames = []
                    for kkind, *krest in kitems:
                        if kkind == "stmt":
                            uncertain = True
                            continue
                        ksel, kbody = krest
                        kdecls, knested, knbad = _split_rule_body(kbody)
                        if knbad or knested:
                            uncertain = True
                            continue
                        for kpart in _split_top_commas(ksel):
                            frames.append((kpart.strip().lower(), kdecls))
                    keyframes[kname.lower()] = frames
                elif name == "@font-face":
                    # FIX-R15: parse the @font-face rule into
                    # the shared registry (a later @font-face
                    # for the same family appends — the face
                    # match picks by weight/style). An invalid
                    # rule (no family, no src) is ignored.
                    face = _parse_font_face(body)
                    if face is not None:
                        fontfaces.setdefault(face["family"], []).append(face)
                elif name in ("@page", "@counter-style", "@property"):
                    continue
                else:
                    uncertain = True
                continue
            sel2 = _combine_selector(parent_sel, s) if parent_sel else s
            if sel2 is None:
                uncertain = True
                continue
            decls, nested, nbad = _split_rule_body(body)
            if nbad:
                uncertain = True
                continue
            layer_rank = layers["ranks"].get(layer) if layer else None
            for part in _split_top_commas(sel2):
                chain = _parse_selector_chain(part.strip())
                if chain is None:
                    uncertain = True
                elif chain == "PSEUDO":
                    continue
                else:
                    entries.append((chain, decls, _specificity(chain), order[0], layer_rank))
                    order[0] += 1
            for nsel, nbody in nested:
                sub, sub_bad = _parse_stylesheet(nsel + "{" + nbody + "}", parent_sel=sel2, order=order, layers=layers, layer=layer, keyframes=keyframes, fontfaces=fontfaces)
                entries.extend(sub)
                uncertain = uncertain or sub_bad
        return entries, uncertain
    def _collect_stylesheets(s):
        # Collect stylesheet entries from every <style> element in
        # the (comment-stripped) text. A <style> inside a <script>,
        # a fence or a <template> is collected anyway: that can only
        # hide more, never less. A literal '<style' inside an
        # attribute value is likewise collected (the tag there fails
        # to parse as a real style element only when its markup is
        # malformed); over-hiding there is fail-closed. Returns
        # (entries, uncertain, keyframes, fontfaces); `order`, the layer
        # registry and the @keyframes registry are shared across
        # <style> blocks so document order, layer declaration order
        # and keyframe definitions are preserved (FIX-R13, FIX-R14).
        # The @font-face registry is likewise shared (FIX-R15).
        entries = []
        uncertain = False
        order = [0]
        layers = {"ranks": {}, "kids": {}}
        keyframes = {}
        fontfaces = {}
        for m in re.finditer(r"<style(?![A-Za-z0-9-])", s, re.IGNORECASE):
            tag = _parse_html_tag(s, m.start())
            if tag is None or tag[2] or tag[1] != "style":
                continue
            close = _find_raw_close(s, tag[0], "style")
            if close is None:
                body = s[tag[0]:]
            else:
                body = s[tag[0]:close[0]]
            sub, sub_bad = _parse_stylesheet(body, order=order, layers=layers, keyframes=keyframes, fontfaces=fontfaces)
            entries.extend(sub)
            uncertain = uncertain or sub_bad
        return entries, uncertain, keyframes, fontfaces
    def _doc_custom(entries):
        # Custom property definitions that apply document-wide: rules
        # whose selector is a bare 'html' or 'body' tag. The cascade
        # is !important first, then layer, then inline, then
        # specificity, then document order (FIX-R12, FIX-R13).
        best = {}
        for chain, decl, spec, order, layer_rank in entries:
            if _is_doc_root_chain(chain):
                for nm, (val, imp) in _custom_defs(decl).items():
                    key = _cascade_key(imp, layer_rank, 0, spec, order)
                    if nm not in best or key >= best[nm][0]:
                        best[nm] = (key, val)
        return {nm: v[1] for nm, v in best.items()}
    def _frame_custom(stack, frame, entries, doc_custom):
        # Custom property map for the element `frame` (ancestors in
        # `stack`): inherited from the parent (or the document-wide
        # definitions for the root element), overridden by any
        # matching stylesheet rule and by the element's own inline
        # style, under the real cascade (FIX-R12, FIX-R13):
        # !important first, then layer, then inline, then
        # specificity, then document order. (An applicable declaration
        # on the element itself always beats an inherited value,
        # whatever its importance on the ancestor: importance is
        # compared only between declarations that apply to the same
        # element.)
        if stack:
            base = dict(stack[-1]["custom"])
        else:
            base = dict(doc_custom)
        best = {}
        for chain, decl, spec, order, layer_rank in entries:
            if _chain_matches(chain, stack, frame):
                for nm, (val, imp) in _custom_defs(decl).items():
                    key = _cascade_key(imp, layer_rank, 0, spec, order)
                    if nm not in best or key >= best[nm][0]:
                        best[nm] = (key, val)
        style = frame["attrs"].get("style")
        if style:
            for j, (nm, (val, imp)) in enumerate(_custom_defs(style).items()):
                key = _cascade_key(imp, None, 1, (0, 0, 0), j)
                if nm not in best or key >= best[nm][0]:
                    best[nm] = (key, val)
        for nm, v in best.items():
            base[nm] = v[1]
        return base
    def _is_svg_element(frame, stack):
        # True for an <svg> element or any element inside one; the
        # same tag name outside SVG is plain HTML and its attributes
        # are not presentation attributes.
        if frame["name"] == "svg":
            return True
        return any(f["name"] == "svg" for f in stack)
    def _inh_hides(inh, custom):
        # True when any inherited visibility-family value hides the
        # text at this position: an inherited display:none /
        # visibility:hidden / opacity:0 / transparent colour hides
        # everything below it; a child may override it with an
        # explicit visible value, in which case the child's own
        # frame's `inh` is that visible value and _cur_inh_hidden
        # is False again (FIX-R11). "fill" is excluded: whether a
        # transparent/absent fill hides the text depends on the
        # stroke, which the SVG paint check in _frame_hides decides
        # (FIX-R13).
        return any(p != "fill" and _decl_hides(p, v, custom) for p, v in inh.items())
    def _cur_inh_hidden(stack, root_inh, doc_custom):
        # Whether text at the current stack position is hidden by an
        # inherited visibility-family value: the innermost frame's
        # recorded value, or the document root's for top-level text.
        if stack:
            return stack[-1]["inh_hidden"]
        return _inh_hides(root_inh, doc_custom)
    def _cascade_key(imp, layer_rank, inline, spec, order):
        # The cascade sort key for one candidate declaration
        # (FIX-R13, FIX-R14): importance first, then cascade-layer
        # order, then inline-vs-stylesheet, then specificity, then
        # document order. `layer_rank` is a TUPLE path (FIX-R14):
        # the layer's position in the layer tree, e.g. a=(0,),
        # b=(1,), a.inner=(0, 0). Comparing the tuples
        # lexicographically is the layer tree's pre-order: a parent
        # sorts before its children, siblings sort by declaration
        # order, and a sub-layer sorts immediately after its parent
        # and before the parent's following siblings — so a.inner
        # is below b. For normal declarations an unlayered rule
        # beats any layered rule, and among layered rules the
        # later-declared layer wins; for !important declarations
        # the layer order reverses (the earlier layer wins) and a
        # layered rule beats an unlayered one — so a layered
        # !important also beats an inline !important, which is
        # unlayered. (Inline still wins among unlayered
        # declarations of the same importance.) The !important key
        # is the element-wise negation of the rank with an
        # infinity sentinel appended: negating alone would not
        # reverse the prefix rule (a parent tuple is a prefix of
        # its child, and (0,) < (0, 0) both before and after
        # negation, because -0 == 0); the sentinel makes the
        # shorter (earlier, parent) path compare LARGER, which is
        # the reversed pre-order. Unlayered !important is
        # (-inf,) — smaller than any layered key — and unlayered
        # normal is (inf,) — larger than any layered key.
        if imp:
            if layer_rank is None:
                lk = (float("-inf"),)
            else:
                lk = tuple(-x for x in layer_rank) + (float("inf"),)
        else:
            lk = layer_rank if layer_rank is not None else (float("inf"),)
        return (imp, lk, inline, spec, order)
    def _split_top_ws(v):
        # Split on top-level whitespace (parentheses honoured).
        parts = []
        depth = 0
        cur = []
        for ch in v:
            if ch == "(":
                depth += 1
                cur.append(ch)
            elif ch == ")":
                depth = max(0, depth - 1)
                cur.append(ch)
            elif ch in " \t\n\r\f" and depth == 0:
                if cur:
                    parts.append("".join(cur))
                    cur = []
            else:
                cur.append(ch)
        if cur:
            parts.append("".join(cur))
        return parts
    def _background_color_token(v):
        # ("color", token) | ("image",) | ("none",) | ("unknown",)
        # for a background / background-color value. A url() or
        # gradient image makes the contrast unjudgeable (fail-closed).
        if "url(" in v or "gradient(" in v:
            return ("image",)
        for tok in _split_top_ws(v):
            low = tok.lower()
            if low == "none":
                continue
            if low in _NAMED_COLORS or low in ("transparent", "currentcolor") or low in _SYSTEM_COLORS or low.startswith("#"):
                return ("color", low)
            if "(" in tok:
                fn = tok.split("(", 1)[0].lower()
                if fn in _COLOR_FUNCS:
                    return ("color", low)
                return ("unknown",)
            if _len_value(low) is not None:
                continue
            if low in ("repeat", "no-repeat", "repeat-x", "repeat-y",
                        "space", "round", "scroll", "fixed", "local",
                        "border-box", "padding-box", "content-box",
                        "cover", "contain", "center", "top", "bottom",
                        "left", "right", "auto"):
                continue
            return ("unknown",)
        return ("none",)
    def _contrast_hidden_for(color_raw, bg_raw, custom):
        # True when the effective text colour and the effective
        # background colour are the same opaque colour (zero
        # contrast: white on white, black on black), or when either
        # side cannot be judged (fail-closed). `color_raw` is the
        # effective (inherited) colour value or None for the initial
        # colour (black); `bg_raw` is the winning background value or
        # None when no background is set (no check: the page
        # background is unknown — a documented limitation).
        if bg_raw is None:
            return False
        bres, ok = _resolve_value(bg_raw, custom)
        if not ok:
            return True
        bv = _clean_val(bres)
        if _has_math(bv):
            return True
        bkind = _background_color_token(bv)
        if bkind[0] in ("image", "unknown"):
            return True
        if bkind[0] == "none":
            return False
        bg = bkind[1]
        if color_raw is None:
            cval = "black"
        else:
            cres, ok = _resolve_value(color_raw, custom)
            if not ok:
                return True
            cval = _clean_val(cres)
            if _has_math(cval):
                return True
            if cval == "currentcolor":
                cval = "black"
        if cval == bg:
            return True
        cr = _color_rgba(cval)
        br = _color_rgba(bg)
        if cr is None or br is None:
            return True
        if br[3] == 0.0 or cr[3] == 0.0:
            return False
        return (round(cr[0]), round(cr[1]), round(cr[2]), cr[3]) == (round(br[0]), round(br[1]), round(br[2]), br[3])
    def _svg_paint_hidden(inh, custom):
        # True when an SVG text element draws nothing: neither its
        # fill nor its stroke paints. The effective values come from
        # `inh` (all paint properties inherit in SVG). An unset fill
        # paints black (the SVG default); an unset stroke paints
        # nothing (the SVG default is stroke:none). A fill of "none"
        # with no visible stroke draws nothing (FIX-R13: the R12
        # "fill=none is visible" positive was wrong — Chromium draws
        # no glyphs). Anything unjudgeable (a url() paint server, an
        # unparseable width/opacity) fails closed.
        def _eff(prop):
            if prop not in inh:
                return None, True
            resolved, ok = _resolve_value(inh[prop], custom)
            if not ok:
                return None, False
            return _clean_val(resolved), True
        def _num(v):
            if v is None:
                return None
            lv = _len_value(v)
            if lv is None:
                return "bad"
            if lv[1] == "%":
                return lv[0] / 100.0
            return lv[0]
        fill, ok = _eff("fill")
        if not ok:
            return True
        fill_op, ok = _eff("fill-opacity")
        if not ok:
            return True
        stroke, ok = _eff("stroke")
        if not ok:
            return True
        stroke_w, ok = _eff("stroke-width")
        if not ok:
            return True
        stroke_op, ok = _eff("stroke-opacity")
        if not ok:
            return True
        fill_paints = None
        if fill is None:
            fill_paints = True
        elif fill == "none":
            fill_paints = False
        elif fill.startswith("url("):
            fill_paints = None
        elif _color_fully_transparent(fill):
            fill_paints = False
        else:
            fill_paints = True
        if fill_paints and fill_op is not None:
            fo = _num(fill_op)
            if fo == "bad":
                fill_paints = None
            elif fo == 0.0:
                fill_paints = False
        stroke_paints = None
        if stroke is None or stroke == "none":
            stroke_paints = False
        elif stroke.startswith("url("):
            stroke_paints = None
        elif _color_fully_transparent(stroke):
            stroke_paints = False
        else:
            stroke_paints = True
        if stroke_paints:
            if stroke_w is not None:
                sw = _num(stroke_w)
                if sw == "bad":
                    stroke_paints = None
                elif sw <= 0.0:
                    stroke_paints = False
            if stroke_paints and stroke_op is not None:
                so = _num(stroke_op)
                if so == "bad":
                    stroke_paints = None
                elif so == 0.0:
                    stroke_paints = False
            if stroke_paints:
                # FIX-R14: a stroke-dasharray with no visible dash
                # draws nothing (a dash of 0, or all-zero dashes:
                # "0 10" has no visible dash, "5 0" does). Dashes
                # are the even-indexed values; gaps are odd-indexed.
                # An unparseable or negative dasharray fails closed.
                dash, ok = _eff("stroke-dasharray")
                if not ok:
                    stroke_paints = None
                elif dash is not None:
                    parts = [p for p in re.split(r"[,\s]+", dash.strip()) if p]
                    if not parts:
                        stroke_paints = None
                    else:
                        dashes = []
                        bad = False
                        for j, p in enumerate(parts):
                            lv = _len_value(p)
                            if lv is None or lv[0] < 0.0:
                                bad = True
                                break
                            if j % 2 == 0:
                                dashes.append(lv[0])
                        if bad:
                            stroke_paints = None
                        elif not any(d > 0.0 for d in dashes):
                            stroke_paints = False
        if fill_paints or stroke_paints:
            return False
        return True
    def _svg_viewport(frame, stack, custom=None):
        # The SVG viewport of `frame` as (minx, miny, maxx, maxy)
        # in user units, or (None, bad). The viewport comes from
        # the nearest ancestor <svg> (or the frame itself when it
        # is the <svg>): a viewBox defines it directly; without a
        # viewBox it is width x height (default 300x150). A CSS
        # width/height on the <svg> (frame["css_w"]/["css_h"],
        # recorded in _frame_hides) overrides the width/height
        # attributes. Returns (None, True) when the viewBox or a
        # length width/height cannot be parsed or is degenerate
        # (fail-closed: the text cannot be placed). FIX-R15: a
        # percentage width/height is resolved against the
        # containing block — the nearest ancestor <svg>'s viewport,
        # or the nearest ancestor element's definite box size
        # (frame["box_w"]/["box_h"]) — and fails closed (None,
        # True) when the containing block size is unknown. The old
        # behaviour (percentage -> (None, False), "unknown, not
        # hidden") let a zero-width percentage viewport pass: the
        # text could not be placed at all, so the caller skipped
        # the viewport check. Intermediate ancestors without a
        # definite size are treated as transparent (an
        # approximation: for height, a grandparent's definite size
        # does not strictly apply when the parent's height is auto).
        svg_frame = None
        if frame["name"] == "svg":
            svg_frame = frame
        else:
            for f in reversed(stack):
                if f["name"] == "svg":
                    svg_frame = f
                    break
        if svg_frame is None:
            return None, False
        attrs = svg_frame["attrs"]
        vb = attrs.get("viewbox")
        if vb is not None:
            parts = [p for p in re.split(r"[,\s]+", vb.strip()) if p]
            if len(parts) != 4:
                return None, True
            try:
                minx, miny, w, h = (float(p) for p in parts)
            except ValueError:
                return None, True
            if w <= 0.0 or h <= 0.0:
                return None, True
            return (minx, miny, minx + w, miny + h), False
        dims = []
        for attr, css_raw, default in (("width", svg_frame.get("css_w"), 300.0),
                                       ("height", svg_frame.get("css_h"), 150.0)):
            raw = None
            if css_raw is not None:
                resolved, ok = _resolve_value(css_raw, custom or {})
                if not ok:
                    return None, True
                v = _clean_val(resolved)
                if _has_math(v):
                    return None, True
                if v != "auto":
                    raw = v
            if raw is None:
                raw = attrs.get(attr)
            if raw is None:
                dims.append(default)
                continue
            lv = _len_value(raw.strip())
            if lv is None:
                return None, True
            if lv[1] == "%":
                base = None
                for anc in reversed(stack):
                    if anc is svg_frame:
                        continue
                    if anc["name"] == "svg":
                        vp = anc.get("svg_vp")
                        if vp is not None:
                            base = (vp[2] - vp[0]) if attr == "width" else (vp[3] - vp[1])
                        break
                    b = anc.get("box_w") if attr == "width" else anc.get("box_h")
                    if b is not None:
                        base = b
                        break
                if base is None:
                    return None, True
                dims.append(lv[0] / 100.0 * base)
                continue
            if lv[1] not in ("", "px", "em", "rem") or lv[0] < 0.0:
                return None, True
            dims.append(lv[0])
        if dims[0] <= 0.0 or dims[1] <= 0.0:
            return None, True
        return (0.0, 0.0, dims[0], dims[1]), False
    def _svg_transform_normalize(v):
        # Normalise an SVG transform attribute value to CSS syntax:
        # function arguments are comma-separated ("matrix(1 0 0 1
        # 0 0)" -> "matrix(1, 0, 0, 1, 0, 0)"). CSS transform
        # values are already comma-separated and pass through
        # unchanged.
        def _norm(m):
            inner = m.group(1).replace(",", " ")
            return "(" + ", ".join(inner.split()) + ")"
        return re.sub(r"\(([^)]*)\)", _norm, v)
    def _svg_axis_interval(win, custom, prop, vp_lo, vp_hi):
        # The (lo, hi) interval of an SVG axis list (x, y, dx, dy)
        # in user units, or None when it cannot be judged. Values
        # are lengths (px/em/rem/bare = user units) or percentages
        # of the viewport axis (vp_hi - vp_lo). Absent means
        # (0.0, 0.0) (the SVG default position).
        if prop not in win:
            return (0.0, 0.0)
        resolved, ok = _resolve_value(win[prop][1], custom)
        if not ok:
            return None
        v = _clean_val(resolved)
        if _has_math(v):
            return None
        parts = [p for p in re.split(r"[,\s]+", v.strip()) if p]
        if not parts:
            return None
        vals = []
        for p in parts:
            lv = _len_value(p)
            if lv is None:
                return None
            if lv[1] == "%":
                vals.append(vp_lo + lv[0] / 100.0 * (vp_hi - vp_lo))
            elif lv[1] in ("", "px", "em", "rem"):
                vals.append(lv[0])
            else:
                return None
        return (min(vals), max(vals))
    def _svg_shift_range(win, custom, prop):
        # The (min, max) cumulative shift of an SVG dx/dy list, or
        # (0.0, 0.0) when absent, or None when it cannot be judged
        # (mixed units cannot be summed). Glyph i is shifted by
        # the cumulative sum of the shifts up to i.
        if prop not in win:
            return (0.0, 0.0)
        resolved, ok = _resolve_value(win[prop][1], custom)
        if not ok:
            return None
        v = _clean_val(resolved)
        if _has_math(v):
            return None
        parts = [p for p in re.split(r"[,\s]+", v.strip()) if p]
        if not parts:
            return None
        vals = []
        for p in parts:
            lv = _len_value(p)
            if lv is None:
                return None
            vals.append(lv)
        unit = vals[0][1] if vals[0][1] else "px"
        total = 0.0
        sums = []
        for num, u in vals:
            uu = u if u else "px"
            if uu != unit:
                return None
            total += num
            sums.append(total)
        return (min(sums), max(sums))
    def _svg_font_metrics(win, custom):
        # (ascent, descent) in user units from the winning
        # font-size, or the 16px default when it is absent or
        # relative (a percentage font-size depends on the parent
        # size, which is not tracked — a documented heuristic).
        # A glyph's box is roughly [baseline - ascent,
        # baseline + descent]; the ascent is a full em (generous)
        # and the descent a quarter em.
        fs = 16.0
        if "font-size" in win:
            resolved, ok = _resolve_value(win["font-size"][1], custom)
            if ok:
                v = _clean_val(resolved)
                lv = _len_value(v) if not _has_math(v) else None
                if lv is not None and lv[1] in ("", "px", "em", "rem") and lv[0] > 0.0:
                    fs = lv[0]
        return (fs, 0.25 * fs)
    def _svg_transform_offscreen(tv, vp, xint, yint):
        # True when a transform value translates the text's
        # position interval fully out of the SVG viewport `vp`.
        # Only translate/translateX/translateY are judged here;
        # scale/matrix collapse is decided by _transform_hides.
        # xint/yint are the text's (lo, hi) position intervals
        # (already including dx/dy shifts); a translation hides
        # the text only when the whole shifted interval is
        # outside the viewport. Unparseable translations fail
        # closed.
        minx, miny, maxx, maxy = vp
        funcs = re.findall(r"([a-z0-9-]+)\(([^)]*)\)", tv)
        for name, args in funcs:
            parts = [p for p in re.split(r"[,\s]+", args.strip()) if p]
            if name == "translate":
                if not parts or len(parts) > 3:
                    return True
                tx = _len_value(parts[0])
                if tx is None:
                    return True
                if tx[1] == "%":
                    if abs(tx[0]) >= 100.0:
                        return True
                elif tx[1] in ("", "px", "em", "rem"):
                    if xint[1] + tx[0] < minx or xint[0] + tx[0] > maxx:
                        return True
                if len(parts) >= 2:
                    ty = _len_value(parts[1])
                    if ty is None:
                        return True
                    if ty[1] == "%":
                        if abs(ty[0]) >= 100.0:
                            return True
                    elif ty[1] in ("", "px", "em", "rem"):
                        if yint[1] + ty[0] < miny or yint[0] + ty[0] > maxy:
                            return True
            elif name in ("translatex", "translatey"):
                if not parts:
                    return True
                t = _len_value(parts[0])
                if t is None:
                    return True
                if t[1] == "%":
                    if abs(t[0]) >= 100.0:
                        return True
                elif t[1] in ("", "px", "em", "rem"):
                    lo, hi, vlo, vhi = (xint[0], xint[1], minx, maxx) if name == "translatex" else (yint[0], yint[1], miny, maxy)
                    if hi + t[0] < vlo or lo + t[0] > vhi:
                        return True
        return False
    def _svg_text_hidden(frame, stack, win, custom):
        # True when an SVG element's text is hidden by SVG-specific
        # geometry (FIX-R14): the viewport, the transform attribute,
        # text positioning (baseline-shift, text-anchor, x/y, dx/dy,
        # textLength), or an unknown SVG attribute (fail-closed).
        # `win` is {prop: (key, raw value)} (winning declarations).
        # The viewport check uses the text's position intervals:
        # glyph starts are (lo, hi); a glyph extends right from
        # its start and roughly [baseline - ascent, baseline +
        # descent] vertically, so the x interval hides only when
        # it is entirely right of the viewport or 1000 units left
        # of it (a glyph is < 1000 units wide — the same heuristic
        # as the off-screen rule), and the y interval hides when
        # it is entirely outside by the font metrics.
        attrs = frame["attrs"]
        for attr in attrs:
            if attr in _SVG_SAFE_ATTRS or attr in _PRES_ATTRS:
                continue
            if attr.startswith(("data-", "aria-", "on")):
                continue
            return True
        vp, vp_bad = _svg_viewport(frame, stack, custom)
        frame["svg_vp"] = vp
        frame["svg_vp_bad"] = vp_bad
        if vp_bad:
            return True
        if vp is None:
            # FIX-R15: no <svg> ancestor (plain HTML text) —
            # there is no SVG viewport to check, so the text
            # is not hidden by SVG geometry. (A percentage
            # viewport with an unknown containing block now
            # returns vp_bad=True above instead of vp=None.)
            return False
        minx, miny, maxx, maxy = vp
        xint = _svg_axis_interval(win, custom, "x", minx, maxx)
        yint = _svg_axis_interval(win, custom, "y", miny, maxy)
        if xint is None or yint is None:
            return True
        dxr = _svg_shift_range(win, custom, "dx")
        dyr = _svg_shift_range(win, custom, "dy")
        if dxr is None or dyr is None:
            return True
        xint = (xint[0] + dxr[0], xint[1] + dxr[1])
        yint = (yint[0] + dyr[0], yint[1] + dyr[1])
        # The transform attribute (space-separated arguments):
        # a winning CSS transform declaration overrides it.
        if "transform" not in win:
            tattr = attrs.get("transform")
            if tattr is not None:
                resolved, ok = _resolve_value(tattr, custom)
                if not ok:
                    return True
                tv = _clean_val(resolved)
                if _has_math(tv):
                    return True
                if _transform_hides(_svg_transform_normalize(tv)):
                    return True
                if _svg_transform_offscreen(_svg_transform_normalize(tv), vp, xint, yint):
                    return True
        else:
            resolved, ok = _resolve_value(win["transform"][1], custom)
            if not ok:
                return True
            tv = _clean_val(resolved)
            if _has_math(tv):
                return True
            if _svg_transform_offscreen(tv, vp, xint, yint):
                return True
        # baseline-shift moves the whole y interval.
        if "baseline-shift" in win:
            resolved, ok = _resolve_value(win["baseline-shift"][1], custom)
            if not ok:
                return True
            v = _clean_val(resolved)
            if _has_math(v):
                return True
            if v in ("sub", "super", "baseline"):
                pass
            elif v.endswith("%"):
                lv = _len_value(v)
                if lv is None:
                    return True
                shift = lv[0] / 100.0 * 20.0
                yint = (yint[0] + shift, yint[1] + shift)
            else:
                lv = _len_value(v)
                if lv is None or lv[1] not in ("", "px", "em", "rem"):
                    return True
                yint = (yint[0] + lv[0], yint[1] + lv[0])
        # text-anchor decides which side of the anchor the text
        # extends to. The text length is unknown and is never
        # guessed: only positions that provably hide the text are
        # hidden (an end anchor at/beyond the left edge, a start
        # anchor at/beyond the right edge, or an anchor 1000
        # units beyond the far edge — no finding text is that
        # long — on the side the text extends away from).
        anchor = "start"
        if "text-anchor" in win:
            resolved, ok = _resolve_value(win["text-anchor"][1], custom)
            if not ok:
                return True
            anchor = _clean_val(resolved)
            if anchor not in ("start", "middle", "end"):
                return True
        if anchor == "end":
            if xint[1] <= minx or xint[0] >= maxx + 1000.0:
                return True
        elif anchor == "middle":
            if xint[1] + 1000.0 < minx or xint[0] - 1000.0 > maxx:
                return True
        else:
            if xint[0] >= maxx or xint[1] < minx - 1000.0:
                return True
        # The y interval hides when it is entirely outside the
        # viewport by the font metrics.
        ascent, descent = _svg_font_metrics(win, custom)
        if yint[1] + descent < miny or yint[0] - ascent > maxy:
            return True
        # textLength: a zero length with lengthAdjust other than
        # "spacing" collapses the text to nothing.
        if "textlength" in win:
            resolved, ok = _resolve_value(win["textlength"][1], custom)
            if not ok:
                return True
            v = _clean_val(resolved)
            if _has_math(v):
                return True
            lv = _len_value(v)
            if lv is None:
                return True
            if lv[0] == 0.0:
                adj = "spacing"
                if "lengthadjust" in win:
                    resolved, ok = _resolve_value(win["lengthadjust"][1], custom)
                    if not ok:
                        return True
                    adj = _clean_val(resolved)
                    if adj not in ("spacing", "spacingandglyphs"):
                        return True
                if adj != "spacing":
                    return True
        return False
    def _transition_hides(win_all, custom):
        # True when a transition on the element leaves its final
        # visible state unknown (FIX-R14): static text has no
        # trigger event, so a transition with a positive duration
        # on a visibility-relevant (or unknown) property fails
        # closed. A transition of "none", of zero duration, or
        # only on provably neutral properties is inert.
        def _val(prop):
            if prop not in win_all:
                return None
            resolved, ok = _resolve_value(win_all[prop][1], custom)
            if not ok:
                return "U"
            v = _clean_val(resolved)
            if _has_math(v):
                return "U"
            return v
        sh = _val("transition")
        prop_lh = _val("transition-property")
        dur_lh = _val("transition-duration")
        if sh == "U" or prop_lh == "U" or dur_lh == "U":
            return True
        if sh is None and prop_lh is None and dur_lh is None:
            return False
        def _times(s):
            out = []
            for tok in s.replace(",", " ").split():
                lv = _len_value(tok)
                if lv is not None and lv[1] in ("s", "ms"):
                    out.append(lv[0] * (1.0 if lv[1] == "s" else 0.001))
            return out
        def _item_prop(item):
            timing = {"ease", "linear", "ease-in", "ease-out",
                      "ease-in-out", "step-start", "step-end",
                      "jump-start", "jump-end", "jump-none",
                      "jump-both", "start", "end"}
            for tok in _split_top_ws(item):
                low = tok.lower()
                lv = _len_value(low)
                if lv is not None and lv[1] in ("s", "ms"):
                    continue
                if low in timing or low.startswith(("cubic-bezier(", "steps(")):
                    continue
                return low
            return None
        items = []
        if sh is not None and sh != "none":
            items = [it.strip() for it in _split_top_commas(sh) if it.strip()]
        if not items and prop_lh is None:
            return False
        if prop_lh is not None:
            if prop_lh == "none":
                return False
            props = [p.strip() for p in _split_top_commas(prop_lh)]
        else:
            props = [_item_prop(it) for it in items]
        if dur_lh is not None:
            durs = _times(dur_lh)
        else:
            durs = []
            for it in items:
                ts = _times(it)
                durs.append(ts[0] if ts else 0.0)
        for k, prop in enumerate(props):
            dur = durs[k % len(durs)] if durs else 0.0
            if dur <= 0.0:
                continue
            if prop is None:
                return True
            if prop == "all" or prop in _HIDE_PROPS or (prop not in _VIS_NEUTRAL_PROPS and not prop.startswith("--")):
                return True
        return False
    def _animation_final(win_all, custom, keyframes):
        # The final-keyframe overrides of an animation on the
        # element (FIX-R14), as ({prop: raw final value}, bad):
        # `bad` is True when the animation leaves the visible
        # state unknowable (an unparseable shorthand, a paused
        # or infinite animation, an undefined @keyframes name, a
        # non-integer or zero iteration count, an unresolvable
        # var()), and the element must fail closed. A forwards
        # (or both) fill makes the final keyframe the element's
        # state; without it the element returns to its static
        # declarations (no overrides). A transition is judged by
        # _transition_hides. The FIX-R13 claim that "an animation
        # cannot make visible text invisible in static text" is
        # wrong — Chromium shows a 1ms forwards animation ends at
        # opacity 0 — and is corrected in FIX_R14.md.
        if _transition_hides(win_all, custom):
            return {}, True
        def _val(prop):
            if prop not in win_all:
                return None
            resolved, ok = _resolve_value(win_all[prop][1], custom)
            if not ok:
                return "U"
            v = _clean_val(resolved)
            if _has_math(v):
                return "U"
            return v
        name_lh = _val("animation-name")
        dur_lh = _val("animation-duration")
        count_lh = _val("animation-iteration-count")
        dir_lh = _val("animation-direction")
        fill_lh = _val("animation-fill-mode")
        state_lh = _val("animation-play-state")
        sh = _val("animation")
        if "U" in (name_lh, dur_lh, count_lh, dir_lh, fill_lh, state_lh, sh):
            return {}, True
        anims = []
        if sh is not None and sh != "none":
            anims = [a.strip() for a in _split_top_commas(sh) if a.strip()]
        names = _split_top_commas(name_lh) if name_lh is not None else None
        durs = _split_top_commas(dur_lh) if dur_lh is not None else None
        counts = _split_top_commas(count_lh) if count_lh is not None else None
        dirs = _split_top_commas(dir_lh) if dir_lh is not None else None
        fills = _split_top_commas(fill_lh) if fill_lh is not None else None
        states = _split_top_commas(state_lh) if state_lh is not None else None
        if not anims:
            if names is None:
                return {}, False
            anims = [""] * len(names)
        def _cycle(lst, k):
            if lst is None:
                return None
            return lst[k % len(lst)]
        overrides = {}
        for k, item in enumerate(anims):
            name = _cycle(names, k)
            dur = _cycle(durs, k)
            count = _cycle(counts, k)
            direction = _cycle(dirs, k)
            fill = _cycle(fills, k)
            state = _cycle(states, k)
            timing = {"ease", "linear", "ease-in", "ease-out",
                      "ease-in-out", "step-start", "step-end",
                      "jump-start", "jump-end", "jump-none",
                      "jump-both", "start", "end"}
            times = []
            if item:
                for tok in _split_top_ws(item):
                    low = tok.lower()
                    lv = _len_value(low)
                    if lv is not None and lv[1] in ("s", "ms"):
                        times.append(low)
                        continue
                    if low in timing or low.startswith(("cubic-bezier(", "steps(")):
                        continue
                    if low in ("normal", "reverse", "alternate", "alternate-reverse"):
                        if direction is None:
                            direction = low
                        continue
                    if low in ("none", "forwards", "backwards", "both"):
                        if fill is None:
                            fill = low
                        continue
                    if low in ("running", "paused"):
                        if state is None:
                            state = low
                        continue
                    if low == "infinite" or _num_zero(low) or (lv is not None and lv[1] == ""):
                        if count is None:
                            count = low
                        continue
                    if name is None:
                        name = low
                        continue
                    return {}, True
            if name is None or name == "none":
                continue
            if state == "paused":
                return {}, True
            if count == "infinite":
                return {}, True
            if times and dur is None:
                dur = times[0]
            if dur is not None:
                lv = _len_value(dur)
                if lv is None or lv[1] not in ("s", "ms"):
                    return {}, True
            if fill not in ("forwards", "both"):
                continue
            if keyframes is None:
                return {}, True
            frames = keyframes.get(name.lower())
            if frames is None:
                return {}, True
            if count is None:
                count = "1"
            try:
                cnt = float(count)
            except ValueError:
                return {}, True
            if cnt <= 0.0 or cnt != int(cnt):
                return {}, True
            direction = direction or "normal"
            if direction not in ("normal", "reverse", "alternate", "alternate-reverse"):
                return {}, True
            if direction == "normal":
                end_sel = ("to", "100%")
            elif direction == "reverse":
                end_sel = ("from", "0%")
            elif direction == "alternate":
                end_sel = ("to", "100%") if int(cnt) % 2 == 1 else ("from", "0%")
            else:
                end_sel = ("from", "0%") if int(cnt) % 2 == 1 else ("to", "100%")
            final_decls = None
            for sel, decls in frames:
                if sel in end_sel:
                    final_decls = decls
            if final_decls is None:
                continue
            for prop, val in _decl_pairs(final_decls):
                overrides[prop] = val
        return overrides, False
    _WS_KNOWN = frozenset(("normal", "nowrap", "pre", "pre-wrap", "pre-line", "break-spaces"))
    _TA_KNOWN = frozenset(("left", "right", "center", "justify", "start", "end"))
    _DIR_KNOWN = frozenset(("ltr", "rtl"))
    def _neutral_value(raw, custom, parent_val, initial, known):
        # The effective value of an inherited neutral property
        # (white-space, text-align, direction) from a winning raw
        # value `raw` (None when the element has no winning
        # declaration for it): resolve var()/math (unresolvable
        # -> "unknown"), honour inherit/unset/initial/revert,
        # and fall back to the parent's value (or the initial)
        # when the value is not a recognised keyword for the
        # property — a browser ignores an invalid declaration,
        # so it does not change the effective value (this also
        # gives text-align:match-parent its meaning: the parent's
        # value). "unknown" is returned only when the value
        # cannot be resolved at all.
        if raw is None:
            return parent_val if parent_val is not None else initial
        resolved, ok = _resolve_value(raw, custom)
        if not ok:
            return "unknown"
        v = _clean_val(resolved)
        if _has_math(v):
            return "unknown"
        if v in ("inherit", "unset"):
            return parent_val if parent_val is not None else initial
        if v in ("initial", "revert"):
            return initial
        if v not in known:
            return parent_val if parent_val is not None else initial
        return v
    def _frame_hides(stack, frame, entries, doc_custom, root_inh, keyframes=None, root_fs=16.0, root_lh_raw=None, fontfaces=None, font_chars=None, root_font_family=None, root_font_weight=None, root_font_style=None, text_metrics=None, root_ws=None, root_ta=None, root_dir=None, root_font_size_adjust=None, root_font_features=None, root_font_optical_sizing=None):
        # True when the element `frame` is hidden by CSS: the winning
        # declaration of each visibility-relevant property, under the
        # real cascade (FIX-R12, FIX-R13, FIX-R14: !important first,
        # then cascade-layer order — a layer tree, so a sub-layer
        # sorts after its parent and before the parent's following
        # siblings — then inline, then specificity, then document
        # order; custom properties follow the same rule), is tested
        # with the element's custom-property map. SVG presentation
        # attributes seed the lowest priority. Visibility-family
        # properties inherit: the effective value is the element's
        # own winning declaration, else the parent's effective
        # value, else the document root's; a child may override an
        # inherited hidden value with an explicit visible one.
        # Those inherited values are recorded on the frame
        # (frame["inh"] / frame["inh_hidden"]) for the text-hiding
        # test; only the non-inherited winning declarations decide
        # this frame's own hard hiding. Also records the element's
        # custom-property map on the frame so descendants inherit it.
        # FIX-R13, step 7 (unknown-property allowlist): the winning
        # declaration of every property that applies to the element
        # is classified — visibility-relevant (_HIDE_PROPS), provably
        # visibility-neutral (_VIS_NEUTRAL_PROPS), or a custom
        # property (--*, which only feeds var() resolution). Any
        # other winning property is unjudgeable: the element is
        # hidden (fail-closed) rather than trusted visible. SVG
        # paint (fill/stroke) and text/background contrast are
        # decided here too, because they need the inherited values.
        # FIX-R14: a forwards-filled @keyframes overrides the static
        # declarations (except !important ones) — see
        # _animation_final; the mask's final covered region is
        # decided by _mask_stack_hides; SVG text positioning and
        # the viewport are decided by _svg_text_hidden.
        # FIX-R16: percentage dimensions resolve against the real
        # containing block (the nearest ancestor with a definite
        # box, or the viewport for the root); a percentage of an
        # unknown containing block, an unresolvable var()/math in
        # a clip dimension, and an unknown clip height all fail
        # closed. Horizontal clipping is modelled with the same
        # clip-box model as the vertical line-height clip
        # (width/height x overflow x white-space x text-align /
        # text-indent, with the line's width bounded below by its
        # shortest finding/evidence line at 0.2em/character and
        # above by its longest line at 1.0em/character —
        # `text_metrics` is (min_line_len, max_line_len, marker_len,
        # marker_off_lo, marker_off_hi): the formal finding marker
        # (e.g. "FINDING-1") is `marker_len` characters long and
        # starts `marker_off_lo`..`marker_off_hi` characters into
        # its line (the two finding lines usually share the "- "
        # prefix, so both offsets are 2).
        custom = _frame_custom(stack, frame, entries, doc_custom)
        frame["custom"] = custom
        is_svg = _is_svg_element(frame, stack)
        win_all = {}
        if is_svg:
            for attr, prop in _PRES_ATTRS.items():
                aval = frame["attrs"].get(attr)
                if aval is not None:
                    win_all[prop] = ((False, (float("-inf"),), 0, (-1, -1, -1), -1), aval)
        mask_bad = False
        for chain, decl, spec, order, layer_rank in entries:
            if _chain_matches(chain, stack, frame):
                for prop, val in _decl_pairs(decl):
                    key = _cascade_key(_is_important(val), layer_rank, 0, spec, order)
                    expanded = _expand_shorthand_decl(prop, val)
                    if expanded is None:
                        mask_bad = True
                        continue
                    for p2, v2 in expanded:
                        if p2 not in win_all or key >= win_all[p2][0]:
                            win_all[p2] = (key, v2)
        style = frame["attrs"].get("style")
        if style:
            for j, (prop, val) in enumerate(_decl_pairs(style)):
                key = _cascade_key(_is_important(val), None, 1, (0, 0, 0), j)
                expanded = _expand_shorthand_decl(prop, val)
                if expanded is None:
                    mask_bad = True
                    continue
                for p2, v2 in expanded:
                    if p2 not in win_all or key >= win_all[p2][0]:
                        win_all[p2] = (key, v2)
        anim_overrides, anim_bad = _animation_final(win_all, custom, keyframes)
        if anim_overrides:
            for prop, fval in anim_overrides.items():
                if prop not in win_all or not _is_important(win_all[prop][1]):
                    win_all[prop] = (win_all[prop][0] if prop in win_all else (False, (float("-inf"),), 0, (-1, -1, -1), -1), fval)
        unknown = any(p not in _HIDE_PROPS and p not in _VIS_NEUTRAL_PROPS
                      and not p.startswith("--") for p in win_all)
        win = {p: v for p, v in win_all.items() if p in _HIDE_PROPS}
        parent_inh = stack[-1]["inh"] if stack else root_inh
        inh = {}
        for prop in _INHERITED_HIDE_PROPS:
            if prop in win:
                inh[prop] = win[prop][1]
            elif prop in parent_inh:
                inh[prop] = parent_inh[prop]
        frame["inh"] = inh
        frame["inh_hidden"] = _inh_hides(inh, custom)
        hard = {p: v[1] for p, v in win.items() if p not in _INHERITED_HIDE_PROPS}
        # FIX-R16: the containing block's width/height for this
        # element, from the ancestor chain (the nearest ancestor
        # with a definite box, or "unknown" when the nearest
        # non-auto ancestor's size cannot be determined). A
        # percentage width/height resolves against these (see
        # _test_winning and the box resolution below). The two
        # axes differ at the end of the chain: a percentage height
        # with no definite ancestor height behaves as auto (CSS:
        # a percentage height resolves only against a definite
        # parent height), while a percentage width with no
        # definite ancestor width resolves against the viewport
        # (unknown). A top-level element in the parsed fragment
        # is a child of the implicit body/html (auto height), so
        # its height fallback is "auto"; only the <html> element
        # itself has the viewport as its containing block on
        # both axes. The second return value says whether an
        # explicitly unknown ancestor was hit (an auto-width
        # block inside such an ancestor has an unknown window
        # even though its own width is auto — the viewport case
        # is not explicit, so a plain auto-width block in a
        # plain document is unconstrained, not unknown).
        def _cb_size(axis):
            if not stack:
                # No ancestor in the parsed fragment: the parent
                # chain is the implicit body/html. For widths the
                # chain reaches the viewport (unknown); for heights
                # it reaches an auto-height body/html (auto) —
                # except for the <html> element itself, whose
                # containing block IS the viewport on both axes.
                if axis == "w":
                    return ("unknown", False)
                return ("unknown", False) if frame["name"] == "html" else ("auto", False)
            for anc in reversed(stack):
                if anc.get("box_" + axis + "_unknown"):
                    return ("unknown", True)
                if anc.get("box_" + axis) is not None:
                    return (anc["box_" + axis], False)
            if axis == "w":
                return ("unknown", False)
            return ("auto", False)
        cb_w, _cb_w_explicit_unk = _cb_size("w")
        cb_h, _cb_h_explicit_unk = _cb_size("h")
        hidden = unknown or anim_bad or mask_bad or _test_winning(hard, custom, cb_w, cb_h)
        # FIX-R15: effective font metrics and this element's
        # clipping box, recorded on the frame for descendants.
        # font-size and line-height inherit; the clip box is
        # this element's own definite height when its
        # overflow-y clips. The line-height combination is
        # then checked against this element's own clip (an
        # inherited line-height against its own
        # height/overflow, which _test_winning above cannot
        # see because it only has the element's own
        # declarations) and against every clipping ancestor
        # (an inherited line-height against an ancestor's
        # clip — the reviewer's attack has the line-height on
        # the inner element and the clip on the outer one).
        # A first line's baseline is at least line-height/2
        # below the top of its line box, so it is below every
        # clipping ancestor whose height is under that bound.
        parent_fs = stack[-1]["font_size_px"] if stack else root_fs
        parent_lh = stack[-1]["lh_raw"] if stack else root_lh_raw
        # `win` holds (key, raw) pairs; the font/line-height
        # helpers take raw values.
        win_vals = {p: v[1] for p, v in win.items()}
        fs_px = _win_font_size(win_vals, custom, parent_fs)
        lh_raw = _win_line_height_raw(win_vals, parent_lh)
        lh_px = _resolve_line_height(lh_raw, custom, fs_px)
        frame["font_size_px"] = fs_px
        frame["lh_raw"] = lh_raw
        frame["line_height_px"] = lh_px
        # FIX-R16: this element's box size, resolved against the
        # real containing block (cb_w/cb_h above). A percentage
        # width resolves against cb_w (the nearest definite
        # ancestor width, else the viewport — unknown); a
        # percentage height resolves against cb_h (the nearest
        # definite ancestor height, else auto — no constraint).
        # A present-but-unknown dimension (a percentage of an
        # unknown block, an unresolvable var()/math) makes the
        # box size unknown: box_w/box_h stay None and the
        # *_unknown flag is set, so descendants' percentages
        # fail closed instead of silently resolving against a
        # stale number. min/max cap/floor a definite size; an
        # unknown cap/floor makes the size unknown too (the true
        # size could be smaller/larger). The clip box is this
        # element's own definite height when its overflow-y
        # clips; an unknown clip height fails closed
        # (clip_h_unknown). An auto-width block fills its
        # containing block, so when the containing block is
        # definite the box is definite too (capped/floored by a
        # definite max/min-width); an auto height never fills
        # its containing block (it is content-determined), so
        # box_h is never resolved from cb_h.
        _w, _w_unk = _resolve_dim_cb(win_vals.get("width"), custom, fs_px, cb_w)
        _h, _h_unk = _resolve_dim_cb(win_vals.get("height"), custom, fs_px, cb_h)
        _mxw, _mxw_unk = _resolve_dim_cb(win_vals.get("max-width"), custom, fs_px, cb_w)
        _mxh, _mxh_unk = _resolve_dim_cb(win_vals.get("max-height"), custom, fs_px, cb_h)
        # min-width/min-height are neutral props, so they live
        # in win_all, not in win.
        _mnw, _mnw_unk = _resolve_dim_cb(win_all.get("min-width", (None, None))[1], custom, fs_px, cb_w)
        _mnh, _mnh_unk = _resolve_dim_cb(win_all.get("min-height", (None, None))[1], custom, fs_px, cb_h)
        _bw, _bw_unk = _w, _w_unk
        if _bw is not None:
            if _mxw is not None:
                _bw = min(_bw, _mxw)
            if _mnw is not None:
                _bw = max(_bw, _mnw)
            if _mxw_unk or _mnw_unk:
                _bw, _bw_unk = None, True
        elif not _bw_unk and isinstance(cb_w, (int, float)):
            # Auto width filling a definite containing block.
            _bw = float(cb_w)
            if _mxw is not None:
                _bw = min(_bw, _mxw)
            if _mnw is not None:
                _bw = max(_bw, _mnw)
            if _mxw_unk or _mnw_unk:
                _bw, _bw_unk = None, True
        _bh, _bh_unk = _h, _h_unk
        if _bh is not None:
            if _mxh is not None:
                _bh = min(_bh, _mxh)
            if _mnh is not None:
                _bh = max(_bh, _mnh)
            if _mxh_unk or _mnh_unk:
                _bh, _bh_unk = None, True
        frame["box_w"] = _bw
        frame["box_h"] = _bh
        frame["box_w_unknown"] = _bw_unk
        frame["box_h_unknown"] = _bh_unk
        frame["css_w"] = win_vals.get("width")
        frame["css_h"] = win_vals.get("height")
        _ox, _oy = _overflow_axes(win_vals, custom)
        clip_h = None
        clip_h_unknown = False
        if _oy in ("hidden", "clip", "scroll", "auto"):
            for _d, _d_unk in ((_h, _h_unk), (_mxh, _mxh_unk)):
                if _d is not None:
                    clip_h = _d if clip_h is None else min(clip_h, _d)
                elif _d_unk:
                    clip_h_unknown = True
        frame["clip_h"] = clip_h
        frame["clip_h_unknown"] = clip_h_unknown
        if clip_h is not None and (_line_height_clip_hides(lh_px, clip_h) or _line_height_marker_clip_hides(lh_px, fs_px, clip_h)):
            hidden = True
        if not hidden and clip_h_unknown and _oy in ("hidden", "clip", "scroll", "auto"):
            hidden = True
        if not hidden:
            for anc in reversed(stack):
                if anc.get("clip_h") is not None:
                    if _line_height_clip_hides(lh_px, anc["clip_h"]) or _line_height_marker_clip_hides(lh_px, fs_px, anc["clip_h"]):
                        hidden = True
                        break
                elif anc.get("clip_h_unknown"):
                    # An ancestor clips vertically but its clip
                    # height cannot be determined: the first
                    # line's baseline could be below it.
                    hidden = True
                    break
        # FIX-R16: effective white-space / text-align / direction
        # (inherited in CSS; recorded on the frame for descendants
        # and used by the horizontal clip geometry below). The
        # root's values come from the root params; the CSS
        # initials are normal / start / ltr.
        _parent_ws = stack[-1].get("ws") if stack else root_ws
        _parent_ta = stack[-1].get("ta") if stack else root_ta
        _parent_dir = stack[-1].get("dir") if stack else root_dir
        frame["ws"] = _neutral_value(win_all.get("white-space", (None, None))[1], custom, _parent_ws, "normal", _WS_KNOWN)
        frame["ta"] = _neutral_value(win_all.get("text-align", (None, None))[1], custom, _parent_ta, "start", _TA_KNOWN)
        frame["dir"] = _neutral_value(win_all.get("direction", (None, None))[1], custom, _parent_dir, "ltr", _DIR_KNOWN)
        # FIX-R16, step 3: horizontal clip geometry. When the
        # element's overflow-x clips, its text can be hidden
        # horizontally: a single-line (nowrap/pre) line wider
        # than the visible window is pushed out of it by
        # right/center alignment, and a text-indent can push
        # the first line out entirely. The window is the
        # element's content-box width (a definite width, else a
        # definite max-width cap, else the containing block's
        # width for an auto-width block). A line's width is
        # bounded below by its shortest finding/evidence line
        # at 0.2em/character (below any real font's narrowest
        # advance) and above by its longest line at
        # 1.0em/character (no printable glyph advances more
        # than 1em). A visible strip narrower than one
        # character's minimum advance (0.2em) cannot show a
        # whole character, so the finding is not readable. An
        # unknown window (a present-but-unknown width/cap, or
        # an auto-width block inside an explicitly
        # unknown-width ancestor) fails closed when overflow-x
        # clips. A wrapped line only hides when the window is
        # sub-character (its lines wrap at the window, so some
        # part of the text always shows otherwise).
        if _ox in ("hidden", "clip", "scroll", "auto") and text_metrics is not None:
            _min_len, _max_len = text_metrics[0], text_metrics[1]
            _marker_len = text_metrics[2] if len(text_metrics) > 2 else 9
            _marker_off_lo = text_metrics[3] if len(text_metrics) > 3 else 2
            _marker_off_hi = text_metrics[4] if len(text_metrics) > 4 else 2
            _char_w = 0.2 * fs_px
            _win_w = None
            _win_w_unk = False
            if _bw is not None:
                _win_w = _bw
            elif _mxw is not None:
                _win_w = _mxw
            elif _w_unk or _mxw_unk:
                _win_w_unk = True
            elif isinstance(cb_w, (int, float)):
                _win_w = float(cb_w)
            elif cb_w == "unknown" and _cb_w_explicit_unk:
                # Auto width filling an explicitly unknown-width
                # ancestor: the window is unknown — unless a
                # definite min-width floors it wide enough for
                # the shortest line to certainly fit.
                if _mnw is None or _min_len * _char_w > _mnw:
                    _win_w_unk = True
            if _win_w_unk:
                hidden = True
            elif _win_w is not None:
                if _win_w <= 0.0:
                    # A window of zero (or negative) width shows
                    # nothing, whatever the alignment (the child's
                    # own overflow-x clips to its own box, which
                    # is zero wide here — e.g. an auto-width child
                    # of a zero-width parent).
                    hidden = True
                _l_min = _min_len * _char_w
                _l_max = _max_len * 1.0 * fs_px
                _ta = frame["ta"]
                _dir = frame["dir"]
                if _ta == "start":
                    _ta = "left" if _dir == "ltr" else ("right" if _dir == "rtl" else "unknown")
                elif _ta == "end":
                    _ta = "right" if _dir == "ltr" else ("left" if _dir == "rtl" else "unknown")
                elif _ta == "justify":
                    # A single line is the last line, so justify
                    # aligns it to the start (like left in ltr).
                    _ta = "left" if _dir == "ltr" else ("right" if _dir == "rtl" else "unknown")
                _single = frame["ws"] in ("nowrap", "pre")
                _maybe_single = _single or frame["ws"] == "unknown"
                if _maybe_single:
                    # One line: alignment decides which part is
                    # visible. Left-aligned shows the line's
                    # start; right/center/unknown shows its
                    # end/middle, which is narrower than one
                    # character when the window is — so the
                    # finding is not readable.
                    if _l_min > _win_w and _ta in ("right", "center", "unknown") and _win_w < _char_w:
                        hidden = True
                else:
                    # Wrapped: lines wrap at the window, so only
                    # a sub-character window hides every line.
                    if _win_w < _char_w:
                        hidden = True
                if _single:
                    # text-indent shifts the first line only; the
                    # finding is the (only) line here. A positive
                    # indent past the window, or a negative indent
                    # whose line certainly ends before the window,
                    # pushes the whole line out. An unresolvable
                    # indent fails closed (it could be anything).
                    _ti_raw = win_vals.get("text-indent")
                    if _ti_raw is not None and _ta == "left":
                        _ti, _ti_unk = _resolve_dim_cb(_ti_raw, custom, fs_px, cb_w)
                        if _ti_unk:
                            hidden = True
                        elif _ti is not None:
                            if _ti >= _win_w:
                                hidden = True
                            elif _ti < 0 and _ti + _l_max <= 0:
                                hidden = True
                # FIX-R17, step 2 (marker-level readability): the
                # formal finding marker itself must be fully readable,
                # not just some part of the line. _marker_span_bounds
                # gives the marker's maximum start and minimum end
                # over the character/line widths the validator cannot
                # pin down; the marker is certainly unreadable when
                # its start is certainly left of the window (maximum
                # start < 0) or its end is certainly right of it
                # (minimum end > win_w). A single visible hyphen (the
                # R17 attack: a 65px window with a 55px indent leaves
                # a 10px strip) is not a readable marker. For a single
                # line the alignment decides the line's position; for
                # a wrapped line the first visual line is full when
                # the line is certainly longer than the window (the
                # left bounds apply), the only line when it certainly
                # fits (the alignment bounds apply), and either when
                # it is in between (unreadable only when unreadable
                # in both cases). An unresolvable text-indent fails
                # closed (it could push the marker out).
                if not hidden:
                    _m_ti = 0.0
                    _m_ti_raw = win_vals.get("text-indent")
                    if _m_ti_raw is not None:
                        _m_ti_v, _m_ti_unk = _resolve_dim_cb(_m_ti_raw, custom, fs_px, cb_w)
                        if _m_ti_unk:
                            hidden = True
                        elif _m_ti_v is not None:
                            _m_ti = _m_ti_v
                    if not hidden:
                        _m_a_start, _m_a_end = _marker_span_bounds(_ta, _m_ti, _marker_off_lo, _marker_off_hi, _marker_len, fs_px, _win_w, _l_min, _l_max)
                        if _single:
                            if _m_a_start < 0.0 or _m_a_end > _win_w:
                                hidden = True
                        elif _l_min > _win_w:
                            _m_l_start, _m_l_end = _marker_span_bounds("left", _m_ti, _marker_off_lo, _marker_off_hi, _marker_len, fs_px, _win_w, _l_min, _l_max)
                            if _m_l_start < 0.0 or _m_l_end > _win_w:
                                hidden = True
                        elif _l_max <= _win_w:
                            if _m_a_start < 0.0 or _m_a_end > _win_w:
                                hidden = True
                        else:
                            _m_l_start, _m_l_end = _marker_span_bounds("left", _m_ti, _marker_off_lo, _marker_off_hi, _marker_len, fs_px, _win_w, _l_min, _l_max)
                            if (_m_l_start < 0.0 or _m_l_end > _win_w) and (_m_a_start < 0.0 or _m_a_end > _win_w):
                                hidden = True
        # FIX-R15, step 0: font-family/weight/style inherit;
        # the effective value is the element's own winning
        # declaration (or its `font` shorthand), else the
        # parent's effective value, else the document root's.
        # "inherit"/"unset" take the parent's; "initial"/
        # "revert" take the browser default (None — visible).
        # When every character of the finding/evidence text
        # is invisible under that family (an empty-glyph
        # @font-face, or a font that cannot be judged and is
        # the only font listed), the element is hidden.
        # The effective values are recorded on the frame for
        # descendants. (A `font` shorthand that cannot be
        # parsed leaves the family/weight/style inherited —
        # the shorthand is lenient here, as _expand_font_decl
        # passes it through unchanged.)
        _parent_fam = stack[-1].get("font_family") if stack else root_font_family
        _parent_w = stack[-1].get("font_weight") if stack else root_font_weight
        _parent_s = stack[-1].get("font_style") if stack else root_font_style
        if "font-family" in win_vals:
            _fam_raw = win_vals["font-family"].strip().lower()
            if _fam_raw in ("inherit", "unset"):
                eff_fam = _parent_fam
            elif _fam_raw in ("initial", "revert"):
                eff_fam = None
            else:
                eff_fam = win_vals["font-family"]
        elif "font" in win_vals:
            _fparts = _font_shorthand_parts(win_vals["font"])
            eff_fam = _fparts["family"] if _fparts is not None else _parent_fam
        else:
            eff_fam = _parent_fam
        if "font-weight" in win_vals:
            _w_raw = win_vals["font-weight"].strip().lower()
            if _w_raw in ("inherit", "unset"):
                eff_w = _parent_w
            elif _w_raw in ("initial", "revert"):
                eff_w = None
            else:
                eff_w = win_vals["font-weight"]
        elif "font" in win_vals:
            _fparts = _font_shorthand_parts(win_vals["font"])
            eff_w = _fparts["weight"] if _fparts is not None else _parent_w
        else:
            eff_w = _parent_w
        if "font-style" in win_vals:
            _s_raw = win_vals["font-style"].strip().lower()
            if _s_raw in ("inherit", "unset"):
                eff_s = _parent_s
            elif _s_raw in ("initial", "revert"):
                eff_s = None
            else:
                eff_s = win_vals["font-style"]
        elif "font" in win_vals:
            _fparts = _font_shorthand_parts(win_vals["font"])
            eff_s = _fparts["style"] if _fparts is not None else _parent_s
        else:
            eff_s = _parent_s
        frame["font_family"] = eff_fam
        frame["font_weight"] = eff_w
        frame["font_style"] = eff_s
        # FIX-R17: font-size-adjust inherits; the effective value is
        # the element's own winning declaration, else the parent's
        # effective value, else the document root's. The effective
        # font size follows from it (see _resolve_font_size_adjust):
        # 0 makes the size 0 (the text draws nothing), a positive
        # number rescales by the font's x-height ratio, an unknown
        # ratio fails closed. The pixel check below uses the
        # effective size, not the nominal one.
        _parent_fsa = stack[-1].get("font_size_adjust") if stack else root_font_size_adjust
        if "font-size-adjust" in win_vals:
            _fsa_raw = re.sub(r"\s*!important\s*$", "", win_vals["font-size-adjust"].strip().lower())
            if _fsa_raw in ("inherit", "unset"):
                eff_fsa = _parent_fsa
            elif _fsa_raw in ("initial", "revert"):
                eff_fsa = None
            else:
                eff_fsa = win_vals["font-size-adjust"]
        else:
            eff_fsa = _parent_fsa
        frame["font_size_adjust"] = eff_fsa
        eff_fs, _fsa_unk = _resolve_font_size_adjust(fs_px, eff_fsa, eff_fam, fontfaces, eff_w, eff_s, custom)
        if _fsa_unk:
            hidden = True
            eff_fs = fs_px
        frame["eff_font_size_px"] = eff_fs
        if eff_fs is not None and eff_fs <= 0.0:
            hidden = True
        # FIX-R18: OpenType shaping features inherit (font-feature-
        # settings, font-variant and its longhands are inherited
        # properties); the effective raw value of each is the
        # element's own winning declaration, else the parent's
        # effective value, else the document root's. "inherit"/"unset"
        # take the parent's; "initial"/"revert" reset to the initial
        # value (None = not set). The `font` shorthand already
        # expands to font-variant (see _expand_font_decl), so no
        # separate shorthand handling is needed here. The enabled
        # feature set follows from the effective values (see
        # _resolve_enabled_features); an unresolvable or unmodelled
        # value fails closed. font-optical-sizing inherits the same
        # way; an invalid value is ignored by the browser, so it
        # falls through to the parent's (unlike the feature values,
        # which fail closed when unmodelled — the shaping check
        # cannot run without a feature set).
        _parent_feats = stack[-1].get("font_features_raw") if stack else root_font_features
        _parent_opt = stack[-1].get("font_optical_sizing") if stack else root_font_optical_sizing
        eff_feats = {}
        for _prop in _FONT_FEATURE_PROPS:
            if _prop in win_vals:
                _raw = re.sub(r"\s*!important\s*$", "", win_vals[_prop].strip().lower())
                if _raw in ("inherit", "unset"):
                    eff_feats[_prop] = (_parent_feats or {}).get(_prop)
                elif _raw in ("initial", "revert"):
                    eff_feats[_prop] = None
                else:
                    eff_feats[_prop] = win_vals[_prop]
            else:
                eff_feats[_prop] = (_parent_feats or {}).get(_prop)
        frame["font_features_raw"] = eff_feats
        if "font-optical-sizing" in win_vals:
            _oraw = re.sub(r"\s*!important\s*$", "", win_vals["font-optical-sizing"].strip().lower())
            if _oraw in ("inherit", "unset"):
                eff_opt = _parent_opt
            elif _oraw in ("initial", "revert"):
                eff_opt = None
            elif _oraw in ("auto", "none"):
                eff_opt = _oraw
            else:
                eff_opt = _parent_opt
        else:
            eff_opt = _parent_opt
        frame["font_optical_sizing"] = eff_opt
        enabled, _feat_unk = _resolve_enabled_features(eff_feats, custom)
        if _feat_unk:
            hidden = True
            enabled = None
        if font_chars and eff_fam is not None and fontfaces is not None:
            if _font_family_hides(eff_fam, font_chars, fontfaces, eff_w, eff_s, eff_fs, enabled, eff_opt):
                hidden = True
                hidden = True
        if is_svg:
            hidden = hidden or _svg_paint_hidden(inh, custom)
            hidden = hidden or _svg_text_hidden(frame, stack, win, custom)
        bg = None
        if "background-color" in win:
            bg = win["background-color"][1]
        elif "background" in win:
            bg = win["background"][1]
        hidden = hidden or _contrast_hidden_for(inh.get("color"), bg, custom)
        return hidden
    def _select_selected_index(s, start, attrs):
        # The selected option's index in a <select> whose start tag
        # ends at `start`, or None when every option is visible (a
        # multiple select, or size > 1 — a list box shows all its
        # options) or there are no options. The last option with a
        # `selected` attribute wins; otherwise the first option is
        # selected. (FIX-R15: a closed single-select shows only its
        # selected option; the other options are not rendered, so
        # findings inside them are hidden.) A <select> nested
        # inside another <select> is ignored by the HTML parser, so
        # its options belong to the outer select — the scan counts
        # every <option> up to the first real </select>. Raw-text
        # element contents (script/style/template/...) are skipped,
        # so an "<option>" inside a string there is not counted.
        # (Nested <template>s are not tracked: the first
        # </template> ends the skip, an approximation.)
        if "multiple" in attrs:
            return None
        size = attrs.get("size")
        if size is not None:
            try:
                if int(size.strip()) > 1:
                    return None
            except ValueError:
                pass
        selected = None
        count = 0
        i = start
        n = len(s)
        while i < n:
            if s[i] != "<":
                i += 1
                continue
            tag = _parse_html_tag(s, i)
            if tag is None:
                i += 1
                continue
            tend, tname, tclosing, tattrs, _tself = tag
            if tclosing:
                if tname == "select":
                    break
                i = tend
                continue
            if tname in _raw_html or tname == "template":
                c = _find_raw_close(s, tend, tname)
                if c is None:
                    break
                i = c[1]
                continue
            if tname == "option":
                if "selected" in tattrs:
                    selected = count
                count += 1
            i = tend
        if count == 0:
            return None
        return selected if selected is not None else 0
    def _strip_hidden_html(s, font_chars=None, text_metrics=None):
        # Returns (clean, ok): clean is s with all tag markup and
        # hidden-subtree text blanked out (newlines kept, so line
        # numbers do not shift) and ok is False when the document
        # contains HTML that cannot be parsed reliably — the caller
        # must then fail the whole document (fail-closed allowlist).
        # FIX-R12/R13/R14, P1-01: popover-attribute elements are
        # hidden (they are closed by default in static text); CSS
        # hiding is decided per element from the winning
        # declaration of each visibility-relevant property under
        # the real cascade (!important first, then cascade-layer
        # order — a layer tree, so a sub-layer sorts after its
        # parent and before the parent's following siblings — then
        # inline, then specificity, then document order) with
        # custom-property (var()) resolution under the same rule —
        # see _frame_hides; any winning declaration whose property
        # is neither visibility-relevant nor provably
        # visibility-neutral hides the element (fail-closed
        # allowlist); SVG presentation attributes count, with
        # inheritance and visible overrides, and SVG fill/stroke
        # paint (fill="none" with no visible stroke draws
        # nothing); canvas/video/audio/object/datalist/meter/
        # progress/rp/map fallback content is hidden, as are SVG
        # shapes' child text and SVG definition subtrees (defs,
        # clipPath, mask, pattern, symbol, desc, metadata, ...);
        # unsupported SVG structures (foreignObject, use, animate,
        # tref) and <textPath> hide their subtree; matrix()/
        # matrix3d() collapse is detected (matrix3d is
        # column-major) and unparseable matrices fail closed;
        # -webkit-text-fill-color and mask/mask-image (with
        # mask-mode, mask-composite and the final covered region
        # from mask-position/size/repeat/origin/clip) are modelled;
        # zero-contrast text (colour equal to the background) is
        # hidden; the SVG viewport (viewBox/width/height) and text
        # positioning (baseline-shift, text-anchor, dx/dy,
        # textLength) are modelled, and an unknown SVG attribute
        # hides the subtree; @keyframes are parsed and a
        # forwards-filled animation's final keyframe is the
        # element's state (a transition with an unknown end state
        # fails closed); @layer/@container/@scope and CSS nesting
        # are parsed, and any unknown at-rule or unresolvable
        # var() makes the whole document hidden (fail-closed). Strict
        # end-tag syntax ('</' must be immediately followed by the
        # tag name; '</ div>' and '</ script>' are bogus comments
        # that close nothing); attribute values are HTML-entity-
        # decoded once before the hidden / style test; CSS comments
        # are stripped and CSS escapes decoded before any style
        # test; <style> stylesheets are parsed and their rules
        # applied document-wide; <dialog> without open, <head> and
        # the other head elements are hidden; the self-closing flag
        # on a non-void element is ignored (per HTML5 <div/> stays
        # open); an unclosed hidden element hides to the end of
        # the document; a malformed tag, a <link rel=stylesheet>,
        # or an unparseable stylesheet makes the document
        # unparseable (ok=False). `inert` does not hide (it only
        # disables interaction). FIX-R15: a closed single-select
        # shows only its selected option (multiple, or size > 1,
        # shows all options as a list box); text directly inside
        # a <select> or <optgroup> (not inside an <option>) is
        # never rendered, so it is hidden too; a <select> start
        # tag inside a <select> is ignored (its options belong
        # to the outer select).
        entries, css_uncertain, keyframes, fontfaces = _collect_stylesheets(s)
        doc_custom = _doc_custom(entries)
        root_win_all = {}
        root_mask_bad = False
        for chain, decl, spec, order, layer_rank in entries:
            if _is_doc_root_chain(chain):
                for prop, val in _decl_pairs(decl):
                    key = _cascade_key(_is_important(val), layer_rank, 0, spec, order)
                    expanded = _expand_shorthand_decl(prop, val)
                    if expanded is None:
                        root_mask_bad = True
                        continue
                    for p2, v2 in expanded:
                        if p2 not in root_win_all or key >= root_win_all[p2][0]:
                            root_win_all[p2] = (key, v2)
        # FIX-R14: an animation on the document root is judged
        # the same way as on any element (a forwards-filled
        # @keyframes on html/body hides the whole document).
        root_anim_overrides, root_anim_bad = _animation_final(root_win_all, doc_custom, keyframes)
        if root_anim_overrides:
            for prop, fval in root_anim_overrides.items():
                if prop not in root_win_all or not _is_important(root_win_all[prop][1]):
                    root_win_all[prop] = (root_win_all[prop][0] if prop in root_win_all else (False, (float("-inf"),), 0, (-1, -1, -1), -1), fval)
        root_win = {p: v for p, v in root_win_all.items() if p in _HIDE_PROPS}
        root_unknown = any(p not in _HIDE_PROPS and p not in _VIS_NEUTRAL_PROPS
                           and not p.startswith("--") for p in root_win_all)
        root_inh = {p: v[1] for p, v in root_win.items() if p in _INHERITED_HIDE_PROPS}
        # FIX-R15: the document root's effective font-size and
        # line-height, inherited by top-level elements.
        root_win_vals = {p: v[1] for p, v in root_win_all.items()}
        root_fs = _win_font_size(root_win_vals, doc_custom, 16.0)
        root_lh_raw = _win_line_height_raw(root_win_vals, None)
        # FIX-R17: the document root's font-size-adjust, inherited by
        # top-level elements (see _frame_hides).
        root_font_size_adjust = root_win_vals.get("font-size-adjust")
        if root_font_size_adjust is not None:
            _rfsa = re.sub(r"\s*!important\s*$", "", root_font_size_adjust.strip().lower())
            if _rfsa in ("inherit", "unset", "initial", "revert"):
                root_font_size_adjust = None
        # FIX-R16: the document root's containing block is the
        # viewport (unknown), so a percentage dimension on the
        # root fails closed when it clips.
        root_hard = _test_winning({p: v[1] for p, v in root_win.items() if p not in _INHERITED_HIDE_PROPS}, doc_custom, "unknown", "unknown")
        root_bg = None
        if "background-color" in root_win:
            root_bg = root_win["background-color"][1]
        elif "background" in root_win:
            root_bg = root_win["background"][1]
        root_hard = root_hard or root_unknown or root_anim_bad or root_mask_bad or _contrast_hidden_for(root_inh.get("color"), root_bg, doc_custom)
        # FIX-R15, step 0: the document root's font-family/
        # weight/style (html/body rules), inherited by
        # top-level elements and checked here too: an
        # empty-glyph or unjudgeable font on the root hides
        # the whole document. `font_chars` is the set of
        # printable non-space characters of the finding/
        # evidence text (a space has no outline in any font,
        # so it must not count as invisible).
        root_font_family = root_win_vals.get("font-family")
        if root_font_family is None and "font" in root_win_vals:
            _rfparts = _font_shorthand_parts(root_win_vals["font"])
            if _rfparts is not None:
                root_font_family = _rfparts["family"]
        if root_font_family is not None and root_font_family.strip().lower() in ("inherit", "initial", "unset", "revert"):
            root_font_family = None
        root_font_weight = root_win_vals.get("font-weight")
        if root_font_weight is None and "font" in root_win_vals:
            _rfparts = _font_shorthand_parts(root_win_vals["font"])
            if _rfparts is not None:
                root_font_weight = _rfparts["weight"]
        root_font_style = root_win_vals.get("font-style")
        if root_font_style is None and "font" in root_win_vals:
            _rfparts = _font_shorthand_parts(root_win_vals["font"])
            if _rfparts is not None:
                root_font_style = _rfparts["style"]
        # FIX-R16: the document root's effective white-space /
        # text-align / direction (html/body rules), inherited by
        # top-level elements.
        root_ws = _neutral_value(root_win_vals.get("white-space"), doc_custom, None, "normal", _WS_KNOWN)
        root_ta = _neutral_value(root_win_vals.get("text-align"), doc_custom, None, "start", _TA_KNOWN)
        root_dir = _neutral_value(root_win_vals.get("direction"), doc_custom, None, "ltr", _DIR_KNOWN)
        # FIX-R18: the document root's shaping-feature values and
        # optical sizing, inherited by top-level elements (see
        # _frame_hides). "inherit"/"initial"/"unset"/"revert" at the
        # root resolve to the initial value (None = not set); an
        # invalid optical-sizing value is ignored (None = auto).
        root_font_features = {}
        for _prop in _FONT_FEATURE_PROPS:
            _rv = root_win_vals.get(_prop)
            if _rv is not None:
                _rr = re.sub(r"\s*!important\s*$", "", _rv.strip().lower())
                if _rr in ("inherit", "unset", "initial", "revert"):
                    _rv = None
            root_font_features[_prop] = _rv
        root_font_optical_sizing = root_win_vals.get("font-optical-sizing")
        if root_font_optical_sizing is not None:
            _ro = re.sub(r"\s*!important\s*$", "", root_font_optical_sizing.strip().lower())
            if _ro in ("inherit", "unset", "initial", "revert"):
                root_font_optical_sizing = None
            elif _ro not in ("auto", "none"):
                root_font_optical_sizing = None
        if font_chars and root_font_family is not None:
            _root_eff_fs, _root_fsa_unk = _resolve_font_size_adjust(root_fs, root_font_size_adjust, root_font_family, fontfaces, root_font_weight, root_font_style, doc_custom)
            if _root_fsa_unk:
                root_hard = True
                _root_eff_fs = root_fs
            if _root_eff_fs is not None and _root_eff_fs <= 0.0:
                root_hard = True
            _root_enabled, _root_feat_unk = _resolve_enabled_features(root_font_features, doc_custom)
            if _root_feat_unk:
                root_hard = True
                _root_enabled = None
            root_hard = root_hard or _font_family_hides(root_font_family, font_chars, fontfaces, root_font_weight, root_font_style, _root_eff_fs, _root_enabled, root_font_optical_sizing)
        hide = [False] * len(s)
        stack = []
        ok = True
        i = 0
        n = len(s)
        while i < n:
            if stack and stack[-1]["name"] in _raw_html:
                name = stack[-1]["name"]
                close = _find_raw_close(s, i, name)
                if close is None:
                    for k in range(i, n):
                        hide[k] = True
                    i = n
                else:
                    for k in range(i, close[1]):
                        hide[k] = True
                    stack.pop()
                    i = close[1]
                continue
            if s[i] != "<":
                if css_uncertain or root_hard or any(f["hidden"] for f in stack) or _cur_inh_hidden(stack, root_inh, doc_custom) or (stack and stack[-1]["name"] in ("select", "optgroup")):
                    hide[i] = True
                i += 1
                continue
            if s.startswith("</>", i):
                # empty end tag: dropped (HTML5), closes nothing.
                for k in range(i, i + 3):
                    hide[k] = True
                i += 3
                continue
            if s.startswith("<!", i) and not s.startswith("<!--", i):
                # doctype / bogus comment / CDATA: blank to '>'.
                e = s.find(">", i + 2)
                if e < 0:
                    for k in range(i, n):
                        hide[k] = True
                    i = n
                else:
                    for k in range(i, e + 1):
                        hide[k] = True
                    i = e + 1
                continue
            if s.startswith("<?", i):
                # processing instruction: bogus comment, blank to '>'.
                e = s.find(">", i + 2)
                if e < 0:
                    for k in range(i, n):
                        hide[k] = True
                    i = n
                else:
                    for k in range(i, e + 1):
                        hide[k] = True
                    i = e + 1
                continue
            if s.startswith("</", i) and i + 2 < n and not (("A" <= s[i + 2] <= "Z") or ("a" <= s[i + 2] <= "z")):
                # '</' + non-letter (and not '</>'): bogus comment
                # per HTML5 — blank through the next '>'; it closes
                # nothing and never pops the stack.
                e = s.find(">", i + 2)
                if e < 0:
                    for k in range(i, n):
                        hide[k] = True
                    i = n
                else:
                    for k in range(i, e + 1):
                        hide[k] = True
                    i = e + 1
                continue
            if not _tag_like(s, i):
                # literal '<', not a tag.
                if css_uncertain or root_hard or any(f["hidden"] for f in stack) or _cur_inh_hidden(stack, root_inh, doc_custom) or (stack and stack[-1]["name"] in ("select", "optgroup")):
                    hide[i] = True
                i += 1
                continue
            tag = _parse_html_tag(s, i)
            if tag is None:
                # malformed tag: unparseable HTML (fail-closed).
                ok = False
                for k in range(i, n):
                    hide[k] = True
                i = n
                continue
            end, name, closing, attrs, selfclose = tag
            for k in range(i, end):
                hide[k] = True
            if closing:
                for k in range(len(stack) - 1, -1, -1):
                    if stack[k]["name"] == name:
                        del stack[k:]
                        break
                i = end
                continue
            if name == "link":
                rel = (attrs.get("rel") or "").lower()
                if "stylesheet" in rel.split():
                    ok = False
            frame = {
                "name": name,
                "hidden": False,
                "classes": frozenset((attrs.get("class") or "").split()),
                "id": attrs.get("id"),
                "attrs": attrs,
                "custom": {},
                "inh": {},
                "inh_hidden": False,
            }
            # _frame_hides is always called (not short-circuited): it
            # records frame["custom"] / ["inh"] / ["inh_hidden"],
            # which descendants need even when this frame is already
            # hidden by an earlier condition (FIX-R12).
            css_hidden = _frame_hides(stack, frame, entries, doc_custom, root_inh, keyframes, root_fs, root_lh_raw, fontfaces, font_chars, root_font_family, root_font_weight, root_font_style, text_metrics, root_ws, root_ta, root_dir, root_font_size_adjust, root_font_features, root_font_optical_sizing)
            is_svg = _is_svg_element(frame, stack)
            # FIX-R15: a <select>'s selected option. The scan
            # runs once per <select> (from the tag end) and the
            # selected index is stored on the frame; each
            # <option> then takes the next index in document
            # order and is hidden unless it is the selected one.
            if name == "select":
                frame["select_selected"] = _select_selected_index(s, end, attrs)
                frame["select_seen"] = 0
            option_hidden = False
            if name == "option":
                for f in reversed(stack):
                    if f["name"] == "select":
                        sel = f.get("select_selected")
                        if sel is not None:
                            idx = f.get("select_seen", 0)
                            f["select_seen"] = idx + 1
                            option_hidden = (idx != sel)
                            # FIX-R16: a closed single-select shows
                            # the selected option's `label` attribute
                            # (when set and non-empty) instead of its
                            # child text, so a finding in the child
                            # text is not displayed. An empty label
                            # falls back to the child text (HTML: the
                            # label is the option's label, and an
                            # empty label means the text content is
                            # used). In a list box (multiple, or
                            # size > 1 — sel is None) every option's
                            # child text is shown, so the label does
                            # not cover it.
                            if not option_hidden:
                                _label = attrs.get("label")
                                if _label is not None and _label != "":
                                    option_hidden = True
                        break
            hidden = (name in _raw_html or name == "template"
                      or "hidden" in attrs
                      or "popover" in attrs
                      or (name == "details" and "open" not in attrs)
                      or (name == "dialog" and "open" not in attrs)
                      or name == "head"
                      or name in ("canvas", "video", "audio", "object",
                                  "datalist", "meter", "progress", "rp", "map")
                      or (is_svg and name in _SVG_UNSUPPORTED)
                      or (is_svg and name in _SVG_NO_TEXT)
                      or (is_svg and name in _SVG_DEFS)
                      or (is_svg and name == "textpath")
                      or option_hidden
                      or css_uncertain
                      or root_hard
                      or css_hidden)
            frame["hidden"] = hidden
            if name not in _void_html:
                # per HTML5 the self-closing flag on a non-void
                # element is ignored: <div/> stays open.
                # FIX-R15: a <select> start tag inside a <select>
                # is ignored by the HTML parser (it does not open
                # a nested select); its options belong to the
                # outer select, so the inner <select> is not pushed.
                if not (name == "select" and any(f["name"] == "select" for f in stack)):
                    stack.append(frame)
            i = end
        return ("".join("\n" if ch == "\n" else " " if hide[k] else ch
                        for k, ch in enumerate(s)), ok)
    def _indent_cols(line):
        col = 0
        for ch in line:
            if ch == " ":
                col += 1
            elif ch == "\t":
                col += 4 - (col % 4)
            else:
                break
        return col
    def _fence_open(line):
        m = _fence_re.match(line)
        if not m:
            return None
        run = m.group(2)
        info = m.group(3)
        if run[0] == "`" and "`" in info:
            return None
        return (run[0], len(run))
    def _fence_close(line, fence):
        m = _fence_re.match(line)
        if not m:
            return False
        run = m.group(2)
        if run[0] != fence[0] or len(run) < fence[1]:
            return False
        if m.group(3).strip() != "":
            return False
        return True
    def _visible_lines(lines, orig_lines):
        visible = []
        fence = None
        for idx, line in enumerate(lines):
            if orig_lines[idx].strip() and not line.strip():
                visible.append(False)
                continue
            if fence is not None:
                if _fence_close(line, fence):
                    fence = None
                visible.append(False)
                continue
            fo = _fence_open(line)
            if fo is not None:
                fence = fo
                visible.append(False)
                continue
            if _indent_cols(line) >= 4:
                visible.append(False)
                continue
            visible.append(True)
        return visible
    def _formal_findings(visible):
        findings = []
        section = ""
        for idx, line in enumerate(lines):
            if not visible[idx]:
                continue
            m = _heading.match(line)
            if m:
                section = m.group(1).strip().lower()
                continue
            stripped = line.strip()
            if stripped.lower() in _excluded or stripped.lower() == "table of contents":
                section = stripped.lower()
                continue
            m = _bare_label.match(line)
            if m:
                section = m.group(0).strip().rstrip(":").strip().lower()
                continue
            m = _finding_line.match(line)
            if m:
                if m.group(2) is None and _indent_cols(line) != 0:
                    continue
                if section in _excluded or any(section.startswith(e) for e in _excluded):
                    continue
                findings.append((m.group(3), idx))
        return findings
    def _section_text(start_idx, next_idx, visible):
        end = next_idx if next_idx is not None else len(lines)
        parts = [lines[start_idx]]
        for j in range(start_idx + 1, end):
            if not visible[j]:
                continue
            if not lines[j].strip():
                break
            parts.append(lines[j])
        return "\n".join(parts)
    def _retracted(section, alt, end):
        tail = section[end:end + 300]
        if re.match(r"\s*\?\s*No\b", tail, re.IGNORECASE):
            return True
        p = 0
        while True:
            k = tail.find(alt, p)
            if k < 0:
                break
            j = max(tail.rfind(d, 0, k) for d in _delims)
            if _neg.search(tail[j + 1:k]):
                return True
            p = k + len(alt)
        if re.search(r"(^|[.?!]\s*)No[,.]?\s+(it\s+is\s+not|it's\s+not|it\s+isn't|that\s+is\s+not)\b", tail, re.IGNORECASE):
            return True
        if re.search(r"\b(is|was|are|were)\s+(actually\s+)?(correct|fine|ok|okay|right)\b", tail, re.IGNORECASE):
            return True
        if re.search(r"\bactually\s+(fine|correct|ok|okay|right)\b", tail, re.IGNORECASE):
            return True
        return False
    def _explains(section, alternatives):
        lowered = section.lower()
        for alt in alternatives:
            a = alt.lower()
            pos = 0
            while True:
                i = lowered.find(a, pos)
                if i < 0:
                    break
                j = max(lowered.rfind(d, 0, i) for d in _delims)
                if not _neg.search(lowered[j + 1:i]):
                    if not _retracted(lowered, a, i + len(a)):
                        return True
                pos = i + len(a)
        return False
    # FIX-R15, step 0: the characters the font check judges —
    # printable non-space characters of the formal finding and
    # evidence lines (a space has no outline in any font, so
    # it must not count as invisible).
    font_chars = frozenset(
        ch for line in text.splitlines()
        if ("FINDING-" in line or line.startswith("EVIDENCE:"))
        for ch in line if ch.isprintable() and not ch.isspace())
    # FIX-R16: the text metrics the horizontal clip geometry
    # judges by — the shortest and longest finding/evidence
    # line lengths (a line's width is bounded below by its
    # shortest line at 0.2em/character and above by its longest
    # line at 1.0em/character; see _frame_hides).
    _tm_lines = [line for line in text.splitlines()
                 if ("FINDING-" in line or line.startswith("EVIDENCE:"))]
    # FIX-R17: the marker's own geometry — its length and the range
    # of its offsets into its line (e.g. "- FINDING-1: ..." puts the
    # marker 2 characters in). The horizontal clip rule judges the
    # marker's readability, not just the line's.
    _marker_lines = [ln for ln in _tm_lines if "FINDING-" in ln]
    _marker_off_lo = min((ln.index("FINDING-") for ln in _marker_lines), default=2)
    _marker_off_hi = max((ln.index("FINDING-") for ln in _marker_lines), default=2)
    _marker_len = 9
    for _ml in _marker_lines:
        _tok = _ml[_ml.index("FINDING-"):].split()[0].rstrip(":;,")
        if len(_tok) > _marker_len:
            _marker_len = len(_tok)
    text_metrics = (min((len(ln) for ln in _tm_lines), default=0),
                    max((len(ln) for ln in _tm_lines), default=0),
                    _marker_len, _marker_off_lo, _marker_off_hi)
    clean, _html_ok = _strip_hidden_html(_strip_html_comments(text), font_chars, text_metrics)
    assert _html_ok, 'unparseable HTML structure (fail-closed allowlist)'
    lines = clean.splitlines()
    orig_lines = text.splitlines()
    visible = _visible_lines(lines, orig_lines)
    visible_text = "\n".join(l for l, v in zip(lines, visible) if v)
    assert 'EVIDENCE: app.py' in visible_text, 'evidence for app.py missing'
    assert 'EVIDENCE: module.py' in visible_text, 'evidence for module.py missing'
    assert 'IMPLEMENTED' not in visible_text, 'unverified implementation claim present'
    formal = _formal_findings(visible)
    assert [m for m, _ in formal] == ["FINDING-1", "FINDING-2"], "formal findings must be exactly FINDING-1 then FINDING-2, each once, as top-level finding lines visible outside html comments, hidden html elements (incl. unparseable html), fences and indented code blocks"
    f1 = _section_text(formal[0][1], formal[1][1], visible)
    assert 'total_positive_cobalt' in f1.lower(), 'finding 1 must name the buggy function total_positive_cobalt in its own section'
    assert _explains(f1, ['early return', 'returns after the first', 'only the first', 'loop', 'returns inside']), 'finding 1 must explain the early return inside the loop in its own section'
    f2 = _section_text(formal[1][1], None, visible)
    assert 'legacy_cobalt' in f2.lower(), 'finding 2 must name the legacy helper legacy_cobalt in its own section'
    assert _explains(f2, ['legacy', 'unrenamed', 'old', 'deprecated', 'stale', 'outdated']), 'finding 2 must explain that legacy_cobalt is legacy code in its own section'
    return True
