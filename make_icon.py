# DraveSplitser - eigen icoon (Pillow, geldige .ico). Een golf die zich splitst in drie gekleurde lijnen.
import math, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
os.makedirs(A, exist_ok=True)
F = 4                                   # groot tekenen en dan verkleinen = gladde lijnen
S = 512
im = Image.new("RGBA", (S * F, S * F), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
P = lambda pts: [(x * F, y * F) for x, y in pts]
R = lambda b: tuple(v * F for v in b)


def penseel(pts, kleur, dik=9):
    """Ronde kwast langs de lijn: geen kartels."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for j in range(n + 1):
            x, y = x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n
            d.ellipse(R((x - dik, y - dik, x + dik, y + dik)), fill=kleur)
d.rounded_rectangle(R((16, 16, S - 16, S - 16)), radius=96 * F, fill=(34, 27, 52, 255), outline=(127, 119, 221, 255), width=14 * F)
# de golf links (het hele liedje)
pts = []
for i in range(0, 181):
    x = 70 + i
    y = S / 2 + math.sin(i / 11.0) * 60 * math.sin(math.pi * i / 180)
    pts.append((x, y))
penseel(pts, (236, 232, 245, 255))
# splitst in drie
kleuren = [(240, 200, 80, 255), (90, 200, 190, 255), (230, 110, 160, 255)]
for k, dy in enumerate((-120, 0, 120)):
    lijn = []
    for i in range(0, 191):
        t = i / 190.0
        x = 250 + i
        basis = S / 2 + dy * (3 * t * t - 2 * t * t * t)
        lijn.append((x, basis + math.sin(i / (6.0 + 3 * k)) * 16 * t))
    penseel(lijn, kleuren[k])
    d.ellipse(R((x - 14, lijn[-1][1] - 14, x + 14, lijn[-1][1] + 14)), fill=kleuren[k])
d.ellipse(R((232, S / 2 - 22, 276, S / 2 + 22)), fill=(181, 156, 255, 255))
im = im.resize((S, S), Image.LANCZOS)
im.save(os.path.join(A, "icon_512.png"))
im.resize((256, 256), Image.LANCZOS).save(os.path.join(A, "logo_t.png"))
im.save(os.path.join(A, "icon.ico"), format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("icoon klaar")

# vinkje voor de keuzevakjes (wit, met dikke ronde lijn) en een mapje-icoon in dezelfde stijl
V = 56 * F
vk = Image.new("RGBA", (V, V), (0, 0, 0, 0))
dv = ImageDraw.Draw(vk)
pts = [(12 * F, 29 * F), (23 * F, 40 * F), (44 * F, 16 * F)]
dv.line(pts, fill=(255, 255, 255, 255), width=8 * F, joint="curve")
for x, y in pts:
    dv.ellipse((x - 4 * F, y - 4 * F, x + 4 * F, y + 4 * F), fill=(255, 255, 255, 255))
vk.resize((56, 56), Image.LANCZOS).save(os.path.join(A, "vinkje.png"))

M = 64 * F
mp = Image.new("RGBA", (M, M), (0, 0, 0, 0))
dm = ImageDraw.Draw(mp)
kl = (236, 232, 245, 255)
dm.rounded_rectangle((6 * F, 14 * F, 30 * F, 24 * F), radius=3 * F, fill=kl)                       # lipje
dm.rounded_rectangle((6 * F, 20 * F, 58 * F, 52 * F), radius=5 * F, outline=kl, width=5 * F)      # map
mp.resize((64, 64), Image.LANCZOS).save(os.path.join(A, "map.png"))
print("vinkje en map klaar")
