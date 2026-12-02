"""Magnesia kuşbakışı canlandırmasının SVG'sini üretir.

Kullanım: python3 i18n/canlandirma/scene.py  ->  canlandirma/index.html içindeki
<!--SCENE-->...<!--/SCENE--> arasını yeniden yazar.

Konumlar kazı planlarına göre yaklaşıktır (1 birim = 10 m). Sanatsal bir
canlandırmadır; küçük yapılar okunabilsin diye bir miktar büyütülmüştür.
"""
import math, random, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
S = 3.6                      # px / birim
C, SN = math.cos(math.radians(30)), math.sin(math.radians(30))
OX, OY = 530, 205            # ekran ofseti

def P(x, y, z=0):
    return ((x - y) * C * S + OX, (x + y) * SN * S - z * S + OY)

def poly(pts, fill, extra=""):
    d = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return f'<polygon points="{d}" fill="{fill}"{extra}/>'

def shade(hexc, k):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: max(0, min(255, int(v * k)))
    return f"#{f(r):02x}{f(g):02x}{f(b):02x}"

def box(x, y, w, d, h, col, z=0):
    top = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)]
    left = [P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)]
    right = [P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)]
    return poly(left, shade(col, .86)) + poly(right, shade(col, .72)) + poly(top, col)

def roof_x(x, y, w, d, z, rh, col):
    """Uzun ekseni x yönünde beşik çatı."""
    yc = y + d / 2
    front = [P(x, y + d, z), P(x + w, y + d, z), P(x + w, yc, z + rh), P(x, yc, z + rh)]
    back = [P(x, y, z), P(x + w, y, z), P(x + w, yc, z + rh), P(x, yc, z + rh)]
    gable = [P(x + w, y, z), P(x + w, y + d, z), P(x + w, yc, z + rh)]
    return poly(back, shade(col, 1.08)) + poly(front, shade(col, .9)) + poly(gable, shade(col, .7))

def roof_y(x, y, w, d, z, rh, col):
    """Uzun ekseni y yönünde beşik çatı."""
    xc = x + w / 2
    left = [P(x, y, z), P(x, y + d, z), P(xc, y + d, z + rh), P(xc, y, z + rh)]
    right = [P(x + w, y, z), P(x + w, y + d, z), P(xc, y + d, z + rh), P(xc, y, z + rh)]
    gable = [P(x, y + d, z), P(x + w, y + d, z), P(xc, y + d, z + rh)]
    return poly(left, shade(col, 1.05)) + poly(right, shade(col, .72)) + poly(gable, shade(col, .86))

MARBLE, MARBLE2, ROOF, ROOF2 = "#efe6d6", "#e2d5bf", "#b5653a", "#9c5530"
HOUSE, PAVE, SAND = "#e6d3b3", "#ddcdb2", "#e8d4a8"

objs = []   # (sıralama anahtarı, gecikme, svg, sınıf)

GRP = [None]   # video için grup etiketi (site sahnesini etkilemez)
def add(key, delay, svg, cls="o"):
    objs.append((key, delay, svg, cls, GRP[0]))

# ---------- Anıtsal yapılar ----------
def stoa_x(x, y, w, d, delay):     # uzun ekseni x
    add(x + w + y + d, delay, box(x, y, w, d, .9, MARBLE2) + roof_x(x, y, w, d, .9, .5, ROOF))

def stoa_y(x, y, w, d, delay):
    add(x + w + y + d, delay, box(x, y, w, d, .9, MARBLE2) + roof_y(x, y, w, d, .9, .5, ROOF))

T0 = 3.2   # anıtların başlama zamanı (sn)

GRP[0] = "artemis"
# 1 Artemis kutsal alanı: avlu üç yanda stoa, batıya açık
add(70 + 34, T0 - .2, poly([P(68, 34), P(112, 34), P(112, 76), P(68, 76)], PAVE), "o flat")
stoa_x(70, 34, 42, 2, T0 + .1)            # kuzey
stoa_y(110, 36, 2, 38, T0 + .2)           # doğu
stoa_x(70, 74, 42, 2, T0 + .3)            # güney
# tapınak: platform, sütunlar, cella, çatı
tx, ty, tw, td = 86, 51, 10.5, 6.2
temple = box(tx - .8, ty - .8, tw + 1.6, td + 1.6, .55, MARBLE)
cols = []
nx, ny = 15, 8
for i in range(nx):
    for j in (0, ny - 1):
        cols.append((tx + i * (tw - .35) / (nx - 1), ty + j * (td - .35) / (ny - 1)))
for j in range(1, ny - 1):
    for i in (0, nx - 1):
        cols.append((tx + i * (tw - .35) / (nx - 1), ty + j * (td - .35) / (ny - 1)))
