# Jimijon — Kerning Measurement and Specimen Protocol

Based on Protocol v7 (2026-12-01), with subsequent production decisions recorded in the [changelog](../CHANGELOG.md).

The 50-unit standard is the geometric letterform-spacing reference. This protocol defines full and compact kerning measurement, optical review, specimen rendering and production validation. Existing approved kerning remains unchanged unless explicitly revised. See [design specifications](design-specifications.md) for construction and metrics, and the [kerning inheritance reference](kerning-inheritance.md) and [directional inheritance map](kerning_inheritance.csv) for character-specific assignments.

## Procedure

1. Load the font with its established metrics: 0-unit left sidebearing and 50-unit right sidebearing for standard glyphs. Recognize intentional outline overhangs, such as accented I/i, and approved exceptions.
2. Apply a temporary **50-unit centered stroke to every glyph**, expanding each outline outward by 25 units. Calculate and cache the expanded geometry for reuse.
3. Select the full or compact testing method below. Measure the selected target against every prescribed reference position for that method. Both methods remain active alternatives.
4. Move the neighboring glyph horizontally until its expanded contour touches the target's expanded contour, respecting their actual vertical positions. The combined expansion establishes a 50-unit clearance between the original contours. Do not add further clearance. Treat the resulting value as a geometric reference, not an automatic replacement of an approved value.
5. Record the resulting kerning adjustment to 1-unit precision. The full test also reports unexpanded contact, clearance and overlap diagnostics; the compact test reports only Current and Tested values. Where needed, separately measure unexpanded contour contact/overlap and identify whether the limiting feature is the main letterform or a diacritic. For collision repairs, verify the final proposed whole-unit value against the unexpanded outlines.
6. Check naturally spaced pairs to confirm they produce values near zero.
7. Measure previously kerned pairs for comparison, but preserve their existing values unless a change is explicitly approved.
8. Measure and report every pair in the selected test sequence, including previously approved pairs and zero-kerning defaults. These rules govern whether a tested value is adopted, not whether it is measured or displayed. Explicitly approved nonzero exceptions (for example, `#7 = −110`) remain valid.
9. Treat absent GPOS pairs as zero adjustments. Do not create explicit zero-valued entries unless technically necessary.
10. Render the specimen using original glyph outlines, without the temporary measurement strokes.
11. Deliver an SVG specimen with glyphs embedded as vector outlines and a UTF-8 CSV of current and tested kerning values for review. **Current** is the value stored in the OTF being tested; **Tested** is the value calculated by this procedure. A separate CSV or running log maintained by the owner records proposed and approved adjustments; neither changes Current until a new OTF contains the adjustment.

### Testing Methods

Both utilities use the same 50-unit measurement standard and optical review requirements. Neither replaces the other.

| Method | Utility | Reference scope | Specimen positions |
| --- | --- | --- | ---: |
| Full | `kerning_test.py` | 73 reference characters, both directions | 146 |
| Compact | `kerning_test_compact.py test` | 82 prescribed directional positions | 82 |

Use full testing for direct review of the complete 73-character reference set and additional measurement diagnostics. Compact testing reduces redundant measurements through directional class representatives and independent sides. Use individual tests or separate collision review whenever the selected sequence does not cover a required pair. Both methods accept explicitly selected mapped characters with nonempty outlines, including punctuation and ligatures; the reference glyphs must also be available. The priority and reference lists do not restrict target selection.

### Full Reference Character Set — 73 Characters

Test each character below in the listed order, in both directions against the target glyph. This is the full reference set, not a complete inventory of the font. The specimen and CSV contain 146 positions (145 unique ordered pairs when the target belongs to the reference set). Both self-pair positions remain in the full output.

```text
ABCDEFGHIJKLMNOPQRSTUVWXYZ
abcdefghijklmnopqrstuvwxyz
0123456789
, . … ' " ‘ ’ “ ” ? ¿
```

### Compact Reference Sequence — 82 Directional Positions

Use the exact 41-row sequence below. The asterisk denotes the selected target glyph, not the literal asterisk. In `*H`, the target precedes H; in `H*`, H precedes the target. The columns are specimen positions, not a requirement that every left column pair be incoming or every right column pair be outgoing.

