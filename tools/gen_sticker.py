"""Generate the OpenPuck bottom sticker print files in docs/brand/sticker/.

Usage: python tools/gen_sticker.py docs/brand/sticker fonts/AtkinsonHyperlegibleNext-Bold.ttf
Needs fontTools. The PDF and PNG preview are written too when rsvg-convert
is on the PATH; otherwise convert the SVG yourself.

Design "A2": a 42 mm disc with a U-shaped notch around the power button,
the Split Duel mark (seam held inside the ring), OPENPUCK under it and
openpuck.win set along the bottom edge. All text is converted to outlines.

Units are millimetres, origin at the centre of the puck, power button up.
Measurements of the Life Puck bottom: 43.91 mm across; power button
cutout 5.37 mm, its edge 2.97 mm in from the rim.
"""
import math, os, shutil, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

OUT = sys.argv[1]
TTF = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# --- Palette (docs/brand/README.md) ---
FIELD = "#0F0F17"
BONE = "#ECEBF5"
VIOLET = "#A08CFF"
AMBER = "#FFB547"
CUT = "#FF00FF"           # cut line: 100% magenta, its own layer

# --- Geometry (mm) ---
PUCK_R = 43.91 / 2
BTN_R = 5.37 / 2
BTN_Y = -(PUCK_R - 2.97 - BTN_R)   # power button centre, -16.30
CLEAR = 0.75                       # clearance around the button cutout
SLOT_R = BTN_R + CLEAR             # half the slot width, 3.435
STICKER_R = 21.0                   # 42 mm sticker, ~1 mm of puck shows around it
FILLET = 0.8                       # rounds the corners where the slot meets the rim
BLEED = 2.5                        # artwork past the cut line (Jetpack: 0.1 in)
CUT_W = 0.176                      # 0.5 pt hairline

# --- Artwork layout (mm) ---
MARK_CY, MARK_S = -2.5, 0.30       # mark centre and scale of the 64-unit grid
WORD_BASE, WORD_SIZE, WORD_TRACK = 9.3, 4.0, 0.25
URL_TEXT, URL_SIZE, URL_TRACK = "openpuck.win", 2.6, 0.3
URL_BASE_R = 16.6 + URL_SIZE * 0.7  # baseline radius; glyph tops face the centre

font = TTFont(TTF)
cmap = font.getBestCmap()
gset = font.getGlyphSet()
UPM = font["head"].unitsPerEm
hmtx = font["hmtx"]


def glyph(ch):
    name = cmap[ord(ch)]
    pen = SVGPathPen(gset)
    gset[name].draw(pen)
    return pen.getCommands(), hmtx[name][0]


def run_width(text, size, track):
    k = size / UPM
    return sum(glyph(c)[1] * k for c in text) + track * (len(text) - 1)


def straight_text(text, x_center, base, size, track, colors):
    """Centred text on a straight baseline. colors: one per character."""
    k = size / UPM
    x = x_center - run_width(text, size, track) / 2
    out = []
    for ch, col in zip(text, colors):
        d, adv = glyph(ch)
        if d:
            out.append(f'<path fill="{col}" transform="translate({x:.4f} {base:.4f}) scale({k:.6f} {-k:.6f})" d="{d}"/>')
        x += adv * k + track
    return "".join(out)


def bottom_arc_text(text, r, size, track, color):
    """Text centred on the bottom of a circle, reading left to right, tops inward."""
    k = size / UPM
    total = run_width(text, size, track)
    s = -total / 2
    out = []
    for ch in text:
        d, adv = glyph(ch)
        w = adv * k
        mid = s + w / 2
        theta = math.pi / 2 - mid / r          # 90 deg = bottom of the circle
        px, py = r * math.cos(theta), r * math.sin(theta)
        rot = math.degrees(theta) - 90
        if d:
            out.append(f'<path fill="{color}" transform="translate({px:.4f} {py:.4f}) rotate({rot:.4f}) '
                       f'translate({-w / 2:.4f} 0) scale({k:.6f} {-k:.6f})" d="{d}"/>')
        s += w + track
    return "".join(out)


