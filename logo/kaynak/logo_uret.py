"""Market Menajer logo v2 — detailed game-style logo, all text converted to paths."""
import os, sys, math, random
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))  # trland.txt lives here
TRLAND = open(os.path.join(HERE, "trland.txt"), encoding="utf-8").read().strip()
BLACK = TTFont(r"C:/Windows/Fonts/seguibl.ttf")
BOLD = TTFont(r"C:/Windows/Fonts/segoeuib.ttf")


def tpath(s, font, size, x, y, spacing=0.0, anchor="start"):
    gs = font.getGlyphSet(); cmap = font.getBestCmap()
    sc = size / font["head"].unitsPerEm; hm = font["hmtx"]
    names = [cmap[ord(c)] for c in s]
    w = sum(hm[n][0] for n in names) * sc + spacing * (len(s) - 1)
    cx = x - (w / 2 if anchor == "middle" else 0)
    out = []
    for n in names:
        pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        gs[n].draw(TransformPen(pen, (sc, 0, 0, -sc, cx, y)))
        out.append(pen.getCommands())
        cx += hm[n][0] * sc + spacing
    return " ".join(out), w


GOLD = [("0", "#fff6b8"), (".35", "#ffd43b"), (".7", "#f5a400"), ("1", "#c46a00")]


