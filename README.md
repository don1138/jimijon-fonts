# Jimijon Logofont

Jimijon is a geometric display typeface by Don Schnitzius. Its heavy strokes, compact spacing and distinctive letterforms are designed for logos, headlines, posters and signage.

![Jimijon upright specimens](documentation/specimen.png)

![Jimijon oblique specimens](documentation/specimen-oblique.png)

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
- [Specimens](documentation/): Type samples and character charts for all eight styles.

### Language Support

Each font contains 371 glyphs and covers the [GF Latin Core](https://github.com/googlefonts/glyphsets/blob/main/GLYPHSETS.md#gf-latin-core) character set, supporting 26 languages:

Albanian, Catalan, Croatian, Czech, Danish, Dutch, English, Finnish, French, German, Hungarian, Icelandic, Italian, Latvian, Lithuanian, Maltese, Norwegian Bokmål, Polish, Portuguese, Romanian, Serbian (Latin), Slovak, Spanish, Swedish, Turkish and Welsh.

Version 2.102 added E with dot below (Ẹ and ẹ) and the combining dot below, completing canonical Unicode normalization for all supported characters.

### OpenType Features

Optical kerning, six ligatures (`ff`, `fi`, `fl`, `ffi`, `ffl` and `st`), superscript and subscript numerals, localized letterforms, combining-mark positioning and ligature caret positioning.

## History

Jimijon Logofont originated in 2000 as an animated wordmark for jimijon.com, a Flash-based website showcasing an early generation of online video creators.

![The original jimijon.com homepage, 2000](documentation/jimijon-homepage.png)

The letterforms were simple but interesting, and I thought they would make a good font. Since the original lettering was skewed upward by 10°, Jimijon began life as an oblique. Skewing the letterforms back to upright gave the dots a 10° slant to the left. A bit wonky, kinda late ’90s rave-y, but I liked the look, so I kept it.

I released the first Bold and Bold Oblique versions in 2001 as an open-source font with only lowercase letters and numerals. Over the next two decades Jimijon underwent numerous revisions, especially whenever a new font editing program came out. One of the more interesting experiments was in 2013, when I expanded the font to five weights, ranging from Light to Black. Black was especially sexy, so I may revive it… someday.

Other highlights: For the 10th anniversary in 2011, I released a WOFF version, and in 2016, I added uppercase characters. By 2022, the design had evolved into three variants distinguished by their corner geometry: Sharp, Sanded and Rounded.

In 2026, I introduced Stubbed, the fourth variant in the family, and began preparing Jimijon for release on GitHub and submission to Google Fonts.

I spent the better part of two months measuring, inspecting, collision-testing and refining thousands of kerning pairs across all four variants. Of the 135,424 possible glyph pairings per font at that stage, I settled on roughly 2,400 to 4,100, depending on the variant. If you spot a pair that could use some attention, let me know.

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

Install the external `ttfautohint` executable (on macOS, `brew install freetype ttfautohint`) and make sure it is on your PATH.

Build all eight hinted TrueType fonts from the native OTFs:

```sh
bash sources/build.sh
```

The generated fonts are written to `build/fonts/ttf/`. The published fonts remain unchanged. Remove the generated `build/fonts/ttf/` directory before running the build again. The script defaults to TrueType version 2.104 and accepts optional `--masters`, `--output-dir` and `--version` arguments.

The eight UFO packages in `sources/` are validated editable interchange copies of the current native OTFs. The build uses the OTFs, not the UFOs. All eight v2.104 TrueType fonts were successfully rebuilt from the repository, with identical font data apart from modification timestamps and checksums.

See the [production tools documentation](tools/README.md) for other commands, dependencies, source data and historical release operations.

## Changelog

**December 27, 2026:** Version 2.104. Harmonized period kerning and inherited pairs across all eight styles. Corrected the Stubbed missing glyph in both styles. All eight hinted TrueType fonts passed the Google Fonts profile and reproduced from the native masters apart from timestamps and checksum adjustments.

**December 26, 2026:** Version 2.103. Corrected selected S, accented s, accented z and dollar-sign outlines. Preserved advance widths and kerning. Updated all eight native OTFs, hinted TTFs and validated UFO sources. All four TrueType families passed Fontspector with zero failures.

**December 19, 2026:** Version 2.102. Added three glyphs to resolve Unicode normalization issues, extended mark positioning and inherited kerning, and rebuilt the eight hinted TrueType fonts. All 16 fonts passed the normalization audit, and all four TrueType families passed Fontspector with zero failures.

**December 15, 2026:** Initial public release preparation. Expanded Latin character coverage, refined kerning, improved OpenType features and outline geometry, and generated hinted TrueType fonts (version 2.101).

See [CHANGELOG.md](CHANGELOG.md) for the full development history.

## License & Credits

Designed by Don Schnitzius / Design for New Media.

Copyright 2001-2026 The Jimijon Project Authors.

The Jimijon fonts are licensed under the [SIL Open Font License, Version 1.1](OFL.txt), with Jimijon as the Reserved Font Name.

The project-specific Python tools are licensed under the [MIT License](tools/LICENSE.txt). Third-party code retains its original license; see the [FontTools license notice](tools/LICENSE-fonttools.txt).

<br><br>

<p align="center">
  <img alt="GitHub latest commit" src="https://img.shields.io/github/last-commit/don1138/jimijon-fonts">
  <img alt="GitHub repo size" src="https://img.shields.io/github/repo-size/don1138/jimijon-fonts">
  <img alt="GitHub all releases" src="https://img.shields.io/github/downloads/don1138/jimijon-fonts/total.svg">
</p>