def mark(cx, cy, s):
    """Split Duel mark, 'large' stroke row from gen_logo.py, seam inside the ring."""
    t = f'translate({cx - 32 * s:.4f} {cy - 32 * s:.4f}) scale({s})'
    return (f'<g transform="{t}">'
            f'<circle cx="32" cy="32" r="24" fill="none" stroke="{BONE}" stroke-width="3"/>'
            f'<polyline points="21,25 32,17 43,25" fill="none" stroke="{VIOLET}" stroke-width="5" stroke-linejoin="miter" stroke-miterlimit="4"/>'
            f'<polyline points="21,39 32,47 43,39" fill="none" stroke="{VIOLET}" stroke-width="5" stroke-linejoin="miter" stroke-miterlimit="4"/>'
            f'<line x1="12" y1="32" x2="52" y2="32" stroke="{AMBER}" stroke-width="2.5"/>'
            f'</g>')


def cut_path():
    """Outer disc with a U slot from the rim down around the button, rounded corners."""
    R, a, f = STICKER_R, SLOT_R, FILLET
    cx = a + f
    cy = -math.sqrt((R - f) ** 2 - cx ** 2)      # fillet centre (right side)
    t1 = (a, cy)                                 # fillet meets the slot wall
    sc = R / (R - f)
    t2 = (cx * sc, cy * sc)                      # fillet meets the rim
    p = [f'M {a:.4f} {BTN_Y:.4f}',
         f'L {t1[0]:.4f} {t1[1]:.4f}',
         f'A {f} {f} 0 0 1 {t2[0]:.4f} {t2[1]:.4f}',
         f'A {R} {R} 0 1 1 {-t2[0]:.4f} {t2[1]:.4f}',
         f'A {f} {f} 0 0 1 {-t1[0]:.4f} {t1[1]:.4f}',
         f'L {-a:.4f} {BTN_Y:.4f}',
         f'A {a} {a} 0 0 0 {a:.4f} {BTN_Y:.4f}',
         'Z']
    return " ".join(p)


def artwork():
    word_colors = [BONE] * 4 + [VIOLET] * 4
    return (f'<circle cx="0" cy="0" r="{STICKER_R + BLEED}" fill="{FIELD}"/>'
            + mark(0, MARK_CY, MARK_S)
            + straight_text("OPENPUCK", 0, WORD_BASE, WORD_SIZE, WORD_TRACK, word_colors)
            + bottom_arc_text(URL_TEXT, URL_BASE_R, URL_SIZE, URL_TRACK, BONE))


def svg(body, size, extra_ns=""):
    h = size / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg"{extra_ns} width="{size}mm" height="{size}mm" '
            f'viewBox="{-h} {-h} {size} {size}">{body}</svg>\n')


INK_NS = ' xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"'
SIZE = 2 * (STICKER_R + BLEED)       # 47 mm artboard: sticker plus bleed
cut = f'<path d="{cut_path()}" fill="none" stroke="{CUT}" stroke-width="{CUT_W}"/>'

files = {
    # Everything a printer needs, artwork and cut line on separate layers.
    "openpuck-sticker-print.svg": svg(
        '<title>OpenPuck bottom sticker, 42 mm, notch</title>'
        f'<g id="Artwork" inkscape:groupmode="layer" inkscape:label="Artwork">{artwork()}</g>'
        f'<g id="CutContour" inkscape:groupmode="layer" inkscape:label="CutContour">{cut}</g>',
        SIZE, INK_NS),
    "openpuck-sticker-artwork.svg": svg(artwork(), SIZE),
    "openpuck-sticker-cutline.svg": svg(cut, SIZE),
}
for name, text in files.items():
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(text)

if shutil.which("rsvg-convert"):
    src = os.path.join(OUT, "openpuck-sticker-print.svg")
    subprocess.run(["rsvg-convert", "-f", "pdf", src, "-o", os.path.join(OUT, "openpuck-sticker-print.pdf")], check=True)
    # Preview: the sticker on the puck, cut line shown, nothing past the cut.
    prev = svg(f'<circle r="{PUCK_R}" fill="#141417"/>'
               f'<circle cy="{BTN_Y}" r="{BTN_R}" fill="#26262C" stroke="#4A4A55" stroke-width="0.25"/>'
               f'<defs><clipPath id="c"><path d="{cut_path()}"/></clipPath></defs>'
               f'<g clip-path="url(#c)">{artwork()}</g>', 2 * PUCK_R + 2)
    ptmp = os.path.join(OUT, "_preview.svg")
    with open(ptmp, "w") as fh:
        fh.write(prev)
    subprocess.run(["rsvg-convert", "-w", "1200", "-b", "#F6F5FB", ptmp,
                    "-o", os.path.join(OUT, "openpuck-sticker-preview.png")], check=True)
    os.remove(ptmp)

print("wrote", sorted(os.listdir(OUT)))
