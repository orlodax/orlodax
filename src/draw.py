"""Banner matching assets/cover.jpg. Run: python3 src/draw.py"""
import math, random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 320
BG, INK = "#090a0b", "#0b0806"
BRASS, BRASS_L, BRASS_D = "#b8863b", "#f0c46a", "#6b4a22"
ROBE, ROBE_L, ROBE_D = "#4b2740", "#70395a", "#2e1729"
SKIN, BEARD, BEARD_D = "#c98f6b", "#e8e4d8", "#a9a598"
G, G_M, G_D = "#4dff88", "#1fa855", "#0f4d2b"

class Layer:
    def __init__(self): self.px = {}
    def set(self, x, y, c): self.px[(int(x), int(y))] = c
    def rect(self, x, y, w, h, c):
        for j in range(y, y+h):
            for i in range(x, x+w): self.set(i, j, c)
    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys)+1):
            yc, cut = y + .5, []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]+pts[:1]):
                if (y1 <= yc) != (y2 <= yc): cut.append(x1 + (yc-y1)*(x2-x1)/(y2-y1))
            cut.sort()
            for a, b in zip(cut[::2], cut[1::2]):
                for x in range(round(a), round(b)): self.set(x, y, c)
    def oval(self, cx, cy, rx, ry, c):
        for y in range(cy-ry, cy+ry+1):
            for x in range(cx-rx, cx+rx+1):
                if ((x-cx)/(rx+.3))**2 + ((y-cy)/(ry+.3))**2 <= 1: self.set(x, y, c)
    def line(self, x1, y1, x2, y2, c, t=1):
        n = max(abs(x2-x1), abs(y2-y1), 1)
        for k in range(n+1): self.rect(round(x1+(x2-x1)*k/n), round(y1+(y2-y1)*k/n), t, t, c)
    def outline(self, c=INK):
        for (x, y) in list(self.px):
            for n in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                self.px.setdefault(n, c)
    def svg(self, attrs=""):
        rows, out = {}, []
        for (x, y), c in self.px.items(): rows.setdefault(y, []).append((x, c))
        for y, r in sorted(rows.items()):
            r.sort(); x0, last, col = r[0][0], r[0][0], r[0][1]
            for x, c in r[1:] + [(None, None)]:
                if x != (last+1) or c != col:
                    out.append(f'<rect x="{x0}" y="{y}" width="{last-x0+1}" height="1" fill="{col}"/>')
                    x0, col = x, c
                last = x
        return f"<g {attrs}>{''.join(out)}</g>"

def svg(self, attrs=""):
        rows, out = {}, []
        for (x, y), c in self.px.items(): rows.setdefault(y, []).append((x, c))
        for y, r in sorted(rows.items()):
            r.sort(); x0, last, col = r[0][0], r[0][0], r[0][1]
            for x, c in r[1:] + [(None, None)]:
                if x != (last+1) or c != col:
                    out.append(f'<rect x="{x0}" y="{y}" width="{last-x0+1}" height="1" fill="{col}"/>')
                    x0, col = x, c
                last = x
        return f"<g {attrs}>{''.join(out)}</g>"

def gear(l, cx, cy, r, c, teeth):
    for k in range(teeth):
        a = 2*math.pi*k/teeth
        l.rect(round(cx+math.cos(a)*(r+1))-1, round(cy+math.sin(a)*(r+1))-1, 3, 3, c)
    l.oval(cx, cy, r, r, c)
    l.oval(cx, cy, max(r-3, 1), max(r-3, 1), BG)
    l.line(cx-r+2, cy, cx+r-2, cy, c); l.line(cx, cy-r+2, cx, cy+r-2, c)
    l.oval(cx, cy, 1, 1, c)