cols.sort(key=lambda c: c[0] + c[1])
inner = box(tx + 2, ty + 1.6, tw - 4, td - 3.2, 2.1, MARBLE2, .55)
back_cols = [c for c in cols if c[1] < ty + td / 2]
front_cols = [c for c in cols if c[1] >= ty + td / 2]
temple += "".join(box(cx, cy, .35, .35, 2.1, "#fbf6ec", .55) for cx, cy in back_cols)
temple += inner
temple += "".join(box(cx, cy, .35, .35, 2.1, "#fbf6ec", .55) for cx, cy in front_cols)
temple += box(tx - .1, ty - .1, tw + .2, td + .2, .35, MARBLE, 2.65)
temple += roof_x(tx - .1, ty - .1, tw + .2, td + .2, 3.0, 1.15, ROOF)
add(tx + tw + ty + td, T0 + .5, temple)
add(80 + 51, T0 + .8, box(79.5, 51.5, 3.4, 3.2, .8, MARBLE))                      # sunak
add(64 + 40, T0 + .9, box(64, 40, 4.5, 3, 1.6, MARBLE) + roof_y(64, 40, 4.5, 3, 1.6, .7, ROOF))  # propylon

GRP[0] = "agora"
# 2 Agora ve Zeus Sosipolis
T2 = T0 + 1.4
add(44 + 37, T2 - .2, poly([P(44, 37), P(64, 37), P(64, 53), P(44, 53)], PAVE), "o flat")
stoa_x(44, 37, 20, 1.6, T2)
stoa_y(44, 38.6, 1.6, 14.4, T2 + .1)
stoa_y(62.4, 38.6, 1.6, 7, T2 + .15)
stoa_x(44, 51.4, 20, 1.6, T2 + .2)
zx, zy = 52, 45.5
zeus = box(zx - .3, zy - .3, 3.2, 1.9, .45, MARBLE)
zeus += "".join(box(zx + i * .85, zy, .25, .25, 1.2, "#fbf6ec", .45) for i in range(4))
zeus += box(zx + .4, zy + .3, 2.2, 1.0, 1.2, MARBLE2, .45)
zeus += "".join(box(zx + i * .85, zy + 1.05, .25, .25, 1.2, "#fbf6ec", .45) for i in range(4))
zeus += roof_x(zx - .2, zy - .2, 3.0, 1.7, 1.65, .55, ROOF)
add(zx + 3 + zy + 1.7, T2 + .45, zeus)

GRP[0] = "basilica"
# 3 Çarşı bazilikası (kutsal alanın güneybatısı)
add(64 + 78 / 10 + 56 + 3, T2 + .9, box(64, 56, 7.8, 3, 1.6, MARBLE2) + roof_x(64, 56, 7.8, 3, 1.6, .9, ROOF2))

GRP[0] = "odeon"
# 4 Odeon (bazilikanın güneyi)
def cavea(cx, cy, r0, R, rows, face_deg, rise, col, span=200):
    out = ""
    for i in reversed(range(rows)):
        a, b = r0 + (R - r0) * i / rows, r0 + (R - r0) * (i + 1) / rows
        z = rise * (i + 1)
        pts = []
        for k in range(25):
            t = math.radians(face_deg + 180 - span / 2 + span * k / 24)
            pts.append(P(cx + b * math.cos(t), cy + b * math.sin(t), z))
        for k in reversed(range(25)):
            t = math.radians(face_deg + 180 - span / 2 + span * k / 24)
            pts.append(P(cx + a * math.cos(t), cy + a * math.sin(t), z))
        out += poly(pts, shade(col, .92 + .08 * (i % 2)))
    return out
od = cavea(67, 62.5, .8, 3.2, 5, 45, .3, MARBLE) + box(65.6, 63.6, 2.8, .7, 1.1, MARBLE2)
add(67 + 62.5 + 2, T2 + 1.2, od)

GRP[0] = "theatre"
# 5 Tiyatro (yamaçta)
th = cavea(27, 6, 1.6, 6.8, 10, 45, .34, MARBLE) + box(23, 10.2, 8, 1.3, 1.8, MARBLE2) + box(23, 10.2, 8, 1.3, .35, ROOF2, 1.8)
add(27 + 6 + 3, T2 + 1.6, th)

GRP[0] = "stadium"
# 6 Stadyum (kentin kuzeydoğusunda, yamaç eteği); yarım daire uç güneyde
sx, sy, L, W = 96, -30, 18.6, 3.6
st = poly([P(sx, sy), P(sx + W, sy), P(sx + W, sy + L - W / 2), P(sx, sy + L - W / 2)], SAND)
for i in range(4):          # batı tribünü (arkada)
    st += box(sx - 2.4 + i * .6, sy, .6, L - W / 2, .45 * (4 - i), MARBLE2)
