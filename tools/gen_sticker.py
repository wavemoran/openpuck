"""Generate the OpenPuck bottom sticker print files in docs/brand/sticker/.

Usage: python tools/gen_sticker.py docs/brand/sticker fonts/AtkinsonHyperlegibleNext-Bold.ttf
The Regular weight is read from the same folder (AtkinsonHyperlegibleNext-Regular.ttf),
or pass its path as a third argument. Needs fontTools. The PDF and PNG preview are written too when rsvg-convert
is on the PATH; otherwise convert the SVG yourself.

Design "A5": a 42 mm disc with a U-shaped notch around the power button.
A violet line follows the notch 2.2 mm inside the cut and breaks around a
power icon under the button. A grey ring sits
4 mm inside the edge, open at the top and around openpuck.win at the bottom.
The Split Duel mark (seam inside the ring) is centred on the puck with
OPENPUCK under it. All text is converted to outlines.

Units are millimetres, origin at the centre of the puck, power button up.
Measurements of the Life Puck bottom: 43.91 mm across; power button
cutout 5.37 mm, its edge 2.97 mm in from the rim.
"""
import math, os, shutil, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

OUT = sys.argv[1]
TTF = sys.argv[2]
TTF_REG = sys.argv[3] if len(sys.argv) > 3 else TTF.replace("-Bold", "-Regular")
os.makedirs(OUT, exist_ok=True)

# --- Palette (docs/brand/README.md) ---
FIELD = "#0F0F17"
BONE = "#ECEBF5"
VIOLET = "#A08CFF"
AMBER = "#FFB547"
GREY_LINE = "#52526E"     # grey ring (LINE_STRONG #3A3A52 lightened for print)
URL_GREY = "#C9C8DA"      # openpuck.win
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
OUTLINE_IN = 2.2                   # violet line, this far inside the cut
OUTLINE_R = STICKER_R - OUTLINE_IN
OUTLINE_A = SLOT_R + OUTLINE_IN    # half-width of the violet U
OUTLINE_GAP = 17                   # degrees either side of the U bottom left open for the icon
GREY_R = 17.0                      # grey ring, 4 mm inside the cut
URL_GAP = 37                       # degrees either side of the bottom left open for the URL
ICON_Y, ICON_R = BTN_Y + OUTLINE_A, 0.9   # power icon sits on the bottom of the U
MARK_CY, MARK_S = 0.0, 0.27        # mark centred on the puck; scale of the 64-unit grid
WORD_BASE, WORD_SIZE, WORD_TRACK = 11.0, 3.7, 0.25
URL_TEXT, URL_SIZE, URL_TRACK = "openpuck.win", 2.2, 0.32
URL_BASE_R = 16.2 + URL_SIZE * 0.7  # baseline radius; glyph tops face the centre


class Face:
    def __init__(self, path):
        self.font = TTFont(path)
        self.cmap = self.font.getBestCmap()
        self.gset = self.font.getGlyphSet()
        self.upm = self.font["head"].unitsPerEm
        self.hmtx = self.font["hmtx"]


BOLD, REGULAR = Face(TTF), Face(TTF_REG)


def glyph(face, ch):
    name = face.cmap[ord(ch)]
    pen = SVGPathPen(face.gset)
    face.gset[name].draw(pen)
    return pen.getCommands(), face.hmtx[name][0]


def run_width(face, text, size, track):
    k = size / face.upm
    return sum(glyph(face, c)[1] * k for c in text) + track * (len(text) - 1)


def straight_text(face, text, x_center, base, size, track, colors):
    """Centred text on a straight baseline. colors: one per character."""
    k = size / face.upm
    x = x_center - run_width(face, text, size, track) / 2
    out = []
    for ch, col in zip(text, colors):
        d, adv = glyph(face, ch)
        if d:
            out.append(f'<path fill="{col}" transform="translate({x:.4f} {base:.4f}) scale({k:.6f} {-k:.6f})" d="{d}"/>')
        x += adv * k + track
    return "".join(out)


