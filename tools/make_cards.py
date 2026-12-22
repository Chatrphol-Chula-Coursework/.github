#!/usr/bin/env python3
"""Builds profile/assets/cards/*.svg.   pip install fonttools brotli && python3 tools/make_cards.py
With --covers OUTDIR it writes just the pictures of the drawn course cards, for the course repos.

A card is a 16:9 picture plus a coloured footer. The picture is either
tools/covers/<name>.jpg or one of the drawings below. Text becomes outlines,
because GitHub does not load fonts inside README images.
"""
import base64, math, pathlib
from html import escape
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "profile/assets/cards"
W, PH, H = 760, 428, 520
FONTS = {}
for w in (500, 700, 800):
    f = TTFont(ROOT / f"tools/fonts/manrope-latin-{w}-normal.woff2")
    FONTS[w] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)

def width(s, size, w=700):
    gs, cm, u = FONTS[w]
    return sum(gs[cm[ord(c)]].width for c in s) * size / u

def T(x, y, s, size, fill, w=700, a="start"):
    gs, cm, u = FONTS[w]
    k = size / u
    x -= {"start": 0, "middle": .5, "end": 1}[a] * width(s, size, w)
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cm[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

def R(x, y, w, h, fill, r=0, st="none", sw=0, ex=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {ex}/>'
def C(x, y, r, fill, st="none", sw=0):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>'
def P(d, st="none", sw=0, fill="none", ex=""):
    return f'<path d="{d}" fill="{fill}" stroke="{st}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {ex}/>'
def L(x1, y1, x2, y2, st, sw=3, ex=""):
    return P(f"M{x1:g} {y1:g}L{x2:g} {y2:g}", st, sw, ex=ex)
def curve(f, x0, x1, n=90):
    return "M" + "L".join(f"{x:.1f} {f(x):.1f}" for x in (x0 + (x1 - x0) * i / n for i in range(n + 1)))

# Drawings fill about x 440-730, y 50-380. k=ink, a/b=accents, s=soft tint.
def python(k, a, b, s):
    o = R(440, 84, 286, 250, k, 16) + "".join(C(464 + i * 20, 108, 6, c) for i, c in enumerate((b, a, s)))
    for i, (ind, parts) in enumerate([(0, [(44, a), (96, s)]), (1, [(30, b), (70, s), (40, a)]), (2, [(110, s)]),
                                      (2, [(54, b), (66, s)]), (1, [(58, a), (44, s)]), (0, [(80, b), (60, s)])]):
        x = 484 + ind * 24
        o += T(456, 151 + i * 29, str(i + 1), 14, s, 500)
        for w, c in parts:
            o += R(x, 140 + i * 29, w, 13, c, 6); x += w + 9
    return o + R(590, 312, 136, 58, b, 14) + T(658, 349, ">>> 108", 24, k, 800, "middle")

def essentials(k, a, b, s):
    o = R(440, 66, 200, 150, "#fff", 14, k, 4)
    for r in range(4):
        for c in range(6):
            v = "010011100110010101101001"[r * 6 + c]
            o += T(464 + c * 30, 104 + r * 32, v, 23, a if v == "1" else "#B9AFA6", 800, "middle")
    o += R(510, 190, 216, 150, k, 14) + C(532, 210, 5, a) + C(548, 210, 5, b) + C(564, 210, 5, s)
    o += R(520, 226, 196, 104, "#fff", 8) + R(534, 240, 70, 76, s, 6)
    o += R(616, 242, 84, 12, a, 6) + R(616, 264, 62, 10, "#D8CFC6", 5) + R(616, 284, 74, 10, "#D8CFC6", 5) + R(616, 303, 44, 14, b, 7)
    return o + P("M556 262l-12 16l12 16M582 262l12 16l-12 16", k, 5)

def probability(k, a, b, s):
    g = lambda x: 330 - 220 * math.exp(-((x - 582) / 54) ** 2 / 2)
    o = "".join(R(x, g(x + 12), 24, 330 - g(x + 12), a if 510 <= x <= 630 else s, 4) for x in range(438, 726, 29))
    o += P(curve(g, 436, 728), k, 5) + L(430, 332, 734, 332, k, 4) + L(582, 90, 582, 332, b, 4, 'stroke-dasharray="3 11"')
    return o + C(582, 110, 9, b) + T(582, 366, "\u00b5" if ord("\u00b5") in FONTS[700][1] else "mean", 24, k, 800, "middle")

def transport(k, a, b, s):
    o = P("M540 60L606 60L730 372L420 372Z", fill=k)
    for y, h, w in ((78, 22, 5), (122, 34, 7), (182, 48, 10), (258, 68, 14)):
        o += R(574 - w / 2, y, w, h, "#fff", 2)
    def car(x, y, z, c):
        return (f'<g transform="translate({x} {y}) scale({z})">' + R(-34, -20, 68, 40, c, 10) + R(-24, -40, 48, 30, c, 10)
                + R(-18, -34, 36, 18, "#fff", 5) + C(-22, 2, 6, "#FFF3C4") + C(22, 2, 6, "#FFF3C4") + R(-28, 18, 14, 10, "#111", 3) + R(14, 18, 14, 10, "#111", 3) + "</g>")
    o += car(510, 300, 1.15, a) + car(620, 218, .85, b) + car(556, 134, .5, s)
    o += R(688, 150, 8, 150, k, 3) + R(670, 60, 44, 112, k, 12) + C(692, 82, 12, "#E4574C") + C(692, 116, 12, "#F2B84B") + C(692, 150, 12, "#57B37A")
    return o

def geospatial(k, a, b, s):
    o = ""
    v = [1, 3, 2, 0, 2, 3, 3, 1, 0, 2, 3, 2, 1, 1, 2, 0, 1, 0]
    sh = [s, "#A9D3BF", "#6FB598", a]
    i = 0
    for r in range(4):
        for c in range(5 if r % 2 == 0 else 4):
            x, y = 470 + c * 58 + (29 if r % 2 else 0), 128 + r * 51
            pts = " ".join(f"{x + 32 * math.sin(t * math.pi / 3):.1f},{y + 32 * math.cos(t * math.pi / 3):.1f}" for t in range(6))
            o += f'<polygon points="{pts}" fill="{sh[v[i % 18]]}" stroke="#fff" stroke-width="3"/>'; i += 1
    pin = lambda x, y, z, c: f'<g transform="translate({x} {y}) scale({z})">' + P("M0 0C-9 -17 -25 -28 -25 -46A25 25 0 1 1 25 -46C25 -28 9 -17 0 0Z", "#fff", 3, c) + C(0, -46, 9, "#fff") + "</g>"
    o += P("M500 282Q560 330 586 240T688 176", k, 4, ex='stroke-dasharray="2 11"')
    return o + pin(500, 284, 1.1, b) + pin(586, 236, .9, k) + pin(690, 176, 1.3, b)

def nlp(k, a, b, s):
    o = R(440, 66, 250, 92, k, 22) + P("M476 150l0 30l32 -26z", fill=k) + T(565, 122, "I love drama", 30, "#fff", 700, "middle")
    for x, w, t, c in ((440, 72, "PRON", s), (524, 74, "VERB", a), (610, 84, "NOUN", b)):
        o += L(x + w / 2, 186, x + w / 2, 212, k, 3) + R(x, 214, w, 38, c, 19) + T(x + w / 2, 239, t, 18, k, 800, "middle")
    o += R(478, 278, 248, 86, "#fff", 22, k, 4)
    for i, h in enumerate((22, 46, 34, 56, 28, 42, 18, 36, 50, 24)):
        o += R(500 + i * 21, 321 - h / 2, 11, h, a if i % 2 else b, 5)
    return o

def simulink(k, a, b, s):
    o = R(440, 86, 80, 64, "#fff", 8, k, 4) + P(curve(lambda x: 118 - 18 * math.sin((x - 452) / 56 * 2 * math.pi), 452, 508), a, 4)
    o += R(440, 200, 80, 64, "#fff", 8, k, 4) + P("M454 246V218H480V246H506V218", b, 4)
    o += C(570, 160, 20, "#fff", k, 4) + L(561, 160, 579, 160, k) + L(570, 151, 570, 169, k)
    o += P("M520 118H570V138M520 232H570V182M590 160H622", k, 4) + P("M620 128L676 160L620 192Z", k, 4, b) + T(638, 167, "K", 20, k, 800, "middle")
    o += P("M676 160H704V226", k, 4) + P("M696 216l8 12l8 -12", k, 4)
    o += R(560, 232, 168, 132, k, 14) + R(572, 244, 144, 108, "#12304A", 6)
    o += "".join(L(572 + i * 36, 246, 572 + i * 36, 350, "#2C5373", 1.5) for i in (1, 2, 3)) + L(574, 298, 714, 298, "#2C5373", 1.5)
    return o + P(curve(lambda x: 298 - 36 * math.sin((x - 574) / 140 * 4 * math.pi) * math.exp(-(x - 574) / 170), 574, 714), a, 5)

def matrix(k, a, b, s):
    sh = [a, b, s, "#fff", s]
    o = "".join(R(474 + c * 46, 90 + r * 46, 40, 40, sh[abs(r - c)], 7) for r in range(5) for c in range(5))
    o += P("M466 74H448V332H466M710 74H728V332H710", k, 7)
    return o + "".join(T(494 + i * 46, 117 + i * 46, "1", 22, "#fff", 800, "middle") for i in range(5)) + T(588, 374, "np.array", 24, k, 800, "middle")

def quantum(k, a, b, s):
    o = "".join(T(450, 126 + i * 90, "q" + str(i), 22, k, 800, "middle") + L(474, 118 + i * 90, 730, 118 + i * 90, k, 4) for i in range(3))
    g = lambda x, y, t, c: R(x - 24, y - 24, 48, 48, c, 9) + T(x, y + 10, t, 27, "#fff", 800, "middle")
    o += g(514, 118, "H", a) + g(514, 298, "X", b)
    for x, y1, y2 in ((582, 118, 208), (634, 208, 298)):
        o += L(x, y1, x, y2, k, 4) + C(x, y1, 9, k) + C(x, y2, 18, s, k, 4) + L(x - 18, y2, x + 18, y2, k, 4) + L(x, y2 - 18, x, y2 + 18, k, 4)
    for y in (118, 208, 298):
        o += R(674, y - 24, 52, 48, "#fff", 9, k, 4) + P(f"M686 {y + 10}A14 14 0 0 1 714 {y + 10}M700 {y + 10}L711 {y - 10}", k, 3)
    return o

def uml(k, a, b, s):
    def box(x, y, t, c, w=128):
        return R(x, y, w, 100, "#fff", 10, k, 4) + P(f"M{x} {y + 34}V{y + 10}Q{x} {y} {x + 10} {y}H{x + w - 10}Q{x + w} {y} {x + w} {y + 10}V{y + 34}Z", k, 4, c) + T(x + w / 2, y + 25, t, 19, k, 800, "middle") + R(x + 14, y + 48, 74, 9, "#DAD3E3", 4) + R(x + 14, y + 65, 94, 9, "#DAD3E3", 4) + R(x + 14, y + 82, 54, 9, "#DAD3E3", 4)
    o = P("M584 188V226M506 256V226H662V256", k, 4) + P("M584 168L570 192H598Z", k, 4, "#fff")
    return o + box(520, 64, "Potion", a) + box(442, 256, "Charm", b) + box(598, 256, "Spark", s)

def signals(k, a, b, s):
    f = lambda x: math.sin((x - 440) / 288 * 4 * math.pi) + .45 * math.sin((x - 440) / 288 * 12 * math.pi)
    o = L(436, 134, 732, 134, s, 3) + P(curve(lambda x: 134 - 50 * f(x), 440, 728, 160), a, 6)
    o += P("M584 208V242M574 232l10 12l10 -12", k, 4) + L(436, 356, 732, 356, k, 4)
    for i, h in enumerate((8, 92, 14, 6, 46, 10, 20, 6, 12)):
        x = 456 + i * 32
        o += L(x, 356, x, 356 - h, b if h > 40 else k, 5) + C(x, 356 - h, 8, b if h > 40 else k)
    return o

def discrete(k, a, b, s):
    o = ""
    for n in range(6):
        for r in range(n + 1):
            x, y, v = 584 + (r - n / 2) * 52, 82 + n * 50, math.comb(n, r)
            o += C(x, y, 22, a if v % 2 else s) + T(x, y + 7, str(v), 20, "#fff" if v % 2 else k, 800, "middle")
    return o

def heap(k, a, b, s):
    pos = [(584, 88), (516, 160), (652, 160), (478, 232), (554, 232), (614, 232), (690, 232)]
    val = [97, 64, 81, 23, 40, 59, 12]
    o = "".join(L(*pos[i], *pos[(i - 1) // 2], k, 4) for i in range(1, 7))
    o += "".join(C(*p, 26, b if i == 0 else a if i < 3 else s, k, 4) + T(p[0], p[1] + 8, str(v), 22, k, 800, "middle") for i, (p, v) in enumerate(zip(pos, val)))
    return o + "".join(R(448 + i * 39, 306, 39, 46, b if i == 0 else a if i < 3 else s, 0, k, 4) + T(467.5 + i * 39, 336, str(v), 19, k, 800, "middle") for i, v in enumerate(val))

def kmap(k, a, b, s):
    v = ["0110", "0110", "1001", "1001"]
    o = ""
    for i, g in enumerate(("00", "01", "11", "10")):
        o += T(521 + i * 58, 82, g, 20, k, 700, "middle") + T(472, 126 + i * 58, g, 20, k, 700, "middle")
        for j in range(4):
            o += R(492 + j * 58, 90 + i * 58, 58, 58, "#fff", 0, k, 3) + T(521 + j * 58, 128 + i * 58, v[i][j], 25, k if v[i][j] == "1" else "#B4BDC6", 800, "middle")
    o += R(556, 96, 104, 104, a, 20, a, 5, 'fill-opacity=".22"')
    for d in ("M492 212H528Q544 212 544 228V300Q544 316 528 316H492", "M724 212H688Q672 212 672 228V300Q672 316 688 316H724"):
        o += P(d, b, 5, b, 'fill-opacity=".2"')
    return o

def pipeline(k, a, b, s):
    o = ""
    for y, c in ((92, a), (182, b), (272, s)):
        o += P(f"M440 {y}V{y + 44}A34 11 0 0 0 508 {y + 44}V{y}", k, 4, c) + f'<ellipse cx="474" cy="{y}" rx="34" ry="11" fill="#fff" stroke="{k}" stroke-width="4"/>'
        o += P(f"M514 {y + 22}C540 {y + 22} 530 204 556 204", k, 4)
    o += P("M590 160L628 182V226L590 248L552 226V182Z", k, 4, b) + P("M594 176L574 208H590L584 232L606 200H590Z", fill="#fff") + L(628, 204, 648, 204, k, 4)
    o += R(650, 110, 78, 188, "#fff", 12, k, 4) + "".join(R(662 + i * 19, 280 - h, 14, h, c, 3) for i, (h, c) in enumerate(((34, s), (58, b), (84, a))))
    return o + P("M664 174L682 156L696 164L716 134", k, 4)

def song(k, a, b, s):
    o = "".join(R(440 + i * 24, 128 - h / 2, 13, h, a if i % 3 else b, 6) for i, h in enumerate((30, 62, 96, 52, 118, 74, 40, 104, 66, 90, 48, 26)))
    o += P("M584 200V228M573 218l11 12l11 -12", s, 5) + R(462, 246, 244, 122, "#fff", 12)
    o += T(482, 280, "SCENE 1", 20, k, 800) + R(482, 294, 60, 11, a, 5) + R(552, 294, 128, 11, "#D6CCE4", 5) + R(482, 316, 48, 11, b, 5) + R(540, 316, 104, 11, "#D6CCE4", 5) + R(482, 338, 156, 11, "#D6CCE4", 5)
    return o

def sprite(name, x, y, w, h):
    b = base64.b64encode((ROOT / f"tools/covers/potionmixie/{name}.png").read_bytes()).decode()
    return f'<image x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{b}"/>'

def sparkle(x, y, r, c):
    q = r * .28
    return P(f"M{x:g} {y - r:g}Q{x + q:g} {y - q:g} {x + r:g} {y:g}Q{x + q:g} {y + q:g} {x:g} {y + r:g}Q{x - q:g} {y + q:g} {x - r:g} {y:g}Q{x - q:g} {y - q:g} {x:g} {y - r:g}Z", fill=c)

def potion(k, a, b, s):
    # A recipe from the game, drawn with its own sprites: Heart Berry + Star Dust = Starlove Charm.
    # The sprites have a solid background, so each sits in a slot of the same colour, as in the game.
    o = R(446, 62, 104, 104, "#FEF9FB", 22, k, 4) + sprite("HeartBerry", 456, 72, 84, 84)
    o += R(620, 62, 104, 104, "#FEF9FB", 22, k, 4) + sprite("StarDust", 630, 72, 84, 84)
    o += L(585, 100, 585, 128, a, 6) + L(571, 114, 599, 114, a, 6)
    o += P("M585 182V212M573 202l12 12l12 -12", k, 5)
    o += R(496, 224, 178, 150, "#FFFFFF", 26, k, 4) + sprite("StarLoveCharm", 516, 230, 138, 138)
    o += R(510, 356, 150, 36, a, 18) + T(585, 380, "Starlove Charm", 17, "#FFFFFF", 800, "middle")
    return o + sparkle(452, 214, 14, b) + sparkle(712, 206, 10, a) + sparkle(724, 318, 16, b) + sparkle(470, 312, 9, s)

# file name: (code/term, footer line, footer colour, alt, cover file OR drawing spec)
# drawing spec: (fn, background, ink, accent a, accent b, soft, label, title lines, subtitle)
D = lambda *x: x
CARDS = {
 "2110101": ("2110101 · Y1 S1", "Types, loops, functions, dicts, NumPy, classes", "#28527A", "Computer Programming",
   D(python, "#EEF4FA", "#1F3B57", "#4B8BBE", "#FFD04A", "#C9DCEB", "2110101", ["COMPUTER", "PROGRAMMING"], "Python · Grader · Past Papers")),
 "2110221": ("2110221 · Y1 S2", "Bits, CPU, Arduino, front-end, back-end, ML", "#A64B1D", "Computer Engineering Essentials",
   D(essentials, "#FFF3EA", "#4A2413", "#E2703A", "#F2B35E", "#FBD9C2", "2110221", ["COMPUTER", "ENGINEERING", "ESSENTIALS"], "Data · CPU · Web · ML")),
 "2102203": ("2102203 · Y2 S1", "Probability, distributions, inference", "#0F6A73", "Probability and Statistics for Electrical Engineering",
   D(probability, "#EAF7F7", "#0E3F46", "#3FA7AE", "#EE7B5B", "#BFE3E4", "2102203", ["PROBABILITY", "AND STATISTICS", "FOR EE"], "Distributions · Inference")),
 "2101553": ("2101553 · Y2 S1", "R data structures, statistics, MATLAB signals", "#3D4654", "Computer Applications in Transportation",
   D(transport, "#F3F1EA", "#353E4B", "#D9573F", "#3C8DBC", "#F2B84B", "2101553", ["COMPUTER", "APPLICATIONS IN", "TRANSPORTATION"], "R · MATLAB · Signals")),
 "2108564": ("2108564 · Y2 S1", "Pandas, maps, spatial SQL, point patterns", "#1F6B52", "Geospatial Data Science and Analysis",
   D(geospatial, "#F1F8F0", "#1B4537", "#2F8F6B", "#E8663D", "#D5EBDD", "2108564", ["GEOSPATIAL", "DATA SCIENCE", "AND ANALYSIS"], "GeoPandas · Folium · SQL")),
 "2209261": ("2209261 · Y2 S1", "Python, Pandas, text processing, LLMs", "#8C2F5B", "Basic Programming for NLP",
   D(nlp, "#FDF0F5", "#54203A", "#F08BB4", "#F7C873", "#F9CFE0", "2209261", ["BASIC", "PROGRAMMING", "FOR NLP"], "Strings · Tokens · Text")),
 "2102206": ("2102206 · Y2 S1", "MATLAB commands, functions, loops, Simulink", "#1C4E7C", "Introduction to Electrical Engineering",
   D(simulink, "#EFF5FB", "#173A5A", "#FF8A3D", "#5EB6E8", "#CFE3F3", "2102206", ["INTRODUCTION", "TO ELECTRICAL", "ENGINEERING"], "MATLAB · Simulink")),
 "2102208": ("2102208 · Y2 S1", "NumPy matrices, recursion, UTF-8 and LZW", "#5A3E9B", "Programming for Electrical Engineering",
   D(matrix, "#F4F0FC", "#33235E", "#6C4BC1", "#A48BE0", "#D9CDF4", "2102208", ["PROGRAMMING", "FOR ELECTRICAL", "ENGINEERING"], "NumPy · Matrices · Recursion")),
 "2110201": ("2110201 · Y2 S2", "Linear algebra for quantum computing", "#28348C", "Computer Engineering Mathematics I",
   D(quantum, "#EEF0FD", "#1E2660", "#4B5BD7", "#C04CB0", "#D3D8F8", "2110201", ["COMPUTER", "ENGINEERING", "MATH I"], "Qubits · Gates · Circuits")),
 "2110215": ("2110215 · Y2 S2", "Java OOP, inheritance, JavaFX, threads", "#B0452C", "Programming Methodology",
   D(uml, "#FFF4EE", "#3F2A4F", "#F4A259", "#F28FA0", "#A9C8EE", "2110215", ["PROGRAMMING", "METHODOLOGY"], "Java · OOP · JavaFX")),
 "2110203": ("2110203 · Y3 S1", "Signals, Fourier, optimization, A/B testing", "#7A2E8E", "Computer Engineering Mathematics II",
   D(signals, "#FAF1FC", "#432050", "#A64BC0", "#F0785A", "#E4CDEB", "2110203", ["COMPUTER", "ENGINEERING", "MATH II"], "Signals · Fourier · Statistics")),
 "2110200": ("2110200 · Y3 S1", "Number theory, counting, recurrences, proofs", "#8A5A00", "Discrete Structures",
   D(discrete, "#FFF9E8", "#4C3508", "#D9971A", "#C2452D", "#F8E3AE", "2110200", ["DISCRETE", "STRUCTURES"], "Counting · Recurrence · Proof")),
 "2110211": ("2110211 · Y3 S1", "C++ STL, stacks, queues, heaps, complexity", "#2D6A2F", "Introduction to Data Structure",
   D(heap, "#F1F8EC", "#234021", "#8CCB74", "#F6B73C", "#DCEFD0", "2110211", ["INTRODUCTION", "TO DATA", "STRUCTURE"], "C++ · STL · Heaps")),
 "2110251": ("2110251 · Y3 S1", "Boolean algebra, K-maps, combinational logic", "#2F4A5F", "Digital Computer Logic",
   D(kmap, "#F0F4F7", "#253A4A", "#E2574C", "#2E9C93", "#CAD6DF", "2110251", ["DIGITAL", "COMPUTER", "LOGIC"], "Boolean · K-map · MUX")),
 "2110446": ("2110446 · Y3 S2", "In progress", "#9C3A12", "Data Science and Data Engineering",
   D(pipeline, "#FFF2E9", "#3E2415", "#E4572E", "#F3A33C", "#8CC5BF", "2110446", ["DATA SCIENCE", "AND DATA", "ENGINEERING"], "Ingest · Process · Visualize")),
 "2107541": ("2107541 · Y3 S1", "Trees, SVM, regression, ensembles, MLP", "#1C5A43", "Machine Learning for Environmental Applications", "2107541"),
 "2107540": ("2107540 · Y3 S1", "SQL, Excel dashboards, Python data viz", "#23557F", "Data Science for Environments and Sustainability", "2107540"),
 "2110263": ("2110263 · Y3 S1", "Logic labs: ALU, flip-flops, counters, FSM", "#5B4185", "Digital Computer Logic Laboratory", "2110263"),
 "2110327": ("2110327 · Y3 S2", "In progress", "#7A1428", "Algorithm Design", "2110327"),
 "2110322": ("2110322 · Y3 S2", "In progress, Postgres with Docker", "#5C3A22", "Database Systems", "2110322"),
 "2110363": ("2110363 · Y3 S2", "In progress", "#1F6A4C", "Hardware Synthesis Laboratory I", "2110363"),
 "2110313": ("2110313 · Y3 S2", "In progress", "#2B3F5C", "Operating System and System Programs", "2110313"),
 "2110352": ("2110352 · Y3 S2", "In progress", "#2F5B85", "Computer and System Architecture", "2110352"),
 "2107543": ("2107543 · Y3 S2", "In progress", "#0E6B63", "Image Processing and Geospatial Analysis for Monitoring Environmental Quality", "2107543"),
 "2107542": ("2107542 · Y3 S2", "In progress", "#4C4A86", "Deep Learning and AI for Environmental Applications", "2107542"),
 "project-cooling": ("Predictive Cooling · 2110582", "ML forecast, MPC control, AI agents, Streamlit", "#1B2450", "Predictive Cooling for Data Centers", "p582"),
 "project-flowledger": ("2110582 - Bonus Score OCR - FlowLedger", "OCR, LLM checks, AI agents, order-to-cash", "#3E5A3F", "FlowLedger, AI order-to-cash", "p582b"),
 "project-turbidity": ("Lake Turbidity · 2107541", "Landsat bands, Random Forest, XGBoost, SHAP", "#7A5230", "Predicting Lake Water Turbidity from Landsat imagery", "p541"),
 "project-bangkok": ("Bangkok Sustainability · 2107540", "SQLite, pandas, PM2.5 and green space, K-Means", "#3F7A35", "Bangkok Sustainability, green space and PM2.5", "p540"),
 "project-potionmixie": ("PotionMixie · 2110215", "JavaFX game, OOP, Gradle, JUnit, TestFX", "#B8487A", "PotionMixie, a JavaFX potion-mixing game",
   D(potion, "#FFF0F6", "#5E1F45", "#D94F8E", "#F2B84B", "#F3B6D0", "JAVAFX GAME", ["POTION", "MIXIE"], "Merge · Mix · Deliver")),
 "project-songthesizr": ("SONG-THE-SIZR · 2209261", "Lyrics to scenes and drama scripts, Streamlit", "#5B2A86", "SONG-THE-SIZR, turns lyrics into scenes and drama scripts",
   D(song, "#2A1745", "#2A1745", "#FF7EB6", "#FFD166", "#C9B6F2", "NLP PROJECT", ["SONG-THE-", "SIZR"], "Lyrics to Drama Script")),
}

def picture(pic):
    if isinstance(pic, str):
        b = base64.b64encode((ROOT / f"tools/covers/{pic}.jpg").read_bytes()).decode()
        art = f'<image width="{W}" height="{PH}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b}"/>'
    else:
        fn, bg, k, a, b, s, label, lines, tag = pic
        ink = "#FFFFFF" if fn is song else k
        size = min(52, *(385 / width(l, 1, 800) for l in lines))
        lh = size * 1.14
        y = 214 - (len(lines) * lh) / 2 + size * .8
        art = R(0, 0, W, PH, bg) + T(34, y - size * .8 - 24, label, 26, ink if fn is not song else b, 700)
        art += "".join(T(34, y + i * lh, l, size, ink, 800) for i, l in enumerate(lines))
        art += T(34, y + (len(lines) - 1) * lh + 44, tag, 21, ink, 500) + fn(k, a, b, s)
    return art

def build(name, head, sub, foot, alt, pic):
    art = picture(pic)
    assert width(sub, 24, 500) < 650, name
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>{escape(alt)}</title>'
           f'<clipPath id="c"><rect width="{W}" height="{H}" rx="24"/></clipPath><g clip-path="url(#c)">{R(0, 0, W, H, foot)}{art}{R(0, PH, W, H - PH, foot)}'
           + T(32, 466, head, 29, "#FFFFFF", 800) + T(32, 499, sub, 24, "#FFFFFF", 500)
           + P("M700 484L724 460M704 460H724V480", "#FFFFFF", 4) + f'</g>{R(1.5, 1.5, W - 3, H - 3, "none", 23, foot, 3)}</svg>')
    (OUT / f"{name}.svg").write_text(svg)

def cover(name, out):
    """The card's picture alone, 760x428, for the top of a course repo's README."""
    alt, pic = CARDS[name][3], CARDS[name][4]
    (out / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{PH}" viewBox="0 0 {W} {PH}" role="img">'
                                     f'<title>{escape(alt)}</title>{picture(pic)}</svg>')

if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["--covers"]:      # python3 tools/make_cards.py --covers OUTDIR
        out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
        drawn = [n for n, c in CARDS.items() if not isinstance(c[4], str) and not n.startswith("project")]
        for n in drawn:
            cover(n, out)
        print(len(drawn), "covers"); sys.exit()
    OUT.mkdir(parents=True, exist_ok=True)
    for n, c in CARDS.items():
        build(n, *c)
    print(len(CARDS), "cards")