st += cavea(sx + W / 2, sy + L - W / 2, W / 2, W / 2 + 2.4, 4, 270, .45, MARBLE2, span=180)
for i in range(4):          # doğu tribünü (önde)
    st += box(sx + W + (3 - i) * .6, sy, .6, L - W / 2, .45 * (4 - i), MARBLE)
add(sx + W + sy + L, T2 + 2.0, st)

GRP[0] = "gym"
# 7 Gymnasion (kuzey)
add(78 + 6 - 22 + 5, T2 + 2.4, box(78, -22, 7, 5, 1.0, MARBLE2) + roof_x(78, -22, 7, 1.2, 1.0, .5, ROOF) + roof_x(78, -18.2, 7, 1.2, 1.0, .5, ROOF))

GRP[0] = "houses"
# ---------- Konut dokusu ----------
rnd = random.Random(7)
reserved = [(66, 32, 114, 78), (42, 35, 66, 55), (62, 54, 73, 67), (18, 0, 36, 14)]
def free(x, y, w, d):
    return all(x + w < a or x > c or y + d < b or y > e for a, b, c, e in reserved)
BLK = 9
houses = []
for gx in range(2, 128, BLK):
    for gy in range(2, 108, BLK):
        for hx, hy in ((.6, .6), (4.4, .6), (.6, 4.4), (4.4, 4.4)):
            x, y = gx + hx, gy + hy
            w, d, h = rnd.uniform(2.6, 3.6), rnd.uniform(2.6, 3.6), rnd.uniform(.9, 1.6)
            if x + w > 128 or y + d > 108 or not free(x, y, w, d) or rnd.random() < .18:
                continue
            col = rnd.choice([HOUSE, "#ead9bb", "#e0caa6"])
            rf = roof_x if rnd.random() < .5 else roof_y
            delay = 1.6 + (x + y) / 240 * 1.4
            add(x + w + y + d, delay, box(x, y, w, d, h, col) + rf(x, y, w, d, h, .7, rnd.choice([ROOF, ROOF2, "#c0703f"])), "o h")

GRP[0] = "trees"
# ---------- Zeytinlikler ----------
def tree(x, y, r=1.1):
    bx, by = P(x, y)
    return (f'<rect x="{bx - 1:.1f}" y="{by - 6:.1f}" width="2" height="6" fill="#7a6142"/>'
            f'<ellipse cx="{bx:.1f}" cy="{by - 9:.1f}" rx="{r * 6.5:.1f}" ry="{r * 5:.1f}" fill="{rnd.choice(["#8f9a5c", "#7f8c50", "#9aa466"])}"/>')
for _ in range(170):
    x, y = rnd.uniform(-40, 175), rnd.uniform(-45, 150)
    if -4 < x < 134 and -4 < y < 114:
        continue
    if 90 < x < 108 and -34 < y < -8 or 74 < x < 89 and -26 < y < -14:
        continue
    if not (-40 < x - y < 170):
        continue
    add(x + y, .5 + rnd.random() * .8, tree(x, y, rnd.uniform(.8, 1.3)), "o t")

GRP[0] = "walls"
# ---------- Surlar ----------
def wall(x1, y1, x2, y2, delay):
    n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(n):
        ax, ay = x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n
        bx, by = x1 + (x2 - x1) * (i + 1) / n, y1 + (y2 - y1) * (i + 1) / n
        x, y = min(ax, bx) - .4, min(ay, by) - .4
        w, d = abs(bx - ax) + .8, abs(by - ay) + .8
        add(x + w + y + d, delay + i * .02, box(x, y, w, d, 1.2, "#cdb894"), "o w")
    for i in range(0, n + 1, 5):
        tx_, ty_ = x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n
        add(tx_ + ty_ + 3, delay + i * .02, box(tx_ - 1, ty_ - 1, 2, 2, 2.2, "#c4ad86"), "o w")
for seg, dl in (((0, 0, 130, 0), .9), ((130, 0, 130, 110), 1.1), ((0, 110, 130, 110), 1.1), ((0, 0, 0, 110), .9)):
    wall(*seg, dl)

GRP[0] = None
objs.sort(key=lambda o: o[0])

# ---------- Zemin, nehir, sokaklar, dağ ----------
def path(pts):
    return "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)

