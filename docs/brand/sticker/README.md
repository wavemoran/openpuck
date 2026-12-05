# OpenPuck bottom sticker

<p align="center"><img src="openpuck-sticker-preview.png" width="320" alt="OpenPuck sticker on the bottom of a Life Puck"></p>

A 42 mm die-cut sticker for the bottom of the Life Puck. It covers the
factory-etched legend, with a U-shaped notch that wraps around the power
button. The artwork is the Split Duel mark with the seam inside the ring,
OPENPUCK under it, and openpuck.win along the bottom edge.

## Files

| File | Use |
|---|---|
| `openpuck-sticker-print.svg` | Artwork and cut line on separate layers (`Artwork`, `CutContour`). Send this to the printer. |
| `openpuck-sticker-print.pdf` | The same file as a vector PDF, 47 × 47 mm |
| `openpuck-sticker-artwork.svg` | Artwork alone, with bleed |
| `openpuck-sticker-cutline.svg` | Cut line alone |
| `openpuck-sticker-preview.png` | How it looks on the puck |

All text is converted to outlines, so no fonts are needed. Regenerate
everything with:

```sh
python tools/gen_sticker.py docs/brand/sticker fonts/AtkinsonHyperlegibleNext-Bold.ttf
```

## Spec

| | |
|---|---|
| Finished size | 42 mm (1.65 in) circle, centred on the 43.91 mm puck, about 1 mm of puck showing all round |
| Notch | 6.87 mm wide U, from the rim to 0.75 mm around the 5.37 mm button cutout; 0.8 mm rounded corners at the rim |
| Bleed | 2.5 mm (0.1 in) past the cut line, so the artboard is 47 mm |
| Cut line | 100% magenta (`#FF00FF`) hairline on its own layer |
| Safe area | All artwork at least 2 mm inside the cut line |
| Colours | Field `#0F0F17`, Bone `#ECEBF5`, Violet `#A08CFF`, Amber `#FFB547` (RGB; the printer converts) |

## Ordering

Order it as a **Custom Shape** die-cut sticker at **1.65 × 1.65 in**, with a
**satin** (matte) laminate to match the puck's finish and hide scuffs.
Upload the print SVG or PDF and add a note: *"Cut along the magenta
CutContour layer; the notch at the top is part of the cut, not an inside
hole."*

- **Jetpack Stickers:** custom die cut, satin or gloss laminate; asks for
  2.5 mm bleed and a 100% magenta cut line on its own layer.
- **StickerGiant:** die-cut minimum is 1 × 1 in and 50 stickers.

Check the proof's notch against the button before approving. Measurements
were taken by hand, so a single test order is worth it.