```text
*A    A*
*H    H*
*O    O*
*a    a*
*i    i*
*u    u*
---------
*S    S*
*T    T*
*V    V*
*Y    Y*
*Z    Z*
*s    s*
*v    v*
*z    z*
*2    2*
*3    3*
*5    5*
*8    8*
---------
*Ì    Ì*
*Í    Í*
*Î    Î*
*Ï    Ï*
*ì    ì*
*í    í*
*î    î*
*ï    ï*
---------
*U    K*
*f    b*
k*    *J
B*    C*
E*    F*
G*    L*
P*    R*
c*    e*
f*    r*
t*    *X
*x    1*
*4    6*
*7    *9
---------
*.    .*
*?    ﬆ*
```

- Rows 1–6: Bilateral class representatives.
- Rows 7–18: Bilateral independent sides.
- Rows 19–26: Accented I/i exceptions.
- Rows 27–39: Remaining representatives and independent sides.
- Rows 40–41: Punctuation and ligature exceptions.

All 82 positions are rendered, including zero-valued pairs. Measure each distinct ordered pair once and export it once, in first-occurrence specimen order. The CSV contains 81 records when the target is present in both reference directions (one repeated self-pair), otherwise 82 records, plus the header. Digit `0` is represented by `O` in both directions. This reference map does not restrict the target to listed characters.

### Zero-kerning defaults

Use the current [directional inheritance map](kerning_inheritance.csv) for character-level zero defaults and exclusions. These govern adoption, not eligibility for measurement, specimen display or collision detection. Preserve explicitly approved exceptions and distinguish zero defaults from independent directions that remain eligible for optical review. Question marks and baseline punctuation may be kerned optically subject to approval. Opening and closing curly quotations normally receive kerning only on their inward-facing sides. See the directional punctuation rules below.

Document approved zero-kern symbol overlaps separately; do not silently adopt nonzero values or describe fonts with residual overlaps as collision-free. Treat absent GPOS pairs as zero, without adding explicit zero records.

### Measurement Geometry

The standard geometric reference for letterform clearance is **50 font units**.

- Apply a 50-unit centered stroke to each glyph.
- Each stroke expands its glyph outward by 25 units.
- Two expanded outlines touch when their original contours are separated by 50 units. If the expanded outlines have no common vertical extent for horizontal contact, report a Tested value of zero.
- Apply the expansion consistently to every glyph, regardless of whether it appears first or second in a pair.
- Calculate each glyph's expanded geometry once and reuse it across measurements where practical.
- Construct filled geometry by resolving the contour winding of every enclosed face (nonzero winding), not by subtracting every contour whose direction differs from the largest contour. Detached marks remain filled regardless of winding; true nested counters remain empty. Verify detached components explicitly before expansion. Audit CFF contour direction separately: exterior contours counterclockwise, counters clockwise. Flag self-intersections independently rather than silently redrawing them. Use regression checks for detached marks and nested counters before running new specimens.
- Use consistent stroke joins, caps, curve handling, and numerical precision throughout testing.
- Round final kerning adjustments to the nearest whole font unit.

Previously approved kerning values remain unchanged unless specifically superseded. A collision repair may require rounding away from contact rather than to the nearest unit; record the actual adopted value and verify it.

### Optical review and adjustment threshold

- For new kerning, disregard measured adjustments with an absolute magnitude below 10 units by default, unless needed to resolve actual contour contact/overlap or explicitly approved. This is a candidate-selection threshold, not a minimum contour-clearance rule. It does not erase existing approved kerning.
- Retain every measurement in the specimen and CSV, including values below the threshold and zero-default pairs. Adopt only pairs with a meaningful optical benefit or an approved collision repair.
- Prioritize the horizontal spacing between principal facing surfaces rather than a small diagonal gap between rounded corners. The 50-unit measurement is a reference, not a mandatory minimum for every local contour gap.
- Use consistent values for geometrically equivalent pairs when optical review supports them. Preserve meaningful exceptions to rounded increments where the facing contours warrant them. Do not force values to multiples of five or ten.
- Examples from Stubbed: selected F/lowercase pairs use −50 rather than the measured −13 where the facing horizontal gap warrants it; selected T/lowercase pairs use −200. These are approved style-specific values, not universal kerning recipes. Validate actual contours at the adopted positions.

### Directional inheritance

Group characters by equivalent complete left or right side profiles rather than individual corners. These are inheritance groups, not OpenType kerning classes. The asterisk represents a neighboring character: `*H` refers to the left side of H; `H*` refers to its right side.