plain = '<rect x="0" y="230" width="1120" height="480" fill="#d6cc9f"/>'
ground = poly([P(-8, -8), P(138, -8), P(138, 118), P(-8, 118)], "#cfc496")
ground += poly([P(0, 0), P(130, 0), P(130, 110), P(0, 110)], "#e9dcc0", ' class="city-ground"')
streets = ""
for gx in range(2, 130, BLK):
    streets += f'<path d="{path([P(gx, 0), P(gx, 110)])}"/>'
for gy in range(2, 110, BLK):
    streets += f'<path d="{path([P(0, gy), P(130, gy)])}"/>'
river_pts = [(160, -80), (145, -40), (137, -5), (138, 30), (135, 70), (140, 110), (134, 170)]
river = path([P(x, y) for x, y in river_pts])

def ridge(pts, col):
    return f'<path d="M{pts[0][0]},{pts[0][1]} ' + " ".join(f"L{a},{b}" for a, b in pts[1:]) + f' Z" fill="{col}"/>'
mount = ridge([(-20, 330), (60, 200), (170, 150), (260, 95), (340, 70), (430, 110), (520, 90), (610, 140), (720, 120), (830, 175), (930, 165), (1040, 220), (1140, 260), (1140, 360), (-20, 360)], "#b8b08a")
mount += ridge([(-20, 300), (110, 230), (220, 190), (330, 160), (450, 175), (560, 150), (700, 200), (820, 215), (950, 240), (1140, 290), (1140, 380), (-20, 380)], "#c6bf98")
x0, y0 = 340, 210

# numaralı işaretler: (no, x, y, z, bağlantı)
markers = [(1, 91, 54, 6.5, "../yapilar/artemis-tapinagi/"), (2, 54, 45, 4.5, "../yapilar/agora/"),
           (3, 68, 57.5, 4, None), (4, 67, 62.5, 3.6, "../yapilar/tiyatro/"), (5, 25, 4, 6.5, "../yapilar/tiyatro/"),
           (6, 98, -20, 4.2, "../yapilar/stadyum/"), (7, 81.5, -19.5, 3.4, None), (8, 135, 30, 2.2, None), (9, None, None, None, None)]
mk = ""
for no, x, y, z, href in markers:
    if no == 9:
        mx, my = 330, 110
        dl = T2 + 3.0
    else:
        mx, my = P(x, y, z)
        dl = {1: T0 + 1.1, 2: T2 + .8, 3: T2 + 1.1, 4: T2 + 1.4, 5: T2 + 1.9, 6: T2 + 2.3, 7: T2 + 2.6, 8: T2 + 2.8}[no]
    g = (f'<g class="mk" data-n="{no}" style="--d:{dl:.2f}s"><line x1="{mx:.1f}" y1="{my:.1f}" x2="{mx:.1f}" y2="{my - 18:.1f}"/>'
         f'<circle cx="{mx:.1f}" cy="{my - 30:.1f}" r="12"/><text x="{mx:.1f}" y="{my - 25.5:.1f}">{no}</text></g>')
    mk += f'<a href="{href}">{g}</a>' if href else g

body = "".join(f'<g class="{cls}" style="--d:{dl:.2f}s">{svg}</g>' for _, dl, svg, cls, _g in objs)
svg = f'''<svg class="scene" viewBox="0 0 1120 640" role="img" aria-labelledby="scene-title">
<title id="scene-title">MAGNESIA</title>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3e2c4"/><stop offset="1" stop-color="#f6efe4"/></linearGradient></defs>
<rect x="0" y="0" width="1120" height="640" fill="url(#sky)"/>
<g class="sun"><circle cx="930" cy="80" r="46" fill="#f2c27f" opacity=".55"/><circle cx="930" cy="80" r="28" fill="#f4b867" opacity=".8"/></g>
{plain}<g class="mount">{mount}</g>
<g class="ground">{ground}</g>
<g class="streets">{streets}</g>
<path class="river" d="{river}"/><path class="river flow" d="{river}"/>
<g class="build">{body}</g>
<g class="cloud c1"><ellipse cx="200" cy="60" rx="70" ry="16"/><ellipse cx="240" cy="48" rx="40" ry="14"/></g>
<g class="cloud c2"><ellipse cx="700" cy="40" rx="60" ry="13"/><ellipse cx="735" cy="30" rx="34" ry="12"/></g>
<g class="markers">{mk}</g>
</svg>'''

if __name__ == "__main__":
    p = ROOT / "canlandirma" / "index.html"
    src = p.read_text(encoding="utf-8")
    src = re.sub(r"<!--SCENE-->.*?<!--/SCENE-->", lambda m: "<!--SCENE-->" + svg + "<!--/SCENE-->", src, flags=re.S)
    p.write_text(src, encoding="utf-8")
    print("sahne yazıldı:", len(objs), "nesne,", len(svg) // 1024, "KB")
