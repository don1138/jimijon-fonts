# Jimijon — Design Specifications

Jimijon is a geometric display typeface by Don Schnitzius / Design for New Media. Its construction preserves heavy strokes, compact spacing and distinctive corner treatments across four related designs. These specifications define the enduring design and engineering standards; revision-specific changes and validation results are recorded in the [changelog](../CHANGELOG.md).

## Family

| Design | Defining treatment |
| --- | --- |
| Sharp | Original sharp geometric construction |
| Sanded | Selected rounded inner corners and counters |
| Stubbed | Sanded-derived geometry with 25-unit-radius rounding of eligible convex exterior corners |
| Rounded | Rounded interior and exterior treatments, with 50-unit-radius small corners |

Preserve the larger established construction curves and intentional design-specific exceptions. Do not mechanically transfer outlines or numerical kerning values between variants.

## Geometry and metrics

All dimensions are expressed in font units unless otherwise specified.

| Property | Standard |
| --- | ---: |
| Units per em | 1,000 |
| Baseline | 0 |
| Cap height | 800 |
| X-height | 600 |
| Nominal main stroke | 200 |
| Principal construction grid | 50 |
| Standard upright left sidebearing | 0 |
| Standard upright right sidebearing | 50 |
| Typical 600-unit outline advance | 650 |
| Word space | 200 |
| Nonbreaking space | 200 |
| Combined upright diaeresis outline width | 316 |
| Enclosing punctuation lower extent | −100 |
| Enclosing punctuation upper extent | 900 |
| Oblique shear | 10° |
| Typographic and hhea ascender | 1,000 |
| Typographic and hhea descender | −300 |
| Typographic and hhea line gap | 50 |
| Nominal baseline-to-baseline distance | 1,350 |

These are construction defaults, not universal constraints on individual outlines. Retain approved stroke-width exceptions, overhangs and optical spacing. Advance width includes sidebearings; intentional accent overhangs need not increase the underlying advance.

For the native OTFs, the established Windows ascent/descent values are 1,000/300 for Rounded and 1,000/500 for the other designs. `USE_TYPO_METRICS` is enabled. Preserve approved format-specific vertical metrics and check multiline layout and clipping when changing them.

### Spacing glyphs

| Unicode | Space | Advance |
| --- | --- | ---: |
| U+0020 / U+00A0 | Word / nonbreaking space | 200 |
| U+2002 | En space | 500 |
| U+2003 | Em space | 1,000 |
| U+2004 | Three-per-em space | 333 |
| U+2005 | Four-per-em space | 250 |
| U+2006 | Six-per-em space | 167 |
| U+2007 | Figure space | Approved digit-matching advance |
| U+2008 | Punctuation space | Approved punctuation-matching advance |
| U+2009 | Thin space | 200 |
| U+200A | Hair space | 75 |
| U+202F | Narrow nonbreaking space | 167 |

These are absolute advances. Do not add sidebearings or kerning to outline-less spaces. Keep horizontal metrics and CFF widths synchronized.

## Outline construction

Work from the approved upright design and preserve its intended proportions. Prefer clean integer construction coordinates where intended, but retain legitimate fractional Bézier control points and transformed coordinates. Do not round coordinates indiscriminately or simplify outlines solely to reduce node counts.

When transferring a correction between designs, compare contours, bounds, advances and sidebearings. Determine whether the correction is already present, directly transferable, requires adaptation or represents an intentional difference.

### Small-radius corners

For an ordinary tangent 90° circular corner, approximate the quarter-circle with one cubic Bézier segment. Each control handle is tangent to the adjacent edge and has length:

`r × (4/3) × tan(π/8) ≈ r × 0.55228475`

| Radius | Control-handle length |
| ---: | ---: |
| 25 | 13.807 |
| 50 | 27.614 |

This is a cubic approximation of a circular arc, not an exact circle. Apply only to approved circular corner treatments. Preserve larger construction curves and existing interior treatment unless explicitly redrawn.