- Use the left-side source when a character follows its neighbor and the right-side source when it precedes its neighbor.
- Class representatives supply values to their class members; individual members supply values only to their own applicable derivatives, not sibling class members.
- Apply inheritance in both positions of a pair and through intermediate characters where applicable.
- Explicit pair approvals, including zero, take precedence. Accent-specific assignments override general character inheritance where approved. More specific inherited sources take precedence when at least as close in both directions and closer in at least one. Review conflicting equally specific or incomparable sources.
- Consolidate identical pairs and retain individual approved values for production. Validate actual geometry separately for each design.

Maintain the complete assignments in the [kerning inheritance reference](kerning-inheritance.md) and [directional inheritance map](kerning_inheritance.csv), rather than duplicating character tables here. The compact specimen sequence remains a measurement reference, not an exhaustive inventory or an independent definition of the inheritance map.

### Directional punctuation kerning

| Punctuation | Eligible for optical kerning | Zero by default |
| --- | --- | --- |
| Opening curly quotes | `“*` `‘*` | `*“` `*‘` |
| Closing curly quotes | `*”` `*’` | `”*` `’*` |
| Baseline punctuation | `*.` `.*` `*,` `,*` `*…` `…*` | Neither direction is restricted to zero |

The asterisk represents any neighboring glyph. Eligibility does not imply that a nonzero adjustment is required. Baseline punctuation may be kerned optically in either direction, subject to approval. When two punctuation rules apply to the same pair, a remaining directional zero rule takes precedence unless explicitly superseded. For new exceptions to the remaining directional zero rules, require actual contour contact or overlap and explicit approval. Preserve previously approved values unless explicitly superseded.

- For a trailing period after an overhang character, use the rightmost extent of the overhanging glyph as the alignment reference: align the right edge of the period with that extent, subject to optical review and collision validation. Do not maximize the tuck-under merely because the geometry permits it.
- Test period as the primary baseline punctuation target in both directions. Use approved period-to-comma and period-to-ellipsis assignments in the current directional map; optical eligibility in both directions does not imply automatic bilateral inheritance. Inherit the value, not the period's right-edge alignment. For example, Stubbed `F. = −200` gives `F, = −200` and `F… = −200`.
- The double curly quotation marks `“` and `”` remain priority targets for full testing. Quotation marks are not included in the compact reference sequence, but may be explicitly tested with either method, including single quotation marks. Apply approved correspondences `“*` to `‘*` and `*”` to `*’`, including quotation-specific assignments and explicit optical exceptions. Do not automatically apply unreviewed single-quotation values. Follow the current inheritance map and pair-level approval record. Preserve separately approved quotation pairs. Straight quotes remain subject to the general zero-kerning defaults; do not automatically inherit curly-quote values.
- Check each inherited pair independently for contact or overlap; flag any required exception for approval rather than silently changing the inherited value. If more than one inheritance rule applies to a pair, flag conflicting values for review.
- Capital P remains in the full reference set and is independently tested on its right side in the compact sequence; its left side inherits from H. Quotation marks do not inherit from period as a character class.
- Continue measuring and displaying both directions in full specimens and every prescribed position in compact specimens. Directional restrictions govern adoption of new optical kerning values, not measurement, reporting or collision detection.

### Optical clearance and diacritics

- Prioritize spacing between the underlying letterforms. A diacritic may have less than 50 units of clearance when the contours do not touch or overlap. Do not open naturally spaced letterforms merely to enforce a 50-unit accent gap.
- Correct actual contour intersections or contacts, subject to explicit zero-default exceptions and owner approval. Distinguish positive-area overlap, zero-area contact and small positive clearance. A small positive clearance is not automatically a defect.
- Ten units of accent clearance may serve as a starting proposal; final values are optically approved, not dictated by a universal 10-unit minimum. The owner-approved Sharp examples include `ïM = +20`, `iï = +14`, `ïF = 0`, `ïV = 0`, `ïT = +20`, and `¿ï = +58`. These values are style-group-specific, not universal recipes.
- Preserve existing values for proposed differences of 1–2 units by default, unless actual contact/overlap is resolved or the owner explicitly approves an override. Previously approved superscript corrections take precedence.
- Accented variants may inherit a base-letter pair when the accent does not cause contact or overlap. Inspect exceptions at their actual positions.
- Use the actual advance width, not merely the stem width, when placing the next glyph. For Sharp `ï`, a 200-unit stem plus 50-unit right sidebearing gives a 250-unit advance; the 316-unit diaeresis centered over the stem extends 58 units beyond each stem edge. This yields geometric bearings −58 and −8 in the upright. Do not increase advance just to contain the accent.
- All 12 diaeresis glyphs have a 316-unit combined dot width in the current approved upright geometry (before oblique shear). Preserve the individual shapes and established optical offsets.

