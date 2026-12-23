# Logo research and tools (23 Dec 2026)

## What makes a minimal mark work
- One idea, one shape: if it needs glow, gradients or a pile of details to look good, the idea isn't strong yet.
- Test it small (16-32 px, Discord avatar, favicon) and in one flat colour before anything else.
- Built from real letterforms, not effects; the custom part is ONE deliberate detail (here: the spark as the dot of the i).
- Spacing decides whether symbol and word read as one mark (Gestalt proximity).
- Minimal usually means sans serif; a serif/blackletter works when the name and the brand's character call for it (ours does: night, street, gothic).

Sources: Adobe, minimalist logo design (adobe.com/creativecloud/design/discover/minimalist-logo-design);
Adobe Express, logo design principles (adobe.com/express/learn/blog/logo-design-principles);
Piktochart, designing minimalist logos (piktochart.com/blog/designing-minimalist-logos);
Inkbot Design, logo design and symbolism (inkbotdesign.com); DesignRush, minimalist logo trends (designrush.com).

## Repos and tools
- fontTools (github.com/fonttools/fonttools): real glyph outlines as paths; what brand/make_marks.py uses.
- opentype.js (github.com/opentypejs/opentype.js): the same in JS, text to path in the browser.
- SVGO (github.com/svg/svgo): optimises the final SVGs.
- potrace / vtracer (github.com/visioncortex/vtracer): turn a hand sketch or scan into clean vectors.
- FontForge (github.com/fontforge/fontforge): edit a letter by hand when a glyph needs a custom cut.
- LogoLoom (github.com/mcpware/logoloom): an MCP server that drives opentype.js + SVGO + sharp for Claude-made logos.

## Fonts (all SIL Open Font License, in brand/fonts)
UnifrakturCook Bold, UnifrakturMaguntia, Pirata One, Grenze Gotisch (google/fonts, ofl/).