def svg(h, body, label):
    css = ("<style>.rain{animation:rn linear infinite}@keyframes rn{from{transform:translateY(-80px)}to{transform:translateY(80px)}}"
           ".up{animation:up 4s ease-in-out infinite}@keyframes up{0%{opacity:.2}50%{opacity:1;transform:translateY(-3px)}100%{opacity:.2}}"
           ".fl{animation:fl 1.3s steps(3) infinite}@keyframes fl{50%{opacity:.55}}"
           ".bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           ".in{animation:in .1s linear both}@keyframes in{from{opacity:0}}"
           ".nz{opacity:0;animation:nz .3s steps(1) both}@keyframes nz{from{opacity:1}to{opacity:0}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W*4}" height="{h*4}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{label}">{css}<rect width="{W}" height="{h}" fill="{BG}"/>{body}</svg>')

GLYPHS = ["111101101101111", "010110010010111"]  # 0 and 1, like the cover
def glyph(l, x, y, c, rng):
    for k, bit in enumerate(rng.choice(GLYPHS)):
        if bit == "1": l.set(x+k % 3, y+k//3, c)

ANSI = {  # the ANSI Shadow face used by Claustrum's splash
 "O": [" ██████╗ ", "██╔═══██╗", "██║   ██║", "██║   ██║", "╚██████╔╝", " ╚═════╝ "],
 "R": ["██████╗ ", "██╔══██╗", "██████╔╝", "██╔══██╗", "██║  ██║", "╚═╝  ╚═╝"],
 "L": ["██╗     ", "██║     ", "██║     ", "██║     ", "███████╗", "╚══════╝"],
 "D": ["██████╗ ", "██╔══██╗", "██║  ██║", "██║  ██║", "██████╔╝", "╚═════╝ "],
 "A": [" █████╗ ", "██╔══██╗", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
 "X": ["██╗  ██╗", "╚██╗██╔╝", " ╚███╔╝ ", " ██╔██╗ ", "██╔╝ ██╗", "╚═╝  ╚═╝"],
}
BOX = {"═": "lr", "║": "ud", "╔": "rd", "╗": "ld", "╚": "ur", "╝": "ul"}  # thin shadow strokes
def cell(ch, x, y):
    if ch == "█": return f'<rect x="{x}" y="{y}" width="4" height="7" fill="{G}"/>'
    out = []
    for d in BOX.get(ch, ""):
        rx, ry, w, h = {"l": (0, 3, 3, 1), "r": (2, 3, 2, 1), "u": (2, 0, 1, 4), "d": (2, 3, 1, 4)}[d]
        out.append(f'<rect x="{x+rx}" y="{y+ry}" width="{w}" height="{h}" fill="{G_M}"/>')
    return "".join(out)

FONT = {  # 5x7
 "D": "11110 10001 10001 10001 10001 10001 11110", "A": "01110 10001 10001 11111 10001 10001 10001",
 "R": "11110 10001 10001 11110 10100 10010 10001", "I": "11111 00100 00100 00100 00100 00100 11111",
 "O": "01110 10001 10001 10001 10001 10001 01110", "C": "01110 10001 10000 10000 10000 10001 01110",
 "G": "01110 10001 10000 10111 10001 10001 01111", "E": "11111 10000 10000 11110 10000 10000 11111",
 "N": "10001 11001 10101 10011 10001 10001 10001", "T": "11111 00100 00100 00100 00100 00100 00100",
 "S": "01111 10000 10000 01110 00001 00001 11110", "M": "10001 11011 10101 10101 10001 10001 10001",
 "#": "01010 01010 11111 01010 11111 01010 01010", "$": "00100 01111 10100 01110 00101 11110 00100",
 "·": "00000 00000 00000 00100 00000 00000 00000", " ": "00000 00000 00000 00000 00000 00000 00000",
}
def text(l, t, x, y, c):
    for k, ch in enumerate(t):
        for j, row in enumerate(FONT[ch].split()):
            for i, bit in enumerate(row):
                if bit == "1": l.set(x+k*6+i, y+j, c)

def banner():
    H, rng, out = 72, random.Random(5), []
    lines = ["".join(ANSI[c][r] for c in "ORLODAX") for r in range(6)]
    cols = len(lines[0]); x0 = (W - cols*4)//2
    for c in range(cols):  # decode left to right, as in the splash
        t = .2 + c*.03
        out.append(f'<g class="in" style="animation-delay:{t:.2f}s">' + "".join(cell(lines[r][c], x0+c*4, 6+r*7) for r in range(6)) + "</g>")
        noise = Layer()
        for r in range(6):
            if lines[r][c] != " ": glyph(noise, x0+c*4, 7+r*7, G_D, rng)
        out.append(noise.svg(f'class="nz" style="animation-delay:{max(t-.3, 0):.2f}s"'))
    for x in range(283, W-3, 6):  # the cover's rain carries on down the right edge
        col, n = Layer(), rng.randrange(4, 9)
        top = rng.randrange(20, 70)
        for k in range(n):
            glyph(col, x, top - k*7, G_M if k == 0 else G_D, rng)
        dur = rng.uniform(6, 11)
        out.append(col.svg(f'class="rain" style="animation-duration:{dur:.1f}s;animation-delay:-{dur/2:.1f}s"'))
    line = "$ C# · AGENTS · GAMES"
    tag = Layer(); text(tag, "$", x0, 56, BRASS_L); text(tag, line[2:], x0+12, 56, "#c9ffe0")
    out.append(tag.svg())
    out.append(f'<rect x="{x0+len(line)*6+1}" y="56" width="5" height="7" fill="{G}" class="bl"/>')
    out.append(f'<rect x="0" y="{H-1}" width="{W}" height="1" fill="{G_D}"/>')
    return svg(H, "".join(out), "orlodax - C sharp, agenti, giochi")

(OUT / "banner.svg").write_text(banner())
