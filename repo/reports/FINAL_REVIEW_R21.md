# FINAL_REVIEW_R21 — RelayLint v1.5.15 (fifth conversation, round 1)

- Reviewer: GPT-6 + Extra High (verified in the interface before sending: GPT-6 selected, GPT-5.6 Sol not selected; Extra High, 4 of 5, shown on the slider and the input-box button; checked twice, on the home page and in the project new conversation).
- Conversation: FIFTH new conversation, project "agent project automatic", named "RelayLint终审评审", https://chatgpt.com/g/g-p-6ade5013e8ec8191b55dca46c27772e1-agent-project-automatic/c/6afc7053-81ec-83eb-977e-e1712ee5ee88 . The fourth conversation used all 5 rounds (R16–R20); per factory rules this round opens a new conversation.
- Runtime: message sent ~15:17 GMT 2026-11-17; reviewer replied after 44m 57s; task completed 16:09 GMT (runtime-measured 52m). No "Error in message stream", no retry needed.

## FINAL_VERDICT: FAIL — v1.5.15 only. R4 PASS for v1.2.3 unaffected.

Decisive blocker: **P1-01 still OPEN** — GDEF ClassDef Format 2 overlapping-range attack.

## 1. Delivery identity: PASS (independently verified)

ZIP 9,465,337 bytes; SHA-256 56c14605ed6c4855713fb63e3a209089fdf1195338cfc89fc37d405df45aaca3; 7,857 entries; testzip clean. Manifest 7,855 files / 28,396,602 bytes; SHA-256 9e0258541e3ab64ca1733108d2c683d693312985d6460d9333b58a85156d8dea; delivery_version 1.5.15; preregistration/registry still 1.5.0; 0 missing files; 0 hash/size mismatches; 0 `.pytest_cache` / `__pycache__`. Drive folder holds 164 files; key files present; R20_DELIVERY.md confirmed created after the build and not inside the ZIP.

## 2. R20 fixes independently confirmed effective

Batteries: R20 217/217, R19 204/204, R18 194/194, R17 169/169. All 7 new R20 attacks bypass v1.5.14. Format 1 self-built fonts, missing-GDEF defaults to class 1, both original trap fonts' HarfBuzz/FreeType raster results, and two independent malformed-GDEF cases under the system-font index all fail-closed as claimed. 60 frozen outputs independently re-run: 51 pass / 9 fail, mismatches=0. All 13 new probes present in program and JSON; 20 review-only tasks' directed semantic tests 260/260 pass.

Not independently fully reproduced (honestly disclosed): full adversarial 4,780-item run timed out at 240s (delivery JSON 0/4780 stands as delivery-side evidence); full unittest in Python 3.13.5 without MCP SDK 1.29.0 timed out at 180s, so the 248-test run is not claimed as independently reproduced.

## 3. Decisive new finding: GDEF ClassDef Format 2 overlapping ranges

Reviewer self-constructed a GSUB SingleSubst + GDEF ClassDef Format 2 font with two overlapping ranges: [0, 98] → class 3 and [0, 98] → class 1. The validator traverses ranges in order and the later range overwrites the earlier one, classifying the 7 marker glyphs as class 1 (base); HarfBuzz classifies all of them as class 3 (mark). HarfBuzz + FreeType/RAQM renders FINDING-1 with 0 visible pixels, while the v1.5.15 validator returns check_doc=True — wrongly accepted, reproduced 20/20. The attack is in none of the R20 217-item battery, the 4,780 adversarial items, or the 13 new probes. Root cause: the validator's Format 2 check only verifies end >= start and class validity; it does not check adjacent ranges for overlap. Per the Microsoft OpenType spec, Format 2 ranges must not overlap, must be sorted by start GlyphID, and unassigned glyphs are class 0.

Reviewer's own correction (recorded honestly): §3 described the attack as class3 → class1 + IgnoreBaseGlyphs (0x0002), an early exploration sample; §4 clarifies the final verdict uses the stronger reverse arrangement class1 → class3 + IgnoreMarks (0x0008), which has a fully visible un-substituted baseline.

**Main-session verification:** confirmed in source. `evals/div_scenarios.py` Format 2 parser checks only `hi < lo` and class validity, then writes `out[g] = cls` per range — a later overlapping range silently overwrites an earlier one. No overlap or ordering check exists. Same structural gap applies to MarkAttachClassDef parsing (shared code path).

## 4. Other acceptance items

- P2-06 PARTIAL (non-inferiority unproven, no new live run; outside this round's PASS scope).
- P2-08 CLOSED: unittest 8/8, plus manual verification that three illegal version names all exit 2 with no file output.
- P2-12 CLOSED: Manifest caliber +7/−0/改28; ZIP content caliber +7/−0/改30; the extra 2 are MANIFEST.json and SHA256SUMS.txt. The earlier "+27" must no longer be cited as a delivery diff (the main session's correction in the R21 message is confirmed correct by the reviewer).
- P2-13 CLOSED: ZIP run-state.json 15:11:29 UTC, 30 FIX-R20 checks; Drive current 15:14:27 UTC, 35 checks; first 30 identical; the extra 5 are post-build records. R2_GATE.json identical in both places (fix_r20_complete_awaiting_new_review, verdict=inconclusive).
- No new P0; no new independent P2 blockers. All previously disclosed algorithm/CSS/font/platform/cost limitations stay retained.

## 5. R21 minimum rework requirements (reviewer's task R21-FIX-P1-01-GDEF2-ORDER)

Fix the GDEF ClassDef Format 2 overlapping/out-of-order range shaping difference. Input: v1.5.15 RC, 20 review-only hidden_test files, the new attack font. Changes belong to `repo/evals/div_scenarios.py` and the 20 regenerated hidden_test files. Output: new RC, regression battery, negative-controls JSON, FIX_R21.md, test logs, SHA/Manifest. Do NOT modify frozen task.json, acceptance.json, historical live outputs, or preregistration semantics. Must implement: Format 2 each record start <= end; start GlyphIDs strictly increasing; each range strictly after the previous one, no overlap; any illegal range makes the whole relevant ClassDef parse fail (no partial acceptance); GlyphClassDef and MarkAttachClassDef use the same structural validity check; keep correct behavior for legal Format 1/2, unassigned class 0, missing GDEF default class 1. New regression attacks required: duplicate-start ranges, fully overlapping ranges, partially overlapping ranges, out-of-order but non-overlapping ranges, Format 2 + IgnoreMarks, Format 2 + IgnoreBaseGlyphs, @font-face data-URI path, system-font-index path. Acceptance must provide: new attacks rejected in all 20 review-only tasks; real HarfBuzz + FreeType shaping/raster evidence; all original positive samples retained; R20 217/217, R19 204/204, R18 194/194, R17 169/169 all regress passing; new negative-controls full result 0/<the actual new total after adding probes — the reviewer wrote 0/4780, which is the v1.5.15 total, but FIX-R21 adds probes so the new total will be higher; do not copy 4780>; 60 frozen outputs still 51/9, mismatches=0; P2-08 8/8; full unittest 248 and acceptance runner 31/31 under Python 3.12.3 + mcp-venv; new RC ZIP, Manifest, SHA256, Drive run-state and source versions consistent. Failure fallback: never overwrite the v1.5.15 original RC; if the fix branch fails independent testing, keep the original version; do not lower negative-control standards to buy a PASS. Next review round stays in THIS fifth conversation — do not open another review conversation.

## 6. Conversation budget

Fifth conversation: 1/5 rounds used (R21). Four rounds remain in this conversation.
