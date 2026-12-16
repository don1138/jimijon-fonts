# Jimijon

Jimijon is a geometric display typeface by Don Schnitzius. Its heavy strokes, compact spacing and distinctive letterforms are designed for logos, headlines, posters and signage.

![Jimijon upright specimens](specimens/specimen.png)

![Jimijon oblique specimens](specimens/specimen-oblique.png)

## Fonts

Jimijon comes in four variants, each with an upright and a 10° oblique style.

| Variant | Corner treatment |
| --- | --- |
| Sharp | Original sharp geometric construction |
| Sanded | Rounded inner corners and counters |
| Stubbed | Sanded with 25-unit-radius outer corners |
| Rounded | Sanded with 50-unit-radius outer corners |

The fonts are free to download and use, including in commercial projects.

- [OpenType (OTF)](fonts/otf/): Bold and Bold Oblique.
- [TrueType (TTF)](fonts/ttf/): Regular and Italic, distributed under the Jimijon One family names.
- [Specimens](specimens/): Type samples and character charts for all eight styles.

Each font contains 368 glyphs, with Latin-script support for English and a range of European languages. OpenType features include kerning, six ligatures (`ff`, `fi`, `fl`, `ffi`, `ffl` and `st`), superscript and subscript numerals, localized forms and combining-mark positioning.

## History

## History

Jimijon Logofont originated in 2000 as an animated wordmark for jimijon.com, a Flash-based website showcasing an early generation of online video creators. The lettering lent itself to a complete alphabet, but removing the original 10° slant left the dots and counters angled in the opposite direction. The effect was visually distinctive and became a defining feature of the first Jimijon fonts in 2001.

![The original jimijon.com homepage, 2000](specimens/jimijon-homepage.png)

Jimijon underwent numerous revisions over the next two decades, including an experiment with five weights in 2013, ranging from Light to Black. By 2022, the design had evolved into three variants distinguished by their corner geometry: Sharp, Sanded and Rounded.

The addition of Stubbed in 2026 brought the family to four variants. A comprehensive refinement of the letterforms, kerning, character coverage and OpenType features culminated in the first open-source release of Jimijon Logofont.

## Design

The four variants share a geometric construction system. Distinctive corner treatments give each variant its own character while maintaining consistent proportions across the family.

| Design specification | Value |
| --- | ---: |
| Units per em | 1,000 |
| Cap height | 800 |
| X-height | 600 |
| Nominal stroke width | 200 |
| Principal construction grid | 50 units |
| Standard upright left sidebearing | 0 |
| Standard upright right sidebearing | 50 |
| Word space | 200 |
| Oblique angle | 10° |

Technical references:

- [Design specifications](sources/design-specifications.md)
- [Kerning measurement and specimen protocol](sources/kerning-protocol.md)
- [Kerning inheritance rules](sources/kerning-inheritance.md)

## Building

The repository includes Python utilities for glyph import, kerning, oblique generation, outline validation, optimization and TrueType conversion. The native OTFs serve as the production baseline.

From the repository root, set up Python 3.10 or newer:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

See the [production tools documentation](tools/README.md) for commands, dependencies, source data and historical release operations.

The repository supports font maintenance and conversion, but does not contain all original editable artwork or historical intermediate files. A complete, reproducible build of the published fonts has not been established.

## Changelog

**December 15, 2026:** Initial public release preparation. Expanded Latin character coverage, refined kerning, improved OpenType features and outline geometry, and generated hinted TrueType fonts (version 2.101).

See [CHANGELOG.md](CHANGELOG.md) for the full development history.

## License & Credits

Designed by Don Schnitzius / Design for New Media.

Copyright 2001-2026 The Jimijon Project Authors.

The Jimijon fonts are licensed under the [SIL Open Font License, Version 1.1](OFL.txt), with Jimijon as the Reserved Font Name.

The project-specific Python tools are licensed under the [MIT License](tools/LICENSE.txt). Third-party code retains its original license; see the [FontTools license notice](tools/LICENSE-fonttools.txt).
