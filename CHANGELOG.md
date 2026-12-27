# Jimijon Logofont — CHANGELOG

This changelog documents the design and development of Jimijon, including glyph construction, kerning, OpenType features, production tools and validation.

Entries are organized in reverse chronological order and use Conventional Commits terminology where applicable. Historical records were reconstructed from development conversations, font audits and build logs. See [Gaps and numbering qualifications](#history-qualifications) for historical limitations.

## Contents

- [Unreleased](#unreleased)
- [2026-12-27 — Kerning and v2.104 release](#milestone-2026-12-27-kerning)
- [2026-12-26 — Glyph corrections and v2.103 release](#milestone-2026-12-26-glyph-corrections)
- [2026-12-19 — Unicode normalization and v2.102 release preparation](#milestone-2026-12-19-unicode-normalization-and-v2102-release-preparation)
- [2026-12-15 — Licensing and public repository release preparation](#milestone-2026-12-15-licensing-and-public-repository-release-preparation)
- [2026-12-15 — Native OTF alignment corrections](#milestone-2026-12-15-native-otf-alignment-corrections)
- [2026-12-13–2026-12-15 — TrueType production and Google Fonts preparation](#milestone-2026-12-13-2026-12-15-truetype-production-and-google-fonts-preparation)
- [2026-12-13–2026-12-15 — Outline normalization and functional improvements](#milestone-2026-12-13-2026-12-15-outline-normalization-and-functional-improvements)
- [2026-12-12 — Latin Core layout completion](#milestone-2026-12-12-latin-core-layout-completion)
- [2026-12-11–2026-12-12 — Family kerning completion and Oblique regeneration](#milestone-2026-12-11-2026-12-12-family-kerning-completion-and-oblique-regeneration)
- [2026-12-09 — Sharp Latin Core expansion](#milestone-2026-12-09-sharp-latin-core-expansion)
- [2026-12-07 — Family-wide metadata standardization](#milestone-2026-12-07-family-wide-metadata-standardization)
- [2026-11-30–2026-12-01 — Compact kerning workflow](#milestone-2026-11-30-2026-12-01-compact-kerning-workflow)
- [2026-11-29 — Stubbed kerning development and reduction](#milestone-2026-11-29-stubbed-kerning-development-and-reduction)
- [2026-11-28 — Sanded and Rounded A and Æ revisions](#milestone-2026-11-28-sanded-and-rounded-a-and-revisions)
- [2026-11-28 — Family-wide technical repairs](#milestone-2026-11-28-family-wide-technical-repairs)
- [2026-11-27–2026-11-28 — Stubbed Bold Oblique and production tooling](#milestone-2026-11-27-2026-11-28-stubbed-bold-oblique-and-production-tooling)
- [2026-11-27–2026-11-28 — Lossless CFF optimization](#milestone-2026-11-27-2026-11-28-lossless-cff-optimization)
- [2026-11-26–2026-11-27 — Selective Stubbed kerning and geometry repairs](#milestone-2026-11-26-2026-11-27-selective-stubbed-kerning-and-geometry-repairs)
- [2026-11-26–2026-11-27 — Stubbed Bold construction](#milestone-2026-11-26-2026-11-27-stubbed-bold-construction)
- [2026-11-26 — Subsequent outline and kerning corrections](#milestone-2026-11-26-subsequent-outline-and-kerning-corrections)
- [2026-11-26 — Technical repairs, diaereses and kerning](#milestone-2026-11-26-technical-repairs-diaereses-and-kerning)
- [2026-11-21 — Early version history](#milestone-2026-11-21-early-version-history)
- [2026-11-20 — Early version history](#milestone-2026-11-20-early-version-history)
- [2026-11-19 — Early version history](#milestone-2026-11-19-early-version-history)
- [2026-11-16 — Early version history](#milestone-2026-11-16-early-version-history)
- [2026-11-15 — Early version history](#milestone-2026-11-15-early-version-history)
- [2026-11-14 — Early version history](#milestone-2026-11-14-early-version-history)
- [2026-11-08 — Early version history](#milestone-2026-11-08-early-version-history)
- [2026-11-06 — Early version history](#milestone-2026-11-06-early-version-history)
- [2026-11-05 — Early version history](#milestone-2026-11-05-early-version-history)
- [2026-11-04 — Early version history](#milestone-2026-11-04-early-version-history)
- [2026-11-03 — Early version history](#milestone-2026-11-03-early-version-history)
- [2026-11-02 — Early version history](#milestone-2026-11-02-early-version-history)
- [2026-11-01 — Early version history](#milestone-2026-11-01-early-version-history)
- [2026-10-31 — Early version history](#milestone-2026-10-31-early-version-history)
- [2026-10-30 — Early version history](#milestone-2026-10-30-early-version-history)
- [2026-10-29 — Early version history](#milestone-2026-10-29-early-version-history)
- [2026-10-28 — Early version history](#milestone-2026-10-28-early-version-history)
- [2026-10-27 — Early version history](#milestone-2026-10-27-early-version-history)
- [2026-10-26 — Early version history](#milestone-2026-10-26-early-version-history)
- [2026-10-25 — Early version history](#milestone-2026-10-25-early-version-history)
- [2026-10-24 — Early version history](#milestone-2026-10-24-early-version-history)
- [2026-10-24 — Project kickoff (19:28–20:13)](#milestone-2026-10-24-project-kickoff-19-28-20-13)
- [Gaps and numbering qualifications](#history-qualifications)

<a id="unreleased"></a>

## [Unreleased]

<a id="milestone-2026-12-27-kerning"></a>

## 2026-12-27 — Kerning and v2.104 release

- **fix:** Harmonized `f.`, `.v` and `v.` at −120, `F.`, `t.`, `.T` and `T.`, at −200, and `.V` and `V.` at −130. Applied 24 directional descendants per master. Rare three-character collisions remain accepted.
- **fix:** Resolved G01 in both Stubbed styles. The upright `.notdef` measures 400 × 533 with a 50-unit stroke, 25-unit exterior radii and 450-unit advance (previously 550). Oblique uses a baseline-anchored 10° shear. Upright and oblique native left bearings are 0 and 4. TrueType bearings are 0 and 3 after conversion.
- **build:** Sharp 2.101/2.032, Rounded 2.082/2.032, Sanded 2.041/2.032 and Stubbed 2.037/2.015. Rebuilt eight hinted TTFs at 2.104, sixteen webfonts and eight validated UFOs.
- **test:** All sixteen comparisons preserved unrelated outlines, metrics and layout. All 4,768 normalization comparisons and 528 mark probes passed. All eight repository rebuilds matched except modification time and checksum adjustment.
- **test:** Fontspector Google Fonts reported zero TrueType failures. Universal native findings matched prior family counts for Mac naming, oblique style naming and Rounded Windows metrics.

<a id="milestone-2026-12-26-glyph-corrections"></a>

## 2026-12-26 — Glyph corrections and v2.103 release

- **fix(glyphs):** Corrected lowercase š geometry and caron placement on š and ž where required.
- **fix(outlines):** Restored the 200-unit lower vertical stroke in uppercase S and its accented derivatives in Sanded and Stubbed.
- **fix(outlines):** Corrected the internal dollar-sign aperture radii in Rounded, Sanded and Stubbed.
- **feat(tools):** Generalized the SVG glyph importer with standardized artwork cells, explicit glyph identifiers and JSON batch configurations.
- **build(fonts):** Replaced 20 upright glyph outlines, regenerated the four 10-degree Oblique styles and rebuilt all eight hinted TrueType fonts as v2.103.
- **test(regression):** Preserved advance widths and kerning throughout. Reviewed and accepted minor oblique coordinate rounding, revised-outline sidebearing differences and four one-unit AE mark-anchor adjustments.
- **test(shaping):** All 16 OTFs and TTFs passed 4,768 Unicode normalization comparisons with zero review findings or errors.
- **test(compliance):** All eight TTFs passed Fontspector with zero failures. Native OTF findings were reviewed against the maintenance scope.
- **build(webfonts):** Generated and verified eight WOFF and eight WOFF2 fonts against native OTF tables, excluding the head table. Updated their CSS and README files.
- **test(build):** Rebuilt all eight v2.103 TTFs from the repository. Every font table matched the approved release, excluding only modification timestamps and checksum adjustments.
- **test(sources):** All eight regenerated UFOs passed outline, advance width, GDEF, GPOS and GSUB equivalence validation.

<a id="milestone-2026-12-19-unicode-normalization-and-v2102-release-preparation"></a>

## 2026-12-19 — Unicode normalization and v2.102 release preparation

### Unicode normalization and combining marks

- **test(shaping):** Introduced `font_shaping_audit.py` to compare precomposed and canonically decomposed Unicode text in HarfBuzz, including glyph selection, advance widths and positioning in isolation and in a kerning context.
- **fix(unicode):** The v2.101 audit identified 64 failures across 4,704 comparisons, all attributable to the missing combining dot below in decomposed forms of Ệ and ệ.
- **feat(glyphs):** Added three glyphs to each native master: U+0323 COMBINING DOT BELOW (`dotbelowcomb`), U+1EB8 LATIN CAPITAL LETTER E WITH DOT BELOW (`Ebelowdot`) and U+1EB9 LATIN SMALL LETTER E WITH DOT BELOW (`ebelowdot`). Increased the inventory from 368 to 371 glyphs per font.
- **fix(outlines):** Reused the approved dot-below geometry from Ệ and ệ, including the 100-unit upright dot, 30-unit baseline clearance, 40-unit uppercase optical offset and respective oblique geometry. Preserved every existing native outline and advance width.
- **feat(layout):** Added a separate below-dot attachment class to the existing mark-to-base and mark-to-mark positioning. Assigned the combining mark zero advance width and inherited horizontal metrics from E and e for the two precomposed forms.
- **feat(kerning):** Inherited directional kerning for the new precomposed glyphs from E and e, adding 372 stored pairs across the eight native OTFs. All 11,104 new dot collision checks passed.
- **test(font):** `font_dotbelow.py` validated the original 368 glyphs in each master, existing kerning and OpenType layout, source metadata, new outlines and composition before writing the eight revised OTFs. Original OTF files were left untouched.

### TrueType production and release validation

- **build(ttf):** Rebuilt the eight hinted TrueType fonts as version 2.102 from the corrected native OTFs.
- **fix(build):** Extended `sources/build.sh` to accept custom master and output directories and a release version. Restored the previously approved conversion-specific one-unit `aogonek` cusp correction in Sharp and Sanded Italic before hinting. Native Rounded alignment corrections remain in the OTF masters.
- **test(shaping):** All 16 fonts in the v2.102 normalization audit passed 4,768 comparisons with zero findings and zero errors (149 decomposable characters per font and 15 encoded combining marks). All 528 non-precomposable mark probes produced a mark-feature effect without missing glyphs. This audit preceded the subsequent restoration of the approved `aogonek` cusp correction.
- **test(compliance):** Following the cusp correction, Fontspector 1.6.0 reported zero failures for each of the four TrueType families. Warning counts were Sharp 16, Sanded 16, Stubbed 13 and Rounded 13 (58 total). Neither the `aogonek` overlap-bit warning nor the previously identified cusp defect remained. The remaining warnings include known advisory findings, auxiliary language coverage, the legacy Reserved Font Name notices and subset reachability.
- **test(regression):** `font_release_parity.py` compared the finalized v2.102 TrueType candidates with v2.101. All 2,944 existing horizontal metrics were unchanged. All existing glyph outlines were unchanged except for one point in each Rounded `m`, shifted horizontally by one unit (0.1% of the em). Vertical coordinates and point counts were unchanged. Accepted both differences as negligible conversion rounding. Existing kerning, OpenType features and protected metadata passed the comparison.

### Kerning inheritance data

- **fix(sources):** Updated `kerning_inheritance.csv` with the three new glyphs and four previously missing functional-glyph rules: line separator, paragraph separator, dotted circle and `iogonek.dotless`. The two precomposed below-dot letters inherit from E and e; combining dot below is excluded from kerning. Preserved all 366 existing rules, yielding 373 total map entries.
- **test(sources):** The updated map passed the existing `kerning_map.py` parser and validated the complete glyph inventories of all 16 revised fonts. No parser changes were necessary.

### Final font inventory — v2.102

All fonts contain 371 glyphs. Native OTF revisions remain independent; the eight TrueType files retain their established family and style names with synchronized version 2.102.

| Design | Bold OTF | Bold Oblique OTF | TTF version |
| --- | --- | --- | --- |
| Sharp | 2.099 | 2.030 | 2.102 |
| Sanded | 2.039 | 2.030 | 2.102 |
| Stubbed | 2.035 | 2.013 | 2.102 |
| Rounded | 2.080 | 2.030 | 2.102 |

### Distribution and validation

- **test(sources):** Regenerated and validated all eight UFO packages against the revised native OTFs.
- **test(build):** Successfully rebuilt all eight v2.102 TTFs from the repository. All font tables matched the release files except for modification timestamps and resulting checksums.

<a id="milestone-2026-12-15-licensing-and-public-repository-release-preparation"></a>

## 2026-12-15 — Licensing and public repository release preparation

### Licensing standardization

- **decision:** Publish all four Jimijon designs under the SIL Open Font License 1.1.
- **decision:** Retain Jimijon as the Reserved Font Name.
- **fix(metadata):** Standardize copyright and license declarations across both native OTF and TrueType distributions.
- **copyright:** Copyright 2001-2026 The Jimijon Project Authors (<https://github.com/don1138/jimijon-fonts>), with Reserved Font Name "Jimijon".
- **attribution:** Preserve Don Schnitzius as the typeface designer and Design for New Media as the established manufacturer.
- **feat(tools):** Introduced `font_license_release.py` 1.0.0 for synchronized licensing metadata updates and version increments.
- **test(font):** All 16 fonts passed the owner's local validation. Protected font data remained unchanged, including outlines, metrics, kerning, OpenType layout and hinting. Original source files were not overwritten.
- **release:** Increment all eight native OTF revisions and advance the synchronized TrueType release to 2.101.

### Final OTF inventory

All eight native CFF OpenType fonts contain 368 glyphs and retain their established Bold or Bold Oblique style classification.

| Style | Filename |
| --- | --- |
| Sharp Bold | `Jimijon-Bold-2.098.otf` |
| Sharp Bold Oblique | `Jimijon-BoldOblique-2.029.otf` |
| Sanded Bold | `JimijonSanded-Bold-2.038.otf` |
| Sanded Bold Oblique | `JimijonSanded-BoldOblique-2.029.otf` |
| Stubbed Bold | `JimijonStubbed-Bold-2.034.otf` |
| Stubbed Bold Oblique | `JimijonStubbed-BoldOblique-2.012.otf` |
| Rounded Bold | `JimijonRounded-Bold-2.079.otf` |
| Rounded Bold Oblique | `JimijonRounded-BoldOblique-2.029.otf` |

### Final TTF inventory — 2.101

All eight TrueType fonts contain 368 glyphs and use the Regular/Italic style classification.

| Style | Filename |
| --- | --- |
| Sharp Regular | `JimijonOne-Regular.ttf` |
| Sharp Italic | `JimijonOne-Italic.ttf` |
| Sanded Regular | `JimijonSandedOne-Regular.ttf` |
| Sanded Italic | `JimijonSandedOne-Italic.ttf` |
| Stubbed Regular | `JimijonStubbedOne-Regular.ttf` |
| Stubbed Italic | `JimijonStubbedOne-Italic.ttf` |
| Rounded Regular | `JimijonRoundedOne-Regular.ttf` |
| Rounded Italic | `JimijonRoundedOne-Italic.ttf` |

### Public repository

- **repository:** <https://github.com/don1138/jimijon-fonts>
- **distribution:** Separate `fonts/otf/` and `fonts/ttf/` directories containing all 16 finalized fonts.
- **license:** Standard OFL 1.1 text in the repository root as `OFL.txt`.
- **docs:** Public README, engineering changelog and historical visual specimens.
- **sources:** Retain the approved directional kerning inheritance map as `sources/kerning_inheritance.csv`.
- **decision:** Preserve historical specimen artwork and its original version references rather than regenerating unchanged artwork for metadata-only releases.
- **decision:** Maintain the repository as the canonical open-source Jimijon project, with Google Fonts as one intended distribution channel.

### Outstanding work — public distribution

- **completed:** Family-wide character expansion, kerning migration, Oblique regeneration, combining-mark layout, localized substitutions, functional glyph additions, ligature caret positioning, outline normalization, TrueType conversion, hinting and licensing standardization.
- **completed:** Final production inventory of eight OTF and eight TTF fonts.
- **remaining:** Organize editable design sources and reusable production utilities for public distribution.
- **remaining:** Document the reproducible font build and validation workflow.
- **remaining:** Complete Google Fonts submission requirements, including Reserved Font Name authorization and subset-reachability review.
- **validation scope:** The final 2.101 TrueType release passed metadata-update regression checks. The full Fontspector reports recorded above apply to 2.100; a separate 2.101 Fontspector audit is not recorded.
- **record limitation:** Final binary checksums, file sizes and updated kerning-pair counts are not included in this documentation update. Intermediate version histories are consolidated where complete individual build records are unavailable.

<a id="milestone-2026-12-15-native-otf-alignment-corrections"></a>

## 2026-12-15 — Native OTF alignment corrections

### Production utility — font_otf_alignment.py

- **feat(tools):** Introduced `font_otf_alignment.py` 1.0.0 to investigate the native cubic geometry corresponding to the final TrueType corrections.
- **test(outlines):** Confirmed that the Sharp and Sanded Oblique `ą` outlines do not require the point corrections introduced in their quadratic counterparts. Preserved the original cubic geometry.
- **fix(outlines):** Corrected the Rounded upright and Oblique shoulder alignment in `m n ñ ń ň ņ`.
- **inventory:** 72 cubic coordinate corrections across 12 glyph instances, 36 corrections per style.
- **test(font):** Owner local validation reported PASS, with unrelated outlines, horizontal metrics, kerning, substitutions and metadata preserved.
- **decision:** Retain corrected native cubic masters independently of the TrueType conversion corrections.

### Final pre-license production inventory

| Design | Bold OTF | Bold Oblique OTF | TTF version |
| --- | --- | --- | --- |
| Sharp | 2.097 | 2.028 | 2.100 |
| Sanded | 2.037 | 2.028 | 2.100 |
| Stubbed | 2.033 | 2.011 | 2.100 |
| Rounded | 2.078 | 2.028 | 2.100 |

<a id="milestone-2026-12-13-2026-12-15-truetype-production-and-google-fonts-preparation"></a>

## 2026-12-13–2026-12-15 — TrueType production and Google Fonts preparation

### TrueType conversion

- **feat(build):** Established TrueType distribution alongside the existing native CFF OpenType fonts.
- **build(tools):** Used the FontTools `otf2ttf.py` conversion utility to convert cubic Bézier outlines to quadratic outlines.
- **fix(outlines):** Normalized the converted TrueType contours. Removed 58 redundant points across the eight fonts.
- **decision:** Preserve native CFF OTFs as the primary design and engineering masters. TrueType conversion does not replace the original cubic outlines.

### TrueType family naming

- **decision:** Establish separate TrueType family names using the suffix `One`, representing a single-weight family for each design.
- **fix(metadata):** Use Regular and Italic style classification with weight class 400 for the TrueType families. The visual weight remains the original Jimijon Bold design.
- **fix(metadata):** Preserve the traditional Bold and Bold Oblique naming and weight class 700 in the native OTF families.
- **fix(metadata):** Synchronize the version number across all eight TrueType fonts while retaining independent OTF revision sequences.

| Design | OTF family | TTF family |
| --- | --- | --- |
| Sharp | Jimijon | Jimijon One |
| Sanded | Jimijon Sanded | Jimijon Sanded One |
| Stubbed | Jimijon Stubbed | Jimijon Stubbed One |
| Rounded | Jimijon Rounded | Jimijon Rounded One |

### Composite glyph construction

- **feat(tools):** Introduced `font_google.py`, subsequently updated to 1.0.2, for TrueType release preparation.
- **fix(glyphs):** Reconstructed `Ľ ľ ď ť` as composite glyphs using their base letters and the shared `caroncomb.alt` component.
- **fix(outlines):** Reconciled one-unit component-coordinate discrepancies in the Oblique fonts.
- **test(font):** Verified expanded composite outlines, horizontal metrics and preservation of existing layout data.
- **test(compliance):** The subsequent Sharp Fontspector audit reported zero failures and no remaining composite-construction warnings.

### Hinting and technical corrections

- **build(font):** Applied TrueType autohinting using `ttfautohint` 1.8.4.
- **fix(metadata):** Enabled the integer-PPEM flag required by the generated hinting instructions.
- **fix(outlines):** Set applicable TrueType contour-overlap flags.
- **decision:** Run Fontspector family checks separately for each Regular/Italic pair rather than treating all four distinct designs as one family.

### TrueType 2.100

- **feat(tools):** Introduced `font_google_release.py` 1.0.0 to consolidate the final TrueType geometry corrections, hinting and version updates.
- **fix(outlines):** Corrected a microscopic self-intersection introduced by cubic-to-quadratic conversion in the Sharp and Sanded italic `ą`, requiring one point adjustment in each font.
- **fix(outlines):** Corrected Rounded Regular and Italic shoulder alignment in `m n ñ ń ņ ň`, including associated control points. Restored intended Y0 and Y600 coordinates where conversion had produced Y−1 and Y599.
- **inventory:** 74 coordinate corrections across 14 glyph instances in the affected fonts.
- **test(font):** All eight owner-executed production builds reported PASS.
- **release:** Unified TrueType version 2.100.

### Fontspector validation — TrueType 2.100

| Family | Failures | Errors | Fatal errors | Warnings |
| --- | ---: | ---: | ---: | ---: |
| Jimijon One | 0 | 0 | 0 | 14 |
| Jimijon Sanded One | 0 | 0 | 0 | 14 |
| Jimijon Stubbed One | 0 | 0 | 0 | 11 |
| Jimijon Rounded One | 0 | 0 | 0 | 11 |
| **Total** | **0** | **0** | **0** | **50** |

- **test(compliance):** Reduced the preceding combined warning count from 55 to 50.
- **decision:** Retain the established D4NM vendor identifier, intentional short outline segments, legitimate acute angles and design-specific mathematical symbol widths.
- **decision:** Do not expand the character inventory solely to eliminate warnings concerning optional language coverage or unsupported currency symbols.
- **known limitation:** Subset-reachability diagnostics identify 40 codepoints per font requiring review in the context of Google Fonts distribution.
- **scope:** These results apply to the 2.100 binaries and the profiles used for the four family audits. They do not constitute Google Fonts acceptance.

<a id="milestone-2026-12-13-2026-12-15-outline-normalization-and-functional-improvements"></a>

## 2026-12-13–2026-12-15 — Outline normalization and functional improvements

### Outline normalization

- **feat(tools):** Introduced `normalize-contours.py` for auditing and correcting contour direction, redundant points, zero-length segments and outline irregularities in static CFF and TrueType fonts.
- **fix(outlines):** Standardized contour winding while preserving intended glyph geometry, counters and detached marks.
- **fix(outlines):** Corrected microscopic outline irregularities, including self-contact associated with Sanded corner treatments.
- **decision:** Preserve intentional fractional Bézier coordinates, small-radius curves and design-specific geometry. Diagnostic warnings alone do not justify outline modification.
- **build(font):** Regenerated Sanded Bold Oblique from the approved upright using the established baseline-anchored 10° shear.
- **feat(tools):** Updated `font_oblique.py` to transform GPOS anchor positions alongside glyph outlines while preserving kerning and horizontal advances.
- **test(font):** Verified 964 transformed anchor records during the Oblique regeneration.

### Functional glyphs and layout

- **feat(tools):** Introduced `font_functional.py` 1.0.0 for family-wide functional glyph and layout additions.
- **feat(glyphs):** Added invisible line separator (U+2028) and paragraph separator (U+2029).
- **feat(glyphs):** Added dotted circle (U+25CC) for displaying isolated combining marks.
- **design(dotted-circle):** Eight circular dots, each 40 units in diameter, arranged on a 300-unit centerline diameter. Circle centered vertically at Y300; total outline diameter 340 units, advance 390 units.
- **feat(glyphs):** Added an unencoded dotless iogonek alternate for combining-mark composition.
- **feat(layout):** Added contextual composition for the dotless iogonek alternate.
- **feat(layout):** Added appropriate mark anchors and mark-to-mark positioning for the functional additions.
- **feat(layout):** Added GDEF caret positions for all six ligatures: `ff`, `fi`, `fl`, `ffi`, `ffl` and `st`.
- **feat(tools):** Updated `font_oblique.py` to 3.2.0 to preserve ligature caret definitions during Oblique generation.
- **feat(tools):** Updated `kern_build.py` to 3.2.0 to support kerning inheritance for the unencoded dotless iogonek alternate.
- **inventory:** Increased each font from 364 to 368 glyphs.
- **test(font):** All eight local production builds passed validation, preserving the preceding 364-glyph inventory and unrelated font data.

<a id="milestone-2026-12-12-latin-core-layout-completion"></a>

## 2026-12-12 — Latin Core layout completion

### OpenType layout implementation

- **feat(tools):** Updated `latin_core.py` to 1.3.0, completing the deferred layout implementation across all eight fonts.
- **feat(layout):** Added combining-mark positioning, mark-to-mark positioning, contextual glyph composition and localized substitutions.
- **fix(kerning):** Extended kerning coverage to accommodate the completed layout implementation.
- **test(shaping):** Verified 1,160 composition tests across the family.
- **test(font):** All eight fonts passed structural and layout validation, including 23,296 FreeType raster comparisons.

### Production inventory

| Style | Source version | Output version | Nonzero GPOS pairs |
| --- | --- | --- | ---: |
| Sharp Bold | 2.095 | 2.096 | 2,930 |
| Sharp Bold Oblique | 2.026 | 2.027 | 2,930 |
| Sanded Bold | 2.035 | 2.036 | 2,926 |
| Sanded Bold Oblique | 2.025 | 2.026 | 2,926 |
| Stubbed Bold | 2.031 | 2.032 | 2,385 |
| Stubbed Bold Oblique | 2.009 | 2.010 | 2,385 |
| Rounded Bold | 2.075 | 2.076 | 4,096 |
| Rounded Bold Oblique | 2.025 | 2.026 | 4,096 |

<a id="milestone-2026-12-11-2026-12-12-family-kerning-completion-and-oblique-regeneration"></a>

## 2026-12-11–2026-12-12 — Family kerning completion and Oblique regeneration

### Production decisions and tooling

- **scope:** Complete Stubbed Bold first, establish the canonical nonzero kerning repertoire, migrate it to Sharp, Sanded and Rounded using style-specific values, and regenerate the four Obliques.
- **feat(tools):** `kern_inherit.py` 1.2.0 and `kerning_test_compact.py` 1.10.0 use the shared `kerning_map.py` and `kerning_inheritance.csv`; `kerning_pair_overrides.csv` supports pair-specific quotation inheritance. The inheritance utility extends existing pairs to new glyphs rather than re-expanding all existing kerning. Explicit pair approvals, including zero, take precedence. The production update package retains manual single-quotation approval rather than automatically applying unreviewed values.
- **decision:** Approve closing and opening single-quotation inheritance from the corresponding double quotations, with explicit optical exceptions. Preserve zero-default punctuation and symbols unless approved optical spacing or collision prevention requires an exception.
- **decision:** Use accent-specific inheritance for capital T and preceding numeral 7, with individual overrides for letter geometry and accent interference. Preserve general w inheritance for accented w; independently resolve problematic accented i and y pairs. Defer development of a new width/contour-based kerning model; use the approved values and existing tools for this production pass.
- **decision:** General directional map revisions: incoming `đ` inherits `d`; outgoing `ħ` inherits `h`; `ø` inherits `o` in both directions. The other sides of `đ` and `ħ`, and both sides of `Ø`, remain independent. Explicit pair values supersede inherited values.
- **decision:** Set `ﬆ2`, `ﬆ7`, `ﬆV` and `ﬆT` to zero. Preserve the approved punctuation and optical exceptions in the working approval records.
- **decision:** `ALL KERN PAIRS.csv` is the canonical reference repertoire exported from Stubbed Bold 2.031. It contains 2,383 nonzero `pair,value` records, with `Đ` representing the shared `Đ`/`Ð` glyph. Values are Stubbed-specific references, not mandatory numerical assignments for other styles. Other styles retain valid legacy optical pairs; canonical coverage does not require identical pair counts. Explicit zeros remain governed by the inheritance and approval records.
- **decision:** Reconcile legacy pairs by removing unnecessary positive spacing and zero-default punctuation/symbol adjustments while preserving intentional optical adjustments and required collision prevention. Reuse existing variant-specific values and directional inheritance before deriving missing values from geometry. Limit manual optical review to material exceptions.
- **test scope:** Pairwise geometric collision audits and local structural verification are distinct from optical approval and full application/shaping validation. All collision-audit counts below are recorded from the production conversation; they were not rerun for this documentation update.

The immediately preceding production sources were Sharp Bold 2.094, Sanded Bold 2.034, Stubbed Bold 2.028 and Rounded Bold 2.074, each with 364 glyphs. Their full intervening development histories after the December 9 inventory are not reconstructed here.

<a id="stubbed-bold-2-029"></a>

### Stubbed Bold 2.029

- **Recorded:** 2026-12-11
- **Source:** `JimijonStubbed-Bold-2.028.otf`.
- **fix(kerning):** Applied approved punctuation corrections, quotation-specific inheritance, single-quotation approvals and directional zero rules. Retained style-specific accent exceptions and the explicitly approved zero pairs.
- **Kerning:** 1,645 → 2,067 nonzero pairs; 425 added, 61 revised, three removed, 1,581 unchanged. Build input: `JimijonStubbed-Bold-2.029-kern-build.csv`.
- **test(font):** Local build reported 364 glyphs preserved, 2,912 identical FreeType comparisons during each verification stage, preserved outlines, advances, cmap and GSUB, and correct version metadata. Optimization reduced file size from 82,040 to 47,372 bytes (42.26%).
- **status:** Punctuation baseline for the subsequent extended-character review.
- **SHA-256:** `fff0f956bef4dd1bb947e68f36982ace21259728b065cd69a66b3a321efce9ff`.

<a id="stubbed-bold-2-030"></a>

### Stubbed Bold 2.030

- **Recorded:** 2026-12-12
- **Source:** `JimijonStubbed-Bold-2.029.otf`.
- **fix(kerning):** Consolidated approved diacritic kerning for capital T and numeral 7, accent-specific inheritance and explicit exceptions, independent extended-character pairs, revised `đ`, `ħ` and `ø` inheritance, and the four zero-valued st-ligature overrides. Added safe missing inherited pairs; preserved unapproved independent-character adjustments.
- **Kerning:** 2,067 → 2,367 nonzero pairs; 402 submitted, 304 added, 44 revised, four removed, 2,019 unchanged. Build input: `Stubbed-2.030-proposed.csv`.
- **test(font):** Local structural and FreeType checks passed; existing optimized CFF encoding retained. Output size 48,404 bytes. Subsequent pairwise audit reported zero collisions in kerned pairs and 16 pre-existing unkerned collisions involving `Ï`.
- **SHA-256:** `52b5779b8c22dbf9eb7f8d40624837db05231ba3954fb2e33718a8e230119e2f`.

<a id="stubbed-bold-2-031"></a>

### Stubbed Bold 2.031

- **Recorded:** 2026-12-12
- **Source:** `JimijonStubbed-Bold-2.030.otf`.
- **fix(kerning):** Corrected the 16 remaining `Ï` collisions, targeting approximately 50 units of clearance while retaining the zero-kerning default elsewhere. Owner approved rounding: +60 for 13 pairs, +70 for `ÎÏ` and `ÏÎ`, +120 for `ÏÏ`.
- **Kerning:** 2,367 → 2,383 nonzero pairs; 16 added, none revised or removed. Build input: `Stubbed-2.031-collision-corrections.csv`.
- **test(font):** Local structural/FreeType checks passed. Final pairwise audit reported 111,556 reachable spacing-glyph combinations, zero collisions and 49.1–54 units of clearance for the corrected pairs.
- **release:** Canonical upright kerning reference. `ALL KERN PAIRS.csv` exported and verified against the actual embedded GPOS table; 2,383 exact nonzero pairs.

<a id="sharp-bold-2-095"></a>

### Sharp Bold 2.095

- **Recorded:** 2026-12-12
- **Source:** `Jimijon-Bold-2.094.otf`.
- **fix(kerning):** Reconciled the canonical repertoire against Sharp's existing optical values; removed redundant legacy spacing and zero-default adjustments while retaining approved and necessary legacy pairs. After the first build, corrected the remaining unkerned `ĺÌ` collision with +70 and rebuilt from 2.094 under the same unreleased version number. The initial 2,912-pair build is superseded.
- **Kerning:** 2,177 → 2,913 nonzero pairs; 1,731 submitted, 1,232 added, three revised, 496 removed, 1,678 unchanged. Build input: `Sharp-2.095-kern-build.csv` with the `ĺÌ` correction.
- **test(font):** Local structural and FreeType checks passed; final correction audit reported 53.33 units of clearance for `ĺÌ`. Final optimized size 33,356 bytes (18.15% compression). Forty-seven hinted/unsupported glyphs were skipped during CFF optimization, not removed from the font.

<a id="sanded-bold-2-035"></a>

### Sanded Bold 2.035

- **Recorded:** 2026-12-12
- **Source:** `JimijonSanded-Bold-2.034.otf`.
- **fix(kerning):** Migrated the canonical repertoire using Sanded-specific values and the approved legacy cleanup criteria; included `ĺÌ` +70.
- **Kerning:** 2,177 → 2,909 nonzero pairs; 1,735 submitted, 1,232 added, three revised, 500 removed, 1,674 unchanged. Build input: `Sanded-2.035-kern-build.csv`.
- **test(font):** Local structural and FreeType checks passed; final pairwise audit reported zero collisions. Final optimized size 33,956 bytes (26.29% compression). Twelve hinted/unsupported glyphs were skipped during CFF optimization.

<a id="rounded-bold-2-075"></a>

### Rounded Bold 2.075

- **Recorded:** 2026-12-12
- **Source:** `JimijonRounded-Bold-2.074.otf`.
- **fix(kerning):** Reconciled the canonical repertoire using Rounded's established optical values first, then directional inheritance and geometry-adjusted reference values. Retained valid Rounded-specific legacy pairs.
- **review:** Owner examined a 40-pair discrepancy specimen and approved `şT`, `șT` and `ț7` at -200. The first 4,086-pair output and intermediate 4,083-pair output are superseded; the latter omitted the three approved pairs after duplicate CSV rows were removed. The corrected build restored the approved pairs and the other submitted values, including `ħv` -28.
- **Kerning:** 3,916 → 4,086 nonzero pairs; 2,094 submitted, 1,128 added, eight revised, 958 removed, 2,950 unchanged. Final build input: `Rounded-2.075-kern-build-corrected.csv`.
- **test(font):** Local structural and FreeType checks passed; corrected build's 2,094 submitted assignments reported exact. The three approved corrections have reported clearances of 25, 25 and 34.45 units. Final optimized size 56,540 bytes (34.95% compression).

### Oblique regeneration

- **Recorded:** 2026-12-12
- **feat(font):** Regenerated all four Obliques from the finalized upright masters using `font_oblique.py` with `--optimize` and independent style version sequences. Applied a baseline-anchored 10-degree shear, preserved contour topology, y coordinates and horizontal advances, recalculated sidebearings/bounds, and updated metadata and style flags. Upright hint instructions were not copied.
- **test(font):** All four local builds reported 364 sheared outlines verified and 2,912 identical FreeType comparisons during optimization. For this documentation update, all four uploaded Oblique binaries were independently checked against their paired upright binaries: cmap, GPOS and GSUB are byte-identical, and all advances match. The production collision audit reported zero collisions across 446,224 reachable spacing-glyph combinations.

| Oblique | Source upright | Version | CFF optimization reduction |
| --- | --- | --- | ---: |
| Sharp Bold Oblique | Sharp Bold 2.095 | 2.026 | 43.20% |
| Sanded Bold Oblique | Sanded Bold 2.035 | 2.025 | 49.27% |
| Stubbed Bold Oblique | Stubbed Bold 2.031 | 2.009 | 59.02% |
| Rounded Bold Oblique | Rounded Bold 2.075 | 2.025 | 49.13% |

### Historical Distribution inventory — 2026-12-12

All eight final supplied binaries have 364 glyphs and 361 Unicode mappings. The file sizes, checksums and embedded nonzero GPOS pair counts below were independently verified from the supplied final binaries for this documentation update. Local upload suffixes such as `(1)` and `(2)` are not part of the Distribution filenames.

| Style | Current OTF | Nonzero GPOS pairs | Bytes |
| --- | --- | ---: | ---: |
| Sharp Bold | `Jimijon-Bold-2.095.otf` | 2,913 | 33,356 |
| Sharp Bold Oblique | `Jimijon-BoldOblique-2.026.otf` | 2,913 | 41,424 |
| Sanded Bold | `JimijonSanded-Bold-2.035.otf` | 2,909 | 33,956 |
| Sanded Bold Oblique | `JimijonSanded-BoldOblique-2.025.otf` | 2,909 | 42,808 |
| Stubbed Bold | `JimijonStubbed-Bold-2.031.otf` | 2,383 | 48,472 |
| Stubbed Bold Oblique | `JimijonStubbed-BoldOblique-2.009.otf` | 2,383 | 60,028 |
| Rounded Bold | `JimijonRounded-Bold-2.075.otf` | 4,086 | 56,540 |
| Rounded Bold Oblique | `JimijonRounded-BoldOblique-2.025.otf` | 4,086 | 69,704 |

#### Binary SHA-256 checksums (at this milestone)

| OTF | SHA-256 |
| --- | --- |
| `Jimijon-Bold-2.095.otf` | `6e6b6a528a0f0a6835f12a4b51ca77dc65d848868236e3856f66a5486d6fb0cf` |
| `Jimijon-BoldOblique-2.026.otf` | `f5feded47a65fd901aba507e89da9502a8708844b5699eceb86f1f8afa1eaf98` |
| `JimijonSanded-Bold-2.035.otf` | `6c536591833b145544931a4b750029980d805bbdb9b4ae9c8ab63988d30aab72` |
| `JimijonSanded-BoldOblique-2.025.otf` | `d2533c21d89174ca81de6826a9a22e71a1aea55d3cfa6895882719c7d6185e38` |
| `JimijonStubbed-Bold-2.031.otf` | `3828f6811c5b504c3bd9047accc88c0de39c1b023d7440e796ad042846c7b73e` |
| `JimijonStubbed-BoldOblique-2.009.otf` | `ee85bcf48f50c585b5bc401c80b584287494966105e4b394075250af1b161e3f` |
| `JimijonRounded-Bold-2.075.otf` | `583ae05180676d4216432da333b560d39531484731788172442df81bd4c5c5ec` |
| `JimijonRounded-BoldOblique-2.025.otf` | `2558b7ec8883b88a2be0ce5256a2096434a2ca5cd4fdc0459860ef59ccba2f99` |

### Historical outstanding work — after the kerning milestone

- **completed:** Upright kerning migration, canonical repertoire export, Oblique generation, local structural checks and reported geometric collision audits. No further manual optical kerning review is scheduled.
- **remaining:** The December 9 plan deferred `latin_core.py layout` until kerning was complete. The final binaries contain only `kern` in GPOS and `liga`, `subs` and `sups` in GSUB; combining-mark positioning and localized substitutions are not yet present. Implement and verify the deferred layout features on the final family, including adapting the build/validation tools if needed to preserve non-kerning GPOS lookups.
- **remaining:** Complete shaping, application compatibility and GF Latin Core compliance testing. Confirm standalone mark artwork and spacing if not already covered by the intervening expansion builds. Do not describe the family as fully Core-compliant solely on the basis of glyph inventory, kerning or pairwise collision checks.

<a id="milestone-2026-12-09-sharp-latin-core-expansion"></a>

## 2026-12-09 — Sharp Latin Core expansion

### Character-set scope

- **decision:** Adopt GF Latin Core as the minimum character-coverage target for all eight fonts. Preserve existing characters outside Core; do not expand further into Latin Plus as part of this milestone.
- **scope:** Complete the upright Sharp master first, including kerning and OpenType layout, before extending coverage to the other upright designs and regenerating Obliques. Existing companion fonts remain on their earlier character inventories.
- **design:** Retain the original lowercase Eth (`ð`) after comparison with two alternative designs. Complete Thorn (`Þ þ`), uppercase Eszett (`ẞ`), dotless j (`ȷ`) and pilcrow (`¶`); redesign dollar sign, ASCII caret and section sign. The dagger and double dagger are not part of the planned additions.

<a id="sharp-bold-2-090"></a>

### Sharp Bold 2.090

- **Source:** `Jimijon-Bold-2.089.otf`.
- **feat(tools):** `glyph_import.py` 1.1.0 imports approved accented and standalone artwork, preserves original glyph IDs and layout tables, and verifies serialized geometry, metrics and raster equivalence.
- **feat(glyphs):** Added 85 precomposed accented characters and five standalone letters (`Ħ ħ Ł ł ð`); mapped uppercase Eth (`Ð`, U+00D0) to existing `Đ`.
- **fix(glyphs):** Replaced `Ø` and `ø` with approved artwork. Existing `Đ` and `đ` were retained. Attached marks and intersecting strokes were joined with curve-preserving outline unions where needed.
- **artwork:** `Jimijon-Sharp-Accented-Characters-Updated.txt`, `Stroked Diacritics.txt`, and `Lowercase Eth.txt`.
- **inventory:** 239 → 329 glyphs; 91 additional Unicode mappings, yielding 330 encoded characters. No new kerning was embedded.
- **test(font):** Owner-reported successful import validation and production build; 237 original glyphs and 1,896 original raster comparisons preserved. Existing GPOS/GSUB and unrelated font data retained.
- **Kerning:** 2,177 existing nonzero pairs; new character kerning remains outstanding.
- **release:** `Jimijon-Bold-2.090.otf`.

<a id="sharp-bold-2-091"></a>

### Sharp Bold 2.091

- **Source:** `Jimijon-Bold-2.090.otf`.
- **feat(glyphs):** Added the five supplied letter/symbol designs, 12 spacing diacritics, 14 encoded combining marks and four unencoded internal glyphs (`caroncomb.alt`, `idotaccent`, `periodcentered.loclCAT`, `periodcentered.loclCAT.case`).
- **fix(glyphs):** Replaced three existing outlines (`$ ^ §`) using approved artwork in `dollar caret section.txt`. Preserved their original glyph IDs and Unicode mappings.
- **fix(metrics):** Standard left/right sidebearings for the five new letter/symbol designs and three replacements are 0/50 units. The newly imported spacing diacritics use 25/25-unit sidebearings; combining marks have zero advance. Diacritic positioning and optical metrics remain subject to review.
- **artwork:** `More Latin Core.txt`, `Jimijon-Sharp-Accented-Characters-Updated.txt`, and `dollar caret section.txt`.

| Character | Unicode | Advance | Change |
| --- | --- | ---: | --- |
| Þ | U+00DE | 650 | Added |
| þ | U+00FE | 650 | Added |
| ẞ | U+1E9E | 750 | Added |
| ȷ | U+0237 | 250 | Added |
| ¶ | U+00B6 | 600 | Added |
| $ | U+0024 | 600 | Replaced |
| ^ | U+005E | 450 | Replaced |
| § | U+00A7 | 550 | Replaced |

- **inventory:** 329 → 364 glyphs; 31 new Unicode mappings, yielding 361 encoded characters. The local dry run confirmed all 319 Core Unicode values, four internal glyphs and `.notdef` present.
- **test(font):** Owner-supplied dry-run log reports PASS: 326 original glyphs and 2,608 raster comparisons preserved, existing GPOS/GSUB lookups and metadata retained, and all three replacement outlines and metrics verified.
- **Kerning:** 2,177 existing nonzero pairs remain embedded; the expanded kerning CSV is separate and not yet applied.
- **known issues:** The construction bar in the ogonek artwork must be excluded from both the spacing ogonek (`˛`, U+02DB) and combining ogonek (U+0328), preserving the hook's intended position. Verify standalone mark outlines and spacing before final kerning. The new layout glyphs are present, but combining-mark positioning and localized substitutions remain deferred.
- **status:** Owner confirmed `Jimijon-Bold-2.091.otf` in `Distribution/`. Complete Core glyph inventory, not a finalized Core-compliant release; optical, layout and shaping validation remain outstanding.

### Production utilities and expanded kerning audit

- **feat(tools):** `latin_core.py` 1.0.0 introduced separate `add` and `layout` commands. Version 1.1.0 added optional `$` and `^` outline replacements; 1.2.0 extended replacement support to `§`. The layout stage is deferred until kerning is complete because the existing kerning builder does not accept the additional GPOS mark-positioning lookups.
- **feat(tools):** `kern_inherit.py` 1.0.0 separates inheritance from measurement and exports a complete sparse `pair,value` baseline CSV using the approved old font's actual GPOS values. Version 1.1.0 supports the new Core inventory and excludes layout-only glyphs. The working rules include incoming `Þ` from `P`, incoming `ẞ` from `ß`, incoming `ð` from `d`, and both sides of `ȷ` from `j`; independent sides remain subject to testing. These are working inheritance assumptions, not new optical approvals.
- **feat(tools):** `kerning_test_compact.py` 1.6.x–1.7.x introduced extended accent review, separate baseline CSV input, collision measurements and explicit approval export. Version 1.8.0 supports the full expanded inventory and authorized replacement outlines. Combining marks and unencoded internal glyphs are excluded from ordinary kerning. Nonzero inherited values, independent sides and overhangs are reviewed without automatically applying proposed values.
- **test(kerning):** Owner ran `kern_inherit.py` on Sharp 2.091 with Sharp 2.089 as the approved reference: 2,177 existing nonzero pairs preserved, 1,538 inherited additions, 56 zero-default candidates omitted, 107 new spacing glyphs and one Unicode alias; 14 combining marks and four internal glyphs excluded. The resulting 3,715-pair CSV passed the production CSV reader.
- **baseline artifact:** `Distribution/Jimijon-Bold-2.091-kern-baseline.csv`.
- **test(kerning):** Owner ran the expanded audit against the same reference and CSV, authorizing `Ø ø $ ^ §` as outline/metric replacements. The audit examined 62,715 affected ordered pairs against 334 mapped nonempty spacing glyphs, including 1,538 inherited baseline pairs and 6,416 standard measurements. It flagged 195 baseline contacts/overlaps and produced 7,977 review rows across 107 SVG pages.
- **review artifact:** `Audit-1.1.0/Jimijon-Bold-2.091-Accent-Review.csv` and associated SVGs (directory name as reported by the owner).
- **decision:** The 107-page audit is too broad for practical optical review. Preserve it as an analytical record; do not adopt its proposals wholesale. Establish independent-letter kerning before inheritance expansion, separate collision detection from selective optical review, and use approved accent geometry and existing accent-pair values to reduce redundant decisions.
- **test scope:** No font was written by either kerning operation. No expanded pair values have been approved or applied merely by completing the audit.

### Historical Distribution inventory — 2026-12-09 (owner-confirmed filenames)

| Style | Current OTF | Glyphs | Embedded nonzero GPOS pairs |
| --- | --- | ---: | ---: |
| Sharp Bold | `Jimijon-Bold-2.091.otf` | 364 | 2,177 |
| Sharp Bold Oblique | `Jimijon-BoldOblique-2.025.otf` | 239 | 2,177 |
| Rounded Bold | `JimijonRounded-Bold-2.071.otf` | 239 | 3,916 |
| Rounded Bold Oblique | `JimijonRounded-BoldOblique-2.024.otf` | 239 | 3,916 |
| Sanded Bold | `JimijonSanded-Bold-2.031.otf` | 239 | 2,177 |
| Sanded Bold Oblique | `JimijonSanded-BoldOblique-2.024.otf` | 239 | 2,177 |
| Stubbed Bold | `JimijonStubbed-Bold-2.025.otf` | 239 | 1,645 |
| Stubbed Bold Oblique | `JimijonStubbed-BoldOblique-2.008.otf` | 239 | 1,645 |

Filenames are confirmed by the owner's current directory listing; glyph and kerning counts are from the corresponding reported validation records. The current binaries were not independently re-audited for this documentation update. The Sharp 2.091 CSV contains 3,715 baseline pairs, not the number of pairs embedded in its OTF. Sharp Oblique 2.025 predates the Core expansion, as do all other companion fonts.

### Outstanding work — dependency order (December 9 historical plan)

Superseded by the December 11–12 milestone and its outstanding-work list below. The following was the working plan, including proposed methodology changes not yet implemented or approved as production rules. Historical unresolved review items remain subject to verification against the final masters.

1. **Finalize glyphs and metrics:** Remove the ogonek construction bar from both mark glyphs; verify all standalone diacritic outlines, spacing and positioning.
2. **Establish kerning eligibility:** Restore Protocol v6 zero defaults and explicitly approved exceptions; restrict routine currency-symbol tests to numerals in both directions, preserving approved exceptions; define relevant mathematical/miscellaneous symbol groups. Evaluate André Fuchs's ranked kerning-pair dataset (`https://github.com/andre-fuchs/kerning-pairs`) as an optical-review priority source, not a collision-safety filter.
3. **Establish independent-character kerning:** Run compact specimens for independent letterforms and redrawn glyphs on the relevant sides; verify directional inheritance, approve general pair values, expand through established classes/accents, and merge authorized new or revised pairs into the baseline CSV without re-expanding or overwriting unrelated historical pairs.
4. **Automate diacritic kerning:** Derive corrections from approved base-letter and comparable accented-letter pairs using actual accent outlines, positions and interference. Preserve natural letterform spacing; do not enforce a universal 50-unit accent gap. Validate calculated values and merge approved results into the baseline CSV.
5. **Streamline the audit:** Separate exhaustive collision detection from selective optical review; use geometrically equivalent representative pairs, retain directional exceptions and omit unchanged or insignificant noncolliding adjustments from routine specimens. The proposed 10-unit review threshold is not a license to ignore contacts or overlaps.
6. **Finalize Sharp kerning:** Rerun the revised audit, resolve or explicitly approve collision exceptions, approve remaining optical adjustments and build a new versioned OTF with the finalized kerning table.
7. **Complete Sharp:** Run `latin_core.py layout` after kerning to add mark positioning and localized substitutions; validate shaping, rendering, application compatibility and Core compliance.
8. **Complete the family:** Extend the finalized inventory and methodology to Rounded, Sanded and Stubbed, using style-specific artwork and kerning values. Regenerate all four Obliques from approved uprights; independently validate their spacing, collisions, shaping and metadata.

<a id="milestone-2026-12-07-family-wide-metadata-standardization"></a>

## 2026-12-07 — Family-wide metadata standardization

### Pre-standardization production inventory

The owner confirmed the following eight files in the local `Distribution/` directory and supplied a successful dry-run log for all eight. This supersedes the November 28 inventory and the December 1 Stubbed inventory. Each source contains 239 glyphs, with the established character coverage and OpenType substitutions.

<a id="rounded-oblique-2-023"></a>

### Rounded Bold Oblique 2.023

- **Source:** Rounded Bold 2.070 was the designated upright for the planned regeneration recorded above.
- **status:** The owner confirmed the presence of `JimijonRounded-BoldOblique-2.023.otf` in `Distribution/`; the December 7 metadata dry run confirmed 239 glyphs and 3,916 preserved kerning pairs.
- **record limitation:** The original generation log, exact outline comparison and output checksum were not supplied for this record. The date of the original build is not established.

<a id="stubbed-bold-2-024"></a>

### Stubbed Bold 2.024

- **status:** The owner confirmed `JimijonStubbed-Bold-2.024.otf` in `Distribution/`.
- **Kerning:** 1,645 nonzero GPOS pairs, as reported by the December 7 metadata dry run; the preceding documented 2.023 revision contained 915.
- **record limitation:** The original pair-level changes, build log, checksum and exact build date were not supplied. The net increase of 730 stored pairs does not establish how many individual pairs were added, removed or revised.

<a id="stubbed-oblique-2-007"></a>

### Stubbed Bold Oblique 2.007

- **status:** The owner confirmed `JimijonStubbed-BoldOblique-2.007.otf` in `Distribution/`.
- **Kerning:** 1,645 nonzero GPOS pairs, as reported by the December 7 metadata dry run, matching the upright count.
- **record limitation:** The original generation log, exact outline and kerning-table comparison, checksum and exact build date were not supplied for this record.

### Production utility — font_metadata.py

- **feat(tools):** Added a reusable batch utility for metadata and OpenType script-coverage standardization of static Jimijon CFF OTFs. The script resides beside `font_optimize.py` in Font Engineering.
- **workflow:** Explicit input filenames; `--dry-run` for validation without writing. A production invocation writes one versioned output per changed source to `Distribution/`, without overwriting existing files. Unchanged fonts are skipped without a version increment. No additional CFF optimization is required.
- **fix(metadata):** Standardized Unicode range flags, code page compatibility flags, Unicode character-index endpoints, average advance-width metadata, and maximum substitution context. Unicode ranges and character indices are derived from the actual font; average advance width remains design-specific.
- **fix(features):** Standardized GSUB and GPOS script coverage to `DFLT` and `latn`, preserving substitution rules and stored kerning values.
- **fix(metadata):** Synchronize Name IDs 3 and 5, `head.fontRevision` and CFF version with each style's independent revision increment.

### Approved metadata standards

All dimensions are font units at 1,000 UPM unless otherwise stated. The synthetic superior/inferior metrics correspond to the existing 50% numeral construction; no drawn glyphs are altered.

| Field | Bold | Bold Oblique |
| --- | ---: | ---: |
| `OS/2.ySuperscriptXSize` | 500 | 500 |
| `OS/2.ySuperscriptYSize` | 500 | 500 |
| `OS/2.ySuperscriptXOffset` | 0 | 79 |
| `OS/2.ySuperscriptYOffset` | 450 | 450 |
| `OS/2.ySubscriptXSize` | 500 | 500 |
| `OS/2.ySubscriptYSize` | 500 | 500 |
| `OS/2.ySubscriptXOffset` | 0 | −9 |
| `OS/2.ySubscriptYOffset` | 50 | 50 |
| `OS/2.yStrikeoutPosition` | 300 | 300 |
| `OS/2.yStrikeoutSize` | 50 | 50 |
| `post.underlinePosition` | −100 | −100 |
| `post.underlineThickness` | 50 | 50 |
| CFF underline center | −125 | −125 |
| `head.lowestRecPPEM` | 7 | 7 |
| `OS/2.usMaxContext` | 3 | 3 |

The positive stored subscript Y offset represents a downward displacement of 50 units. Oblique X offsets are the rounded horizontal components of the baseline-anchored 10° shear at +450 and −50 units. The CFF underline center and `post` underline top-edge values describe the same 50-unit-thick underline. Underline, strikethrough and minimum PPEM settings retain the established Sharp/Sanded/Rounded values.

The dry run reports common `OS/2.ulUnicodeRange1 = 2684354567`, `ulUnicodeRange2 = 1073741899`, `ulCodePageRange1 = 1`, and last character index U+FB06 (64262) where corrected. The Latin-1 code page flag is a compatibility fallback, not an assertion of complete Windows-1252 coverage. Average character widths were recalculated for each source (Sharp and Sanded 520, Rounded 517; Stubbed already met the calculation).

### Approved revision inventory

All eight sources required changes. The owner approved the production command and the metadata standardization. The following table records the source-to-output mapping. The December 9 owner-reported directory inventory confirms the seven companion outputs; Sharp Bold 2.089 is also documented as the source of the subsequent 2.090 build and kerning baseline.

| Style | Source OTF | Approved output OTF | Glyphs | Nonzero GPOS pairs |
| --- | --- | --- | ---: | ---: |
| Sharp Bold | `Jimijon-Bold-2.088.otf` | `Jimijon-Bold-2.089.otf` | 239 | 2,177 |
| Sharp Bold Oblique | `Jimijon-BoldOblique-2.024.otf` | `Jimijon-BoldOblique-2.025.otf` | 239 | 2,177 |
| Sanded Bold | `JimijonSanded-Bold-2.030.otf` | `JimijonSanded-Bold-2.031.otf` | 239 | 2,177 |
| Sanded Bold Oblique | `JimijonSanded-BoldOblique-2.023.otf` | `JimijonSanded-BoldOblique-2.024.otf` | 239 | 2,177 |
| Rounded Bold | `JimijonRounded-Bold-2.070.otf` | `JimijonRounded-Bold-2.071.otf` | 239 | 3,916 |
| Rounded Bold Oblique | `JimijonRounded-BoldOblique-2.023.otf` | `JimijonRounded-BoldOblique-2.024.otf` | 239 | 3,916 |
| Stubbed Bold | `JimijonStubbed-Bold-2.024.otf` | `JimijonStubbed-Bold-2.025.otf` | 239 | 1,645 |
| Stubbed Bold Oblique | `JimijonStubbed-BoldOblique-2.007.otf` | `JimijonStubbed-BoldOblique-2.008.otf` | 239 | 1,645 |

### Validation and approval

- **test(font):** Owner-supplied dry-run log: `DRY RUN PASS: 8 changed font(s); no files written.` All eight candidates passed structural validation, with 239 exact outlines/widths per font (1,912 total), unchanged encoded CFF and subroutines, cmap, advances, substitution rules, kerning pairs and values, and unrelated tables.
- **test(rendering):** 1,912 identical FreeType raster comparisons per font, 15,296 total. Version and changed metadata checks passed for every candidate.
- **approval:** Owner approved the metadata pass and production command on December 7, 2026.
- **evidence update (December 9):** The owner confirmed the seven companion outputs in `Distribution/`; Sharp Bold 2.089 served as the source of 2.090 and the approved kerning reference for 2.091. The original metadata production-run completion log, output checksums and independent inspection of all eight resulting binaries remain unavailable.
- **not tested:** Application compatibility, optical review and exhaustive collision validation were outside this metadata pass. The canonical kerning repertoire and independent Oblique review remain outstanding; see the earlier review items. No new outline or kerning changes were authorized.

<a id="milestone-2026-11-30-2026-12-01-compact-kerning-workflow"></a>

## 2026-11-30–2026-12-01 — Compact kerning workflow

### Production utilities

#### kerning_test_compact.py 1.5.0

- **feat(tools):** Version 1.0.0: Introduced compact SVG kerning specimens using the established winding-aware, 50-unit measurement methodology and Protocol v6 rendering standards.
- **feat(tools):** Version 1.1.0: Added UTF-8 measurement CSV export with `pair,current,tested` columns.
- **refactor(tools):** Version 1.1.1: Removed redundant numeral `0` testing.
- **refactor(tools):** Version 1.2.0: Replaced corner-based inheritance classes with complete directional side classes. Established 41 specimen rows and 82 directional test positions, including accented exceptions, punctuation and ligatures.
- **feat(tools):** Version 1.3.0: Added EXPAND for directional class, accent, ligature and punctuation inheritance. Implemented explicit-value precedence, zero-value preservation, duplicate consolidation and conflict detection.
- **feat(tools):** Version 1.4.0: Extended EXPAND to accept both native measurement CSVs and approved `pair,value` CSVs through automatic header recognition.
- **feat(tools):** Version 1.5.0: Added MERGE for consolidating master and revision CSVs without duplicate pairs or loss of unrelated values.
- **test(tools):** All three operations successfully tested by the owner.
- **release:** `kerning_test_compact.py` 1.5.0.

Directional class expansion requires the designated class representative. Individual base characters expand to their applicable accented and ligature derivatives without expanding the entire parent class.

The original `kerning_test.py` and `kern_build.py` remain unchanged. No font binaries were modified during utility development. Expanded kerning values remain subject to optical review and collision validation before production.

<a id="stubbed-bold-2-023"></a>

### Stubbed Bold 2.023

- **Source:** `JimijonStubbed-Bold-2.022.otf`.
- **feat(kerning):** Added bidirectional period kerning, trailing comma and ellipsis inheritance, and right single quotation mark kerning.
- **fix(kerning):** Refined 21 existing punctuation pairs.
- **Kerning:** 915 nonzero GPOS pairs; 106 additions, 21 revisions and no removals.
- **test(font):** Binary comparison confirms unchanged outlines, metrics, cmap and GSUB.
- **release:** `JimijonStubbed-Bold-2.023.otf`.

<a id="stubbed-oblique-2-006"></a>

### Stubbed Bold Oblique 2.006

- **Source:** `JimijonStubbed-Bold-2.023.otf`.
- **refactor(kerning):** Inherited all 915 upright kerning pairs.
- **test(font):** GPOS table byte-identical to upright. Outlines and metrics unchanged from Oblique 2.005.
- **release:** `JimijonStubbed-BoldOblique-2.006.otf`.

### Historical Stubbed inventory (at this milestone)

| Style | Version | Glyphs | Nonzero GPOS pairs |
| --- | --- | ---: | ---: |
| Stubbed Bold | 2.023 | 239 | 915 |
| Stubbed Bold Oblique | 2.006 | 239 | 915 |

Glyph counts and kerning pair counts confirmed by binary inspection. Independent optical and exhaustive collision validation remain outstanding.

### Historical outstanding review items (at this milestone)

- Independently review Stubbed Oblique kerning.
- Complete or explicitly waive uppercase accent kerning and inheritance.
- Review stroked letters and remaining numeral spacing.
- Complete the final exhaustive collision audit.
- Evaluate application of Stubbed's reduced kerning repertoire to the other variants without automatically transferring kerning values.
- Evaluate equivalent accented i width corrections for Sharp, Rounded and Sanded.

<a id="milestone-2026-11-29-stubbed-kerning-development-and-reduction"></a>

## 2026-11-29 — Stubbed kerning development and reduction

<a id="stubbed-bold-2-015"></a>

### Stubbed Bold 2.015

- **feat(kerning):** Continued targeted kerning review and applied approved adjustments.
- **Kerning:** 385 nonzero GPOS pairs.

<a id="stubbed-bold-2-016"></a>

### Stubbed Bold 2.016

- **Source:** `JimijonStubbed-Bold-2.015.otf`.
- **feat(kerning):** Added 110 approved and inherited accented-character pairs.
- **Kerning:** 495 nonzero GPOS pairs; 385 existing pairs preserved.
- **test(font):** PASS; all 239 glyphs preserved and 1,912 identical FreeType comparisons.
- **build:** Retained existing optimized CFF encoding.
- **File size:** 30,196 bytes.
- **SHA-256:** `210982c6d035ae888a4a85d6e7170470c6c765201ba68d1ec7137932dba52401`.

<a id="stubbed-bold-2-017"></a>

### Stubbed Bold 2.017

- **fix(metrics):** Widened lowercase accented i characters to accommodate their complete outlines with nominal 0/50 sidebearings.

| Character | Previous advance | Revised advance | Horizontal translation |
| --- | ---: | ---: | ---: |
| ì | 250 | 282 | +32 |
| í | 250 | 282 | 0 |
| î | 250 | 294 | +22 |
| ï | 250 | 366 | +58 |

- **test(font):** Preserved glyph shapes, 495 existing kern pairs, GSUB substitutions and CFF subroutines.
- Uppercase counterparts remain unchanged.

<a id="stubbed-bold-2-018"></a>

<a id="stubbed-bold-2-019"></a>

### Stubbed Bold 2.018–2.019

- **feat(kerning):** Added directional width-compensation pairs for widened lowercase accented i characters.
- Established nominal compensation values of −30, −20 and −60 units.
- Extended compensation to ordinary accented lowercase equivalents.
- Added approved punctuation and accented i-to-i combinations.
- Added 41 pairs involving the `ﬆ` ligature.
- **Kerning:** 813 nonzero GPOS pairs in 2.019.

<a id="stubbed-bold-2-020"></a>

### Stubbed Bold 2.020

- **feat(kerning):** Extended incoming and outgoing kerning to `ﬀ ﬁ ﬂ ﬃ ﬄ` using constituent-letter inheritance.
- **Kerning:** 918 nonzero GPOS pairs; 105 additions.

### Multilingual kerning analysis

- Analyzed all 918 pairs using 1.8 million sentences across 25 multilingual corpora, supplemented by word-frequency lists, names, abbreviations and technical designators.
- Preserved exact capitalization, accents and character order.
- Verified actual glyph sequences under default OpenType ligature substitution.
- Measured isolated outline clearance with existing kerning and with kerning removed.

| Classification | Pairs |
| --- | ---: |
| Common | 137 |
| Plausible | 358 |
| Improbable | 5 |
| Unverified | 418 |
| **Total** | **918** |

- All 918 isolated pairs had positive outline clearance at zero kerning.
- Practical typographic utility, rather than corpus occurrence alone, determined subsequent removal recommendations.
- Detailed methodology and classified CSV retained as separate analytical records.

<a id="stubbed-bold-2-021"></a>

### Stubbed Bold 2.021

- **refactor(kerning):** Removed 120 low-utility kerning pairs following multilingual and practical usage review.
- Preserved the values of all retained pairs.
- Removed GPOS entries entirely rather than storing zero-value adjustments.
- **Kerning:** 798 nonzero GPOS pairs, a 13.1% reduction.
- **File size:** Approximately 200 bytes smaller than 2.020.
- **release:** `JimijonStubbed-Bold-2.021.otf`.

<a id="stubbed-oblique-2-004"></a>

### Stubbed Bold Oblique 2.004

- **Source:** `JimijonStubbed-Bold-2.021.otf`.
- **build:** Regenerated Oblique from the updated upright using the established 10° shear and optimized CFF workflow.
- **Kerning:** 798 inherited nonzero GPOS pairs.
- **release:** `JimijonStubbed-BoldOblique-2.004.otf`.
- Local build confirmed by owner. Independent Oblique optical and collision review remains pending.

### Production utilities

- **feat(tools):** Added `accent_kern.py` 1.1.0 for accented-character specimens, exception testing and kerning inheritance. CSV-only expansion no longer requires a source OTF.
- **feat(tools):** Added `accent_width.py` 1.0.0 for the Stubbed lowercase accented i width correction. Currently restricted to the approved 2.016 source binary; retained for adaptation to other variants.
- **docs(tools):** Reorganized instructions for `accent_kern.py`, `kerning_test.py`, `kern_build.py`, `kern_export.py` and `font_optimize.py`.

<a id="stubbed-bold-2-022"></a>

### Stubbed Bold 2.022

- **Source:** `JimijonStubbed-Bold-2.021.otf`.
- **fix(kerning):** Set `55` to −50 and refined eight lowercase accented i combinations.
- **build:** Applied nine approved kerning instructions using `kern_build.py --optimize`.
- **Kerning:** 809 nonzero GPOS pairs, subsequently confirmed by binary inspection.
- **release:** `JimijonStubbed-Bold-2.022.otf`.

<a id="stubbed-oblique-2-005"></a>

### Stubbed Bold Oblique 2.005

- **Source:** `JimijonStubbed-Bold-2.022.otf`.
- **build(font):** Regenerated using the established baseline-anchored 10° shear and optimized CFF workflow.
- **refactor(kerning):** Inherited the revised upright kerning table.
- **Kerning:** 809 inherited nonzero GPOS pairs, subsequently confirmed by binary inspection.
- **release:** `JimijonStubbed-BoldOblique-2.005.otf`.

<a id="sanded-oblique-2-023"></a>

### Sanded Bold Oblique 2.023

- **Source:** `JimijonSanded-Bold-2.030.otf`.
- **build(font):** Regenerated using the established baseline-anchored 10° shear, incorporating the revised `A`, accented derivatives and `Æ`.
- **refactor(kerning):** Inherited all 2,177 upright kerning pairs.
- **build:** Optimized CFF output.
- **release:** `JimijonSanded-BoldOblique-2.023.otf`.

<a id="milestone-2026-11-28-sanded-and-rounded-a-and-revisions"></a>

## 2026-11-28 — Sanded and Rounded A and Æ revisions

The owner supplied separate SVG outlines as text files for the Sanded and Rounded uppercase `A` and `Æ`. The revised forms change the counter and internal stem; the owner confirmed that widths and meaningful external spacing geometry remain unchanged. Preserve all existing kerning. Dedicated kerning retests were explicitly deemed unnecessary after that clarification; this is an owner-directed decision, not a new optical test result.

The replacements were performed on the repaired upright OTFs using `font_replace_a.py` and `font_replace_ae.py`. SVG coordinates were converted to font coordinates using Y = 1000 − SVG Y, without scaling. Supplied outline geometry was retained, including the Rounded `Æ` width of 801 units. Existing CFF subroutines were preserved; the replacement glyph programs were not newly subroutinized. Further standalone optimization of the uprights was deemed optional and was not required for production. Generate corresponding Obliques from the final uprights with `font_oblique.py --optimize`, using their independent version sequences and no intermediate master files.

The following four builds are confirmed by the owner's local production logs. SHA-256 values and test counts are taken from those logs, not a new inspection of the resulting binaries.

<a id="sanded-bold-2-029"></a>

### Sanded Bold 2.029

- **Source:** `JimijonSanded-Bold-2.028.otf`; artwork `Sanded-A.txt`.
- **fix(outlines):** Replaced `A À Á Â Ã Ä Å` using the approved A outline. Preserved original diacritic geometry and placement; all seven advances remain 650 units.
- **test(font):** PASS; 232 unchanged glyphs, 1,856 identical raster/horizontal-metric comparisons and 28 modified-glyph raster smoke tests. All 2,177 GPOS pairs preserved (74 involve revised glyphs); GSUB, cmap, metrics and original CFF subroutines unchanged.
- **release:** `JimijonSanded-Bold-2.029.otf`.
- **SHA-256:** `1fd24ee98c358941e93ef7bcddf9dcf3850ac64da43504585a47dfe6d1ef5980`.

<a id="rounded-bold-2-069"></a>

### Rounded Bold 2.069

- **Source:** `JimijonRounded-Bold-2.068.otf`; artwork `Rounded-A.txt`.
- **fix(outlines):** Replaced `A À Á Â Ã Ä Å` using the approved A outline. Preserved original diacritic geometry and placement; all seven advances remain 650 units.
- **test(font):** PASS; 232 unchanged glyphs, 1,856 identical raster/horizontal-metric comparisons and 28 modified-glyph raster smoke tests. All 3,916 GPOS pairs preserved (133 involve revised glyphs); GSUB, cmap, metrics and original CFF subroutines unchanged.
- **release:** `JimijonRounded-Bold-2.069.otf`.
- **SHA-256:** `2d518d725abea9d9c3c894b929f7725be263ab3c8559d961bee6865a3679ebef`.

<a id="sanded-bold-2-030"></a>

### Sanded Bold 2.030

- **Source:** `JimijonSanded-Bold-2.029.otf`; artwork `Sanded-Æ.txt`.
- **fix(outlines):** Replaced uppercase `Æ` (U+00C6). Preserved 850-unit advance and 50-unit right sidebearing. Lowercase `æ` unchanged.
- **test(font):** PASS; 238 unchanged glyphs, 1,904 identical raster/horizontal-metric comparisons and four modified-glyph raster smoke tests. All 2,177 GPOS pairs preserved (seven involve `Æ`); GSUB, cmap, metrics and original CFF subroutines unchanged.
- **release:** `JimijonSanded-Bold-2.030.otf`.
- **SHA-256:** `ed0457b6058cdf5206354c80100f3834f234b6f653df553f5699fc1786137da1`.

<a id="rounded-bold-2-070"></a>

### Rounded Bold 2.070

- **Source:** `JimijonRounded-Bold-2.069.otf`; artwork `Rounded-Æ.txt`.
- **fix(outlines):** Replaced uppercase `Æ` (U+00C6). Preserved 851-unit advance and 50-unit right sidebearing. Lowercase `æ` unchanged.
- **test(font):** PASS; 238 unchanged glyphs, 1,904 identical raster/horizontal-metric comparisons and four modified-glyph raster smoke tests. All 3,916 GPOS pairs preserved (24 involve `Æ`); GSUB, cmap, metrics and original CFF subroutines unchanged.
- **release:** `JimijonRounded-Bold-2.070.otf`.
- **SHA-256:** `5640df3d4510b67dda4806b509be19c58345f8f719ca19129006bef1624f5a02`.

### Historical plan — Oblique generation

Regenerate Sanded Bold Oblique 2.023 from Sanded Bold 2.030 and Rounded Bold Oblique 2.023 from Rounded Bold 2.070. Use the established baseline-anchored 10° shear, preserving advances and existing layout tables, and optimize in memory with `--optimize`. Build commands were supplied; successful local outputs, validation logs and checksums have not yet been confirmed. These planned versions are not counted as completed builds. Independent optical review of Oblique spacing remains separate from automated validation.

### Historical production inventory — 2026-11-28 (owner-reported)

| Style | Version | Glyphs | Nonzero GPOS pairs |
| --- | --- | ---: | ---: |
| Sharp Bold | 2.088 | 239 | 2,177 |
| Sharp Bold Oblique | 2.024 | 239 | 2,177 |
| Sanded Bold | 2.030 | 239 | 2,177 |
| Sanded Bold Oblique | 2.022 | 239 | 2,177 |
| Rounded Bold | 2.070 | 239 | 3,916 |
| Rounded Bold Oblique | 2.022 | 239 | 3,916 |
| Stubbed Bold | 2.014 | 239 | 325 |
| Stubbed Bold Oblique | 2.003 | 239 | 325 |

Sanded and Rounded Oblique 2.022 remain the latest confirmed Oblique builds; the planned 2.023 revisions are pending confirmation.

### Historical outstanding review items (at this milestone)

- Complete or explicitly waive the remaining Stubbed tests listed in the pre-repair inventory record; review accented and ligature inheritance and run a separate exhaustive collision audit as needed. Independently review Oblique spacing and collisions.
- The Sanded/Rounded `A`, accented derivatives and `Æ` replacements and the orphan `s_t` removal are recorded above. Remaining earlier outline/ligature proposals to verify against the actual approved fonts before editing include simplified `7` curves and regenerated superior/inferior forms, and `st` internal spacing. Review `@`, `ª`, `©`, `®` and `™` separately where warranted. These are review candidates, not authorized changes; do not automatically change `a`, `e`, `æ`, `Œ` or `œ`.
- Remaining outline irregularities and cross-application multiline layout testing are described in the family-wide repair record. No new optical review or application test is implied by this documentation reorganization.

<a id="milestone-2026-11-28-family-wide-technical-repairs"></a>

## 2026-11-28 — Family-wide technical repairs

- **audit(font):** FontAnalyzer Engineers Check on Rounded Bold 2.067: 318/318 tests passed, zero errors, 710 warnings (1 unreachable glyph `s_t`, 708 outline warnings, 1 vertical-metrics discrepancy); 100% printable ASCII coverage. This is the pre-repair report, not a post-repair rerun. Incomplete optional character sets are not automatically defects.
- **tooling:** `font_repair.py` v1.0.0 accepts optimized static Jimijon CFF1 OTFs and uses the adjacent `font_optimize.py` and `kern_build.py` v3.0.0. The owner ran a successful eight-font dry run followed by a successful production run. No source overwritten; all eight outputs saved in `Distribution/` with independent version increments and SHA-256 checksums.
- **fix(metrics):** All eight fonts: synchronize hmtx/CFF widths for the following outline-less spaces, reversing the apparent unintended +20-unit increase. Word space/NBSP remain 200; other advances unchanged.

| Unicode | Space | Before | After |
| --- | --- | ---: | ---: |
| U+2002 | En space | 520 | 500 |
| U+2003 | Em space | 1020 | 1000 |
| U+2004 | Three-per-em space | 353 | 333 |
| U+2005 | Four-per-em space | 270 | 250 |
| U+2006 | Six-per-em space | 187 | 167 |
| U+2009 | Thin space | 220 | 200 |
| U+200A | Hair space | 95 | 75 |
| U+202F | Narrow nonbreaking space | 187 | 167 |

- **fix(metrics):** All eight fonts: `OS/2.sTypoAscender` 850 → 1,000 to match `hhea.ascent`; preserve remaining OS/2 and hhea fields except hmtx compression bookkeeping if necessary. Typographic baseline-to-baseline metric increases by 150 units; application layout testing remains outstanding.
- **test(font):** Owner production log reports PASS for all eight fonts, 239 decoded glyphs per output and 1,848 identical FreeType raster/horizontal-metric comparisons per output (14,784 total), excluding the eight intentionally changed space widths. Tests at 12, 24, 48 and 96 px with and without hinting; validate Unicode mappings, GSUB, unrelated GPOS, decoded outline/bounds/width, metadata and preserved original CFF subroutine encodings. Version metadata incremented; no separate optimization pass required.
- **scope:** No automatic correction of suspected kinks, zero-length Bézier handles or alignment irregularities. The script's retained-handle counts describe curves, not confirmed errors. No new optical or collision approvals, post-repair FontAnalyzer report, or cross-application multiline layout validation are implied.
- **evidence limitation:** Entries below are based on the owner's successful local production log and the previously inspected source inventory. The resulting OTFs have not been supplied for independent reinspection; output file sizes were not included in the log. Checksums are transcribed, not independently recalculated.

<a id="sharp-bold-2-088"></a>

### Sharp Bold 2.088

- **Source:** `Jimijon-Bold-2.087.otf`.
- **fix(glyphs/kerning):** Removed unreachable `s_t` and 91 residual GPOS pairs; preserved functional `st`. Nonzero pairs 2,268 → 2,177; glyph count 240 → 239.
- **fix(metrics):** Applied the eight space-width corrections and typographic ascender correction above.
- **test(outlines):** No exact zero-length straight segments removed; no deferred exact-line removals reported.
- **test(font):** PASS; 1,848 identical raster/horizontal-metric comparisons. Retained 26 curves with zero-length handles for separate review.
- **release:** `Jimijon-Bold-2.088.otf`.
- **SHA-256:** `29fc5e4b473051b3b03be1be08b1664822764a2f71b5e27a1f9c2e6b679f8960`.

<a id="sharp-oblique-2-024"></a>

### Sharp Bold Oblique 2.024

- **Source:** `Jimijon-BoldOblique-2.023.otf`.
- **fix(glyphs/kerning):** Removed unreachable `s_t` and 91 residual GPOS pairs; preserved functional `st`. Nonzero pairs 2,268 → 2,177; glyph count 240 → 239.
- **fix(metrics):** Applied the eight space-width corrections and typographic ascender correction above.
- **test(outlines):** No exact zero-length straight segments removed; no deferred exact-line removals reported.
- **test(font):** PASS; 1,848 identical raster/horizontal-metric comparisons. Retained 26 curves with zero-length handles for separate review.
- **release:** `Jimijon-BoldOblique-2.024.otf`.
- **SHA-256:** `0d445e835fb4aa72603832c0bc1248220a3fda9bf23d66bc9f3ecd035fbac4ca`.

<a id="sanded-bold-2-028"></a>

### Sanded Bold 2.028

- **Source:** `JimijonSanded-Bold-2.027.otf`.
- **fix(glyphs/kerning):** Removed unreachable `s_t` and 91 residual GPOS pairs; preserved functional `st`. Nonzero pairs 2,268 → 2,177; glyph count 240 → 239.
- **fix(metrics):** Applied the eight space-width corrections and typographic ascender correction above.
- **test(outlines):** No exact zero-length straight segments removed; no deferred exact-line removals reported.
- **test(font):** PASS; 1,848 identical raster/horizontal-metric comparisons. Retained 26 curves with zero-length handles for separate review.
- **release:** `JimijonSanded-Bold-2.028.otf`.
- **SHA-256:** `f0d428fe81bdadb195f8b73147fed33f54e6059ee99943bff29d412f1bb89391`.

<a id="sanded-oblique-2-022"></a>

### Sanded Bold Oblique 2.022

- **Source:** `JimijonSanded-BoldOblique-2.021.otf`.
- **fix(glyphs/kerning):** Removed unreachable `s_t` and 91 residual GPOS pairs; preserved functional `st`. Nonzero pairs 2,268 → 2,177; glyph count 240 → 239.
- **fix(metrics):** Applied the eight space-width corrections and typographic ascender correction above.
- **test(outlines):** No exact zero-length straight segments removed; no deferred exact-line removals reported.
- **test(font):** PASS; 1,848 identical raster/horizontal-metric comparisons. Retained 26 curves with zero-length handles for separate review.
- **release:** `JimijonSanded-BoldOblique-2.022.otf`.
- **SHA-256:** `f8e2248b6764f2d78ebcac6bad4ea06b9e9978bfedb28a76ba41ac7db87646cf`.

<a id="rounded-bold-2-068"></a>

### Rounded Bold 2.068

- **Source:** `JimijonRounded-Bold-2.067.otf`.
- **fix(glyphs/kerning):** Removed unreachable `s_t` and 124 residual GPOS pairs; preserved functional `st`. Nonzero pairs 4,040 → 3,916; glyph count 240 → 239.
- **fix(metrics):** Applied the eight space-width corrections and typographic ascender correction above.
- **fix(outlines):** Removed two exact zero-length straight segments, one each in `sevensuperior` and `seveninferior`; validated remaining outlines and rendered results.
- **test(font):** PASS; 1,848 identical raster/horizontal-metric comparisons. Retained 49 curves with zero-length handles for separate review.
- **release:** `JimijonRounded-Bold-2.068.otf`.
- **SHA-256:** `1f67b3b0655531dc5de48ce7845b34256272e2f1592e1583f7c4bffd9df2025a`.

<a id="rounded-oblique-2-022"></a>

### Rounded Bold Oblique 2.022

- **Source:** `JimijonRounded-BoldOblique-2.021.otf`.
- **fix(glyphs/kerning):** Removed unreachable `s_t` and 124 residual GPOS pairs; preserved functional `st`. Nonzero pairs 4,040 → 3,916; glyph count 240 → 239.
- **fix(metrics):** Applied the eight space-width corrections and typographic ascender correction above.
- **test(outlines):** No exact zero-length straight segments removed; no deferred exact-line removals reported.
- **test(font):** PASS; 1,848 identical raster/horizontal-metric comparisons. Retained 49 curves with zero-length handles for separate review.
- **release:** `JimijonRounded-BoldOblique-2.022.otf`.
- **SHA-256:** `38c02e4febbf2c629ef4201d9304ef52c436ea7970ce06816dccb39b86d842db`.

<a id="stubbed-bold-2-014"></a>

### Stubbed Bold 2.014

- **Source:** `JimijonStubbed-Bold-2.013.otf`.
- **test(glyphs/kerning):** `s_t` already absent; preserved all 239 glyphs and 325 nonzero GPOS pairs.
- **fix(metrics):** Applied the eight space-width corrections and typographic ascender correction above.
- **test(outlines):** No exact zero-length straight segments removed; no deferred exact-line removals reported.
- **test(font):** PASS; 1,848 identical raster/horizontal-metric comparisons. Retained 1 curves with zero-length handles for separate review.
- **release:** `JimijonStubbed-Bold-2.014.otf`.
- **SHA-256:** `02cb3fc0e4b4b60d83613c32e611c0e7701ea00e6034cd63ceca5c906ce0467f`.

<a id="stubbed-oblique-2-003"></a>

### Stubbed Bold Oblique 2.003

- **Source:** `JimijonStubbed-BoldOblique-2.002.otf`.
- **test(glyphs/kerning):** `s_t` already absent; preserved all 239 glyphs and 325 nonzero GPOS pairs.
- **fix(metrics):** Applied the eight space-width corrections and typographic ascender correction above.
- **test(outlines):** No exact zero-length straight segments removed; no deferred exact-line removals reported.
- **test(font):** PASS; 1,848 identical raster/horizontal-metric comparisons. Retained 1 curves with zero-length handles for separate review.
- **release:** `JimijonStubbed-BoldOblique-2.003.otf`.
- **SHA-256:** `abfa8c9c74118286d15841810da7bfe48f1a2ab7b7bcac420ef46cc2b83dd9be`.

<a id="milestone-2026-11-27-2026-11-28-stubbed-bold-oblique-and-production-tooling"></a>

## 2026-11-27–2026-11-28 — Stubbed Bold Oblique and production tooling

<a id="stubbed-oblique-2-001"></a>

### Stubbed Bold Oblique 2.001

- **build(font):** Initial Oblique working master reported generated from Stubbed Bold 2.012 using baseline-anchored 10° rightward shear. Retained all vertical coordinates, horizontal advances, 325 kerning pairs and layout features; recalculated left sidebearings and bounds. Set Oblique naming, −10° italic angles, caret slope and style flags.
- **test(font):** Reported successful structural/rendering validation. Unoptimized experimental build size 89,540 bytes.
- **record limitation:** No standalone 2.001 OTF or owner build log available in this update; the entry describes the reported construction test, not a separately confirmed production installation.

<a id="stubbed-oblique-2-002"></a>

### Stubbed Bold Oblique 2.002

- **Source:** Oblique 2.001 construction stage (reported); immediate source binary unavailable.
- **perf(font):** Optimized Oblique output, 38,364 bytes with 200 global subroutines. Reported unoptimized experimental size 89,540 bytes (57.15% reduction).
- **test(font):** Supplied 2.002 binary confirms 239 glyphs, 325 nonzero GPOS pairs, 200-unit word space, −10° CFF and post italic angles, and oblique caret slope. Direct comparison to upright 2.012 confirms identical GPOS, GSUB, cmap and all horizontal advances.
- **record limitation:** No owner optimization log or immediate source OTF available for independent lossless comparison. Separate Oblique optical/collision review not documented.

### Production tooling and documentation

- `jimijon_kerning_test.py`: standalone winding-aware kerning measurement with SVG specimen and CSV output. Flagged glyph pairs and bold labels use `#800000`; unchanged pairs use `#101010`. Measurement and CSV data remain unchanged by the color revision.
- `jimijon_kern_build.py`: reusable source-font/pair-list/new-version workflow; adds and revises explicit GPOS pairs, removes zero-valued entries, rejects duplicates, preserves unrelated data, and refuses overwrites. Owner validated the reusable workflow in the 2.012 build.
- `jimijon_kern_export.py`: exports horizontal kerning from static OTF/TTF fonts, including supported class-based and legacy tables; bracketed names preserve unencoded glyphs but are not directly importable by the Unicode-only builder.
- `font_optimize.py`: separate lossless CFF optimization with mandatory structural and FreeType rendering verification. Supports static CFF OTF, not TrueType `glyf` or CFF2.
- `font_oblique.py`: reusable 10° shear workflow; revised to accept optimized and unoptimized CFF sources by expanding and validating subroutines before shearing. The reported test produced identical Oblique outputs from the two source types. Output is an unoptimized master for review.
- README and Kerning Measurement & Specimen Protocol v6 updated during the development cycle, including priority characters, directional punctuation inheritance, contour classes, winding-aware measurement and specimen colors.
- Remaining family-wide outline/ligature cleanup proposals (including `A`/accented derivatives, Rounded `Æ`, `7` derivatives and orphan `s_t` removal) are not recorded as completed releases here.

### Pre-repair supplied binaries — November 28, 2026

| Style | Version | Glyphs | Nonzero GPOS pairs | File size (bytes) |
| --- | --- | ---: | ---: | ---: |
| Sharp Bold | 2.087 | 240 | 2,268 | 22,912 |
| Sharp Bold Oblique | 2.023 | 240 | 2,268 | 27,928 |
| Rounded Bold | 2.067 | 240 | 4,040 | 44,100 |
| Rounded Bold Oblique | 2.021 | 240 | 4,040 | 52,640 |
| Sanded Bold | 2.027 | 240 | 2,268 | 24,176 |
| Sanded Bold Oblique | 2.021 | 240 | 2,268 | 29,376 |
| Stubbed Bold | 2.013 | 239 | 325 | 29,460 |
| Stubbed Bold Oblique | 2.002 | 239 | 325 | 38,364 |

All eight supplied pre-repair binaries were opened and their internal versions, glyph counts, explicit nonzero GPOS pair counts and file sizes checked. This table does not imply completion of every optical or collision test. The remaining dedicated Stubbed tests at the last recorded review were `2 4 5 6 9 ? . “ ”`; no completion of those nine tests is assumed.

<a id="milestone-2026-11-27-2026-11-28-lossless-cff-optimization"></a>

## 2026-11-27–2026-11-28 — Lossless CFF optimization

Adopted efficient CFF drawing instructions and shared subroutines as a separate production step. Rejected coordinate rounding to preserve approved geometry exactly. The optimizer compares decoded outlines, topology, widths, layout tables, unrelated metadata and FreeType bitmaps/metrics with and without hinting at 12, 24, 48 and 96 pixels. Existing hinted Sharp/Sanded glyph programs are retained where necessary. Original working masters remain separate from optimized distribution fonts. The reported seven-font optimizer test passed; the supplied optimized binaries have additionally been opened in this changelog update to confirm their versions, glyph counts, GPOS pair counts, subroutine counts and sizes.

<a id="stubbed-bold-2-013"></a>

### Stubbed Bold 2.013

- **Source:** `JimijonStubbed-Bold-2.012.otf`.
- **perf(font):** Losslessly optimized CFF drawing instructions and extracted 179 global subroutines. CFF 67,957 → 24,376 bytes; total file 73,044 → 29,460 bytes (59.67% smaller).
- **test(font):** Owner local PASS: all 239 decoded outlines, contour directions, bounds, widths and unrelated tables (including 325 kerning pairs and GSUB) preserved exactly; 1,912 identical FreeType bitmap and metric comparisons. Current binary comparison confirms exact decoded outlines and byte-identical tables except `head`, `name` and `CFF`.
- **fix(metadata):** Updated version to 2.013; unrelated metadata preserved.
- **SHA-256 (owner; supplied binary matches):** `3666e079c8a674dcb0e1383fa9a5e145866688822f60cb57e576bdf98586aa3b`.
- **status:** Optimized distribution font; owner reported satisfactory initial visual check. Retain 2.012 as working master.

<a id="sharp-bold-2-087"></a>

### Sharp Bold 2.087

- **Source:** `Jimijon-Bold-2.086.otf`.
- **perf(font):** Applied lossless CFF instruction optimization and subroutinization. Reported source size 27,920 → 22,912 bytes (17.94% smaller); supplied output contains 87 global subroutines.
- **test(font):** Optimization validation reported PASS for geometry, metrics, kerning, OpenType features and FreeType rendering. Current binary confirms 240 glyphs, 239 cmap entries, 2,268 nonzero GPOS pairs and updated version metadata.
- **record limitation:** Immediate unoptimized source binary is unavailable in this update; the lossless comparison is supported by the earlier optimizer test report.

<a id="sharp-oblique-2-023"></a>

### Sharp Bold Oblique 2.023

- **Source:** `Jimijon-BoldOblique-2.022.otf`.
- **perf(font):** Applied lossless CFF instruction optimization and subroutinization. Reported source size 44,512 → 27,928 bytes (37.26% smaller); supplied output contains 131 global subroutines.
- **test(font):** Optimization validation reported PASS for geometry, metrics, kerning, OpenType features and FreeType rendering. Current binary confirms 240 glyphs, 239 cmap entries, 2,268 nonzero GPOS pairs and updated version metadata.
- **record limitation:** Immediate unoptimized source binary is unavailable in this update; the lossless comparison is supported by the earlier optimizer test report.

<a id="rounded-bold-2-067"></a>

### Rounded Bold 2.067

- **Source:** `JimijonRounded-Bold-2.066.otf`.
- **perf(font):** Applied lossless CFF instruction optimization and subroutinization. Reported source size 70,448 → 44,100 bytes (37.40% smaller); supplied output contains 200 global subroutines.
- **test(font):** Optimization validation reported PASS for geometry, metrics, kerning, OpenType features and FreeType rendering. Current binary confirms 240 glyphs, 239 cmap entries, 4,040 nonzero GPOS pairs and updated version metadata.
- **test(font):** Independent comparison of supplied 2.066 and 2.067 confirms identical decoded outlines and byte-identical tables except `head`, `name` and `CFF`. Owner reported approximately 44 KB output.

<a id="rounded-oblique-2-021"></a>

### Rounded Bold Oblique 2.021

- **Source:** `JimijonRounded-BoldOblique-2.020.otf`.
- **perf(font):** Applied lossless CFF instruction optimization and subroutinization. Reported source size 93,396 → 52,640 bytes (43.64% smaller); supplied output contains 200 global subroutines.
- **test(font):** Optimization validation reported PASS for geometry, metrics, kerning, OpenType features and FreeType rendering. Current binary confirms 240 glyphs, 239 cmap entries, 4,040 nonzero GPOS pairs and updated version metadata.
- **record limitation:** Immediate unoptimized source binary is unavailable in this update; the lossless comparison is supported by the earlier optimizer test report.

<a id="sanded-bold-2-027"></a>

### Sanded Bold 2.027

- **Source:** `JimijonSanded-Bold-2.026.otf`.
- **perf(font):** Applied lossless CFF instruction optimization and subroutinization. Reported source size 34,980 → 24,176 bytes (30.89% smaller); supplied output contains 129 global subroutines.
- **test(font):** Optimization validation reported PASS for geometry, metrics, kerning, OpenType features and FreeType rendering. Current binary confirms 240 glyphs, 239 cmap entries, 2,268 nonzero GPOS pairs and updated version metadata.
- **record limitation:** Immediate unoptimized source binary is unavailable in this update; the lossless comparison is supported by the earlier optimizer test report.

<a id="sanded-oblique-2-021"></a>

### Sanded Bold Oblique 2.021

- **Source:** `JimijonSanded-BoldOblique-2.020.otf`.
- **perf(font):** Applied lossless CFF instruction optimization and subroutinization. Reported source size 53,108 → 29,376 bytes (44.69% smaller); supplied output contains 166 global subroutines.
- **test(font):** Optimization validation reported PASS for geometry, metrics, kerning, OpenType features and FreeType rendering. Current binary confirms 240 glyphs, 239 cmap entries, 2,268 nonzero GPOS pairs and updated version metadata.
- **record limitation:** Immediate unoptimized source binary is unavailable in this update; the lossless comparison is supported by the earlier optimizer test report.

<a id="milestone-2026-11-26-2026-11-27-selective-stubbed-kerning-and-geometry-repairs"></a>

## 2026-11-26–2026-11-27 — Selective Stubbed kerning and geometry repairs

Adopted selective kerning rather than importing the existing Sharp/Sanded or Rounded tables. Protocol v6 reduced the reference set to 73 characters, retained bidirectional measurement and 50-unit geometric clearance, and introduced a default 10-unit adoption threshold. Optical review prioritizes principal facing surfaces over diagonal corner clearance. Priority characters: `F f J L S s T t V v 2 4 5 6 7 9 ? . “ ”`. Period values inherit to comma and ellipsis; double curly quotation values inherit to corresponding single quotes. Baseline punctuation is eligible only after neighboring glyphs and curly quotes only on their inward-facing sides, subject to collision exceptions. Directional lowercase contour classes guide shared-value review without reducing the complete specimen. `P` and `r` need no dedicated tests under this approach.

<a id="stubbed-bold-2-008"></a>

### Stubbed Bold 2.008

- **Source:** Stubbed Bold 2.007.
- **feat(kerning):** Installed 90 approved nonzero GPOS pairs from the `F`, `T` and `t` tests, with DFLT and latn coverage.
- **test(font):** Owner local PASS: preserved all 239 outlines, metrics, cmap, GSUB and unrelated tables; updated metadata. Optical and collision validation remained separate.
- **SHA-256 (owner):** `baf029ec50815a8cd8c34da8d156e84b829fa41bf4837452679cda0533bd2f07`.

<a id="stubbed-bold-2-009"></a>

### Stubbed Bold 2.009

- **Source:** Stubbed Bold 2.008.
- **fix(glyphs):** Reversed 278 contours in 166 glyphs after auditing 406 contours across all 239 glyphs. The audit followed a measurement defect that omitted detached oppositely wound question-mark dots.
- **fix(tooling):** Updated kerning measurement to use nonzero winding fill, including detached contours and nested counters. Owner manual kerning adjustments superseded prior flawed measurements; no retrospective pair changes were embedded in this revision.
- **test(font):** Owner local PASS: exact Bézier geometry and CFF widths preserved; GPOS (90 pairs), GSUB, cmap, metrics and unrelated tables byte-identical.
- **known issue at this revision:** Eleven potential self-intersections flagged for separate geometry audit.
- **SHA-256 (owner):** `fe1ed75cff6f597649d162a6c1ae054ca1a9da296c3063f1f7a02ca097956a52`.

<a id="stubbed-bold-2-010"></a>

### Stubbed Bold 2.010

- **Source:** Stubbed Bold 2.009.
- **fix(glyphs):** Removed 123 zero/near-zero segments in 105 glyphs (two exact duplicate nodes and 121 microscopic segments). The follow-up audit reported resolution of two path crossings and nine overlapping straight segments; no manual redraw or general coordinate rounding.
- **test(font):** Owner local PASS: retained all 239 glyphs, contour counts and directions, CFF widths, metrics, GPOS (90 pairs), GSUB, cmap and unrelated tables. Maximum local node adjustment 0.000248395 units; maximum bounds change 0.000045776 units.
- **SHA-256 (owner):** `271f09e44fa0d8843a30d7e3f9cad187bea345a279cbc538b4da2bbddd72d2c4`.

<a id="stubbed-bold-2-011"></a>

### Stubbed Bold 2.011

- **Source:** Stubbed Bold 2.010.
- **refactor(kerning):** Consolidated subsequent approved pairs from `P`, `V`, `v`, `7`, `J`, `L`, `f`, `S` and `s` review with the existing 90-pair table. Preserved unlisted pairs.
- **fix(kerning):** Owner corrected duplicate definitions in the supplied list before the final local build. The original submission contained conflicting `PJ` and `vJ` entries; final selected values are not asserted here from the uncorrected submission.
- **test(font):** Owner local PASS: 317 exact nonzero GPOS pairs with DFLT/latn coverage; all 239 outlines, metrics, cmap, GSUB and unrelated tables preserved.
- **SHA-256 (owner):** `c887fcd2c38e284528076b717b713a35671abfef6311c91f9261e9ff71df867d`.

<a id="stubbed-bold-2-012"></a>

### Stubbed Bold 2.012

- **Source:** Stubbed Bold 2.011.
- **fix(kerning):** Applied ten submitted adjustments using reusable `jimijon_kern_build.py`: eight added, two revised, none removed; 315 existing pairs unchanged. Final count 325.
- **test(font):** Owner local PASS: all 239 glyph charstrings, outlines, widths, metrics, cmap, GSUB and unrelated tables preserved; updated metadata. Owner reported satisfactory spacing in sample layouts before the remaining numeral and punctuation tests.
- **SHA-256 (owner; supplied binary matches):** `45b328a69b23bd3c0f573e3c239c8d715ad0abba16a21e3b07ebe853ca28eea0`.
- **status:** Unoptimized upright working master; optical and collision review remain separate.

<a id="milestone-2026-11-26-2026-11-27-stubbed-bold-construction"></a>

## 2026-11-26–2026-11-27 — Stubbed Bold construction

New variant built from approved vector outlines, using Sanded as the design reference rather than inheriting its OTF tables. Eligible convex sharp exterior corners use tangent 25-unit-radius fillets; existing curves and interior corners are retained unless explicitly redrawn. Standard metrics: 1,000 UPM, 800 cap height, 600 x-height, nominal left sidebearing 0 and right sidebearing 50; word space/NBSP 200. No inherited kerning. Exact dates within this construction cycle are not assigned where the delivery timestamps are unavailable. Glyph counts below were checked against the supplied binaries.

<a id="stubbed-bold-2-001"></a>

### Stubbed Bold 2.001

- **build(font):** Created a fresh CFF OpenType font from the approved uppercase A–Z outlines, including revised `A`.
- **feat(metadata):** Established Jimijon Stubbed Bold naming, D4NM vendor, designer/manufacturer attribution and SIL OFL 1.1 licensing.
- **test(font):** 28 glyphs, including `.notdef` and space; no GPOS kerning.

<a id="stubbed-bold-2-002"></a>

### Stubbed Bold 2.002

- **Source:** Stubbed Bold 2.001.
- **feat(glyphs):** Added 26 lowercase letters, including the approved open-counter `a` and `e` revisions.
- **test(font):** 54 glyphs; retained uppercase and existing metrics.

<a id="stubbed-bold-2-003"></a>

### Stubbed Bold 2.003

- **Source:** Stubbed Bold 2.002.
- **feat(glyphs):** Added numerals `0`–`9`.
- **test(font):** 64 glyphs; existing coverage retained.

<a id="stubbed-bold-2-004"></a>

### Stubbed Bold 2.004

- **Source:** Stubbed Bold 2.003.
- **feat(glyphs):** Added 67 punctuation and symbol glyphs, including owner-reviewed `@`, `ª`, `©`, `®` and `™`.
- **test(font):** 131 glyphs; no inherited kerning.

<a id="stubbed-bold-2-005"></a>

### Stubbed Bold 2.005

- **Source:** Stubbed Bold 2.004.
- **feat(glyphs):** Added 72 accented and extended Latin glyphs, including `Æ`, `æ`, `Œ` and `œ`. Used approved base letterforms and Stubbed accent treatment; retained original cedilla tip geometry.
- **fix(metrics):** Accented `I`/`i` retain 250-unit stem-based advances with intentional accent overhangs.
- **test(font):** 203 glyphs.

<a id="stubbed-bold-2-006"></a>

### Stubbed Bold 2.006

- **Source:** Stubbed Bold 2.005.
- **feat(numerals):** Added all 20 superscript/subscript numerals at 50% scale, using +450/−50 vertical offsets.
- **fix(glyphs):** Simplified the upper-right curve of `7` to a single cubic quarter-ellipse; regenerated its superior and inferior forms. Retained 548-unit full-size advance.
- **test(font):** 223 glyphs.

<a id="stubbed-bold-2-007"></a>

### Stubbed Bold 2.007

- **Source:** Stubbed Bold 2.006.
- **feat(ligatures):** Added six ligatures (`ff`, `fi`, `fl`, `ffi`, `ffl`, `st`); `st` internal gap 40 units. Did not add the obsolete orphan `s_t` glyph.
- **feat(spacing):** Added ten spacing glyphs; retained 200-unit ordinary and nonbreaking spaces.
- **feat(features):** Registered `liga`, `sups` and `subs` substitutions.
- **test(font):** 239 glyphs and 239 cmap entries; no GPOS kerning. Established the unkerned master.

<a id="milestone-2026-11-26-subsequent-outline-and-kerning-corrections"></a>

## 2026-11-26 — Subsequent outline and kerning corrections

Recovered from subsequent conversation records. The earlier final baseline above remains a historical checkpoint, not the latest release. The immediate pre-optimization binaries are not all available for independent comparisons.

<a id="rounded-bold-2-066"></a>

### Rounded Bold 2.066

- **Source:** `JimijonRounded-Bold-2.065.otf`.
- **Recorded:** 2026-11-26.
- **fix(glyphs):** Replaced uppercase `V` with the revised outline; Oblique uses the corresponding slanted design.
- **fix(metrics):** Set `V` advance to 630 units.
- **test(font):** Reported preservation of all 4,040 kerning pairs and no new `V` collisions. Updated internal version metadata.

<a id="rounded-oblique-2-020"></a>

### Rounded Bold Oblique 2.020

- **Source:** `JimijonRounded-BoldOblique-2.019.otf`.
- **Recorded:** 2026-11-26.
- **fix(glyphs):** Replaced uppercase `V` with the revised outline; Oblique uses the corresponding slanted design.
- **fix(metrics):** Set `V` advance to 630 units.
- **test(font):** Reported preservation of all 4,040 kerning pairs and no new `V` collisions. Updated internal version metadata.

<a id="sharp-bold-2-086"></a>

### Sharp Bold 2.086

- **Source:** `Jimijon-Bold-2.085.otf`.
- **Recorded:** 2026-11-26.
- **fix(kerning):** Reset `JÎ`, `ÍÎ` and `ÎÌ` from +36 to zero, removing the three stored adjustments; retained `ï7 = +36`.
- **test(font):** Reported shared Sharp/Sanded kerning count 2,271 → 2,268 nonzero pairs. Rounded was not included in this correction. Updated internal version metadata.

<a id="sharp-oblique-2-022"></a>

### Sharp Bold Oblique 2.022

- **Source:** `Jimijon-BoldOblique-2.021.otf`.
- **Recorded:** 2026-11-26.
- **fix(kerning):** Reset `JÎ`, `ÍÎ` and `ÎÌ` from +36 to zero, removing the three stored adjustments; retained `ï7 = +36`.
- **test(font):** Reported shared Sharp/Sanded kerning count 2,271 → 2,268 nonzero pairs. Rounded was not included in this correction. Updated internal version metadata.

<a id="sanded-bold-2-026"></a>

### Sanded Bold 2.026

- **Source:** `JimijonSanded-Bold-2.025.otf`.
- **Recorded:** 2026-11-26.
- **fix(kerning):** Reset `JÎ`, `ÍÎ` and `ÎÌ` from +36 to zero, removing the three stored adjustments; retained `ï7 = +36`.
- **test(font):** Reported shared Sharp/Sanded kerning count 2,271 → 2,268 nonzero pairs. Rounded was not included in this correction. Updated internal version metadata.

<a id="sanded-oblique-2-020"></a>

### Sanded Bold Oblique 2.020

- **Source:** `JimijonSanded-BoldOblique-2.019.otf`.
- **Recorded:** 2026-11-26.
- **fix(kerning):** Reset `JÎ`, `ÍÎ` and `ÎÌ` from +36 to zero, removing the three stored adjustments; retained `ï7 = +36`.
- **test(font):** Reported shared Sharp/Sanded kerning count 2,271 → 2,268 nonzero pairs. Rounded was not included in this correction. Updated internal version metadata.

<a id="milestone-2026-11-26-technical-repairs-diaereses-and-kerning"></a>

## 2026-11-26 — Technical repairs, diaereses and kerning

The supplied source versions are listed explicitly below. The intervening history from the last reconstructed 2.002-v revisions to these supplied versions is not documented here. All changes in this section were executed by local fontTools scripts and reported PASS by the owner.

### Phase 1 — Technical repair

<a id="sharp-bold-2-083"></a>

#### Sharp Bold 2.083

- **Source:** `Jimijon-Bold-2.082.otf`.
- **fix(metrics):** Restore shared space/NBSP advance 220 → 200; reconcile 239 CFF width records and 6 stored left sidebearings. Preserve standard 50-unit right sidebearing and unrelated advances.
- **test(font):** Preserve outlines (within CFF fixed-point precision), Unicode coverage and all 2,227 kerning pairs. Update version metadata; local validation PASS.

<a id="sharp-oblique-2-019"></a>

#### Sharp Bold Oblique 2.019

- **Source:** `Jimijon-BoldOblique-2.018.otf`.
- **fix(metrics):** Restore shared space/NBSP advance 220 → 200; reconcile 239 CFF width records and 168 stored left sidebearings. Preserve standard 50-unit right sidebearing and unrelated advances.
- **test(font):** Preserve outlines (within CFF fixed-point precision), Unicode coverage and all 2,227 kerning pairs. Update version metadata; local validation PASS.

<a id="sanded-bold-2-023"></a>

#### Sanded Bold 2.023

- **Source:** `JimijonSanded-Bold-2.022.otf`.
- **fix(metrics):** Restore shared space/NBSP advance 220 → 200; reconcile 239 CFF width records and 6 stored left sidebearings. Preserve standard 50-unit right sidebearing and unrelated advances.
- **test(font):** Preserve outlines (within CFF fixed-point precision), Unicode coverage and all 2,227 kerning pairs. Update version metadata; local validation PASS.

<a id="sanded-oblique-2-017"></a>

#### Sanded Bold Oblique 2.017

- **Source:** `JimijonSanded-BoldOblique-2.016.otf`.
- **fix(metrics):** Restore shared space/NBSP advance 220 → 200; reconcile 239 CFF width records and 168 stored left sidebearings. Preserve standard 50-unit right sidebearing and unrelated advances.
- **test(font):** Preserve outlines (within CFF fixed-point precision), Unicode coverage and all 2,227 kerning pairs. Update version metadata; local validation PASS.

<a id="rounded-bold-2-063"></a>

#### Rounded Bold 2.063

- **Source:** `JimijonRounded-Bold-2.062.otf`.
- **fix(metrics):** Restore shared space/NBSP advance 220 → 200; reconcile 240 CFF width records and 0 stored left sidebearings. Preserve standard 50-unit right sidebearing and unrelated advances.
- **fix(metrics):** Correct number-sign advance 530 → 750.
- **fix(features):** Restore superscript and subscript substitutions; preserve existing ligatures.
- **test(font):** Preserve outlines (within CFF fixed-point precision), Unicode coverage and all 4,040 kerning pairs. Update version metadata; local validation PASS.

<a id="rounded-oblique-2-017"></a>

#### Rounded Bold Oblique 2.017

- **Source:** `JimijonRounded-BoldOblique-2.016.otf`.
- **fix(metrics):** Restore shared space/NBSP advance 220 → 200; reconcile 240 CFF width records and 45 stored left sidebearings. Preserve standard 50-unit right sidebearing and unrelated advances.
- **fix(metrics):** Correct number-sign advance 530 → 750.
- **fix(features):** Restore superscript and subscript substitutions; preserve existing ligatures.
- **test(font):** Preserve outlines (within CFF fixed-point precision), Unicode coverage and all 4,040 kerning pairs. Update version metadata; local validation PASS.

### Phase 2 — Diaeresis geometry

<a id="sharp-bold-2-084"></a>

#### Sharp Bold 2.084

- **Source:** `Jimijon-Bold-2.083.otf`.
- **fix(glyphs):** Widen 12 diaereses from 315 to 316 units before shear: `Ä Ë Ï Ö Ü Ÿ ä ë ï ö ü ÿ`. Preserve dot shapes, vertical placement, intended centering/optical offsets and oblique shear. Interdot clearance increases from 15 to 16 units.
- **test(font):** Preserve all unrelated outlines, advances, OpenType features and 2,227 existing kerning pairs. Update version metadata; local validation PASS.

<a id="sharp-oblique-2-020"></a>

#### Sharp Bold Oblique 2.020

- **Source:** `Jimijon-BoldOblique-2.019.otf`.
- **fix(glyphs):** Widen 12 diaereses from 315 to 316 units before shear: `Ä Ë Ï Ö Ü Ÿ ä ë ï ö ü ÿ`. Preserve dot shapes, vertical placement, intended centering/optical offsets and oblique shear. Interdot clearance increases from 15 to 16 units.
- **test(font):** Preserve all unrelated outlines, advances, OpenType features and 2,227 existing kerning pairs. Update version metadata; local validation PASS.

<a id="sanded-bold-2-024"></a>

#### Sanded Bold 2.024

- **Source:** `JimijonSanded-Bold-2.023.otf`.
- **fix(glyphs):** Widen 12 diaereses from 315 to 316 units before shear: `Ä Ë Ï Ö Ü Ÿ ä ë ï ö ü ÿ`. Preserve dot shapes, vertical placement, intended centering/optical offsets and oblique shear. Interdot clearance increases from 15 to 16 units.
- **test(font):** Preserve all unrelated outlines, advances, OpenType features and 2,227 existing kerning pairs. Update version metadata; local validation PASS.

<a id="sanded-oblique-2-018"></a>

#### Sanded Bold Oblique 2.018

- **Source:** `JimijonSanded-BoldOblique-2.017.otf`.
- **fix(glyphs):** Widen 12 diaereses from 315 to 316 units before shear: `Ä Ë Ï Ö Ü Ÿ ä ë ï ö ü ÿ`. Preserve dot shapes, vertical placement, intended centering/optical offsets and oblique shear. Interdot clearance increases from 15 to 16 units.
- **test(font):** Preserve all unrelated outlines, advances, OpenType features and 2,227 existing kerning pairs. Update version metadata; local validation PASS.

<a id="rounded-bold-2-064"></a>

#### Rounded Bold 2.064

- **Source:** `JimijonRounded-Bold-2.063.otf`.
- **fix(glyphs):** Widen 10 diaereses from 315 to 316 units before shear: `Ä Ë Ö Ü Ÿ ä ë ö ü ÿ`. Preserve dot shapes, vertical placement, intended centering/optical offsets and oblique shear. `Ï` and `ï` already measured 316 and remain unchanged.
- **test(font):** Preserve all unrelated outlines, advances, OpenType features and 4,040 existing kerning pairs. Update version metadata; local validation PASS.

<a id="rounded-oblique-2-018"></a>

#### Rounded Bold Oblique 2.018

- **Source:** `JimijonRounded-BoldOblique-2.017.otf`.
- **fix(glyphs):** Widen 10 diaereses from 315 to 316 units before shear: `Ä Ë Ö Ü Ÿ ä ë ö ü ÿ`. Preserve dot shapes, vertical placement, intended centering/optical offsets and oblique shear. `Ï` and `ï` already measured 316 and remain unchanged.
- **test(font):** Preserve all unrelated outlines, advances, OpenType features and 4,040 existing kerning pairs. Update version metadata; local validation PASS.

### Phase 3 — Optical kerning corrections

Owner-approved rules: preserve stem spacing rather than forcing a 50-unit gap around accents; avoid contact/overlap, retain explicitly approved exceptions, preserve negligible 1–2-unit differences by default, and retain approved superscript changes. The final Sharp/Sanded changes include 48 diaeresis collision pairs, 17 other collision pairs, 32 superscript pairs, six accented-A inheritance pairs and two explicit optical overrides (105 total). The manually reviewed diaeresis values supersede the initial +58 clearance proposals. Examples: `ïM = +20`, `iï = +14`, `ïF = 0`, `ïV = 0`, `Vï = 0`, `ïT = +20`, `¿ï = +58`, `fî = −40`, `ﬀî = −40`. Six `ï` + accented A pairs use zero. The Rounded corrections use shared upright/oblique values from the approved 49-row specimen; principally inherited `7` and `T` collisions, plus `L#`, `¿’` and `¿”`. Ten-unit accent clearance was a review starting point, not a universal requirement.

<a id="sharp-bold-2-085"></a>

#### Sharp Bold 2.085

- **Source:** `Jimijon-Bold-2.084.otf`.
- **fix(kerning):** Apply 105 approved corrections from `Sharp-2.085-approved-kerning.csv`.
- **test(font):** Nonzero pairs 2,227 → 2,271; preserve outlines, metrics, coverage and other OpenType features. Update version metadata. Local validation PASS. Final uploaded binary checked; approved pair values and pair count confirmed in documentation update.

<a id="sharp-oblique-2-021"></a>

#### Sharp Bold Oblique 2.021

- **Source:** `Jimijon-BoldOblique-2.020.otf`.
- **fix(kerning):** Copy the complete approved Sharp Bold 2.085 GPOS table, applying the same 105 changes.
- **test(font):** Nonzero pairs 2,227 → 2,271; preserve outlines, metrics, coverage and other OpenType features. Update version metadata. Local validation PASS. Identical master GPOS reported by local validation; final companion binary not independently re-audited.

<a id="sanded-bold-2-025"></a>

#### Sanded Bold 2.025

- **Source:** `JimijonSanded-Bold-2.024.otf`.
- **fix(kerning):** Copy the complete approved Sharp Bold 2.085 GPOS table, applying the same 105 changes.
- **test(font):** Nonzero pairs 2,227 → 2,271; preserve outlines, metrics, coverage and other OpenType features. Update version metadata. Local validation PASS. Identical master GPOS reported by local validation; final companion binary not independently re-audited.

<a id="sanded-oblique-2-019"></a>

#### Sanded Bold Oblique 2.019

- **Source:** `JimijonSanded-BoldOblique-2.018.otf`.
- **fix(kerning):** Copy the complete approved Sharp Bold 2.085 GPOS table, applying the same 105 changes.
- **test(font):** Nonzero pairs 2,227 → 2,271; preserve outlines, metrics, coverage and other OpenType features. Update version metadata. Local validation PASS. Identical master GPOS reported by local validation; final companion binary not independently re-audited.

<a id="rounded-bold-2-065"></a>

#### Rounded Bold 2.065

- **Source:** `JimijonRounded-Bold-2.064.otf`.
- **fix(kerning):** Apply 49 approved Rounded corrections, preserving all unrelated pairs.
- **test(font):** Nonzero pairs 4,040 → 4,040; preserve outlines, metrics, coverage and other OpenType features. Update version metadata. Local validation PASS. Final uploaded binary checked; approved pair values and pair count confirmed in documentation update.

<a id="rounded-oblique-2-019"></a>

#### Rounded Bold Oblique 2.019

- **Source:** `JimijonRounded-BoldOblique-2.018.otf`.
- **fix(kerning):** Apply 49 approved Rounded corrections, preserving all unrelated pairs.
- **test(font):** Nonzero pairs 4,040 → 4,040; preserve outlines, metrics, coverage and other OpenType features. Update version metadata. Local validation PASS. Final uploaded binary checked; approved pair values and pair count confirmed in documentation update.

### Historical baseline and validation (at this milestone)

| Style | Production OTF | Nonzero GPOS pairs | Validation evidence |
| --- | --- | ---: | --- |
| Sharp Bold | `Jimijon-Bold-2.085.otf` | 2,271 | Local PASS; final binary checked |
| Sharp Bold Oblique | `Jimijon-BoldOblique-2.021.otf` | 2,271 | Local PASS; identical Sharp master GPOS reported |
| Sanded Bold | `JimijonSanded-Bold-2.025.otf` | 2,271 | Local PASS; identical Sharp master GPOS reported |
| Sanded Bold Oblique | `JimijonSanded-BoldOblique-2.019.otf` | 2,271 | Local PASS; identical Sharp master GPOS reported |
| Rounded Bold | `JimijonRounded-Bold-2.065.otf` | 4,040 | Local PASS; final binary checked |
| Rounded Bold Oblique | `JimijonRounded-BoldOblique-2.019.otf` | 4,040 | Local PASS; final binary checked |

All six final builds passed the owner's local script validation. The final Sharp Bold and both Rounded binaries were also uploaded for independent checks. The three synchronized Sharp/Sanded companion binaries were not uploaded for a separate final geometry audit; their final status is supported by the local validation logs. Each design uses 1,000 UPM. The Sharp/Sanded group shares one 2,271-pair GPOS table, and Rounded uses a separate 4,040-pair table shared by both styles.

Reported final collision checks: Sharp Bold 91 → 26 positive-area overlaps (65 resolved, none new); Rounded 64 → 15 per style (49 resolved, none new). Residual overlaps are deliberately excluded zero-kern symbol pairs, not evidence of a collision-free font. No blanket optical approval of every possible pair or cross-platform installation testing is implied.

The owner generated all six final fonts locally in `kerning-corrected`. The historical zero-kern overlap lists remain documented, not silently corrected. `Sharp-2.085-approved-kerning.csv` and `Rounded-2.064-collision-review.csv` are the pair-level approval records.

---

<a id="milestone-2026-11-21-early-version-history"></a>

## 2026-11-21 — Early version history

<a id="sharp-oblique-2-002-v08"></a>

### Sharp Bold Oblique 2.002-v08

- **Recorded:** 2026-11-21 CST  
- **refactor(kerning):** Applied the identical 484 approved curly-quotation pairs used in Jimijon Bold v50 and both Sanded styles.
- **fix(kerning):** Added 28 pairs, removed 16 pairs, and revised 178 values; preserved all 1,705 unrelated pairs.
- **chore(metadata):** Updated Oblique revision identifiers to v08; preserved Jimijon Bold Oblique naming, official version 2.002, italic angle (−10°), licensing, and vendor metadata.
- **test(font):** Verified 239 unchanged Oblique glyph outlines, 2,189 nonzero kerning pairs, six GSUB ligatures, unchanged horizontal metrics, and 200-unit word space.
- **test(font):** Confirmed matching kerning across all four updated styles, successful FreeType loading, and ZIP integrity.
- **release:** Jimijon Bold Oblique 2.002-v08.

<a id="sharp-bold-2-002-v50"></a>

### Sharp Bold 2.002-v50

- **Recorded:** 2026-11-21 CST  
- **refactor(kerning):** Replaced all curly-quotation kerning involving `‘ ’ “ ”` with the approved Rounded Bold v30 values, matching Sanded Bold v09.
- **fix(kerning):** Added 28 pairs, removed 16 obsolete pairs, and revised 178 values. Preserved all 1,705 unrelated pairs.
- **chore(metadata):** Updated revision identifiers to v50; retained traditional Jimijon Bold naming, official version 2.002, licensing, and vendor metadata.
- **test(font):** Verified all 484 quotation pairs, 2,189 total nonzero kerning pairs, 239 unchanged glyph outlines, six GSUB ligatures, and 200-unit word space.
- **test(font):** Confirmed unchanged unrelated metrics, successful FreeType loading, and matching kerning with Sanded Bold v09.
- **release:** Jimijon Bold 2.002-v50.

<a id="sanded-oblique-2-002-v08"></a>

### Sanded Bold Oblique 2.002-v08

- **Recorded:** 2026-11-21 CST  
- **refactor(kerning):** Applied the identical 484 approved curly-quotation pairs used in Sanded Bold v09.
- **fix(kerning):** Added 28 pairs, removed 16 pairs, and revised 178 values; preserved all 1,705 unrelated pairs.
- **chore(metadata):** Updated Oblique revision identifiers to v08; preserved family/style naming, official version 2.002, italic angle (−10°), licensing, and vendor metadata.
- **test(font):** Verified 239 original Oblique outlines, 2,189 nonzero kerning pairs, six GSUB ligatures, unchanged horizontal metrics, and 200-unit word space.
- **test(font):** Confirmed matching kerning with Sanded Bold v09 and successful FreeType loading.
- **release:** Jimijon Sanded Bold Oblique 2.002-v08.

<a id="sanded-bold-2-002-v09"></a>

### Sanded Bold 2.002-v09

- **Recorded:** 2026-11-21 CST  
- **refactor(kerning):** Replaced all curly-quotation kerning involving `‘ ’ “ ”` with the approved Rounded Bold v30 values.
- **fix(kerning):** Added 28 pairs, removed 16 obsolete pairs, and revised 178 values. Another 278 pairs already matched.
- **test(kerning):** Verified all 484 quotation pairs against Rounded v30; preserved all 1,705 unrelated pairs, including straight quotation marks.
- **chore(metadata):** Updated revision identifiers to v09; retained Sanded family naming, official version 2.002, licensing, and vendor metadata.
- **test(font):** Verified 239 glyphs, 2,189 nonzero kerning pairs, six GSUB ligatures, 200-unit word space, unchanged outlines and metrics, and FreeType loading.
- **release:** Jimijon Sanded Bold 2.002-v09.

<a id="milestone-2026-11-20-early-version-history"></a>

## 2026-11-20 — Early version history

<a id="sharp-oblique-2-002-v07"></a>

### Sharp Bold Oblique 2.002-v07

- **Recorded:** 2026-11-20–21 CST  
- **build(font):** Rebuilt all 239 glyphs exclusively from Jimijon Bold v49 using the established baseline-anchored 10° rightward shear. No previous Oblique outlines were used.
- **fix(glyphs):** Transformed the revised 900-unit `st` source outline, retaining its 930-unit horizontal advance.
- **refactor(kerning):** Inherited all 2,177 kerning pairs, including accented-character combinations, without modification.
- **feat(ligatures):** Preserved all six GSUB ligatures from Bold v49.
- **fix(metrics):** Preserved horizontal advances and 200-unit word space. Normalized 213 inherited internal CFF width discrepancies against the approved horizontal metrics.
- **fix(metadata):** Set correct Jimijon Bold Oblique naming, revision identifiers, italic angle (−10°), licensing, and embedding metadata.
- **test(font):** Verified all transformed outlines against Bold v49. Maximum coordinate deviation was 0.000042 font units.
- **test(font):** Confirmed byte-identical GPOS and GSUB tables, rendering, metadata, ZIP integrity, and identical SHA-256 checksums from two independent builds.
- **release:** Jimijon Bold Oblique 2.002-v07.

<a id="sharp-bold-2-002-v49"></a>

### Sharp Bold 2.002-v49

- **Recorded:** 2026-11-20–21 CST  
- **feat(glyphs):** Replaced eight glyphs using approved Sharp SVG artwork: `!`, `?`, `i`, `j`, `s`, `¡`, `§`, and `¿`.
- **feat(glyphs):** Added grave accent and revised 900-unit `st` ligature, with a 930-unit advance. Increased glyph count from 237 to 239.
- **feat(ligatures):** Registered `s + t → st`, retaining all five existing `f` ligature substitutions.
- **refactor(kerning):** Completely replaced Sharp's existing kerning table with the approved 2,177-pair table from Sanded Bold v08. No merging or optical recalculation.
- **fix(spacing):** Changed word-space advance width from 230 to 200 units.
- **fix(metadata):** Retained traditional Jimijon Bold family naming rather than introducing "Sharp" into the published name. Updated revision, licensing, vendor, and identification records.
- **test(font):** Compared all 233 supplied SVG path points against the saved OTF; maximum deviation was 0.000019 font units.
- **test(font):** Verified preservation of all 229 untouched glyph outlines, accented kerning, six GSUB ligatures, and unrelated metrics. Repeated builds produced identical SHA-256 checksums.
- **known limitation:** Preserved 213 inherited CFF internal-width discrepancies in untouched glyph programs rather than altering unapproved outlines; horizontal metrics remained authoritative.
- **release:** Jimijon Bold 2.002-v49.

<a id="sanded-oblique-2-002-v07"></a>

### Sanded Bold Oblique 2.002-v07

- **Recorded:** 2026-11-20–21 CST  
- **build(font):** Rebuilt all 239 glyphs exclusively from Sanded Bold v08 using the established baseline-anchored 10° rightward shear. No earlier Oblique outlines were used.
- **fix(glyphs):** Incorporated the revised `st` ligature from the 900-unit upright outline, preserving its 930-unit advance.
- **refactor(kerning):** Inherited all 2,177 Sanded Bold v08 kerning pairs without modification.
- **fix(metrics):** Preserved horizontal advances and 200-unit word space; recalculated font bounding boxes.
- **fix(metadata):** Updated Oblique family/style naming, revision identifiers, italic angle (−10°), and related metadata.
- **test(font):** Verified all transformed outlines, including all 45 `st` points. Maximum coordinate deviation from the mathematical shear was below 0.00007 font units.
- **test(font):** Confirmed byte-identical GPOS and GSUB tables relative to Sanded Bold v08. Verified rendering, ZIP integrity, and reproducible build output.
- **release:** Jimijon Sanded Bold Oblique 2.002-v07.

<a id="sanded-bold-2-002-v08"></a>

### Sanded Bold 2.002-v08

- **Recorded:** 2026-11-20–21 CST  
- **refactor(kerning):** Compared 120 incoming comma/period pairs against Rounded Bold v30.
- **fix(kerning):** Removed 109 pairs absent from Rounded. Retained 11 shared pairs at their original Sanded values without substituting Rounded values.
- **fix(kerning):** Left eight ampersand/currency exceptions absent, as approved.
- **refactor(kerning):** Reduced nonzero kerning pairs from 2,286 to 2,177.
- **fix(metadata):** Corrected internal CFF PostScript naming, Sanded description, website records, and Mac naming records.
- **test(font):** Verified preservation of all 239 glyph outlines, horizontal metrics, 200-unit word space, GSUB ligatures, and unrelated kerning.
- **release:** Jimijon Sanded Bold 2.002-v08.

<a id="sanded-oblique-2-002-v06"></a>

### Sanded Bold Oblique 2.002-v06

- **Recorded:** 2026-11-20–21 CST  
- **build(font):** Reported rebuild incorporating the revised 900-unit `st` ligature, 200-unit word space, and Sanded v07-era kerning.
- **test(font):** Subsequent inspection reported matching ligature geometry and OpenType substitutions.
- **known limitation:** Construction history was not separately documented, and the font was initially omitted from the Sanded delivery.
- **decision:** Did not adopt this version as the final production baseline. Authorized a fresh rebuild directly from approved Sanded Bold v08.

<a id="sanded-bold-2-002-v07"></a>

### Sanded Bold 2.002-v07

- **Recorded:** 2026-11-20–21 CST  
- **refactor(kerning):** Applied approved symbol and punctuation policies, removing 586 unnecessary or conflicting nonzero pairs.
- **feat(kerning):** Added 162 pairs, including 117 inherited accented-character pairs.
- **fix(kerning):** Applied 59 owner-approved `st` and `t` adjustments from `Kern Table v06.txt`, including explicit zero overrides.
- **fix(kerning):** Preserved approved optical exceptions, directional-symbol rules, and existing unrelated kerning.
- **refactor(kerning):** Reduced nonzero kerning pairs from 2,710 to 2,286.
- **fix(spacing):** Changed word-space advance width from 230 to 200 units, matching Rounded.
- **test(font):** Verified 239 glyphs, revised 900-unit `st` outline, GSUB substitutions, kerning, and metrics.
- **release:** Jimijon Sanded Bold 2.002-v07.

<a id="sanded-bold-2-002-v06"></a>

### Sanded Bold 2.002-v06

- **Recorded:** 2026-11-20–21 CST  
- **fix(glyphs):** Replaced the initial `st` ligature with the owner's revised SVG, extending the `t` arm by five units.
- **fix(metrics):** Increased `st` outline width from 895 to 900 units and advance width from 925 to 930 units.
- **test(font):** Preserved all other outlines, metrics, kerning, GSUB substitutions, and word-space width.
- **release:** Jimijon Sanded Bold 2.002-v06.

<a id="sanded-bold-2-002-v05"></a>

### Sanded Bold 2.002-v05

- **Recorded:** 2026-11-20–21 CST  
- **feat(glyphs):** Replaced eight glyphs from owner-supplied SVG artwork: `!`, `?`, `i`, `j`, `s`, `¡`, `§`, and `¿`.
- **feat(glyphs):** Added grave accent and `st` ligature, expanding coverage from 237 to 239 glyphs. Initial `st` outline width was 895 units, with a 925-unit advance.
- **feat(ligatures):** Added GSUB substitution `s + t → st`, retaining the five existing `f` ligatures.
- **refactor(kerning):** Added 29 incoming `*st` pairs inherited from `*s` and corrected existing ligature inheritance.
- **test(kerning):** Measured outgoing `st*` combinations using Protocol v3. Proposed values were recorded for review, not applied.
- **test(font):** Preserved unrelated glyphs, metrics, approved kerning, and 230-unit word space.
- **release:** Jimijon Sanded Bold 2.002-v05.

<a id="milestone-2026-11-19-early-version-history"></a>

## 2026-11-19 — Early version history

<a id="rounded-oblique-2-002-v12"></a>

### Rounded Bold Oblique 2.002-v12

- **Recorded:** 2026-11-19
- **fix(kerning):** Applied the same 60 approved v30 kerning values and ligature-inheritance corrections as Rounded Bold v30.
- **fix(kerning):** Preserved existing outgoing `st*` values except explicitly approved revisions.
- **chore(metadata):** Updated internal revision to v12; retained official version 2.002 and −10° italic angle.
- **test(font):** Validated matching kerning, OpenType substitutions, existing oblique outlines and unrelated font data.

<a id="rounded-bold-2-002-v30"></a>

### Rounded Bold 2.002-v30

- **Recorded:** 2026-11-19
- **fix(kerning):** Applied 60 approved kerning values from `Kern Table v30`, including revised `st` ligature pairs and three `t` punctuation pairs.
- **fix(kerning):** Corrected ligature inheritance for `ff`, `fi`, `fl`, `ffi`, `ffl` and incoming `*st` pairs, including accented-character combinations.
- **fix(kerning):** Preserved existing outgoing `st*` kerning except where explicitly superseded by approved values.
- **fix(kerning):** Removed obsolete or conflicting inherited values and unnecessary explicit zero entries.
- **chore(metadata):** Updated internal revision to v30; retained official version 2.002.
- **test(font):** Validated GPOS/GSUB, glyph outlines, Unicode mappings, metadata and unrelated font data.

<a id="rounded-oblique-2-002-v11"></a>

### Rounded Bold Oblique 2.002-v11

- **Recorded:** 2026-11-19
- **fix(spacing):** Increased word-space advance width from 140 to 200 units.
- **fix(kerning):** Applied the same 108 quotation-mark pair values as Rounded Bold v29, including 94 actual adjustments.
- **chore(metadata):** Updated internal revision to v11; retained official version 2.002 and −10° italic angle.
- **test(font):** Verified preservation of all 239 glyph outlines, Unicode mappings, OpenType substitutions and unrelated font data. Passed FreeType loading tests.

<a id="rounded-bold-2-002-v29"></a>

### Rounded Bold 2.002-v29

- **Recorded:** 2026-11-19
- **fix(spacing):** Increased word-space advance width from 140 to 200 units.
- **fix(kerning):** Applied 54 supplied double-quotation-mark pair values and mirrored them to corresponding single quotation marks, covering 108 pairs.
- **fix(kerning):** Updated 94 existing kerning values; 14 pairs already matched the supplied values.
- **chore(version):** Replaced obsolete v07xx revision numbering with sequential v29; retained official version 2.002.
- **chore(metadata):** Updated internal revision and identification records.
- **test(font):** Verified preservation of all 239 glyph outlines, Unicode mappings, OpenType substitutions and unrelated metrics and kerning. Passed FreeType loading tests.

<a id="milestone-2026-11-16-early-version-history"></a>

## 2026-11-16 — Early version history

Includes two undated revisions placed with their documented November 16 successors; the original delivery dates are unknown.

<a id="rounded-oblique-2-002-v09"></a>

### Rounded Bold Oblique 2.002-v09

- **Recorded:** 2026-11-16
- **Source:** Rounded Bold Oblique 2.002-v08.
- **fix(kerning):** Applied the same four J quotation-mark corrections as Rounded Bold v0721.
- **fix(kerning):** Applied the same six positive closing-quote adjustments (+30) for `i`, `j`, and `l`.
- **test(font):** Verified all 10 effective kerning values using HarfBuzz. Passed automated validation. Confirmed preservation of all 239 glyphs, Oblique outlines, metrics, Unicode mappings, unrelated kerning, substitutions, and family metadata.
- **release:** JimijonRounded-BoldOblique-2.002-v09.otf.

<a id="rounded-bold-2-002-v0721"></a>

### Rounded Bold 2.002-v0721

- **Recorded:** 2026-11-16
- **Source:** Rounded Bold 2.002-v0720.
- **fix(kerning):** Corrected quotation-mark direction: `“J` and `‘J` set to −150; `J”` and `J’` reset to zero.
- **fix(kerning):** Added six positive closing-quote adjustments: `i”`, `i’`, `j”`, `j’`, `l”`, and `l’` set to +30.
- **test(font):** Verified all 10 effective kerning values using HarfBuzz. Passed automated validation (49 checks across both styles). Confirmed preservation of all 239 glyphs, outlines, metrics, Unicode mappings, unrelated GPOS kerning, GSUB substitutions, and family metadata.
- **release:** JimijonRounded-Bold-2.002-v0721.otf.

<a id="rounded-oblique-2-002-v08"></a>

### Rounded Bold Oblique 2.002-v08

- **Source:** Rounded Bold Oblique 2.002-v07; exact delivery date not recovered. Precedes v09 (recorded November 16).
- **Approved changes:** Same 73-instruction edit set as Rounded Bold v0720, preserving Oblique identity and all unrelated data; official version remains 2.002. The subsequent v09 record identifies v08 as its source. No independent v08 binary or completion report was available for this consolidation.

<a id="rounded-bold-2-002-v0720"></a>

### Rounded Bold 2.002-v0720

- **Source:** Rounded Bold 2.002-v0719; exact delivery date not recovered. Precedes v0721 (recorded November 16).
- **Approved changes (from INFODUMP, not independently verified against the historical binary):** Comma advance 236 → 180, preserving 150-unit outline and zero LSB (RSB 86 → 30). Shift `!` and `?` outlines 30 units right and increase their advances by 30, preserving RSB and existing kerning; leave `¡ ¿` unchanged. Add the supplied backtick (U+0060) outline, Unicode mapping and appropriate spacing. Retain the then-current 140-unit word space.
- **Approved period pairs:** `f.` −100, `ﬀ.` −100, `F.` −100, `t.` −200, `T.` −200, `st.` −170 (single ligature), `&.` −120, `V.` −130, `v.` −120.
- **Approved quote pairs:** Mirror each double-quote value to its single-quote counterpart. Closing quotes after `a b e g h m n o p q`: −80; after `c f k r s t v`: −30; after `L`: −50. Opening quotes before `a c d e f g o q r s`: −80; before `v`: 0. The source lists `”J`/`’J` = −150, but its next correction calls for `J”`/`J’` = 0 and `“J`/`‘J` = −150; the actual initial J direction cannot be independently established. See v0721 for the verified subsequent correction.
- **Scope:** The source records 72 approved changes before the backtick addition and 73 including it, per style (three metrics, nine period pairs, 60 quote pairs and one new character). Preserve all unrelated data. Subsequent v0721 records identify v0720 as their source, but the source note is an approved edit list rather than a completed delivery/validation report. Historical values are not current defaults.

<a id="rounded-oblique-2-002-v07"></a>

### Rounded Bold Oblique 2.002-v07

- **Recorded:** 2026-11-16
- **fix(metadata):** Corrected OpenType typographic family (name ID 16) from `Jimijon` to `Jimijon Rounded`, matching the upright font and establishing a separate Rounded family.
- **fix(metadata):** Updated internal revision identifiers to v07; retained official version 2.002 and typographic style `Bold Oblique`.
- **test(font):** Reopened and validated the OTF. Preserved all 238 glyphs, outlines, metrics, Unicode mappings, GPOS kerning, and GSUB substitutions.
- **release:** Jimijon Rounded Bold Oblique 2.002-v07.

<a id="rounded-bold-2-002-v0719"></a>

### Rounded Bold 2.002-v0719

- **Recorded:** 2026-11-16
- **fix(metadata):** Corrected OpenType typographic family (name ID 16) from `Jimijon` to `Jimijon Rounded`, separating Rounded from the Sharp family in applications such as Affinity.
- **fix(metadata):** Updated internal revision identifiers to v0719; retained official version 2.002.
- **test(font):** Reopened and validated the OTF. Preserved all 238 glyphs, outlines, metrics, Unicode mappings, GPOS kerning, and GSUB substitutions.
- **release:** Jimijon Rounded Bold 2.002-v0719.

<a id="milestone-2026-11-15-early-version-history"></a>

## 2026-11-15 — Early version history

<a id="rounded-oblique-2-002-v06"></a>

### Rounded Bold Oblique 2.002-v06

- **Recorded:** 2026-11-15
- **feat(kerning):** Added the approved `st` ligature kerning set, producing 3,868 nonzero pairs while preserving all earlier Oblique kerning.
- **fix(metadata):** Corrected the temporary v0718 label to the Oblique style’s proper independent revision, v06. Updated filename, OpenType version identifiers, CFF metadata, and checksum.
- **test(font):** Binary comparison confirmed all 238 glyph outlines, GPOS kerning, GSUB ligatures, metrics, and Unicode mappings are identical to the approved temporary v0718 Oblique build. The OTF is 16 bytes smaller solely because of shorter identifiers and adjusted CFF offsets.
- **release:** Jimijon Rounded Bold Oblique 2.002-v06.

<a id="rounded-bold-2-002-v0718"></a>

### Rounded Bold 2.002-v0718

- **Recorded:** 2026-11-15
- **feat(kerning):** Added the approved `st` ligature kerning set. The 86 instructions included 47 revised measured values and two explicit zeros, producing 84 new nonzero pairs.
- **Historical review method (production methods record):** Mapped incoming pairs from `s` and outgoing pairs from `t`, treating the self-pair independently; tested the exact proposed pairs and reviewed separate upright and Oblique specimens. A contemporary Sharp/Sanded inheritance audit reported 586 matches, 76 differences and 236 absent expected pairs (898 opportunities), not 312 confirmed errors. Those counts relate to the then-current 2,677-pair baseline and are superseded by later builds.
- **refactor(kerning):** Increased the upright font from 3,784 to 3,868 nonzero pairs while preserving all previously approved kerning.
- **test(font):** Verified 238 glyphs, six ligatures, original outlines and metrics, end-to-end `st` substitution plus kerning, vendor `D4NM`, unrestricted embedding, SIL OFL 1.1, and v0718 upright metadata.
- **release:** Jimijon Rounded Bold 2.002-v0718.

<a id="rounded-oblique-2-002-v05"></a>

### Rounded Bold Oblique 2.002-v05

- **Recorded:** 2026-11-15
- **build(font):** Rebuilt all 238 glyphs from Rounded Bold v0717 using the established 10° rightward shear.
- **refactor(kerning):** Preserved all 3,784 v0717 kerning pairs and all six ligature substitutions.
- **fix(metrics):** Preserved horizontal advances.
- **fix(metadata):** Applied Oblique naming, style, licensing, and italic metadata. The delivery was temporarily labeled v0717 before the style’s independent revision sequence was reconciled.
- **test(font):** Verified transformed outlines, kerning, substitutions, advances, metadata, FreeType rendering, and ZIP integrity.

<a id="rounded-bold-2-002-v0717"></a>

### Rounded Bold 2.002-v0717

- **Recorded:** 2026-11-15
- **fix(metadata):** Corrected vendor ID to `D4NM`, embedding permissions to unrestricted, copyright to © 2001–2026, licensing to SIL OFL 1.1, and associated naming/version records.
- **test(font):** Binary regression confirmed glyph outlines, metrics, Unicode mappings, all 3,784 kerning pairs, and all six substitutions were unchanged from v0716. OTF reopening, FreeType rendering, fontconfig checks, and ZIP integrity passed.
- **release:** Finalized Rounded Bold production baseline for the Oblique rebuild.

<a id="rounded-bold-2-002-v0716"></a>

### Rounded Bold 2.002-v0716

- **Recorded:** 2026-11-15
- **refactor(kerning):** Consolidated the approved master list, inheritance, directional-zero policies, and eight ampersand/currency exceptions into 3,784 nonzero pairs. Added 1,057 pairs, revised 460, and removed 1,015; covered 60 accented glyphs by inheritance.
- **fix(kerning):** Preserved the approved `ø7 = −293`, `9ø = −60`, and `ø2 = −60` values.
- **Historical policy rationale (production methods record):** Rejected extreme asterisk tucking (example `*J = −305`) in favor of zero in both directions. Of 59 reported conflicting entries, 51 were set to zero and eight explicit ampersand/currency exceptions (`&` with `$ £ ¥ €`, both directions) retained. This was the policy for that build, not a replacement for Protocol v6.
- **test(font):** Verified GPOS against the consolidated list. Preserved all six ligatures, glyph outlines, character mappings, and metrics; updated Mac and Windows revision records to v0716.
- **release:** Jimijon Rounded Bold 2.002-v0716.

<a id="rounded-bold-2-002-v0715"></a>

### Rounded Bold 2.002-v0715

- **Recorded:** 2026-11-15
- **fix(kerning):** Corrected `ÌÎ` from −40 to 0 and `ÍÎ` from −90 to 0 by removing both pairs from GPOS.
- **test(font):** Preserved all other kerning, glyph outlines, metrics, and six ligatures. Verification passed; ZIP contained only the OTF.
- **release:** Jimijon Rounded Bold 2.002-v0715.

<a id="rounded-bold-2-002-v0714"></a>

### Rounded Bold 2.002-v0714

- **Recorded:** 2026-11-15
- **fix(ligatures):** Restored active OpenType substitutions for `ff`, `fi`, `fl`, `ffi`, and `ffl` alongside the existing `st` substitution.
- **test(font):** Verified all six ligatures in shaping. Preserved kerning, glyph outlines, and metrics.
- **release:** Jimijon Rounded Bold 2.002-v0714.

<a id="rounded-bold-2-002-v0713"></a>

### Rounded Bold 2.002-v0713

- **Recorded:** 2026-11-15
- **refactor(kerning):** Applied all 1,225 supplied kerning entries: updated 281 existing pairs, added 813 pairs, and removed 45 existing pairs assigned zero. Preserved all unlisted kerning.
- **test(font):** Verified the saved values and preserved glyph outlines, metrics, and the `st` ligature.
- **release:** Jimijon Rounded Bold 2.002-v0713.

<a id="rounded-bold-2-002-v0712"></a>

### Rounded Bold 2.002-v0712

- **Recorded:** 2026-11-15
- **fix(glyphs):** Updated lowercase `i` and `j` outlines with the shared angled-dot construction.
- **feat(ligatures):** Added the `st` ligature and `s + t → st` OpenType `liga` substitution.
- **test(font):** Preserved existing kerning. Verified ZIP contained only the OTF.
- **release:** Jimijon Rounded Bold 2.002-v0712.

<a id="milestone-2026-11-14-early-version-history"></a>

## 2026-11-14 — Early version history

<a id="rounded-bold-2-002-v0711"></a>

### Rounded Bold 2.002-v0711

- **Recorded:** 2026-11-14
- **fix(glyphs):** Replaced lowercase `s` with the approved more-open outline.
- **test(font):** Preserved all existing kerning, metrics, and other glyphs. Verified ZIP contained only the OTF.
- **release:** Jimijon Rounded Bold 2.002-v0711.

<a id="rounded-bold-2-002-v0710"></a>

### Rounded Bold 2.002-v0710

- **Recorded:** 2026-11-14
- **refactor(kerning):** Applied 764 reviewed kerning instructions to v0709: changed 345 existing nonzero pairs, added 321 pairs, and removed 22 pairs reset to zero. Thirty-seven zero-valued absent pairs remained unstored.
- **refactor(kerning):** Preserved all 2,271 unlisted original pairs. Final GPOS contains 2,976 explicit pairs.
- **test(font):** Verified the comparison audit, ZIP integrity, OTF loading, glyph outlines, widths, Unicode mappings, and unrelated tables. Only GPOS, revision metadata, and checksum changed.
- **release:** Jimijon Rounded Bold 2.002-v0710.

<a id="rounded-bold-2-002-v0709"></a>

### Rounded Bold 2.002-v0709

- **Recorded:** 2026-11-14
- **fix(glyphs):** Restored the approved lowercase `r` outline used when the existing kerning was established. Outline width is approximately 443.003 units.
- **fix(metrics):** Set `r` advance to 473, retaining left sidebearing 0 and right sidebearing 30.
- **test(font):** Verified that every other glyph outline and metric remained unchanged and GPOS was byte-identical to v0708.
- **release:** Jimijon Rounded Bold 2.002-v0709.

<a id="rounded-bold-2-002-v0708"></a>

### Rounded Bold 2.002-v0708

- **Recorded:** 2026-11-14
- **test(font):** Completed the 237-character metrics audit: 223 matching metrics, two preserved discrepancies (`#` and `,`), and 12 outline-less spaces.
- **test(font):** Verified all seven approved accented-`i` X origins, 316-unit diaeresis widths, and 230-unit stem-based advances. Preserved v0705 GPOS unchanged.
- **fix(metadata):** Updated revision metadata; v0708 otherwise matches v0707.
- **release:** Jimijon Rounded Bold 2.002-v0708.

<a id="rounded-bold-2-002-v0707"></a>

### Rounded Bold 2.002-v0707

- **Recorded:** 2026-11-14
- **fix(metrics):** Corrected X positions and 58 advance-width or sidebearing entries after the v0706 outline replacements.
- **test(font):** Preserved the complete v0705 GPOS table unchanged.
- **release:** Jimijon Rounded Bold 2.002-v0707.

<a id="rounded-bold-2-002-v0706"></a>

### Rounded Bold 2.002-v0706

- **Recorded:** 2026-11-14
- **fix(glyphs):** Replaced 19 supplied glyph outlines in the v0705 baseline.
- **test(font):** Preserved the complete v0705 GPOS table unchanged.
- **release:** Jimijon Rounded Bold 2.002-v0706.

<a id="rounded-bold-2-002-v0705"></a>

### Rounded Bold 2.002-v0705

- **Recorded:** 2026-11-14
- **refactor(kerning):** Backed up and removed Rounded’s 507-pair table, then imported Sanded’s complete 2,677-pair table without optical adjustment. Removed 197 Rounded-only pairs and added 2,367 Sanded-only pairs.
- **test(font):** Verified all 2,677 pairs and values against Sanded. Preserved all 237 glyphs, outlines, widths, metadata, and non-GPOS tables; only GPOS and the required checksum changed.
- **release:** Experimental Jimijon Rounded Bold 2.002-v0705.

<a id="rounded-bold-2-002-v0704"></a>

### Rounded Bold 2.002-v0704

- **Recorded:** 2026-11-14
- **build(font):** Established the 237-glyph Phase 4 baseline subsequently used to build v0705.
- **feat(numerals):** Added the planned superscript and subscript numeral sets and completed the target character coverage.
- **feat(spacing):** Added the planned outline-less spacing characters. The later v0705 audit confirms 237 glyphs and preserves v0704’s outlines, widths, metadata, and non-GPOS tables.
- **Supplementary verification evidence:** The separately retained production checklist v05 (prepared 2026-11-13) reports completion and verification of v0704: 20 Rounded numerals scaled by 0.5 with vertical offsets +450/−50, using Sanded advances, and ten outline-less spaces with Sanded metrics. All 207 preceding glyph programs and metrics were unchanged; GPOS was byte-identical to v0703. Reported SHA-256: `60d53b7a67bd37ae5ca1f26f4fe019a46828b3ba411b0d184997bf334eb8dbb3`. This is a historical checklist assertion, not a new binary verification.
- **Historical space advances:** U+2002 500, U+2003 1000, U+2004 333, U+2005 250, U+2006 167, U+2007 630, U+2008 180, U+2009 200, U+200A 75, U+202F 167. These are v0704 metrics, not instructions to overwrite current advances.
- **Known record limitation:** The original completion message and historical binary have not been recovered for this consolidation. The checklist supplements the approved plan and later v0705 audit; no new verification of v0704 is claimed.

#### Rounded phases 1–4: historical source and construction provenance

The checklist v05 identifies these exact sources and reported SHA-256 hashes:

| Source | Role | SHA-256 |
| --- | --- | --- |
| `JimijonRounded-Bold-2.002-v06.otf` | 113-character Rounded baseline | `d26ac3b64ab1d622cb9753f32af2c1bead87dcafbec954cd61d4f4d93fd38609` |
| `JimijonSanded-Bold-2.002-v04.otf` | Seven authorized imports and metric/placement reference | `e0205d4d44fd4923e11af6aad1809f0706bf81e6d2b08f474a2e4174c8545c15` |
| `Jimijon-Bold-2.002-v48.otf` | Coverage cross-check only | `d5b80003a94c68179cf0319c3c1878043f1fd83579e75a84d62e08a6644aa18a` |
| `Jimijon-Rounded-Revised-Shapes(2).txt` | Owner artwork, 91 SVG entries | `c7d73a0e718749675850b815553f9308994c89f3f24e10e3c74f93ace9b717a6` |

- Source precedence for this build: owner complete SVG, owner accent/special-i specification, existing Rounded contours and kerning, then Sanded only for explicitly assigned imports or placement/metrics. Sharp was not an outline source.
- Complete SVG imports (83): `C` `N` `O` `T` `f` `o` `7` `Æ` `Ç` `Ø` `Đ` `Œ` `æ` `ç` `ì` `í` `î` `ï` `ø` `đ` `ı` `œ` `ß` `,` `;` `'` `"` `‘` `’` `“` `”` `‚` `„` `‹` `›` `«` `»` `(` `)` `[` `]` `{` `}` `-` `–` `—` `_` `/` `\` `\|` `+` `−` `=` `×` `÷` `<` `>` `^` `~` `%` `‰` `*` `#` `@` `&` `′` `″` `$` `¢` `£` `¥` `€` `₿` `©` `®` `™` `§` `ª` `ﬀ` `ﬁ` `ﬂ` `ﬃ` `ﬄ`.
- Eight accent examples were used for marks only, as recorded under v0703. The historical accent construction mapping follows the base/variant mapping in the Character Reference with `ì í î ï` treated as supplied complete outlines; `Ç ç` likewise came from complete artwork. The uppercase `Ệ` used the circumflex from `ê` and dot from `ệ`.
- Seven Sanded imports: `º` in v0701; `. : • · ° …` in v0702. The 61 remaining original Rounded characters were retained. Total coverage: 83 complete SVG imports + 56 accent constructions + 20 small numerals + 7 Sanded imports + 10 spaces + 61 retained = 237.
- Historical supporting files named by the checklist: `JimijonRounded-Phase2-v0701-Report.md`, `JimijonRounded-Phase2-v0702-Report.md`, `JimijonRounded-Phase3-v0703-Report.md`, `JimijonRounded-Phase4-v0704-Report.md`, `JimijonRounded-v0704-small-numeral-and-spacing-specimen.svg`. These were not supplied for this consolidation. Preserve original owner artwork independently of this record.

<a id="rounded-bold-2-002-v0703"></a>

### Rounded Bold 2.002-v0703

- **Recorded:** 2026-11-14
- **feat(glyphs):** Added 56 accented characters using existing Rounded letterforms and supplied accent artwork, increasing coverage from 151 to 207 of 237 target glyphs.
- **Construction (checklist v05):** Copied mark-only artwork from `à` (grave), `é` (acute), `ê` (circumflex), `ñ` (tilde), `ü` (diaeresis), `å` (ring), `š` (caron) and `ệ` (dot below and circumflex); retained Rounded bases and used Sanded only as horizontal placement reference. Upper marks Y820–970 and lowercase marks Y620–770; lower dot-below Y−130 to −30. The six whole-outline SVG exceptions were `Ç ç ì í î ï`. Reported source mark coordinate maximum error <0.04 units. Existing metrics and GPOS were retained.
- **fix(metrics):** Increased ascent from 900 to 1000 units to accommodate uppercase accents reaching Y970.
- **test(font):** Verified the new character coverage and rendered specimen. Preserved all 151 previous glyphs and approved kerning.
- **release:** Jimijon Rounded Bold 2.002-v0703.

<a id="rounded-bold-2-002-v0702"></a>

### Rounded Bold 2.002-v0702

- **Recorded:** 2026-11-14
- **fix(glyphs):** Replaced `.`, `:`, `•`, `·`, `°`, and `…` with the Sanded outlines.
- **fix(metrics):** Replaced the six glyphs’ advances with their Sanded metrics; glyph count remained 151.
- **test(font):** Verified the six outlines and advances against Sanded. Preserved the other 145 glyphs and existing GPOS kerning.
- **release:** Jimijon Rounded Bold 2.002-v0702.

<a id="rounded-bold-2-002-v0701"></a>

### Rounded Bold 2.002-v0701

- **Recorded:** 2026-11-14
- **feat(glyphs):** Imported 83 supplied SVG glyphs and `º` from Sanded, producing a 151-glyph Rounded Bold build from the 113-glyph baseline.
- **Source and construction record (production checklist v05):** 46 SVG replacements and 37 additions; complete source artwork was `Jimijon-Rounded-Revised-Shapes(2).txt` (91 entries, eight of them accent examples). Owner-approved 175-unit top bars for `T` and `7` were retained. The original artboard mapping was viewBox `0 0 1100 1430`, X unchanged and font Y = 1000 − transformed SVG Y. See the phase provenance below.
- **test(font):** Verified that all 67 untouched glyphs retained their original CFF outlines, all existing character widths remained unchanged, and GPOS was byte-identical to Rounded Bold v06. The revised `T` and `7` were imported without alteration.
- **release:** Jimijon Rounded Bold 2.002-v0701.

<a id="milestone-2026-11-08-early-version-history"></a>

## 2026-11-08 — Early version history

<a id="sanded-oblique-2-002-v05"></a>

### Sanded Bold Oblique 2.002-v05

- **Recorded:** 2026-11-08
- **build(font):** Rebuilt 237 glyphs from Sanded Bold 2.002-v04 using baseline-anchored 10° shear, preserving Sanded outlines, accented characters, ligatures, superscripts, subscripts, and punctuation.
- **fix(metrics):** Preserved all horizontal advances and sidebearings.
- **fix(metrics):** Synchronized internal CFF widths for empty-space glyphs with existing horizontal metrics.
- **fix(metadata):** Updated family and style identifiers, PostScript name, CFF version, italic angle (−10°), and OpenType style flags.
- **test(font):** Verified glyph order, Unicode mappings, 2,677 GPOS kerning pairs, GSUB substitutions, horizontal metrics, transformed outlines, metadata, and rendered SVG specimens.
- **release:** Jimijon Sanded Bold Oblique 2.002-v05.

<a id="sanded-bold-2-002-v04"></a>

### Sanded Bold 2.002-v04

- **Recorded:** 2026-11-08
- **build(font):** Consolidated development from Sanded Bold v03 through v04, including interim v03.1 build. Expanded character coverage from 113 to 237 glyphs.
- **feat(glyphs):** Imported 69 Sanded outlines.
- **feat(glyphs):** Rebuilt 51 accented characters using Sanded base shapes while preserving original diacritics.
- **feat(glyphs):** Imported final redraws for braces, lowercase `đ`, `%`, and `‰`.
- **fix(glyphs):** Corrected reversed percent/per mille SVG labels.
- **feat(ligatures):** Installed final outlines for `ﬀ`, `ﬁ`, `ﬂ`, `ﬃ`, and `ﬄ`.
- **feat(numerals):** Generated all 20 superscript and subscript numerals from Sanded `0`–`9` at 50% scale. Superscript top Y850, subscript top Y350, left sidebearing 0, right sidebearing 30.
- **refactor(kerning):** Inherited Sharp Bold v48 kerning baseline, preserving all 2,677 pairs, GSUB substitutions, and spacing through final release.
- **test(font):** Verified 237 glyphs, Unicode mappings, glyph order, advance widths, sidebearings, kerning, substitutions, metadata, and rendered specimens.
- **release:** Jimijon Sanded Bold 2.002-v04.

<a id="sharp-oblique-2-002-v06"></a>

### Sharp Bold Oblique 2.002-v06

- **Recorded:** 2026-11-08
- **build(font):** Regenerated from Sharp Bold v48 using established baseline-anchored 10° shear. Transformed all 237 glyphs, including corrected `C`, `Ç`, `N`, `Ñ`, `Œ`, and `&` outlines. Maximum transformation deviation: 0.000042 font units.
- **fix(metadata):** Corrected OpenType Name IDs 3 and 5 and CFF version identifiers to 2.002-v06. Set both OpenType and CFF italic angles to −10°. Preserved official version 2.002, family/style naming, vendor, copyright, licensing, and embedding permissions.
- **refactor(kerning):** Inherited all 2,677 kerning pairs from Sharp Bold v48 without modification.
- **test(font):** Verified glyph outlines, Unicode mappings, advance widths, GSUB features, kerning tables, and metadata. All checks passed.

<a id="sharp-bold-2-002-v48"></a>

### Sharp Bold 2.002-v48

- **Recorded:** 2026-11-08
- **fix(glyphs):** Replaced six glyph outlines using owner-supplied SVGs: `C`, `Ç`, `N`, `Ñ`, `Œ`, and `&`. Corrected 200-unit-radius corners to use single cubic Bézier segments with two anchor points, eliminating unintended intermediate points. Preserved all unrelated glyph outlines.
- **fix(metrics):** Updated ampersand (`&`) to outline width 783, left sidebearing 0, right sidebearing 30, and advance 813; vertical bounds −106 to +800.
- **fix(metadata):** Updated OpenType Name IDs 3 and 5 and CFF revision identifiers to 2.002-v48. Preserved official version 2.002, family/style naming, vendor, copyright, licensing, and embedding permissions.
- **test(font):** Verified corrected Bézier construction, glyph metrics, and revision metadata. Preserved all 2,677 existing kerning pairs, unrelated glyphs, advance widths, Unicode mappings, and OpenType features.

<a id="milestone-2026-11-06-early-version-history"></a>

## 2026-11-06 — Early version history

<a id="sharp-oblique-2-002-v05"></a>

### Sharp Bold Oblique 2.002-v05

**Inspected:** 2026-11-06

- **build(font):** Supplied font contains same 237 glyphs and Unicode mappings as Sharp Bold 2.002-v47. All outlines match a baseline-anchored 10° shear of upright v47 glyphs within 0.5 font units of rounding error across recorded contour points; horizontal advance widths unchanged.
- **refactor(kerning):** GPOS table `is` byte-identical to Sharp Bold v47, containing 2,677 stored kerning pairs. GSUB `is` also identical. This verifies table inheritance, not separate optical approval of slanted pairs.
- **Known metadata issues:** Filename identifies Oblique v05, but OpenType Name ID 3 reads `2.002-v04;D4NM;Jimijon-BoldOblique` while Name ID 5 and CFF version read v47.
- **Known metadata issues:** `post` italic angle `is` −10°, but CFF `ItalicAngle` `is` 0°. These observations are inspection-only; the font was not modified.

<a id="sharp-bold-2-002-v47"></a>

### Sharp Bold 2.002-v47

- **Recorded:** 2026-11-06
- **fix(kerning):** Applied approved 295-pair revision list to supplied v46 baseline (2,479 existing pairs).
- **fix(kerning):** Removed 38 obsolete symbol kerning pairs involving `%` (4), `§` (15), and `@` (19), deleting their stored adjustments rather than retaining zero-valued records.
- Updated 19 existing pairs and added 236 new pairs; preserved 2,422 unrelated existing pairs. The revision list also specifies zero for `i` and `j`.
- Final font contains 2,677 kerning pairs. The saved-font audit reports all 295 instructions verified and all unrelated baseline values preserved.
- **chore(metadata):** Updated OpenType and CFF revision identifiers to 2.002-v47; preserved established family identity, licensing, vendor and embedding settings.
- **chore(metadata):** Updated CFF copyright to © 2001–2026 Don Schnitzius.
- **test(font):** Numerical regression audit completed; optical specimen review remains pending.

<a id="milestone-2026-11-05-early-version-history"></a>

## 2026-11-05 — Early version history

<a id="sharp-bold-2-002-v46"></a>

### Sharp Bold 2.002-v46

- **Recorded:** 2026-11-05
- **fix(glyphs):** Modified outlines of `C`, `Ç`, `c`, `ç`, and `r`.
- **fix(metrics):** Increased advance width of `r` from 430 to 480 units.
- **refactor(kerning):** Added 1,006 pairs, removed 560, and modified four existing values. Final kerning table contains 2,479 pairs.
- **test(font):** Binary comparison against v45 confirmed no glyph additions or removals.
- **Known issue:** Internal OpenType version records still identify the font as v44.

<a id="milestone-2026-11-04-early-version-history"></a>

## 2026-11-04 — Early version history

<a id="sharp-bold-2-002-v45"></a>

### Sharp Bold 2.002-v45

- **Recorded:** 2026-11-04
- **fix(glyphs):** Modified outlines of `C` and `Ç`.
- **fix(kerning):** Added 96 kerning pairs and removed 268.
- **fix(kerning):** Changed `ı7` from −200 to −300.
- **test(font):** Binary comparison against v44 confirmed no changes to glyph coverage or advance widths.

<a id="milestone-2026-11-03-early-version-history"></a>

## 2026-11-03 — Early version history

<a id="sharp-bold-2-002-v44"></a>

### Sharp Bold 2.002-v44

- **Recorded:** 2026-11-03
- **fix(kerning):** Applied ligature inheritance for `æ` `œ` `ﬀ` `ﬁ` `ﬂ` `ﬃ` `ﬄ`: 268 pairs added/eight revised, excluding 17 punctuation conflicts.
- **fix(kerning):** Applied `Vı`/`ıV` −50 and `ıv`/`vı` −10; retained five approved dotless-`i` slash/backslash/7 pairs.
- Dotted `i` unchanged.
- Zeroed specified punctuation/math symbols; retained accented `I`/`i` vertical-bar exceptions.
- **fix(kerning):** Removed all hyphen/en-dash/em-dash kerning pending tests.
- **fix(kerning):** Zeroed outward-facing guillemet kerning, retaining inward-facing values.
- Reported 2,205 stored pairs versus 2,085 in v43.

<a id="sharp-bold-2-002-v43"></a>

### Sharp Bold 2.002-v43

- **Recorded:** 2026-11-03
- **fix(kerning):** Consolidated 527 supplied entries into 485 distinct pairs; changed 458, retained 27 matches.
- Applied rounding corrections. Set conflicting `ìî`/`îì` values to previously approved zero. Preserved outlines.

<a id="sharp-bold-2-002-v42"></a>

### Sharp Bold 2.002-v42

- **Recorded:** 2026-11-03
- **fix(kerning):** Applied all 816 entries from corrected kerning list and verified saved values, preserving unrelated pairs.
- **chore(metadata):** Updated revision metadata. Baseline for accented `I`/`i` tests.

<a id="sharp-bold-2-002-v41"></a>

### Sharp Bold 2.002-v41

- **Recorded:** 2026-11-03
- **fix(kerning):** Applied 816 approved entries: `F` 68, `f` 102, `J` 74, slash 288, backslash 284. Preserved unrelated kerning. Corrected list followed in v42.

<a id="sharp-bold-2-002-v40"></a>

### Sharp Bold 2.002-v40

- **Recorded:** 2026-11-03
- **fix(kerning):** Applied all 318 approved `T`-pair values, including eight missing pairs and `àT` −204. Changed 142 existing or previously zero pairs; reported 855 nonzero pairs.

<a id="milestone-2026-11-02-early-version-history"></a>

## 2026-11-02 — Early version history

<a id="sharp-bold-2-002-v39"></a>

### Sharp Bold 2.002-v39

- **Recorded:** 2026-11-02
- **fix(metrics):** Normalized `Đ`/`đ` spacing: width 650, advance 680, left 0/right 30.
- **fix(glyphs):** Shifted `Đ` outline right 50; increased `đ` advance 50. Preserved other geometry/kerning.

<a id="sharp-bold-2-002-v38"></a>

### Sharp Bold 2.002-v38

- **Recorded:** 2026-11-02
- Replaced `È`, `Ê`, and `Ë`; added `Đ`, `đ`, `Ệ`, and `ệ`.
- **fix(kerning):** Applied nine approved kerning updates, preserving `Ñ7` −42. Vietnamese glyph kerning remained untested; overhangs were explicitly noted.

<a id="milestone-2026-11-01-early-version-history"></a>

## 2026-11-01 — Early version history

<a id="sharp-bold-2-002-v37"></a>

### Sharp Bold 2.002-v37

- **Recorded:** 2026-11-01
- Rebuilt complete approved 7 specimen against v35: 44 new nonzero pairs, 20 revisions, five zeroed values (69 changes). Total 748 nonzero pairs. Retained `ﬀ7` −300 and 233 glyphs; designated new baseline.

<a id="sharp-bold-2-002-v36"></a>

### Sharp Bold 2.002-v36

- **Recorded:** 2026-11-01
- **fix(kerning):** Applied 14 approved 7 revisions and zero overrides, including `ﬀ7` −300 and zero for all 40 superscript/subscript combinations with 7. Reported 18 changed stored values and 713 GPOS pairs; replaced by fuller v37 rebuild.

<a id="sharp-bold-2-002-v35"></a>

### Sharp Bold 2.002-v35

- **Recorded:** 2026-11-01
- Imported `J` (width 500/advance 530) and caret (400/430).
- **fix(metrics):** Corrected asterisk right sidebearing to 30.
- **fix(metrics):** Increased all 20 superscript/subscript advances by 15.
- Preserved `77` −53; changed `v7` to −310.
- **chore(metadata):** Updated revision/unique ID. Ampersand 0.1-unit left-offset cleanup remained outstanding.

<a id="sharp-bold-2-002-v34"></a>

### Sharp Bold 2.002-v34

- **Recorded:** 2026-11-01
- **feat(glyphs):** Added ten spacing glyphs. Widths: em 1000; en 500; three-per-em 333; four-per-em 250; ordinary/NBSP 230; thin 200; punctuation 180; six-per-em/narrow NBSP 167; hair 75; figure 630. Empty outlines; 233 glyphs.

<a id="sharp-bold-2-002-v33"></a>

### Sharp Bold 2.002-v33

- **Recorded:** 2026-11-01
- **fix(kerning):** Set ordinary space and nonbreaking space advances to 230. Preserved all other metrics/kerning/features.

<a id="sharp-bold-2-002-v32"></a>

### Sharp Bold 2.002-v32

- **Recorded:** 2026-11-01
- Installed `ﬀ`, `ﬁ`, `ﬂ`, `ﬃ`, and `ﬄ` from approved SVGs: three added, `ﬁ`/`ﬂ` replaced; left sidebearing 0/right 30.
- Updated Unicode mappings and `liga` substitutions, preserving kerning and `sups`/`subs`. Reported 223 glyphs.

<a id="sharp-bold-2-002-v31"></a>

### Sharp Bold 2.002-v31

- **Recorded:** 2026-11-01
- **fix(glyphs):** Replaced asterisk from supplied vector: six arms, 75 × 300 strokes; Y550–850; outline width 297, advance 330. Other glyphs preserved; 220 glyphs.

<a id="sharp-bold-2-002-v30"></a>

### Sharp Bold 2.002-v30

- **Recorded:** 2026-11-01
- **feat(glyphs):** Added `§` from supplied vector: Y−100–700, width 600, advance 630, left 0/right 30. Reported 220 glyphs.

<a id="sharp-bold-2-002-v29"></a>

### Sharp Bold 2.002-v29

- **Recorded:** 2026-11-01
- **fix(glyphs):** Replaced straight apostrophe using `Marks.txt` geometry: 150 × 250, advance 180.
- Replaced straight quotation with two such strokes, 30-unit gap, advance 360. Both glyphs Y550–800, left 0/right 30.

<a id="sharp-bold-2-002-v28"></a>

### Sharp Bold 2.002-v28

- **Recorded:** 2026-11-01
- **feat(glyphs):** Added ₿ ¥ £ € from supplied artwork. Advances 630/730/730/630 respectively; left 0/right 30. Reported 219 glyphs.

<a id="sharp-bold-2-002-v27"></a>

### Sharp Bold 2.002-v27

- **Recorded:** 2026-11-01
- **fix(glyphs):** Moved subscripts upward 400: most bottoms Y−50, `₇` bottom Y−100. Preserved scale, outlines, advances and superscripts.

<a id="sharp-bold-2-002-v26"></a>

### Sharp Bold 2.002-v26

- **Recorded:** 2026-11-01
- Corrected superscript tops to Y850: most bottoms Y450, `⁷` bottom Y400 preserving overshoot. Retained 50% scale; subscripts unchanged; updated vertical bounds.

<a id="sharp-bold-2-002-v25"></a>

### Sharp Bold 2.002-v25

- **Recorded:** 2026-11-01
- **feat(glyphs):** Installed complete superscript/subscript numerals at 50% source scale; rebuilt `¹`, `²`, and `³` consistently. Initial placement put superscript bottoms at Y850 and subscript tops at Y−50; ascent enlarged. Placement corrected in v26–v27.
- **feat(layout):** Added `sups`/`subs` features. Reported 215 glyphs.

<a id="milestone-2026-10-31-early-version-history"></a>

## 2026-10-31 — Early version history

<a id="sharp-bold-2-002-v24"></a>

### Sharp Bold 2.002-v24

- **Recorded:** 2026-10-31
- **fix(glyphs):** Replaced ! ? `i` `j` ¡ ¿ using supplied SVG designs. Dots 200 × 200; retained advances, horizontal origins and vertical dimensions. Kerning unchanged; 198 glyphs.

<a id="sharp-bold-2-002-v23"></a>

### Sharp Bold 2.002-v23

- **Recorded:** 2026-10-31
- **fix(metrics):** Normalized eight accented `I`/`i` advances to 230 and aligned stems to X0; `i`/`j` advances 230.
- Added dotless `ı` with 200-unit stem and 230 advance.
- **fix(metrics):** Set `!`/`¡` advances to 230 and `?`/`¿` to 530.
- Reported removal of 74 kerning entries while retaining 52 protected-character entries for review.

<a id="sharp-bold-2-002-v22"></a>

### Sharp Bold 2.002-v22

- **Recorded:** 2026-10-31
- **fix(glyphs):** Moved dollar outline upward 200, from Y125–675 to Y325–875. Other glyphs, metrics and kerning preserved.

<a id="sharp-bold-2-002-v21"></a>

### Sharp Bold 2.002-v21

- **Recorded:** 2026-10-31
- Integrated `@` © ® # $ ¢ using supplied SVGs. Replaced four glyphs, added two; correct Unicode mappings, original scale, left 0/right 30. Preserved unrelated outlines/kerning.

<a id="milestone-2026-10-30-early-version-history"></a>

## 2026-10-30 — Early version history

<a id="sharp-bold-2-002-v20"></a>

### Sharp Bold 2.002-v20

- **Recorded:** 2026-10-30
- Imported `·`, `•`, `°`, and `…`.
- **feat(glyphs):** Imported `Ç`, `ç`, `Ø`, `ø`, `ß`, `Š`, `š`, `Ž`, and `ž`. Across both groups, four glyphs were replaced and nine added; left sidebearing 0, right 30, total 195 glyphs.
- Existing GPOS preserved; imported glyphs not yet kerned.

<a id="sharp-bold-2-002-v19"></a>

### Sharp Bold 2.002-v19

- **Recorded:** 2026-10-30
- Added `æ` `Œ` `œ` using supplied outlines. Advances 1030/830/1030, left 0/right 30. Retained existing GPOS; new ligatures had no kerning. Reported 186 glyphs.

<a id="sharp-bold-2-002-v18"></a>

### Sharp Bold 2.002-v18

- **Recorded:** 2026-10-30
- **feat(glyphs):** Imported `¹`, `²`, `³`, `ª`, `º`, `%`, `‰`, and `Æ`: seven added glyphs and one replaced (`%`). `Æ` width 800/advance 830.
- **fix(kerning):** Removed seven existing percent kerning pairs, preserving 783 others. All eight imported glyphs started at zero kerning.

<a id="sharp-bold-2-002-v17"></a>

### Sharp Bold 2.002-v17

- **Recorded:** 2026-10-30
- Replaced standalone tilde with accent copied from `Ã`: width 400, height 150, Y325–475, advance 430, left 0/right 30.

<a id="sharp-bold-2-002-v16"></a>

### Sharp Bold 2.002-v16

- **Recorded:** 2026-10-30
- **feat(glyphs):** Imported ten glyphs: hyphen, en dash, em dash, `<`, `>`, `‹`, `›`, `«`, `»`, and underscore.
- Set dash advances to 230/430/830, `<`/`>` to 330, single guillemets to 230, double guillemets to 380, and underscore to 630. Left sidebearing 0; right 30. Reported 176 glyphs.

<a id="sharp-bold-2-002-v15"></a>

### Sharp Bold 2.002-v15

- **Recorded:** 2026-10-30
- **feat(glyphs):** Added low single/double quotes ‚ „: comma copy and double closing quote shifted down 650. Advances 180/340; approximate bounds Y−75–150; 171 glyphs.

<a id="sharp-bold-2-002-v14"></a>

### Sharp Bold 2.002-v14

- **Recorded:** 2026-10-30
- Built from v11: replaced curly quotes and comma/period/colon/semicolon.
- Added prime and double prime.
- Preserved full-height accented capitals, bypassing v12–v13 shortened-capital branch. Advances = outline width +30; kerning preserved.

<a id="milestone-2026-10-29-early-version-history"></a>

## 2026-10-29 — Early version history

<a id="sharp-bold-2-002-v13"></a>

### Sharp Bold 2.002-v13

- **Recorded:** 2026-10-29
- **fix(kerning):** Replaced eight accented `E`/`I` capitals using revised supplied SVGs, preserving accents/widths/kerning and 900-unit limit. Later v14 reverted to v11 ancestry, retaining full-height capitals.

<a id="sharp-bold-2-002-v12"></a>

### Sharp Bold 2.002-v12

- **Recorded:** 2026-10-29
- Experimental accented-capital redraw: replaced base forms in 27 accented `A`/`E`/`I`/`N`/`O`/`U`/`Y` capitals, lowered accents 70 and capped total height at Y900. Retained widths/kerning; unaccented capitals/lowercase unchanged. This branch was not used as the base of v14.

<a id="sharp-bold-2-002-v11"></a>

### Sharp Bold 2.002-v11

- **Recorded:** 2026-10-29
- **fix(glyphs):** Replaced 13 supplied glyphs: `+`, `−`, `×`, `÷`, `=`, `,`, `.`, `:`, `;`, `“`, `”`, `‘`, and `’`. Retained SVG vertical positions; left 0/right 30; recalculated advances.
- Preserved straight quotes and GPOS. Reported 167 glyphs.

<a id="milestone-2026-10-28-early-version-history"></a>

## 2026-10-28 — Early version history

<a id="sharp-bold-2-002-v10"></a>

### Sharp Bold 2.002-v10

- **Recorded:** 2026-10-28 → 2026-10-29
- **fix(kerning):** Increased accented kerning coverage: 54 accented glyphs inherit 18 base letters’ kerning in both directions, including accented-to-accented pairs. Added 354 inherited pairs to 436 originals, totaling 790.
- Earlier v10 delivery corrected `Ï`/`ï` to left 0/right 30 and advance 345; final ancestry should be checked if exact binary lineage matters.

<a id="sharp-bold-2-002-v09"></a>

### Sharp Bold 2.002-v09

- **Recorded:** 2026-10-28
- Consolidated same-number deliveries: added 22 diaeresis, tilde, and ring characters from supplied geometry.
- **feat(glyphs):** Added 32 acute, grave, and circumflex characters from supplied geometry.
- Used 20-unit vertical clearance.
- Corrected circumflex orientation and acute/grave horizontal positions.
- Latest v09 copy included this expanded character set. `A` separate early v10 diaeresis-spacing fix `is` not assumed to establish v09’s exact later geometry.

- **Historical design decisions (working v09, reconstructed from the October 28 session notes):** The original accent construction used 20-unit vertical clearance, with optically centered marks except where specified. The following dimensions document that design session, not current production requirements; later approved artwork and revision records supersede them.

  | Accent | Historical v09 decision | Alternatives rejected or deferred |
  | --- | --- | --- |
  | Diaeresis | Two circular dots, each 150 units in diameter, nominal 20-unit separation, 0° skew; nominal combined width 320 (earlier measured width about 315). Replace the original dot on lowercase `i`. | 10° skew rejected in this session. Later production adopted 316-unit combined outline width and 16-unit interdot clearance; do not restore the historical 320-unit target. |
  | Ring above | Concentric circular outlines: 150 outer diameter, 50 inner diameter, 50 radial stroke, 0° skew. | Skewed counter rejected in this session. |
  | Tilde | 400-unit-wide geometric S-curve constructed from opposing circular arcs, with flat terminals. Approved SVG governs the final outline. | Angular Z-like swash and matching the narrower diaeresis width rejected. |
  | Acute and grave | Mirrored geometry, 30° angle relative to horizontal, uniform 100-unit stroke, flat terminals. Acute left edge 50 units left of base center; grave right edge 50 units right of base center. | 45° angle and 100-unit horizontal offset rejected; 75- and 125-unit stroke alternatives considered. |
  | Circumflex | 280-unit width, upward peak, centered over the base; first imported upside down, then corrected. Approved SVG governs the final outline. | 300-unit width rejected. |

- **Kerning investigation:** The initial lowercase `ì` test failed to follow the measurement procedure; a subsequent 150-pair test produced excessive negative proposals (e.g. `Aì`, `Bì`, `Dì`, `Gì`). Those proposals were rejected. The established conclusion was to preserve base-letter spacing where appropriate and evaluate detached-accent collisions separately. At the time, corrected `ì` measurements and narrow accented-I/i metrics remained open; later revisions and Protocol v6 govern subsequent work. The historical 59-unit measurement stroke, 75-reference layout, PNG output and 30-unit right sidebearing are superseded.

<a id="rounded-oblique-2-002-v04"></a>

### Rounded Bold Oblique 2.002-v04

- **Recorded:** 2026-10-28
- Applied final 129 approved corrections and zero overrides, matching Rounded Bold v06’s 507-pair table; preserved outlines/metrics.

<a id="rounded-bold-2-002-v06"></a>

### Rounded Bold 2.002-v06

- **Recorded:** 2026-10-28
- **fix(kerning):** Applied 129 final approved kerning corrections, clearing 73 existing pairs through zero overrides. Final 507 pairs, matching Oblique v04; preserved Rounded geometry/metrics.

<a id="sanded-bold-2-002-v03"></a>

### Sanded Bold 2.002-v03

- **Recorded:** 2026-10-28
- Transferred finalized Sharp Bold v08’s 436-pair kerning table, preserving Sanded outlines and metrics.
- Corrected initial v08 mislabel to individual revision v03.

<a id="sanded-oblique-2-002-v04"></a>

### Sanded Bold Oblique 2.002-v04

- **Recorded:** 2026-10-28
- Transferred finalized Sharp Bold v08’s 436 pairs, preserving Sanded Oblique outlines and metrics.
- Corrected temporary v08 label to individual revision v04.

<a id="sharp-oblique-2-002-v04"></a>

### Sharp Bold Oblique 2.002-v04

- **Recorded:** 2026-10-28
- Transferred finalized Sharp Bold v08 kerning (436 pairs), preserving Oblique outlines and metrics.
- **fix(metadata):** Corrected an initial v08 mislabel to this font’s individual revision v04 without changing non-metadata tables.

<a id="sharp-bold-2-002-v08"></a>

### Sharp Bold 2.002-v08

- **Recorded:** 2026-10-28
- **fix(kerning):** Applied 91 approved kerning changes: 86 new pairs and five existing punctuation values zeroed; preserved 351 existing values. Reported 436 resulting pairs.
- **fix(metadata):** Corrected revision metadata/unique ID in final same-version delivery.

<a id="milestone-2026-10-27-early-version-history"></a>

## 2026-10-27 — Early version history

<a id="rounded-bold-2-002-v05"></a>

### Rounded Bold 2.002-v05

- **Recorded:** 2026-10-27
- **fix(kerning):** Applied approved `s` kerning including custom `ss` −50. Retained 415 protected pairs and added 36 nonzero pairs; total 451.
- Updated Oblique to matching values.

<a id="rounded-oblique-2-002-v03"></a>

### Rounded Bold Oblique 2.002-v03

- **Recorded:** 2026-10-27
- **fix(kerning):** Transferred approved Rounded `s` kerning, including `ss` −50. Matched upright v05’s 451-pair table.

<a id="rounded-bold-2-002-v04"></a>

### Rounded Bold 2.002-v04

- **Recorded:** 2026-10-27
- Experimental `s` kerning test covering 176 pairs. Nonzero proposals included `*s` −5, `/s` −15, and `s<` −15; protected values retained.
- Review pending at delivery.

<a id="rounded-bold-2-002-v03"></a>

### Rounded Bold 2.002-v03

- **Recorded:** 2026-10-27
- **fix(kerning):** Cleaned inherited kerning: retained 415 protected pairs, removed 23 obsolete pairs. Preserved `V`/`v`/7/`T`/`J`/`L`/`F`/`f` except approved punctuation overrides.

<a id="sharp-oblique-2-002-v03"></a>

### Sharp Bold Oblique 2.002-v03

- **Recorded:** 2026-10-27
- **fix(kerning):** Replaced entire GPOS table with corrected Sharp Bold v07 table, including `f]` = 0. Both reported 356 identical pairs.

<a id="sharp-bold-2-002-v07"></a>

### Sharp Bold 2.002-v07

- **Recorded:** 2026-10-27
- **fix(kerning):** Restored all 56 incorrectly deleted protected `7` pairs, preserving existing v06 values. Reported 356 pairs.
- Later same-version correction set `f]` to 0; this corrected table became the transfer baseline for Sharp Bold Oblique and Sanded.

<a id="sharp-bold-2-002-v06"></a>

### Sharp Bold 2.002-v06

- **Recorded:** 2026-10-27
- Applied approved `s` values from cleaned v03: `Vs` −70, `Ss` −15, `ss` −55, `Bs` −15, `is` −5, `js` −5. Did not apply unapproved numeral/slash experiments.

<a id="sharp-bold-2-002-v05"></a>

### Sharp Bold 2.002-v05

- **Recorded:** 2026-10-27
- Revised experimental `s` calculation to 30-unit clearance, preserving protected values and zero punctuation rules.
- Proposed `s/` −50 and `/s` −85; neither was approved.

<a id="sharp-bold-2-002-v03"></a>

### Sharp Bold 2.002-v03

- **Recorded:** 2026-10-27
- Kerning cleanup baseline: retained 295 of 351 pairs, removing 56 inherited pairs. Later found all 56 were protected incoming-7 pairs deleted incorrectly; restored in v07.

<a id="sharp-bold-2-002-v04"></a>

### Sharp Bold 2.002-v04

- **Recorded:** 2026-10-27
- Experimental lowercase-`s` kerning font covering 149 pairs, initially using 59-unit geometric clearance. Not designated canonical.

<a id="rounded-oblique-2-002-v02"></a>

### Rounded Bold Oblique 2.002-v02

- **Recorded:** 2026-10-27
- **build(font):** Rebuilt parentheses from approved upright using baseline-anchored 10° shear, advance 303. Brackets/braces retained 330/430.
- **fix(kerning):** Removed 25 obsolete punctuation pairs.

<a id="rounded-bold-2-002-v02"></a>

### Rounded Bold 2.002-v02

- **Recorded:** 2026-10-27
- **fix(metrics):** Corrected parenthesis advance from 330 to 303, giving approximately 30–31 right sidebearing; retained brackets 330/braces 430. Oblique received matching update.
- **fix(kerning):** Removed 25 inherited punctuation pairs.

<a id="sharp-oblique-2-002-v02"></a>

### Sharp Bold Oblique 2.002-v02

- **Recorded:** 2026-10-27
- **build(font):** Rebuilt six glyphs from Sharp upright v02 using baseline-anchored 10° shear. Confirmed +45.47 left bound followed approved geometry, rather than an unintended shift.
- **fix(kerning):** Removed 16 obsolete punctuation pairs; optical review remained pending.

<a id="sharp-bold-2-002-v02"></a>

### Sharp Bold 2.002-v02

- **Recorded:** 2026-10-27
- Removed all 15 GPOS pairs involving parentheses; preserved outlines, advances and unrelated kerning.

<a id="rounded-oblique-2-002-v01"></a>

### Rounded Bold Oblique 2.002-v01

- **Recorded:** 2026-10-27
- Imported correct Rounded enclosing punctuation using 10° transformation, correcting earlier family mix-up. Advances 330/330/430.

<a id="rounded-bold-2-002-v01"></a>

### Rounded Bold 2.002-v01

- **Recorded:** 2026-10-27
- **fix(glyphs):** Imported approved rounded-terminal parentheses/brackets/braces into the actual Rounded family, correcting the earlier Sanded/Rounded mix-up. Advances 330/330/430.

<a id="sanded-oblique-2-002-v03"></a>

### Sanded Bold Oblique 2.002-v03

- **Recorded:** 2026-10-27
- Consolidated same-number changes: initial Rounded-punctuation hybrid rejected.
- **build(font):** Rebuilt approved Sanded punctuation from upright, preserving family-specific geometry.
- **fix(kerning):** Removed 22 obsolete pairs.
- Installed corrected Sharp Bold v07’s complete 356-pair table.

<a id="sanded-bold-2-002-v02"></a>

### Sanded Bold 2.002-v02

- **Recorded:** 2026-10-27
- Consolidated same-number changes: an intermediate file mistakenly used Rounded punctuation and was rejected.
- **fix(glyphs):** Restored the approved Sanded-specific six glyphs, retaining Sanded geometry.
- **fix(kerning):** Removed 22 obsolete punctuation pairs.
- **fix(kerning):** Replaced complete kerning with corrected Sharp Bold v07 (356 pairs).

<a id="sanded-oblique-2-002-v02"></a>

### Sanded Bold Oblique 2.002-v02

- **Recorded:** 2026-10-27
- **fix(glyphs):** Corrected all six glyphs using established 10° transformation; parentheses/brackets advances 330, braces 430. Preserved Sanded outlines.

<a id="sanded-oblique-2-002-v01"></a>

### Sanded Bold Oblique 2.002-v01

- **Recorded:** 2026-10-27
- **feat(glyphs):** Imported six enclosing-punctuation glyphs with 10° transformation, retaining vertical positions. Required corrected transformation in v02.

<a id="sanded-bold-2-002-v01"></a>

### Sanded Bold 2.002-v01

- **Recorded:** 2026-10-27
- **fix(glyphs):** Imported six approved Sanded parentheses/brackets/braces, removed redundant line points and retained Bézier/corner geometry. Y−100–900, right sidebearing 30.

<a id="sharp-oblique-2-002-v01"></a>

### Sharp Bold Oblique 2.002-v01

- **Recorded:** 2026-10-27
- Applied six approved enclosing-punctuation outlines with existing 10° shear; retained vertical positions/advances.

<a id="sharp-bold-2-002-v01"></a>

### Sharp Bold 2.002-v01

- **Recorded:** 2026-10-27
- **fix(glyphs):** Replaced parentheses, brackets, and braces using approved SVG outlines; all span Y−100–900. Parentheses/brackets advance 330, braces 430.
- **fix(glyphs):** Corrected `bracketright` lower interior to Y100. Consolidates earlier bracket geometry study under v01.

<a id="sharp-oblique-2-001-v06"></a>

### Sharp Bold Oblique 2.001-v06

- **Recorded:** 2026-10-27
- **fix(metadata):** Corrected Name ID 3 to 2.001;D4NM;Jimijon-BoldOblique. All other tables unchanged. Marked completion of 2.001.

<a id="sharp-oblique-2-001-v05"></a>

### Sharp Bold Oblique 2.001-v05

- **Recorded:** 2026-10-27
- Transferred Sharp Bold v15 cleanup while preserving Oblique outlines/metrics. A duplicated Oblique in Name ID 3 remained to be corrected.

<a id="sharp-bold-2-001-v15"></a>

### Sharp Bold 2.001-v15

- **Recorded:** 2026-10-27
- Zeroed `f.`, `f,`, `f:`, and `f;`.
- **fix(kerning):** Removed 34 insignificant ±1 adjustments; confirmed no duplicate pairs. Reported 366 stored pairs; glyph metrics unchanged.

<a id="sanded-oblique-2-001-v02"></a>

### Sanded Bold Oblique 2.001-v02

- **Recorded:** 2026-10-27
- **build(font):** Incorporated all Sanded Bold v05 kerning while preserving 10° outlines and metrics.

<a id="sanded-bold-2-001-v05"></a>

### Sanded Bold 2.001-v05

- **Recorded:** 2026-10-27
- Set `t)` to −172, `t/` to −89, `t\` to −53, and `t&` to −29. Other kerning, outlines, and metrics unchanged.

<a id="sanded-bold-2-001-v04"></a>

### Sanded Bold 2.001-v04

- **Recorded:** 2026-10-27
- **fix(kerning):** Applied global zero-kerning rule for comma/period/colon/semicolon in both directions; corrected four nonzero pairs.

<a id="milestone-2026-10-26-early-version-history"></a>

## 2026-10-26 — Early version history

<a id="rounded-oblique-2-001-v01"></a>

### Rounded Bold Oblique 2.001-v01

- **Recorded:** 2026-10-26
- **build(font):** Generated from approved Rounded Bold v07 using 10° transformation, preserving advances and all kerning.
- **chore(metadata):** Updated names and metadata.

<a id="rounded-bold-2-001-v07"></a>

### Rounded Bold 2.001-v07

- **Recorded:** 2026-10-26
- Rounded 45 kerning values whose magnitude ended in 1 toward the preceding multiple of 10 (−71 → −70, −201 → −200). Retained 463 stored pairs; no outline/metric changes.

<a id="rounded-bold-2-001-v06"></a>

### Rounded Bold 2.001-v06

- **Recorded:** 2026-10-26
- Reported generated, without an OTF download link: consolidated eight approved kerning sets and optical overrides.
- Removed ±1 adjustments; retained standing punctuation rules.
- Resolved 17 overlapping pair definitions using approved overrides; reported 463 stored pairs.

<a id="rounded-bold-2-001-v05"></a>

### Rounded Bold 2.001-v05

- **Recorded:** 2026-10-26
- **fix(kerning):** Applied all 149 distinct `T` pairs: 31 pairs −200; comma/period/colon/semicolon in both directions zero; `TT` zero. Preserved `V`/7 updates.

<a id="rounded-bold-2-001-v04"></a>

### Rounded Bold 2.001-v04

- **Recorded:** 2026-10-26
- **fix(kerning):** Applied approved `V`/7 kerning, including punctuation/slash exceptions, `VV` 0, 77 −42 and selected incoming-7 values −290. Replaced entries to avoid duplicates.

<a id="rounded-bold-2-001-v03"></a>

### Rounded Bold 2.001-v03

- **Recorded:** 2026-10-26
- Normalized 112 outlined glyphs to left 0/right 30.
- **fix(glyphs):** Corrected `f` advance to 522 for its 492-unit outline. Preserved existing GPOS.

<a id="rounded-bold-2-001-v02"></a>

### Rounded Bold 2.001-v02

- **Recorded:** 2026-10-26
- Moved `f` down exactly 100; resulting bounds approximately Y−293–600. Retained approved 7.

<a id="rounded-bold-2-001-v01"></a>

### Rounded Bold 2.001-v01

- **Recorded:** 2026-10-26
- **feat(glyphs):** Imported approved `f` SVG v02 and `7` SVG v01 (175-unit top stroke); preserved existing glyph widths and layout tables.
- **chore(metadata):** Updated release metadata.

<a id="sanded-oblique-2-001-v01"></a>

### Sanded Bold Oblique 2.001-v01

- **Recorded:** 2026-10-26
- **build(font):** Generated from Sanded Bold v03 with 10° slant, 113 glyphs and identical horizontal metrics and kerning.
- **chore(metadata):** Updated naming, licensing, and metadata.

<a id="sanded-bold-2-001-v03"></a>

### Sanded Bold 2.001-v03

- **Recorded:** 2026-10-26
- Set `T!` and `!T` to zero; retained approved punctuation overrides, outlines, and normalized spacing. Reported 514 explicit pairs.
- Added missing description and checked metadata.

<a id="sanded-bold-2-001-v02"></a>

### Sanded Bold 2.001-v02

- **Recorded:** 2026-10-26
- Normalized right sidebearings to 30 across 108 glyphs; preserved outlines/kerning. Greater-than retained its existing 20-unit left offset.

<a id="sanded-bold-2-001-v01"></a>

### Sanded Bold 2.001-v01

- **Recorded:** 2026-10-26
- **fix(glyphs):** Replaced `f` and `7` with refined Sharp Bold outlines and metrics.
- **fix(kerning):** Copied complete Sharp kerning (reported 516 records).
- **chore(metadata):** Updated version, D4NM, OFL, and embedding metadata.

<a id="sharp-oblique-2-001-v04"></a>

### Sharp Bold Oblique 2.001-v04

- **Recorded:** 2026-10-26
- **build(font):** Regenerated from Bold v14 with curved `f`, `ff` −50 and revised 7; kerning matched upright.

<a id="sharp-bold-2-001-v14"></a>

### Sharp Bold 2.001-v14

- **Recorded:** 2026-10-26
- **fix(kerning):** Set `ff` = −50. Other geometry and kerning unchanged.

<a id="sharp-bold-2-001-v13"></a>

### Sharp Bold 2.001-v13

- **Recorded:** 2026-10-26
- **fix(glyphs):** Installed supplied curved `f`: outline width 500, advance 530, bounds Y−300–600.
- **fix(kerning):** Applied 149 `f` test pairs; overrides `Tf`/`fT` −204, `fc` −50, `;f` 0, `f7` −300, and `ff` 0.

<a id="sharp-oblique-2-001-v03"></a>

### Sharp Bold Oblique 2.001-v03

- **Recorded:** 2026-10-26
- **build(font):** Regenerated from Bold v12 with `f` lowered 100 and all approved kerning, including `Tf`/`fT` −204.

<a id="sharp-bold-2-001-v12"></a>

### Sharp Bold 2.001-v12

- **Recorded:** 2026-10-26
- Lowered `f` by 100 units (top Y600, bottom Y−300).
- **fix(kerning):** Applied 149 approved `f` pairs, including `fT`/`Tf` = −204, while preserving revised `7`. Consolidates test and final delivery.

<a id="sharp-oblique-2-001-v02"></a>

### Sharp Bold Oblique 2.001-v02

- **Recorded:** 2026-10-26
- **build(font):** Regenerated from Sharp Bold v11 with corrected 7 and approved kerning overrides; retained 10° geometry.

<a id="sharp-bold-2-001-v11"></a>

### Sharp Bold 2.001-v11

- **Recorded:** 2026-10-26
- **fix(kerning):** Applied all 159 recalculated `7` test pairs with optical overrides.
- **fix(kerning):** Set ten specified pairs to −300; `.7`, `,7`, `:7`, and `;7` to 0; and `07`, `17`, `27`, `37`, and `77` to −53.

<a id="sharp-bold-2-001-v10"></a>

### Sharp Bold 2.001-v10

- **Recorded:** 2026-10-26
- **fix(kerning):** Set `c7`, `k7`, `r7`, `s7`, `u7`, `v7`, `w7`, `x7`, `y7`, and `z7` to −300; preserved unrelated kerning including `77`.

<a id="sharp-bold-2-001-v09"></a>

### Sharp Bold 2.001-v09

- **Recorded:** 2026-10-26
- **fix(metrics):** Corrected 7 to upright orientation, preserving bounds X0–500/Y−100–800 and advance 530.

<a id="sharp-bold-2-001-v08"></a>

### Sharp Bold 2.001-v08

- **Recorded:** 2026-10-26
- **fix(glyphs):** Imported supplied revised 7 SVG. Reported bounds X0–500/Y−100–800, advance 530. Its orientation required correction in v09.

<a id="sharp-oblique-2-001-v01"></a>

### Sharp Bold Oblique 2.001-v01

- **Recorded:** 2026-10-26
- **build(font):** Generated from finalized Sharp Bold 2.001 using 10° slant, preserving 115 glyphs and GPOS.
- **chore(metadata):** Applied family/style, OFL, D4NM, and embedding metadata.

<a id="sharp-bold-2-001-v07"></a>

### Sharp Bold 2.001-v07

- **Recorded:** 2026-10-26
- **chore(metadata):** Established designer/manufacturer metadata: Don Schnitzius and Design for New Media.
- **chore(metadata):** Set vendor D4NM (registration then pending), SIL OFL 1.1, Reserved Font Name Jimijon, no trademark, and unrestricted embedding. Preserved GPOS.

<a id="milestone-2026-10-25-early-version-history"></a>

## 2026-10-25 — Early version history

<a id="sharp-bold-2-001-v06"></a>

### Sharp Bold 2.001-v06

- **Recorded:** 2026-10-25
- **feat(kerning):** Added approved `F`/`f`/`v` kerning. `FF`/`ff`/`vv` = 0 at this stage; retained earlier overrides. Reported 383 active pairs. An unnumbered 2.001 download was also supplied for the same work.

<a id="sharp-bold-2-001-v05"></a>

### Sharp Bold 2.001-v05

- **Recorded:** 2026-10-25
- **fix(kerning):** Consolidated `V`, `7`, `T`, `J`, and `L` kerning tables: 725 distinct reviewed pairs, 288 nonzero adjustments.
- **fix(kerning):** Set `VV`, `TT`, `JJ`, and `LL` to 0; `77` to −42. All other pairs starting with `7` remained zero; approved `T` overrides retained.

<a id="sharp-bold-2-001-v04"></a>

### Sharp Bold 2.001-v04

- **Recorded:** 2026-10-25
- Tested uniform right sidebearings 35, left 0; kerning disabled. Space retained original width.

<a id="sharp-bold-2-001-v03"></a>

### Sharp Bold 2.001-v03

- **Recorded:** 2026-10-25
- Tested uniform right sidebearings 40, left 0; kerning disabled. Space retained original width.

<a id="sharp-bold-2-001-v02"></a>

### Sharp Bold 2.001-v02

- **Recorded:** 2026-10-25
- Tested uniform right sidebearings 30, left 0; kerning disabled. Space retained original width.

<a id="sharp-bold-2-001-v01"></a>

### Sharp Bold 2.001-v01

- **Recorded:** 2026-10-25
- Created new spacing master: left sidebearings 0, right sidebearings 25. Preserved outline geometry with necessary horizontal repositioning; space retained original width.
- **fix(kerning):** Removed existing kerning. Version 2.000 preserved.

<a id="rounded-oblique-2-000-v02"></a>

### Rounded Bold Oblique 2.000-v02

- **Recorded:** 2026-10-25
- **build(font):** Regenerated from approved Rounded Bold v25, including `A`, `B`, `R`, and `8` revisions; preserved 113 glyphs, advances, and GPOS values.
- **chore(metadata):** Updated naming/style metadata; visual approval still outstanding at delivery.

<a id="rounded-bold-2-000-v25"></a>

### Rounded Bold 2.000-v25

- **Recorded:** 2026-10-25
- Transferred approved Sharp Bold v14 `B`, `R`, and `8` geometry while preserving Rounded corner treatment. `A` already matched; `O`/`S` retained.
- **fix(glyphs):** Updated `R` counter, middle stroke, lower opening, and notch.

<a id="sanded-oblique-2-000-v02"></a>

### Sanded Bold Oblique 2.000-v02

- **Recorded:** 2026-10-25
- **build(font):** Generated from approved Sanded Bold v04, including corrected `R` counter. Preserved advances, kerning, and 113 glyphs.
- **chore(metadata):** Updated Oblique naming and CFF version to 2.000.

<a id="sanded-bold-2-000-v04"></a>

### Sanded Bold 2.000-v04

- **Recorded:** 2026-10-25
- **fix(glyphs):** Squared `R` counter’s upper-left and lower-left corners; retained rounded right corners.
- Upright internal revision/CFF metadata discrepancies were still noted when its Oblique was generated.

<a id="sanded-bold-2-000-v03"></a>

### Sanded Bold 2.000-v03

- **Recorded:** 2026-10-25
- Used Sharp Bold v14 as reference for `A`, `B`, `R`, and `8`, preserving Sanded interior treatment; retained existing `O`/`S`.
- **fix(glyphs):** Updated `R` counter, middle stroke, lower opening, and notch.

<a id="sharp-oblique-2-000-v01"></a>

### Sharp Bold Oblique 2.000-v01

- **Recorded:** 2026-10-25
- Generated 10° Oblique from approved Sharp Bold v14, preserving 115 glyphs, advances, and kerning.
- **chore(metadata):** Set Oblique naming and `italicAngle` −10°. Technical validation reported; visual approval remained pending.

<a id="sharp-bold-2-000-v14"></a>

### Sharp Bold 2.000-v14

- **Recorded:** 2026-10-25
- Applied 350-unit overlapping-circle notch construction to both sides of `8`, approximately 53 units deep.
- Approved upright master includes `A`’s 200 × 200 counter, `B`’s shallow notch, and Alt 1 `R`.
- CFF version discrepancy 020.220 versus OpenType 2.000 remained recorded.

<a id="sharp-bold-2-000-v13"></a>

### Sharp Bold 2.000-v13

- **Recorded:** 2026-10-25
- **fix(glyphs):** Installed approved Alt 1 `R`: counter 200 × 150 at Y450–600; middle stroke Y250–450; 68-unit notch at Y350; advance 620.

<a id="sharp-bold-2-000-v12"></a>

### Sharp Bold 2.000-v12

- **Recorded:** 2026-10-25
- Final v12 state: `B` uses approved 300-unit circle construction, notch depth approximately 38.234 at Y400.
- `R` retains K-derived 68-unit notch at Y350. Earlier same-number `B` and `R` positioning tests are consolidated here.

<a id="sharp-bold-2-000-v11"></a>

### Sharp Bold 2.000-v11

- **Recorded:** 2026-10-25
- Preferred `R` test: used `K`’s exact notch curves, depth 68, vertical span Y200–500, center Y350. Still experimental at delivery.

<a id="sharp-bold-2-000-v10"></a>

### Sharp Bold 2.000-v10

- **Recorded:** 2026-10-25
- **fix(glyphs):** Imported supplied `R` SVG into v09. Its geometry was identical to existing `R` except explicit closing segments, so no visible change. Preserved advance 620.

<a id="sharp-bold-2-000-v09"></a>

### Sharp Bold 2.000-v09

- **Recorded:** 2026-10-25
- **build(font):** Rebuilt `R` from v06 with original width/`X` coordinates. Shifted notch down 50 to center Y300; retained 200-unit middle stroke. Notch geometry remained open.

<a id="sharp-bold-2-000-v08"></a>

### Sharp Bold 2.000-v08

- **Recorded:** 2026-10-25
- Rejected experiment rebuilt from v06: widened `R` construction by 27 units, placing notch at X600 and right stem at X427–627. Explicitly discarded.

<a id="sharp-bold-2-000-v07"></a>

### Sharp Bold 2.000-v07

- **Recorded:** 2026-10-25
- Rejected experiment: moved `R` notch’s deepest point from X573 to X600 and adjusted neighboring curves. Superseded by the rebuilds below.

<a id="sharp-bold-2-000-v06"></a>

### Sharp Bold 2.000-v06

- **Recorded:** 2026-10-25
- **fix(glyphs):** Corrected `R` middle stroke to Y200–400, 200 units thick; retained Y400–600 counter.

<a id="sharp-bold-2-000-v05"></a>

### Sharp Bold 2.000-v05

- **Recorded:** 2026-10-25
- Changed `A`/`R` counters to 200 × 200, with `R` at Y400–600.
- **fix(glyphs):** Standardized `O` outer curves against Sanded.
- Matched `S` advance. Other identified glyph comparisons remained incomplete.

<a id="sharp-bold-2-000-v04"></a>

### Sharp Bold 2.000-v04

- **Recorded:** 2026-10-25
- **fix(glyphs):** Moved `A` lower opening from Y300 to Y250, establishing a 200-unit middle stroke. `R` unchanged.

<a id="sharp-bold-2-000-v03"></a>

### Sharp Bold 2.000-v03

- **Recorded:** 2026-10-25
- **fix(glyphs):** Moved `A` counter to Y450–600, matching `R` at 200 × 150.

<a id="sharp-bold-2-000-v02"></a>

### Sharp Bold 2.000-v02

- **Recorded:** 2026-10-25
- Candidate: made `A` counter 200 × 200.
- **fix(glyphs):** Moved `R` counter lower edge from Y429 to Y450. `R` remained provisional.

<a id="sharp-bold-2-000-v01"></a>

### Sharp Bold 2.000-v01

- **Recorded:** 2026-10-25
- Candidate: revised `A`/`R` proportions against Sanded.
- Reversed `1` with advance 230.
- Adopted corrected `7`/`T`.
- Standardized `o` exterior to 600 × 600.
- Shortened slashes to Y−100–900.
- **fix(kerning):** Transferred spacing and kerning corrections. Retained 115 glyphs, including Aacute and Adieresis.

<a id="sanded-oblique-2-000-v01"></a>

### Sanded Bold Oblique 2.000-v01

- **Recorded:** 2026-10-25
- Candidate generated from Sanded Bold v02 with 10° shear. Preserved 113 glyphs, advances, kerning and mappings; removed glyph hints.

<a id="sanded-bold-2-000-v02"></a>

### Sanded Bold 2.000-v02

- **Recorded:** 2026-10-25
- Candidate: standardized `C`, `O`, and `c` exterior curves while retaining sharp terminals and rounded counters; retained `G`, `S`, `a`, `e`, and `s` geometry.
- **fix(metrics):** Set `V`/`v` advances to 620.
- Set `i`/`j` dot tops to Y850.

<a id="sanded-bold-2-000-v01"></a>

### Sanded Bold 2.000-v01

- **Recorded:** 2026-10-25
- Candidate: transferred `T`, `m`/`n`, `o`, and slash corrections from Rounded while retaining straight terminals. Not a complete geometry transfer.
- **fix(kerning):** Transferred selected advances and Rounded v24 kerning.
- **chore(metadata):** Updated family, version, and copyright metadata.

<a id="rounded-oblique-2-000-v01"></a>

### Rounded Bold Oblique 2.000-v01

- **Recorded:** 2026-10-25
- **build(font):** Generated from Rounded Bold v24 using baseline 10° clockwise shear (factor 0.17632698), `italicAngle` −10°. Delivered for visual review.
- Preserved advances, kerning, mappings, and features; removed incompatible original CFF hints.

<a id="rounded-bold-2-000-v24"></a>

### Rounded Bold 2.000-v24

- **Recorded:** 2026-10-25
- Established official release 2.000, separate from working revision v24.
- **chore(metadata):** Set family Jimijon Rounded, style Bold, and copyright © 2022–2026 Don Schnitzius; removed duplicated family naming and FEAKit text.
- **fix(glyphs):** Standardized filename ordering. Geometry and kerning unchanged from v23.

<a id="rounded-bold-2-000-v23"></a>

### Rounded Bold 2.000-v23

- **Recorded:** 2026-10-25
- **fix(glyphs):** Standardized `c`/`o` outer curves to the 200-unit corner geometry. Preserved bounding dimensions, counters, metrics and kerning. Declared the working baseline.

<a id="rounded-bold-2-000-v22"></a>

### Rounded Bold 2.000-v22

- **Recorded:** 2026-10-25
- **fix(glyphs):** Standardized `C` left outer corners using `A`’s established large-corner geometry.
- **fix(glyphs):** Standardized all four `O` outer corners to the same geometry. Preserved counters, advances, and kerning. Initially delivered for visual review.

<a id="milestone-2026-10-24-early-version-history"></a>

## 2026-10-24 — Early version history

<a id="rounded-bold-2-000-v21"></a>

### Rounded Bold 2.000-v21

- **Recorded:** 2026-10-24
- Set `TA`, `TE`, `TF`, and `TG` to −20.
- **fix(kerning):** Restored `TU`, `TV`, `TW`, `TX`, `TY`, and `TZ` to v20; other `T` pairs retained experimental settings.
- **fix(kerning):** Set `TJ` to −200; lowercase kerning unchanged. These changes consolidate the optical test and final corrections.

<a id="rounded-bold-2-000-v20"></a>

### Rounded Bold 2.000-v20

- **Recorded:** 2026-10-24
- Removed 25 unintended uppercase `T` overrides and restored original uppercase spacing, including `TJ`. Preserved lowercase `T` changes.
- Updated OTF and Glyphs source; source recompilation remained untested.

<a id="rounded-bold-2-000-v19"></a>

### Rounded Bold 2.000-v19

- **Recorded:** 2026-10-24
- Added 20 units before `!`; preserved spacing after it and left period/comma/colon/semicolon unchanged.
- Later synchronized the Glyphs source with the numeral, slash, and exclamation changes. Source had not been recompiled in Glyphs.

<a id="rounded-bold-2-000-v18"></a>

### Rounded Bold 2.000-v18

- **Recorded:** 2026-10-24
- Approved shortened slash/backslash geometry: Y−100–900, height 1,000, advance 277. Shortened straight segments and repositioned original rounded terminals without scaling.

<a id="rounded-bold-2-000-v17"></a>

### Rounded Bold 2.000-v17

- **Recorded:** 2026-10-24
- Test: shifted slash/backslash outlines right 35 units and changed advances from 242 to 312. Retained vertical range Y−200–1000, angles and stroke weights.

<a id="rounded-bold-2-000-v16"></a>

### Rounded Bold 2.000-v16

- **Recorded:** 2026-10-24
- Test: increased 7 advance from 520 to 530 and right sidebearing from 20 to 30. Preserved outlines and kerning.

<a id="rounded-bold-2-000-v15"></a>

### Rounded Bold 2.000-v15

- **Recorded:** 2026-10-24
- Test: increased `1` advance from 220 to 230 and right sidebearing from 20 to 30.
- Removed the outgoing +10 overrides on `13`, `16`, and `18`; retained +10 before `1`.

<a id="rounded-bold-2-000-v14"></a>

### Rounded Bold 2.000-v14

- **Recorded:** 2026-10-24
- Set 13, 16 and 18 to +10. Left 10 unchanged.

<a id="rounded-bold-2-000-v13"></a>

### Rounded Bold 2.000-v13

- **Recorded:** 2026-10-24
- **fix(kerning):** Set all ten numeral-to-1 pairs (01 through 91) to +10. Left outgoing 1 pairs unchanged.

<a id="rounded-bold-2-000-v12"></a>

### Rounded Bold 2.000-v12

- **Recorded:** 2026-10-24
- **fix(metrics):** Changed `o` advance from 623 to 620; right sidebearing from 23 to 20.

<a id="rounded-bold-2-000-v11"></a>

### Rounded Bold 2.000-v11

- **Recorded:** 2026-10-24
- Standardized `o` exterior from 603 × 603 to 600 × 600, retaining its 200-unit opening.
- Lowered `i` dot top from Y851 to Y850, matching `j`.

<a id="rounded-bold-2-000-v10"></a>

### Rounded Bold 2.000-v10

- **Recorded:** 2026-10-24
- **fix(glyphs):** Lowered `m`/`n` upper contours and shoulder junctions from Y611 to Y600. Preserved widths and lower terminals.

<a id="rounded-bold-2-000-v09"></a>

### Rounded Bold 2.000-v09

- **Recorded:** 2026-10-24
- Opened `Tb`, `Tj`, `Tk`, `Tl`, and `Tt` toward the `Th` reference.
- Tightened `Tm`, `Tn`, `Tp`, `Tr`, `Tv`, `Tx`, and `Tz` toward `To`.
- Retained the 175-unit `T` crossbar. OTF updated; Glyphs synchronization was still pending.

<a id="rounded-bold-2-000-v08"></a>

### Rounded Bold 2.000-v08

- **Recorded:** 2026-10-24
- Preview only: retained `T` crossbar Y625–800; proposed `Tj`/`Tl` −75, `Tu`/`Tw`/`Ty` −165 and `Tv` −45. `Tf` and unrelated pairs unchanged. No linked OTF delivery was found; the next OTF was v09.

<a id="rounded-bold-2-000-v07"></a>

### Rounded Bold 2.000-v07

- **Recorded:** 2026-10-24
- Test: set `T` crossbar to Y625–800, 175 units thick. Retained previous kerning; `LT`/`LM` corrections were not part of this test.

<a id="rounded-bold-2-000-v06"></a>

### Rounded Bold 2.000-v06

- **Recorded:** 2026-10-24
- **fix(kerning):** Restored original `T` construction, then reduced crossbar thickness to 190; retained 600-unit width and existing kerning.

<a id="rounded-bold-2-000-v05"></a>

### Rounded Bold 2.000-v05

- **Recorded:** 2026-10-24
- **fix(kerning):** Changed `T` crossbar thickness to 180, spanning Y620–800; retained 600-unit width and existing kerning.

<a id="rounded-bold-2-000-v04"></a>

### Rounded Bold 2.000-v04

- **Recorded:** 2026-10-24
- **fix(kerning):** Restored `T` crossbar width to 600; reduced its thickness from 200 to 150 by raising the lower edge to Y650. Retained v03 kerning.

<a id="rounded-bold-2-000-v03"></a>

### Rounded Bold 2.000-v03

- **Recorded:** 2026-10-24
- Tightened 49 T-to-uppercase/lowercase combinations. Preserved `Th`, `Ti` and the existing `TJ` value. Retained v02 `T` geometry.

<a id="rounded-bold-2-000-v02"></a>

### Rounded Bold 2.000-v02

- **Recorded:** 2026-10-24
- **fix(glyphs):** Shortened `T` crossbar by 40 units on each side.
- Reduced the previously proposed corrections for `AW`, `LT`, `LV`, `LY`, `JO`, `YP`, `ll`, `yp`, `si`, `ts`, `le`, `de`, and `ig` by approximately half. `T` geometry remained under review.

<a id="milestone-2026-10-24-project-kickoff-19-28-20-13"></a>

## 2026-10-24 — Project kickoff (19:28–20:13)

- Project: improve and standardize the Jimijon display-font family while preserving its tight display spacing and the distinct Sharp, Sanded and Rounded designs.
- Owner reported supplying OTF and Glyphs sources, then existing AFM and metrics files. Selected Rounded Bold first.
- Initial inspection reported 1,000 UPM, 113 glyphs and 177 GPOS records (168 nonzero).
- Initial correction list: tighten `Te`/`To`/`Tr`/`Tu`/`Ty`/`ts`; loosen `AW`/`LT`/`LV`/`LY`/`JO`/`YP`/`ll`/`yp`/`si`; review right spacing of `1`/`7`.
- Decision at 20:05: preserve default letter and word spacing; correct collisions, inconsistent pairs and gaps rather than globally opening the display face.
- Approved pair audit and uppercase/lowercase contact sheets before font changes.

<a id="history-qualifications"></a>

## Gaps and numbering qualifications

- Sharp Bold 2.002-v45/v46: entries reconstructed from supplied font binary comparisons, not from their missing development conversations. Dates (November 4 and 5) are inferred from v44 (November 3) and v47 (November 6); exact times and design rationale are unverified.
- Rounded Bold 2.001-v06: explicitly reported generated, but no linked OTF delivery found in its completion message. Included as a documented revision with that limitation.
- Rounded Bold 2.000-v08 is a specimen/preview record, not a linked OTF. It is included because its numbered changes are explicitly described.
- Sharp Bold 2.002-v09/v10 overlap: v10 was first used for Ï/ï spacing, followed by more v09 development and then a later v10 accented-kerning build. Both same-number histories are consolidated, but binary ancestry is not independently established.
- Sharp Bold 2.002-v12/v13 shortened-capital branch was bypassed when v14 was built from v11. Do not assume every higher revision contains every earlier experiment.
- Three companion v08 labels are aliases, not additional revisions: Sharp Bold Oblique → v04, Sanded Bold → v03, Sanded Bold Oblique → v04 (all release 2.002).
- Historical download links are not reproduced as working downloads. The export preserves messages and some assets; a linked historical filename does not prove its binary is present.
- v44 audit discrepancy: the plan reports 275 nonconflicting ligature changes; completion reports 268 additions plus eight revisions (276). These remain reported figures, not independently reconciled counts.
- Rounded Bold 2.002-v0704: the separately supplied production checklist v05 supplements the approved plan and later v0705 audit with a reported verification record and SHA-256. The original completion message and binary remain unavailable.
- Rounded Bold v0720 / Oblique v08: two historical entries recovered from the approved edit list in INFODUMP; the next revisions identify them as sources. The list is not proof of implementation or delivery; the initial J quote direction is uncertain.
- Rounded Bold Oblique temporary labels: the rebuild from upright v0717 belongs to Oblique v05, and the later temporary v0718 Oblique build belongs to v06. The temporary labels are aliases, not additional style revisions.
- **Historical revision count (before November 26 additions):** The 182 version entries in the earlier record (before the two recovered v0720/v08 entries were inserted) comprise 47 under 2.000, 36 under 2.001, and 99 under 2.002. The count includes experimental and preview entries, reported-but-unlinked builds, the inspection-only Sharp Bold Oblique 2.002-v05, and the partially recovered Rounded Bold 2.002-v0704 record; it excludes the three temporary companion v08 aliases and the temporary Rounded Oblique v0717/v0718 labels. It does not assert that all 182 entries correspond to independently verified OTF binaries. The November 26 section adds 18 style-specific build records; the intervening source-version history remains undocumented. The two recovered 2.002 entries bring that earlier 182-entry subtotal to 184 (101 under 2.002), without changing the later November 26–28 counts.
- **November 26–28 additions:** 27 style-specific records added (six pre-optimization Sharp/Sanded/Rounded revisions, 13 Stubbed Bold revisions, six Sharp/Sanded/Rounded optimization revisions and two Stubbed Bold Oblique revisions). Dates are grouped where exact deliveries are unavailable. Reported intermediate builds and directly inspected final binaries are distinguished above. Earlier undocumented revision ranges remain gaps.
- **November 28 repair additions:** Eight style-specific production records added from the owner's successful local build log. Output binaries not independently inspected; reported SHA-256 values retained above.
- **November 28 A and Æ revisions:** Four additional style-specific upright production records added from the owner's successful local build logs. Sanded Bold Oblique 2.023 was subsequently confirmed and recorded on November 29. Rounded Bold Oblique 2.023 was subsequently confirmed present in the owner's December 7 directory listing; its original generation log remains unavailable.
- **November 29 additions:** Ten development records covering eleven font revisions: eight Stubbed Bold revisions (2.015–2.022), two Stubbed Bold Oblique revisions (2.004–2.005) and Sanded Bold Oblique 2.023. Stubbed Bold 2.018 and 2.019 share a combined entry. Missing intermediate validation results and checksums remain undocumented.
- **November 30–December 1 additions:** Two style-specific font revisions added: Stubbed Bold 2.023 and Stubbed Bold Oblique 2.006. Both supplied binaries were inspected. The previous estimated count of 801 kerning pairs for Stubbed Bold 2.022 and Oblique 2.005 was corrected to 809. Seven accepted development versions of `kerning_test_compact.py` were documented separately from font revisions. Discarded prototypes are excluded.
- **December 7 additions:** Three previously unrecorded source revisions are documented from the owner's directory listing and dry-run log. Eight metadata-standardization revisions were approved and validated in dry run. The December 9 directory listing and subsequent Sharp build records establish the output revisions as described above; production checksums and independent binary validation remain outstanding.
- **December 9 additions:** Two Sharp upright revisions (2.090 and 2.091), the Core expansion utilities and the reported baseline/audit results are documented. Current companion filenames are confirmed by the owner; new binary checksums and independent output inspection are unavailable. The kerning and layout work remains open.
- **December 11–12 additions:** Three Stubbed upright, three companion upright and four Oblique production revisions recorded. Superseded same-version Sharp and Rounded builds are consolidated. Final supplied binaries, embedded pair counts, checksums and Oblique layout-table equivalence were independently verified for this documentation update. Reported geometric audits are retained as reported results. Intermediate expansion histories between the December 9 inventory and the December 11 source revisions remain incomplete.
- **December 12–15 additions:** Documented family-wide Latin Core layout completion, functional glyph expansion, contour normalization, TrueType production, Fontspector validation, native OTF alignment corrections, licensing standardization and final public distribution inventory. The final 16-font release is supported by owner-reported successful local production validation. Earlier outstanding-work lists describe historical development stages and are superseded by the December 15 public distribution status. Individual intermediate revisions are consolidated where their complete production records are unavailable.