def lg(i, stops, x2="0", y2="1", x1="0", y1="0"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rg(i, stops, cx=".5", cy=".5", r=".5"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def sparkle(x, y, s, op=1):
    return (f'<path d="M{x} {y-s} Q{x} {y} {x+s} {y} Q{x} {y} {x} {y+s} Q{x} {y} {x-s} {y} Q{x} {y} {x} {y-s}Z" '
            f'fill="#fff" opacity="{op}"/>')


def defs_common(p):
    return "".join([
        lg(p + "gold", GOLD),
        lg(p + "red", [("0", "#ff5a64"), (".6", "#e63946"), ("1", "#a4121f")]),
        lg(p + "glass", [("0", "#d9f4ff"), (".5", "#7cc6ee"), ("1", "#3d86b8")]),
        lg(p + "wall", [("0", "#fff8e8"), ("1", "#f0d39c")]),
        lg(p + "land", [("0", "#3cc9a0"), ("1", "#1a7a66")]),
        lg(p + "awn", [("0", "#000", ), ("1", "#000")]).replace('stop-color="#000"/></l', 'stop-color="#000" stop-opacity="0"/></l'),
        rg(p + "coin", [("0", "#fffbd0"), (".45", "#ffd43b"), ("1", "#e08e00")], cx=".38", cy=".32", r=".75"),
        rg(p + "pin", [("0", "#ff7b84"), ("1", "#c1121f")], cx=".35", cy=".3", r=".8"),
        f'<filter id="{p}sh" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur in="SourceAlpha" stdDeviation="10"/>'
        f'<feOffset dy="14"/><feComponentTransfer><feFuncA type="linear" slope=".45"/></feComponentTransfer>'
        f'<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    ])


def coin(p, cx, cy, r):
    d, w = tpath("₺", BOLD, r * 1.25, cx, cy + r * 0.44, anchor="middle")
    return (f'<g><ellipse cx="{cx}" cy="{cy + r*.16}" rx="{r}" ry="{r*.97}" fill="#a85a00"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}coin)" stroke="#8a4a00" stroke-width="{r*.06:.1f}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*.74:.1f}" fill="none" stroke="#e39a00" stroke-width="{r*.08:.1f}"/>'
            f'<path d="{d}" fill="#b86a00" transform="translate(0 {r*.05:.1f})"/><path d="{d}" fill="#fff4b0"/></g>')


def pin(p, x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="0" cy="2" rx="12" ry="4" fill="#000" opacity=".35"/>'
            f'<path d="M0 0 C-7 -14 -22 -24 -22 -40 A22 22 0 1 1 22 -40 C22 -24 7 -14 0 0Z" fill="url(#{p}pin)" stroke="#fff" stroke-width="5"/>'
            f'<circle cx="0" cy="-40" r="8" fill="#fff"/></g>')


def art(p):
    """Main illustration in a 1024x1024 frame."""
    s = []
    # Turkey silhouette with depth
    MX, MY = 60, 430
    s.append(f'<g transform="translate({MX} {MY + 16})"><path d="{TRLAND}" fill="#06101a" opacity=".55"/></g>')
    s.append(f'<g transform="translate({MX} {MY})"><path d="{TRLAND}" fill="url(#{p}land)" stroke="#9af5d8" stroke-width="3" stroke-linejoin="round"/></g>')
    # rising arrow (behind the store)
    pts = [(96, 700), (236, 596), (296, 628), (560, 410), (640, 452), (842, 262)]
    pl = " ".join(f"{x},{y}" for x, y in pts)
    s.append(f'<polyline points="{pl}" transform="translate(0 12)" fill="none" stroke="#8a4a00" stroke-width="64" stroke-linejoin="round" stroke-linecap="round"/>')
    s.append(f'<polyline points="{pl}" fill="none" stroke="#5a2f00" stroke-width="66" stroke-linejoin="round" stroke-linecap="round"/>')
    s.append(f'<polyline points="{pl}" fill="none" stroke="url(#{p}gold)" stroke-width="52" stroke-linejoin="round" stroke-linecap="round"/>')
    s.append(f'<polyline points="{pl}" transform="translate(-4 -9)" fill="none" stroke="#fff8c8" stroke-width="10" stroke-linejoin="round" stroke-linecap="round" opacity=".75"/>')
    # arrow head at (842,262) pointing up-right
    ah = "M800 226 L944 160 L906 312 Z"
    s.append(f'<path d="{ah}" transform="translate(0 12)" fill="#8a4a00" stroke="#8a4a00" stroke-width="18" stroke-linejoin="round"/>')
    s.append(f'<path d="{ah}" fill="url(#{p}gold)" stroke="#5a2f00" stroke-width="10" stroke-linejoin="round"/>')
    s.append('<path d="M826 226 L918 184 L904 240 Z" fill="#fff8c8" opacity=".6"/>')

    # ---- store building ----
    L, R, T, B, D = 342, 682, 452, 800, 46  # front rect + depth
    g = [f'<g filter="url(#{p}sh)">']
    g.append(f'<ellipse cx="{(L+R)/2+20}" cy="{B+6}" rx="250" ry="26" fill="#000" opacity=".35"/>')
    # side + roof
    g.append(f'<path d="M{R} {T} L{R+D} {T-30} L{R+D} {B-30} L{R} {B}Z" fill="#c99a5a" stroke="#3a2614" stroke-width="7" stroke-linejoin="round"/>')
    g.append(f'<path d="M{L} {T} L{L+D} {T-30} L{R+D} {T-30} L{R} {T}Z" fill="#6b4423" stroke="#3a2614" stroke-width="7" stroke-linejoin="round"/>')
    # front wall
    g.append(f'<rect x="{L}" y="{T}" width="{R-L}" height="{B-T}" fill="url(#{p}wall)" stroke="#3a2614" stroke-width="7"/>')
    # brick-ish band lines
    for yy in range(T + 90, B - 30, 26):
        g.append(f'<line x1="{L+6}" y1="{yy}" x2="{R-6}" y2="{yy}" stroke="#e2c08a" stroke-width="2" opacity=".55"/>')
    # windows
    rnd = random.Random(7)
    cols = ["#e63946", "#2ec27e", "#57c7ff", "#ffd43b", "#f08c00", "#9b5de5", "#ffffff"]
    for wx in (L + 26, R - 26 - 128):
        wy, ww, wh = T + 112, 128, 150
        g.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="6" fill="url(#{p}glass)"/>')
        for k, sy in enumerate((wy + 48, wy + 98, wy + 146)):
            x = wx + 8
            while x < wx + ww - 14:
                bw = rnd.choice((12, 14, 16, 18)); bh = rnd.choice((22, 26, 30, 34))
                g.append(f'<rect x="{x}" y="{sy - bh}" width="{bw}" height="{bh}" rx="2" fill="{rnd.choice(cols)}" stroke="#2a1a0c" stroke-width="1.5"/>')
                x += bw + 3
            g.append(f'<rect x="{wx}" y="{sy}" width="{ww}" height="5" fill="#6b4423"/>')
        g.append(f'<path d="M{wx+10} {wy+wh} L{wx+70} {wy} L{wx+98} {wy} L{wx+38} {wy+wh}Z" fill="#fff" opacity=".28"/>')
        g.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="6" fill="none" stroke="#3a2614" stroke-width="7"/>')
        g.append(f'<rect x="{wx-8}" y="{wy+wh}" width="{ww+16}" height="12" rx="4" fill="#8a5a2b" stroke="#3a2614" stroke-width="4"/>')
    # door (sliding glass)
    dx, dw, dy = (L + R) / 2 - 54, 108, T + 128
    g.append(f'<rect x="{dx}" y="{dy}" width="{dw}" height="{B-dy}" fill="#2a4d66" stroke="#3a2614" stroke-width="7"/>')
    g.append(f'<rect x="{dx+8}" y="{dy+8}" width="{dw/2-12}" height="{B-dy-8}" fill="url(#{p}glass)"/>')
    g.append(f'<rect x="{dx+dw/2+4}" y="{dy+8}" width="{dw/2-12}" height="{B-dy-8}" fill="url(#{p}glass)"/>')
    g.append(f'<path d="M{dx+12} {B} L{dx+40} {dy+10} L{dx+50} {dy+10} L{dx+22} {B}Z" fill="#fff" opacity=".3"/>')
    g.append(f'<line x1="{dx+dw/2}" y1="{dy}" x2="{dx+dw/2}" y2="{B}" stroke="#3a2614" stroke-width="5"/>')
    ad, aw = tpath("AÇIK", BLACK, 22, (L + R) / 2, dy - 12, spacing=1.5, anchor="middle")
    g.append(f'<rect x="{(L+R)/2-aw/2-12}" y="{dy-40}" width="{aw+24}" height="34" rx="8" fill="#2ec27e" stroke="#0f5a35" stroke-width="4"/>')
    g.append(f'<path d="{ad}" fill="#fff"/>')
    # sidewalk
    g.append(f'<path d="M{L-24} {B} L{R+24} {B} L{R+D+10} {B-26} L{R+D} {B-30} L{R} {B}Z" fill="#9aa7b4"/>')
    g.append(f'<rect x="{L-24}" y="{B}" width="{R-L+48}" height="18" rx="4" fill="#cfd8e1" stroke="#3a2614" stroke-width="5"/>')
    # awning
    ay, ah2, n = T + 10, 52, 6
    sw = (R - L + 24) / n
    ax0 = L - 12
    for i in range(n):
        x = ax0 + i * sw
        c = "#e63946" if i % 2 == 0 else "#fffaf0"
        g.append(f'<path d="M{x:.1f} {ay} h{sw:.1f} v{ah2} a{sw/2:.1f} {sw/2*0.62:.1f} 0 0 1 -{sw:.1f} 0z" fill="{c}" stroke="#3a2614" stroke-width="5" stroke-linejoin="round"/>')
    g.append(f'<rect x="{ax0}" y="{ay}" width="{R-L+24}" height="22" fill="#000" opacity=".14"/>')
    g.append(f'<rect x="{ax0-6}" y="{ay-10}" width="{R-L+36}" height="18" rx="9" fill="url(#{p}gold)" stroke="#3a2614" stroke-width="5"/>')
    g.append(f'<path d="M{ax0} {ay+ah2+sw*0.31+6} H{R+12}" stroke="#000" stroke-width="10" opacity=".12"/>')
    # sign board on roof
    sx0, sx1, sy0, sy1 = L - 34, R + 34, T - 122, T - 14
    g.append(f'<path d="M{sx1} {sy0+10} L{sx1+34} {sy0-12} L{sx1+34} {sy1-28} L{sx1} {sy1-6}Z" fill="#8a0f19" stroke="#3a2614" stroke-width="6" stroke-linejoin="round"/>')
    g.append(f'<rect x="{sx0}" y="{sy0}" width="{sx1-sx0}" height="{sy1-sy0}" rx="22" fill="url(#{p}red)" stroke="#3a2614" stroke-width="7"/>')
    g.append(f'<rect x="{sx0+12}" y="{sy0+12}" width="{sx1-sx0-24}" height="{sy1-sy0-24}" rx="14" fill="none" stroke="url(#{p}gold)" stroke-width="6"/>')
    sd, _ = tpath("MARKET", BLACK, 74, (sx0 + sx1) / 2, sy1 - 30, spacing=6, anchor="middle")
    g.append(f'<path d="{sd}" fill="#5a0a10" transform="translate(0 5)"/>')
    g.append(f'<path d="{sd}" fill="#fff"/>')
    g.append(f'<rect x="{sx0+24}" y="{sy0+18}" width="{sx1-sx0-48}" height="14" rx="7" fill="#fff" opacity=".22"/>')
    # bulbs along sign
    for i in range(9):
        bx = sx0 + 30 + i * (sx1 - sx0 - 60) / 8
        g.append(f'<circle cx="{bx:.1f}" cy="{sy0}" r="7" fill="#fff3a0" stroke="#3a2614" stroke-width="3"/>')
    g.append("</g>")
    s += g

    # pins on map (visible both sides of the store)
    for (x, y) in ((131.6, 61.2), (84.7, 240.5), (743.8, 136.8), (842.6, 236.2)):
        s.append(pin(p, MX + x, MY + y, 0.95))
    # coins & sparkles
    s.append(coin(p, 196, 318, 54))
    s.append(coin(p, 286, 210, 34))
    s.append(coin(p, 880, 470, 42))
    for (x, y, r, o) in ((140, 196, 22, .95), (760, 150, 18, .9), (950, 360, 14, .8), (420, 214, 12, .7), (110, 470, 12, .6), (980, 560, 10, .6)):
        s.append(sparkle(x, y, r, o))
    return "\n".join(s)


def rays(cx, cy, n=18, L=1100, op=.06):
    out = []
    for i in range(n):
        a0 = math.radians(i * 360 / n); a1 = math.radians(i * 360 / n + 180 / n)
        out.append(f'M{cx} {cy} L{cx+L*math.cos(a0):.0f} {cy+L*math.sin(a0):.0f} L{cx+L*math.cos(a1):.0f} {cy+L*math.sin(a1):.0f}Z')
    return f'<path d="{" ".join(out)}" fill="#fff" opacity="{op}"/>'


def ext_text(p, key, d, depth, ext, outline, ow, grad):
    """Chunky 3D text: extrusion, outline, gradient face, gloss."""
    o = [f'<path id="{p}{key}" d="{d}"/>']
    defs = "".join(o)
    g = [f'<use href="#{p}{key}" transform="translate(0 {depth+10})" fill="#000" stroke="#000" stroke-width="{ow}" stroke-linejoin="round" opacity=".35"/>']
    for i in range(depth, 0, -2):
        g.append(f'<use href="#{p}{key}" transform="translate(0 {i})" fill="{ext}" stroke="{ext}" stroke-width="{ow}" stroke-linejoin="round"/>')
    g.append(f'<use href="#{p}{key}" fill="none" stroke="{outline}" stroke-width="{ow}" stroke-linejoin="round"/>')
    g.append(f'<use href="#{p}{key}" fill="url(#{grad})"/>')
    g.append(f'<use href="#{p}{key}" fill="#fff" opacity=".35" clip-path="url(#{p}{key}clip)"/>')
    return defs, "\n".join(g)


def wordmark(p, cx, y1, size=230):
    defs, body = [], []
    d1, w1 = tpath("MARKET", BLACK, size, cx, y1, spacing=10, anchor="middle")
    d2, w2 = tpath("MENAJER", BLACK, size, cx, y1 + size * 0.86, spacing=10, anchor="middle")
    cap = size * 0.70
    defs.append(lg(p + "wht", [("0", "#ffffff"), (".55", "#e6f4ff"), ("1", "#9fd3f5")]))
    defs.append(f'<clipPath id="{p}w1clip"><rect x="0" y="{y1-cap-4}" width="5000" height="{cap*0.42}"/></clipPath>')
    defs.append(f'<clipPath id="{p}w2clip"><rect x="0" y="{y1+size*.86-cap-4}" width="5000" height="{cap*0.42}"/></clipPath>')
    a, b = ext_text(p, "w1", d1, 22, "#0d3b66", "#071a2c", 26, p + "wht")
    defs.append(a); body.append(b)
    a, b = ext_text(p, "w2", d2, 22, "#9a4a00", "#3a1a00", 26, p + "gold")
    defs.append(a); body.append(b)
    # ribbon with tagline
    ry = y1 + size * 0.86 + 52
    tag, tw = tpath("ZİNCİRİNİ KUR · TÜRKİYE'Yİ FETHET", BOLD, 46, cx, ry + 61, spacing=4, anchor="middle")
    W = tw + 110; H = 86; x0 = cx - W / 2
    rb = []
    for side in (-1, 1):
        ex = x0 if side < 0 else x0 + W
        tail_x = ex + side * 90
        rb.append(f'<path d="M{ex - side*20} {ry+24} L{tail_x} {ry+24} L{tail_x - side*34} {ry+24+H/2} L{tail_x} {ry+24+H} L{ex - side*20} {ry+24+H}Z" fill="#9b111e" stroke="#3a0a0e" stroke-width="6" stroke-linejoin="round"/>')
        rb.append(f'<path d="M{ex} {ry+H} L{ex - side*20} {ry+24+H} L{ex - side*20} {ry+H}Z" fill="#5a0a10"/>')
    rb.append(f'<rect x="{x0}" y="{ry}" width="{W}" height="{H}" rx="6" fill="url(#{p}red)" stroke="#3a0a0e" stroke-width="6"/>')
    rb.append(f'<rect x="{x0+10}" y="{ry+8}" width="{W-20}" height="12" rx="6" fill="#fff" opacity=".22"/>')
    rb.append(f'<path d="{tag}" fill="#5a0a10" transform="translate(0 4)"/><path d="{tag}" fill="#fff"/>')
    return "".join(defs), "\n".join(rb) + "\n" + "\n".join(body), max(w1, w2), ry + H + 24


def svg(w, h, defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'<defs>{defs}</defs>\n{body}\n</svg>\n')


def bg_dark(p, w, h, cx, cy):
    d = rg(p + "bgd", [("0", "#24507d"), (".55", "#122a44"), ("1", "#070f18")], cx=f"{cx/w:.3f}", cy=f"{cy/h:.3f}", r=".75")
    return d, f'<rect width="{w}" height="{h}" fill="url(#{p}bgd)"/>' + rays(cx, cy, 20, max(w, h) * 1.2, .05)


# ---------- ICON ----------
p = "i"
icon_defs = defs_common(p) + rg(p + "bg", [("0", "#2a5d92"), (".6", "#132d4a"), ("1", "#081320")], cy=".42", r=".7")
icon_defs += f'<clipPath id="{p}clip"><rect x="0" y="0" width="1024" height="1024" rx="224"/></clipPath>'
icon_body = (f'<g clip-path="url(#{p}clip)"><rect width="1024" height="1024" fill="url(#{p}bg)"/>{rays(512, 430, 18, 1200, .06)}'
             f'<g transform="translate(-43 -5) scale(1.05)">{art(p)}</g></g>'
             f'<rect x="6" y="6" width="1012" height="1012" rx="220" fill="none" stroke="#ffffff" stroke-opacity=".12" stroke-width="8"/>')
open(os.path.join(OUT, "market-menajer-ikon.svg"), "w", encoding="utf-8").write(svg(1024, 1024, icon_defs, icon_body))

# ---------- SQUARE (full-bleed, for iOS) + MASKABLE (art inside 80% safe zone) ----------
def square_icon(p, k, tx, ty):
    d = defs_common(p) + rg(p + "bg", [("0", "#2a5d92"), (".6", "#132d4a"), ("1", "#081320")], cy=".42", r=".7")
    b = (f'<rect width="1024" height="1024" fill="url(#{p}bg)"/>{rays(512, 430, 18, 1200, .06)}'
         f'<g transform="translate({tx} {ty}) scale({k})">{art(p)}</g>')
    return svg(1024, 1024, d, b)

open(os.path.join(OUT, "market-menajer-ikon-kare.svg"), "w", encoding="utf-8").write(square_icon("q", 1.05, -43, -5))
open(os.path.join(OUT, "market-menajer-ikon-maskable.svg"), "w", encoding="utf-8").write(square_icon("m", .80, 512 - 529 * .80, 512 - 512 * .80 - 6))

# ---------- MAIN LOGO (stacked) ----------
def stacked(p, dark):
    W, H = 1600, 1520
    d = defs_common(p)
    body = ""
    if dark:
        bd, bb = bg_dark(p, W, H, 800, 470); d += bd; body += bb
    wd, wb, ww, bottom = wordmark(p, 800, 1080, 236)
    d += wd
    body += f'<g transform="translate(186 -150) scale(1.2)">{art(p)}</g>' + wb
    return svg(W, H, d, body)

open(os.path.join(OUT, "market-menajer-logo.svg"), "w", encoding="utf-8").write(stacked("s", False))
open(os.path.join(OUT, "market-menajer-logo-koyu.svg"), "w", encoding="utf-8").write(stacked("k", True))

# ---------- HORIZONTAL ----------
def horizontal(p, dark):
    W, H = 2000, 800
    d = defs_common(p)
    body = ""
    if dark:
        bd, bb = bg_dark(p, W, H, 380, 380); d += bd; body += bb
    wd, wb, ww, bottom = wordmark(p, 1340, 330, 196)
    d += wd
    body += f'<g transform="translate(20 -20) scale(.78)">{art(p)}</g>' + wb
    return svg(W, H, d, body)

open(os.path.join(OUT, "market-menajer-logo-yatay.svg"), "w", encoding="utf-8").write(horizontal("h", False))
open(os.path.join(OUT, "market-menajer-logo-yatay-koyu.svg"), "w", encoding="utf-8").write(horizontal("y", True))

html = """<!DOCTYPE html><meta charset="utf-8"><title>Market Menajer logo v2</title>
<style>body{margin:0;padding:24px;background:#3a4654;font-family:Segoe UI;color:#cfd8e3;display:grid;gap:22px;justify-items:center}
img{max-width:100%;border-radius:18px}.chk{background:repeating-conic-gradient(#e9edf1 0 25%,#fff 0 50%) 0 0/24px 24px;border-radius:18px}
.row{display:flex;gap:22px;flex-wrap:wrap;justify-content:center;align-items:end}</style>
<img src="market-menajer-logo-koyu.svg" width="760">
<div class="row"><img class="chk" src="market-menajer-logo.svg" width="380"><img src="market-menajer-ikon.svg" width="300"><img src="market-menajer-ikon.svg" width="120"><img src="market-menajer-ikon.svg" width="60"></div>
<img src="market-menajer-logo-yatay-koyu.svg" width="900"><img class="chk" src="market-menajer-logo-yatay.svg" width="900">"""
open(os.path.join(OUT, "onizleme.html"), "w", encoding="utf-8").write(html)
print("ok")