def bottom_arc_text(face, text, r, size, track, color):
    """Text centred on the bottom of a circle, reading left to right, tops inward."""
    k = size / face.upm
    total = run_width(face, text, size, track)
    s = -total / 2
    out = []
    for ch in text:
        d, adv = glyph(face, ch)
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
    """Split Duel mark, seam inside the ring. Strokes a little heavier than the
    'large' row in gen_logo.py so the 12 mm mark holds up in print."""
    t = f'translate({cx - 32 * s:.4f} {cy - 32 * s:.4f}) scale({s})'
    return (f'<g transform="{t}">'
            f'<circle cx="32" cy="32" r="24" fill="none" stroke="{BONE}" stroke-width="3.5"/>'
            f'<polyline points="21,25 32,17 43,25" fill="none" stroke="{VIOLET}" stroke-width="5.5" stroke-linejoin="miter" stroke-miterlimit="4"/>'
            f'<polyline points="21,39 32,47 43,39" fill="none" stroke="{VIOLET}" stroke-width="5.5" stroke-linejoin="miter" stroke-miterlimit="4"/>'
            f'<line x1="12" y1="32" x2="52" y2="32" stroke="{AMBER}" stroke-width="3"/>'
            f'</g>')


def notch_corners(R, a, f):
    """Where a U slot of half-width a meets a circle of radius R, rounded by f."""
    cx = a + f
    cy = -math.sqrt((R - f) ** 2 - cx ** 2)
    sc = R / (R - f)
    return (a, cy), (cx * sc, cy * sc)


def outline_path():
    """The violet line: follows the notch, open at the U bottom around the power icon."""
    R, a, f = OUTLINE_R, OUTLINE_A, 0.6
    t1, t2 = notch_corners(R, a, f)
    tr, tl = math.radians(90 - OUTLINE_GAP), math.radians(90 + OUTLINE_GAP)
    pr = (a * math.cos(tr), BTN_Y + a * math.sin(tr))
    pl = (a * math.cos(tl), BTN_Y + a * math.sin(tl))
    return " ".join([
        f'M {pr[0]:.4f} {pr[1]:.4f}',
        f'A {a:.4f} {a:.4f} 0 0 0 {a:.4f} {BTN_Y:.4f}',
        f'L {t1[0]:.4f} {t1[1]:.4f}',
        f'A {f} {f} 0 0 1 {t2[0]:.4f} {t2[1]:.4f}',
        f'A {R} {R} 0 1 1 {-t2[0]:.4f} {t2[1]:.4f}',
        f'A {f} {f} 0 0 1 {-t1[0]:.4f} {t1[1]:.4f}',
        f'L {-a:.4f} {BTN_Y:.4f}',
        f'A {a:.4f} {a:.4f} 0 0 0 {pl[0]:.4f} {pl[1]:.4f}'])


def grey_ring_path():
    """Two side arcs of the grey ring, open at the top (clear of the violet U) and bottom (URL)."""
    r = GREY_R
    top = math.degrees(math.asin((OUTLINE_A + 1.0) / r))
    def pt(deg):                     # degrees clockwise from the top
        t = math.radians(deg - 90)
        return r * math.cos(t), r * math.sin(t)
    a0, a1 = pt(top), pt(180 - URL_GAP)
    b0, b1 = pt(180 + URL_GAP), pt(360 - top)
    return (f'M {a0[0]:.4f} {a0[1]:.4f} A {r} {r} 0 0 1 {a1[0]:.4f} {a1[1]:.4f} '
            f'M {b0[0]:.4f} {b0[1]:.4f} A {r} {r} 0 0 1 {b1[0]:.4f} {b1[1]:.4f}')


def power_icon(cx, cy, r):
    g = math.radians(50)             # gap either side of the top
    x0, y0 = cx + r * math.sin(g), cy - r * math.cos(g)
    return (f'<path d="M {x0:.4f} {y0:.4f} A {r} {r} 0 1 1 {cx - r * math.sin(g):.4f} {y0:.4f}" '
            f'fill="none" stroke="{VIOLET}" stroke-width="0.3" stroke-linecap="round"/>'
            f'<line x1="{cx}" y1="{cy - r * 1.25:.4f}" x2="{cx}" y2="{cy - r * 0.2:.4f}" '
            f'stroke="{VIOLET}" stroke-width="0.3" stroke-linecap="round"/>')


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
            + f'<path d="{grey_ring_path()}" fill="none" stroke="{GREY_LINE}" stroke-width="0.3"/>'
            + f'<path d="{outline_path()}" fill="none" stroke="{VIOLET}" stroke-width="0.32" stroke-linecap="round"/>'
            + power_icon(0, ICON_Y, ICON_R)
            + mark(0, MARK_CY, MARK_S)
            + straight_text(BOLD, "OPENPUCK", 0, WORD_BASE, WORD_SIZE, WORD_TRACK, word_colors)
            + bottom_arc_text(REGULAR, URL_TEXT, URL_BASE_R, URL_SIZE, URL_TRACK, URL_GREY))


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