## Kerning Priority Characters and approved values

### Kerning Priority Characters — 20

`F f J L S s T t V v 2 4 5 6 7 9 ? . “ ”`

These are the established priority targets for systematic full kerning tests, selected for their demonstrated spacing requirements. Priority status does not imply that every pair involving the character is approved, or that every combination needs kerning. Lowercase t and f belong to the protruding-arm category. Period is the shared test target for baseline punctuation; the double curly quotation marks are the full-test priority targets for curly quotations. Capital P is not a dedicated priority target, but remains a reference character. Compact testing uses its separate directional reference sequence; either method may explicitly test any supported target.

### Preservation Rules

1. Preserve all existing approved kerning values unless explicitly superseded, regardless of priority status.
2. Read Current kerning values from the OTF being tested. Proposed or approved adjustments recorded separately do not change Current until incorporated into a new OTF.
3. Do not replace existing values merely because a new measurement differs.
4. Flag discrepancies for review, but do not automatically classify them as errors.
5. Record proposed and approved adjustments in a CSV or running log separate from the tested OTF. Do not substitute logged adjustments for Current values in specimens or measurements.
6. Apply zero-kerning defaults and the current directional punctuation rules. Preserve previously approved exceptions; for new exceptions to remaining directional punctuation zero rules, require actual contour collision or contact and explicit approval. Approved optical kerning of baseline punctuation in either direction is eligible without a collision requirement.
7. Store only necessary nonzero pairs in a new kerning table. When rebuilding from zero, do not import a legacy table automatically. When revising a previously approved table, apply only approved changes.

### New Character Testing

New glyphs, including accented letters, ligatures and symbols, require kerning evaluation. Test explicitly with either utility, using the priority set for targeted review and the full reference set or additional glyphs when geometry or collision findings warrant it. For derivatives, inherit suitable base-letter kerning after inspecting actual outlines, accents and metrics. Preserve existing approved values; an absent pair is zero, not inherently an error. Expanded testing and exhaustive collision audits remain available beyond either specimen sequence.

### Accent and ligature inheritance

Use approved base-character and constituent-letter values as starting points where assigned by the current directional map. Independently test `Ì Í Î Ï ì í î ï` in both directions. Inspect accents whose position materially affects clearance, and use approved accent-specific assignments and exceptions for capital T and incoming numeral 7. Numerical approvals from Stubbed are design-specific; do not treat them as family-wide values.

Ligatures inherit external kerning from the component forming the relevant visible edge, subject to the actual geometry and approved assignments. The incoming side of `ﬆ` inherits from `s`; its outgoing side is independent. Review ligature-to-ligature pairs separately. `ﬆ` means the single substituted glyph, not a two-character string. OpenType substitution does not automatically establish external kerning relationships; check actual shaping as well as individual outlines and effective pair values.

Keep an explicit pair-level approval record and resolve duplicate or conflicting entries before applying them. Preserve approved values, including deliberate zeros, over inherited proposals. Include approved inherited values explicitly in build input; the build utility does not generate them. Compare the saved effective table against intended additions, revisions and removals.

## Kerning Specimen Layout — Approved Standard