### Diacritics

- Construct accented glyphs from the correct design's base letterform and approved mark artwork. Reposition marks without scaling unless the design explicitly requires it.
- Above-letter marks normally begin 20 units above the cap height or x-height; typical mark extents are Y820–970 and Y620–770, respectively.
- The upright diaeresis has a combined outline width of 316 units, with 150-unit dots and 16 units of clearance between them.
- Preserve approved special positioning, below-letter marks, integrated cedillas and complete outlines for specially drawn accented i forms. Do not replace these with generic mark constructions.
- Distinguish the construction of precomposed glyphs from OpenType combining-mark positioning and kerning inheritance. Preserve all three.

### Superior and inferior numerals

Use the corresponding upright digit at 50% scale. Apply the following vertical transformations:

- Superior: `Y′ = 0.5Y + 450`.
- Inferior: `Y′ = 0.5Y − 50`.

Preserve the descender of `7`. Retain approved small-numeral advances rather than mechanically halving the full-size advance. The nominal right sidebearing remains 50 units.

### Enclosing punctuation

Parentheses, brackets and braces share the Y−100 to Y900 range and nominal 200-unit stroke. Retain matching left/right designs and each variant's approved corner treatment.

- Sharp and Sanded parentheses use continuous curves with flat terminals; Rounded uses rounded terminal corners. Use approved Stubbed artwork for its corresponding treatment.
- Brackets use a vertical stem and horizontal terminals. The original Sharp lower interior terminal is at Y100, giving a 200-unit lower terminal.
- Braces use a rectangular outward waist projection, rounded outer transitions and opposing inner curves meeting at a central point.

Use `(Hgj)`, `[Hgj]` and `{Hgj}` as basic proofs. Inspect extents, opening and closing spacing, and Oblique overhangs. Preserve current approved advances and kerning.

### Oblique construction

Generate Obliques from the corresponding approved upright with a baseline-anchored 10° rightward shear:

`X′ = X + Y × tan(10°)`

`Y′ = Y`

Retain horizontal advances and vertical coordinates. Recalculate bounds and geometric sidebearings, transform positioning anchors and preserve OpenType substitutions, kerning and ligature caret definitions. Do not reuse incompatible upright hint instructions. Review slanted spacing and collisions separately; identical kerning tables do not establish optical equivalence.

## Character coverage and OpenType features

The initial public distribution contains 368 glyphs per font. GF Latin Core was adopted as the minimum inventory target, with additional existing characters retained. Preserve Unicode mappings, including approved aliases and unencoded layout glyphs.

| Feature | Function |
| --- | --- |
| `kern` | Horizontal pair positioning |
| `liga` | Six ligatures: ff, fi, fl, ffi, ffl, st |
| `sups` | Superscript numerals |
| `subs` | Subscript numerals |
| `ccmp` | Glyph composition and decomposition |
| `locl` | Localized glyph forms |
| `mark` | Combining-mark positioning |
| `mkmk` | Mark-to-mark positioning |

Preserve the GDEF caret positions for the six ligatures. Stubbed's `st` ligature has a 40-unit internal gap. Retain the functional mapped `st` (U+FB06), not the obsolete orphan `s_t` glyph. Preserve the unencoded dotless iogonek alternate used for combining-mark composition.

The dotted circle (U+25CC) consists of eight 40-unit-diameter dots on a 300-unit-diameter centerline circle centered at Y300. The outer diameter is 340 units and its advance is 390 units. Retain its combining-mark anchors. Preserve invisible line and paragraph separators (U+2028 and U+2029).

## Kerning and optical review

Follow the [kerning protocol](kerning-protocol.md) for measurement, specimen preparation, optical review and validation. Consult the [kerning inheritance reference](kerning-inheritance.md) for directional classes and exceptions, and use the approved [directional inheritance map](kerning_inheritance.csv) for production. The canonical pair repertoire established during Stubbed development is a coverage reference, not a requirement to share numerical values or identical pair counts across designs.

