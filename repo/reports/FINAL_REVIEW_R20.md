# FINAL_REVIEW_R20 — RelayLint v1.5.14 (fourth conversation, round 5, LAST round)

- Reviewer: GPT-6 + Extra High (verified in the interface before sending: GPT-6 selected, GPT-5.6 Sol not selected; Extra High, 4 of 5, shown on the slider and the input-box button).
- Conversation: https://chatgpt.com/c/6afc1772-d4cc-83ed-a633-44fe9a2bed4b ("RelayLint终审评审"), same conversation as R16–R19.
- Runtime: message sent ~13:34 GMT 2026-11-17; first reply timed out after ~3m 21s ("Message delivery timed out. Please try again.", reached only §2 with a preliminary finding about a language-system GSUB bypass, no verdict); retried ONCE in the same conversation (Retry button on the failed reply, same message, no new conversation); the retry completed in ~20 minutes and is the authoritative verdict. The retry's decisive finding differs from the interrupted first attempt. Task completed 14:41 GMT (runtime-measured 1h 07m).
- Review target: RelayLint_R19_Validator_v1.5.14_Delivery_2026-11-17.zip.

## FINAL_VERDICT: FAIL — v1.5.14 only. R4 PASS for v1.2.3 unaffected.

Decisive blocker: **P1-01 still OPEN** — GSUB GlyphClass / LookupFlag visibility bypass.

## 1. Delivery identity: PASS (independently verified)

Reviewer re-downloaded the ZIP from Google Drive and verified in an independent container, not reusing prior numbers. ZIP 7,850 entries; ZIP 9,355,067 bytes; Manifest 7,848 files / 27,110,559 bytes (sum of item sizes); Manifest SHA-256 **bf894d4f7e58931390938944532e048f708af239df5e04dd42188dde89be406e**; SHA256SUMS 7,848 items; 0 missing files; 0 hash/size mismatches; 0 `.pytest_cache`; 0 `__pycache__`; testzip clean. ZIP SHA-256 d83f3c9cde86d07ce45dd7e62acf2816468ecd47d7a055facedf962f4e17aa51 matches the delivery claim. delivery_version 1.5.14; preregistration/registry still 1.5.0; R18_DELIVERY.md inside the ZIP, R19_DELIVERY.md outside; battery_r19.py, real hidden_test.py and negative-controls JSON all inside. No identity or integrity issue found.

## 2. R19 fixes confirmed effective

Reviewer independently ran the in-ZIP battery_r19.py against the real new validator (not the delivery-side summary): R19 79/79 positive + 125/125 attacks = 204/204; R18 76/76 + 118/118 = 194/194; R17 64/64 + 105/105 = 169/169. Required Feature: parsed ~line 4110, MarkFilteringSet checked ~4134, required lookups stored ~4153, unconditionally executed ~4269, default enabled set includes rlig ~4369 — no longer handled as an ordinary enabled feature but via an independent required-lookup path. UseMarkFilteringSet: 0x0010 no longer a whole-lookup skip; GDEF MarkGlyphSetsDef parsed from the correct byte 12; coverage offsets converted relative to it; fail-closed on unparseable GDEF or out-of-range set index. R19 battery on v1.5.13: 119/125 fail vs 125/125 on the new validator — six new attacks genuinely distinguish old from new. No R18/R17 regression.

## 3. Decisive new finding: GDEF GlyphClassDef + LookupFlag gaps (P1-01)

The implementation still assumes the formal marker string's characters are always OpenType base glyphs. That assumption has no guarantee.

- **IgnoreMarks (0x0008) not modeled.** `_parse_gsub_table()` only sets skip for 0x0002; `_apply_gsub_sub()` only handles 0x0004 IgnoreLigatures; there is no glyph filtering for 0x0008 and no parsing of GDEF GlyphClassDef to tell whether a character's glyph is base, ligature, mark or component. A browser may skip a character in ligature matching under IgnoreMarks while the validator still matches the original consecutive glyph sequence. Example: a font classifies marker `I` as mark via GDEF; a ligature lookup with IgnoreMarks lets the browser skip that `I` in matching and replace the remaining marker sequence with an empty glyph (the `I` itself still draws, the rest of the marker vanishes); the validator, not simulating mark skipping, would still see non-empty outlines in the original sequence. This is distinct from the R19 UseMarkFilteringSet fix (filtering marks by a named set).
- **IgnoreBaseGlyphs (0x0002) symmetric problem.** Current code: `skip = bool(flag & 0x0002)`, then `if lk.get("skip"): continue` in `_apply_gsub()` — the whole lookup is ignored. But OpenType IgnoreBaseGlyphs ignores base glyphs, not mark glyphs. If a malicious font classifies marker characters' glyphs as marks, the browser may still apply the substitution on those characters while the validator skips the lookup entirely.
- **Status of the evidence:** this is a code-audit finding. The reviewer explicitly did NOT present it as a completed HarfBuzz/FreeType new-font attack reproduction; the pixel result of a concrete new font still needs to be built and verified separately. For this project's P1-01 safety acceptance the gap is enough to block closure: the validator cannot prove the real execution of these legal LookupFlags matches the browser.
- **Main-session verification:** confirmed in source. Generated hidden_test.py line 4149: `skip = bool(flag & 0x0002)`; line 4170: only 0x0004 IgnoreLigatures handled in `_apply_gsub_sub`; no 0x0008 handling anywhere in the GSUB path (the other 0x0008 hits are GPOS/other). Zero occurrences of GlyphClassDef / glyph_class in either `evals/div_scenarios.py` or the generated hidden_test.py — GDEF GlyphClassDef is not parsed at all.

