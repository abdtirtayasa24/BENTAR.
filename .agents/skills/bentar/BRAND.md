# BENTAR. — Canonical brand contract

| Identity | Canonical value |
|---|---|
| Brand | **BENTAR.** |
| Author | **abdtirtayasa24** |
| Tagline | **Emang sesederhana itu?** |
| Symbol | **B.** |
| Primary | Lime `#C8F560` on ink `#111418` |
| Alternatives | Paper `#F3F0E7` and ink `#111418` |

## Logo

The `B.` monogram is bold, geometric and neo-brutalist: flat fills, chamfered bowls, squared counters and a square period on the baseline. The wordmark shares that construction; the terminal period is part of the artwork. Use the outlined SVG master, or its transparent 4× RGBA PNG export where SVG is unsupported. Backgrounds in the table are placement guidance, not baked into the assets.

| Asset stem (`assets/brand/`, `.svg` and `.png`) | Use |
|---|---|
| `monogram-primary` | Lime on ink; default compact mark |
| `monogram-inverted` | Ink on lime or paper |
| `monogram-monochrome` | Paper on ink; light one-color mark (use the inverted mark for dark one-color use) |
| `wordmark` | Full lime `BENTAR.` on ink, for titles or end cards |

Keep at least the width of the square period clear around the artwork, preserve the aspect ratio, and never retype, recolor, rotate, add an underline, or distort the mark. Do not use character art as part of the logo. The optional scene logo reveal is not a substitute for attribution.

## Mandatory video attribution

Burn **`BENTAR. by abdtirtayasa24`** into every generated video, whether voiced or silent. It is not a subtitle, a platform watermark, a logo-only lockup, or end-card-only copy. `BENTAR.` is lime, `by abdtirtayasa24` is paper, and the opaque, square-corner badge is ink. Use local Space Grotesk, 32 px, weight 600; no fallback for the credit. `assets/fonts/` includes the Latin WOFF2 and its SIL Open Font License. Inspect the badge at phone size.

- On 1080×1920, anchor the badge to the top-right of the BENTAR. safe rectangle: `top: 160px; right: 160px` (top-right at x=920, y=160). The 52 px badge occupies y=160–212; leave 24 px clearance around it. There is no separate lower credit band. Keep captions and other essential content clear of the target platform's UI and review the badge on the target app, where top overlays may differ. Other formats need explicit top and right safe-area offsets and visual review; do not crop the portrait export to fit.
- Mount the clip once as a direct child of the root composition, outside scene, camera, caption, transition and end-card layers. The clip starts at 0 and lasts exactly as long as the root. It paints above all of those layers. It never moves, fades, masks, recolors, or disappears, including on black, holds or credits. Never include it in a root-wide visual effect; scope effects to scene content instead.
- Apply the [mounting and QA workflow](references/MOTION.md#mount-the-permanent-credit). A source check is required before render, and the actual encoded export must pass the frame review before delivery. No attribution exceptions.