- Measure nominal 50-unit geometric clearance by expanding each glyph outline by 25 units. Use nonzero winding, including detached contours and nested counters.
- The full specimen uses 73 bidirectional reference characters. The compact specimen uses 82 directional test positions. Both follow the same measurement and review principles.
- Priority targets: `F f J L S s T t V v 2 4 5 6 7 9 ? . “ ”`.
- Treat geometric measurements as references, not mandatory adjustments. Prioritize principal facing surfaces and natural base-letter spacing. Avoid contact and overlap, preserving explicitly approved exceptions. Do not force a universal 50-unit gap around diacritics.
- Normally omit new adjustments below 10 units in magnitude unless needed to prevent collisions or explicitly approved.
- Expand directional class, accent, ligature and punctuation inheritance only where applicable. Explicit pair values, including zero, take precedence. Resolve conflicting inherited values before building. Use corresponding single- and double-quotation inheritance subject to approved optical exceptions.
- Preserve valid existing optical values and necessary legacy pairs. Store only necessary nonzero adjustments; zero is a removal instruction.
- Keep measured and proposed values separate from approved changes. Exhaustive collision detection and selective optical review are distinct operations.

Inspect outlines in multiple words and combinations. Do not change a sound glyph solely to accommodate one awkward pair. For verified internal-only outline changes, preserve kerning when external spacing geometry and advances remain unchanged and the existing values are approved.

## Naming and distribution standards

| Design | Native OTF family | TrueType family |
| --- | --- | --- |
| Sharp | Jimijon | Jimijon One |
| Sanded | Jimijon Sanded | Jimijon Sanded One |
| Stubbed | Jimijon Stubbed | Jimijon Stubbed One |
| Rounded | Jimijon Rounded | Jimijon Rounded One |

| Property | Standard |
| --- | --- |
| Designer | Don Schnitzius |
| Manufacturer | Design for New Media |
| Vendor ID | D4NM |
| Copyright | Copyright 2001-2026 The Jimijon Project Authors |
| License | SIL Open Font License 1.1 |
| Reserved Font Name | Jimijon |
| Embedding permissions | Unrestricted |
| OTF styles / weight class | Bold, Bold Oblique / 700 |
| TTF styles / weight class | Regular, Italic / 400 |
| Slanted italic angle | −10° (`post`; also CFF for OTF) |

TrueType classification represents four single-weight families; it does not change the visual weight of the design. See [OFL.txt](../OFL.txt) for the complete license and copyright declaration.

Native OTF revisions use independent style-specific version sequences and `Family-Style-major.xxx.otf` filenames. TrueType release versions are synchronized across the eight fonts and stored internally; filenames omit the version. Keep version metadata consistent within each font.

## Source integrity and validation

Approved editable artwork defines the intended design. The approved native CFF OTF establishes the implemented outlines, metrics and layout baseline. Confirm SVG coordinate mappings and resolve nested transforms before importing; never assume all artboards share the same origin or scale.

Preserve native cubic outlines as the design baseline. TrueType conversion uses quadratic outlines and requires its own geometry and hinting checks. Lossless CFF optimization must preserve decoded geometry, contour topology, widths, layout tables and rendering. Do not modify approved geometry merely to eliminate analyzer warnings.

Validate saved outputs against the exact source and intended changes: outlines, advances, bounds, Unicode mappings, metadata, OpenType substitutions and positioning, and unrelated data. Check actual text shaping and rendering, not just table presence. For lossless CFF optimization, compare FreeType rendering and horizontal metrics at 12, 24, 48 and 96 pixels with and without hinting.

Document intentional changes and unresolved exceptions in the changelog. Structural validation, geometric collision checks, optical approval and application compatibility testing establish different properties; none substitutes for the others.