| Property | Specification |
| --- | --- |
| Columns | 2 |
| Rows | Full: 73; compact: 41 |
| Pair arrangement | Full: reflected pairs on the same row; compact: prescribed two-column sequence |
| Example | Full: sA / As, sB / Bs; compact: sA / As, sH / Hs |
| Character order | Exact reference sequence for the selected method above |
| Section dividers | Full: none; compact: after rows 6, 18, 26 and 39 |
| Row height | 150 px |
| Column width | 770 px |
| Total width | 1540 px |
| Pair font size | 120 px (1000 UPM) |
| Main heading | 24 px, bold |
| Pair labels | 16 px |
| Pair label format | `{pair} current {signed value} tested {signed value}` |
| Pair label example | `54 current +0 tested −51` |
| Signed value examples | +0, −15, +10 |
| Label color (matching values) | #101010, regular weight |
| **Label color (different values)** | **#800000, bold weight** |
| Glyph baseline | 133 px below row top |
| Alternating backgrounds | White / #EFEFED |
| Glyph color | #101010 when values match; #800000 when values differ |
| Canvas height | 64 px header plus 150 px per row; full: 11,014 px; compact: 6,214 px |
| Measurement strokes | Never displayed in specimen |
| Deliverable format | SVG with embedded vector glyph outlines; labels remain text |
| Measurement data | Full: UTF-8 CSV with `Pair,Current,Tested` and diagnostic columns; compact: UTF-8 CSV with exactly `pair,current,tested` |

### Rendering Rules