## 4. Other acceptance items

- 60 frozen outputs: independently re-run — PASS 51 / FAIL 9, mismatches 0. 009/094 legal-paraphrase false negative retained, no relaxation of alternatives.
- Negative controls: evidence complete (program and JSON inspected, not just summary numbers): marker-only 0/100, correct 100/100, positives 440/440, adversarial 0/4640 (232 variants × 20). All 7 R19 new attack names genuinely present in div_negative_controls.py and the JSON. validator_version correctly updated to "FIX-R19 GSUB required-feature/mark-filtering review-only validator". The reviewer did NOT fully re-run the 4,640 items, so those totals remain delivery-side results, not reviewer reproductions.
- P2-08 CLOSED: tests.test_build_delivery 8/8 PASS; build_delivery.py rejects v1.5.14rc1 / v1.5.14.1 / xv1.5.14x with exit 2 and no file written.
- P2-12 CLOSED: Manifest caliber +5/−0/改28; ZIP size caliber +5/−0/改28; ZIP content SHA-256 caliber +5/−0/改30 (the extra 2 are MANIFEST.json and SHA256SUMS.txt); 20 review-only hidden_test.py changed; registry only 20 hidden_test_sha256; task.json 0; acceptance.json 0; no extra deletions.
- P2-13 CLOSED: Drive run-state vs ZIP snapshot — FIX-R19 checks 22 in ZIP vs 27 on Drive; updated_at 13:30:13 in ZIP vs 13:32:03 on Drive; FIX-R19 passed_local on both sides. The five differences are post-build/upload operation records, consistent with the post-build state update rule already adopted in FIX_R19.md. R2_GATE.json: decision fix_r19_complete_awaiting_new_review; verdict inconclusive; comparative_claims unproven; p1_01_status_before_round = not closed. After this round P1-01 must stay not closed; passed_local must not be read as review PASS.
- Full unittest / acceptance: delivery side 248 tests OK (Python 3.12.3, MCP SDK 1.29.0, skipped=1, 50.140s). Reviewer-side independent run in Python 3.13 timed out at 300s without completing, so not claimed as an independent reproduction. Acceptance independent: 30 PASS / 0 FAIL / 1 SKIP (AC-27 skipped for missing MCP SDK in the reviewer's environment; delivery side passes in mcp-venv with a real stdio test). Derivability 5/5; leak audit PASS; build delivery 8/8; batteries R17/R18/R19 all pass.

## 5. Honesty limitations (all retained)

GSUB lookup types 5/6/8 first-glyph coverage only; type 7 recursion ≤2; system fonts via fixed DejaVu/Liberation mapping; CSS/HTML visibility model is a heuristic subset; negation is clause-level; kern/GPOS positioning not modeled; font-size-adjust from-font treated as identity; 1 px² threshold is not equivalent to real rasterization; vertical marker em-box lower bound may over-hide; 009/094 legal paraphrases still rejected; Windows/macOS unverified. In particular, GDEF glyph classification and the remaining LookupFlag semantics must NOT be disclosed as mere performance/compatibility limits — they concern whether the validator wrongly accepts hidden findings and must be treated as an unclosed P1 safety issue.

## 6. Final P0/P1/P2 list

- P0: new P0 — 0.
- P1-01: GSUB GlyphClass / LookupFlag visibility bypass — OPEN.
- P2-06: confirmatory non-inferiority evidence — PARTIAL.
- P2-08: build protection — CLOSED.
- P2-12: dual-caliber diff — CLOSED.
- P2-13: run-state post-build sync — CLOSED.

Statistics unchanged: no new live runs; still v1.5.0's 300 rows (native 97/100, plain 96/100, RelayLint 97/100; primary conservative lower bound −0.060; secondary −0.062; non-inferiority margin −0.05; both comparisons INCONCLUSIVE). Cost UNKNOWN, no cost-saving claim; Claude Code adoption blocked_external; hooks unverified.

## 7. R20 minimum rework requirements (reviewer's)

Do not keep adding simple liga/rlig samples. Instead: (1) parse GDEF GlyphClassDef — never assume marker glyphs are base; (2) correctly implement IgnoreMarks and IgnoreBaseGlyphs; (3) audit MarkAttachmentType and all remaining LookupFlags; (4) fail-closed on any unparseable glyph class or filtering semantics; (5) build independent IgnoreMarks / IgnoreBaseGlyphs trap fonts and verify with real HarfBuzz + FreeType; (6) cover both the system-font index and @font-face paths; (7) put the new attacks and normal positive font samples into the battery and the 20-task negative controls; (8) keep the 60 frozen outputs at 51/9 and complete a full regression on the new RC. Any future PASS is still scoped to engineering fixes + offline engineering acceptance + delivery completeness only — never confirmatory non-inferiority. R4 PASS for v1.2.3 unaffected.

## 8. Conversation budget

This conversation has used 5/5 rounds (R16–R20). Per factory rules, the next review round must open a FIFTH new conversation, reviewing v1.5.15 or a later RC.