1. For full testing, display both pair directions on the same row. For compact testing, follow the approved 41-row sequence, including non-reflected pairs and repeated self-pair positions.
2. Render each pair using its Tested kerning value, independently of its Current OTF value, including previously approved and zero-default pairs.
3. Label each pair with its characters, Current OTF kerning value, and Tested kerning value.
4. Display signed values, including `+0` for zero and `+` for positive adjustments.
5. When current and measured values differ, render the **entire pair label in bold dark red (#800000)** and both glyph outlines in the same dark red (#800000). Otherwise, use regular-weight #101010 for the label and #101010 for both glyph outlines. Apply this rule independently to each pair.
6. Use original glyph outlines, without the temporary measurement strokes.
7. Preserve existing approved values for all pairs unless explicitly authorized to change them.
8. Display the Tested value for every pair, including zero-kerning defaults and previously approved pairs. Do not suppress or replace a measurement because of a preservation rule; adoption of a Tested value is a separate decision.
9. Include all prescribed positions for the selected method, even when their kerning values are zero.
10. Use the same layout for each method and the same scale across all Jimijon font variants for consistent visual comparison.

**Purpose:** Provide a complete, consistent visual record of the selected test sequence, comparing Current OTF values with Tested values for optical review. The full specimen contains 146 positions; the compact specimen contains 82. Neither is an exhaustive collision audit.

## Kerning CSV and Production Workflow

### TEST — Generate measurement specimens

Both utilities read the source font without changing it and support the Jimijon explicit horizontal XAdvance GPOS pair format. Dependencies and installation instructions belong to the production tools documentation. Quote shell-sensitive target characters and filenames as necessary.

```bash
python3 kerning_test.py SOURCE.otf TARGET
python3 kerning_test_compact.py test SOURCE.otf TARGET
```

| Method | Output |
| --- | --- |
| Full | SVG and diagnostic CSV; existing `Stubbed-VERSION-Kern-TARGET` filename convention |
| Compact | `SOURCE-STEM-Compact-U+XXXX.svg` and `.csv`, where U+XXXX is the target code point |

The full CSV retains all 146 position records, including the repeated self-pair where applicable. Its exact header is:

```csv
Pair,Current,Tested,UnroundedTested,CurrentClearance,CurrentOverlapArea,TestedClearance,UnexpandedContactKern,PunctuationReviewRequired
```

The compact CSV retains only the 81 or 82 unique ordered pairs in specimen order, with exactly these columns:

```csv
pair,current,tested
```

Current is the source font's stored value; Tested is a geometric proposal, not approval. Review the SVG and CSV. Record selected or adjusted values in a separate `pair,value` CSV. When a full test is used as the basis for EXPAND or BUILD, prepare a `pair,value` CSV from its selected measurements; the original nine-column full CSV is not a directly accepted input to those operations.

### EXPAND — Generate inherited pair values

```bash
python3 kerning_test_compact.py expand SOURCE.csv
```

The compact utility automatically recognizes either of the following exact headers:

| Input header | Value used |
| --- | --- |
| `pair,current,tested` | Tested; Current is ignored |
| `pair,value` | Supplied value |

Output: `SOURCE-STEM-expanded.csv`, using `pair,value`.

- Expand both pair positions using the approved assignments in `kerning_inheritance.csv` and applicable pair-specific rules. Designated representatives expand to their class members and applicable descendants; a nonrepresentative expands only to its own applicable derivatives.
- Preserve every explicitly supplied pair, including zero. Apply explicit-value and more-specific-source precedence; consolidate identical records and reject unresolved conflicting values.
- Each pair must contain exactly two Unicode characters and each value must be a signed whole-unit integer within the signed 16-bit range. EXPAND does not require a source font and does not check whether characters are mapped in a particular font.
- EXPAND is a candidate-generation operation, not optical approval. Do not rely on it to enforce all optical thresholds, zero-default exceptions or collision rules; inspect the output. It does not establish the geometric safety or optical suitability of inherited pairs. Review all proposed changes before merging or building. If expanding a native measurement CSV, every Tested value in that file is treated as an explicit source value for the expansion, not as production approval.

### Extended character review

For an expanded glyph inventory, use `kern_inherit.py` to establish a baseline from the approved previous font and current inheritance assignments. Extend existing values to newly mapped glyphs rather than re-expanding all historical kerning. Keep independently assigned directions and explicit zeros distinct. Use the compact utility's audit operation to review new and authorized replacement outlines against that baseline. Export explicitly approved audit adjustments before merging or building. The inherited baseline and measurement results are not production approvals, and the audit must not silently replace them.

### MERGE — Consolidate the kerning record

```bash
python3 kerning_test_compact.py merge MASTER.csv REVISIONS.csv
```

Both inputs and the output use `pair,value`. Output: `MASTER-STEM-merged.csv`.

- Replace master values for matching pairs with revision values and append new pairs.
- Preserve unrelated master pairs and explicit zero values. Reject duplicate records within either input file, even when their values match.
- Review the consolidated changes, including inherited values, against the source OTF and approval record. Neither input is modified.

The master may be the existing approved pair record or an appropriate export of the current source font. `kern_export.py` can export its existing kerning table; use only records supported by `kern_build.py` for production. MERGE is optional when an approved incremental pair list is sufficient.

### BUILD — Apply approved kerning

```bash
python3 kern_build.py SOURCE.otf PAIRS.csv NEW_VERSION --optimize
```

Use `pair,value` records containing only approved instructions, including approved inherited changes. Negative values tighten spacing, positive values loosen spacing, and explicit zero removes an existing pair. Unlisted pairs remain unchanged in the source font's kerning table. Omitting a pair from an input CSV is not a removal instruction; use zero for any approved removal. Reject duplicate records and characters not mapped in the source font.

Complete CSV preparation, inheritance review, conflict resolution and merging before incrementing the font version. Build once per approved revision using a new version greater than the source version. `--optimize` requests an optimized OTF. Consult the installed build utility and production tools documentation for output locations; do not overwrite the approved source.

The full test, compact test, EXPAND and MERGE do not modify fonts or source CSVs. They refuse to overwrite their existing outputs and accept `--output-dir DIRECTORY`, defaulting to the current working directory. BUILD is a separate production operation with its own output and version safeguards. Neither automated measurement nor CSV preparation constitutes optical approval, collision validation or a production release.


## Collision-only review and production validation

The normal reflected-pair specimen remains the standard for a full target-glyph test, and the compact specimen is an active alternative. An exhaustive collision audit is a separate review: test all ordered combinations of nonempty glyphs, using actual advances and GPOS values. Include accented glyphs and directly positioned ligatures, and distinguish this scope from full multi-glyph shaping coverage. Polygonal approximations of vector contours may be used; state the precision and distinguish approximated intersections from exact Bézier geometry.

For a collision-only or change-only comparison sheet, use current on the left and proposed on the right, clearly labeled. Preserve the normal scale and width, but increase row height where needed to accommodate ascenders, accents and descenders. Do not replace either standard test layout with this exception. List previously approved pairs and zero-default conflicts separately for approval; retain actual overlaps in the report even if the current value is preserved.

Accumulate approved changes in one pair-level record before incrementing a style's version. Preserve originals, validate the exact baseline, apply only approved changes, then reopen the new OTF and verify all approved values, unrelated kerning, outlines, advances, Unicode mapping, OpenType features and version metadata. Repeat collision checks where required; report residual exceptions. For synchronized designs, verify identical complete GPOS tables and preserve each style's own contours and metadata. Do not infer independent optical or geometric validation of companion styles solely from matching GPOS.

Consult the [project README](../README.md) and [changelog](../CHANGELOG.md) for release information. Record revision-specific validation results and approved residual exceptions in the changelog. Do not import an existing kerning table into a new independently kerned design without explicit approval.
