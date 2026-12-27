"""Dibuja el arte pixelado original de la invitación en img/.  Uso: python dibujar_sprites.py"""
import math, random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SALIDA = Path(__file__).parent / "img"
TINTA = (62, 44, 74, 255)

class Sprite:
    def __init__(self, w, h):
        self.im = Image.new("RGBA", (w, h))
    def forma(self, tipo, xy, base, sombra=None, luz=None, borde=True):
        """Pinta una forma con sombra abajo-derecha, luz arriba-izquierda y contorno."""
        m = Image.new("L", self.im.size)
        getattr(ImageDraw.Draw(m), tipo)(xy, fill=255)
        if borde:
            self.im.paste(TINTA, mask=m.filter(ImageFilter.MaxFilter(3)))
        self.im.paste(base, mask=m)
        for color, d in ((sombra, -2), (luz, 2)):
            if color:
                corrida = Image.new("L", m.size)
                corrida.paste(m, (d, d))
                self.im.paste(color, mask=ImageChops.subtract(m, corrida))
        return m
    def px(self, color, *puntos):
        for p in puntos:
            self.im.putpixel(p, color)
    def cara(self, x1, x2, y, boca=True):
        d = ImageDraw.Draw(self.im)
        for x in (x1, x2):
            d.rectangle((x, y, x + 2, y + 3), fill=TINTA)
            self.px((255, 255, 255, 255), (x, y), (x, y + 1))
        rubor = (244, 140, 150, 255)
        d.rectangle((x1 - 3, y + 4, x1 - 1, y + 5), fill=rubor)
        d.rectangle((x2 + 3, y + 4, x2 + 5, y + 5), fill=rubor)
        c = (x1 + x2 + 2) // 2
        if boca:
            self.px(TINTA, (c - 1, y + 4), (c, y + 5), (c + 1, y + 4))
    def guardar(self, nombre):
        self.im.save(SALIDA / nombre)

def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

def sonajin():
    """Caracol cuya concha es una sonaja."""
    s = Sprite(48, 44)
    s.forma("ellipse", (5, 32, 43, 41), rgb("8fd6b4"), rgb("5fae93"), rgb("b9efcf"))
    s.forma("rectangle", (8, 11, 9, 20), rgb("8fd6b4"))
    s.forma("rectangle", (18, 11, 19, 20), rgb("8fd6b4"))
    s.forma("ellipse", (6, 7, 11, 12), rgb("ffd98a"))
    s.forma("ellipse", (16, 7, 21, 12), rgb("ffd98a"))
    s.forma("ellipse", (20, 9, 44, 34), rgb("f7a072"), rgb("d97757"), rgb("ffc59e"))
    d = ImageDraw.Draw(s.im)
    d.ellipse((25, 14, 39, 29), outline=rgb("fff3d6"), width=2)
    s.forma("ellipse", (30, 19, 34, 24), rgb("ffd98a"))
    s.forma("ellipse", (4, 18, 24, 37), rgb("8fd6b4"), rgb("5fae93"), rgb("b9efcf"))
    s.cara(8, 17, 25)
    s.guardar("sonajin.png")

def cobijin():
    """Polilla envuelta en una cobija de parches."""
    s = Sprite(52, 44)
    lila, osc, cla = rgb("b9a2e8"), rgb("8c74c4"), rgb("dccfff")
    for x in (2, 32):
        s.forma("ellipse", (x, 9, x + 17, 28), lila, osc, cla)
        s.forma("ellipse", (x + 2, 25, x + 15, 38), rgb("f6b7c8"), rgb("d98aa4"))
        s.forma("rectangle", (x + 6, 15, x + 11, 20), rgb("ffe3a3"))
    d = ImageDraw.Draw(s.im)
    d.line((20, 9, 14, 2), fill=TINTA, width=2)
    d.line((31, 9, 37, 2), fill=TINTA, width=2)
    s.forma("ellipse", (11, 1, 14, 4), rgb("ffe3a3"))
    s.forma("ellipse", (37, 1, 40, 4), rgb("ffe3a3"))
    m = s.forma("rounded_rectangle", (15, 21, 36, 41), rgb("a8d8ea"), rgb("76aecb"))
    parches = Image.new("RGBA", s.im.size)
    p = ImageDraw.Draw(parches)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2:
                p.rectangle((15 + i * 6, 22 + j * 6, 20 + i * 6, 27 + j * 6), fill=rgb("fdf3dc"))
    s.im.paste(parches, mask=ImageChops.multiply(m, parches.getchannel("A")))
    s.forma("ellipse", (13, 8, 38, 28), rgb("fff6e6"), rgb("e6d3c4"))
    s.cara(18, 30, 16)
    s.guardar("cobijin.png")

def biberin():
    """Biberón de leche con patitas."""
    s = Sprite(40, 48)
    s.forma("ellipse", (9, 39, 17, 45), rgb("f7a072"), rgb("d97757"))
    s.forma("ellipse", (22, 39, 30, 45), rgb("f7a072"), rgb("d97757"))
    s.forma("ellipse", (2, 24, 9, 34), rgb("8cc8ec"), rgb("5f9bc9"))
    s.forma("ellipse", (30, 24, 37, 34), rgb("8cc8ec"), rgb("5f9bc9"))
    s.forma("ellipse", (16, 2, 23, 10), rgb("ffcf9f"), rgb("e8a878"))
    s.forma("rounded_rectangle", (12, 8, 27, 14), rgb("ffcf9f"), rgb("e8a878"))
    s.forma("rounded_rectangle", (6, 17, 33, 41), rgb("fffaf0"), rgb("dcd6ea"))
    s.forma("rounded_rectangle", (8, 13, 31, 18), rgb("8cc8ec"), rgb("5f9bc9"), rgb("c6e8fb"))
    ImageDraw.Draw(s.im).rectangle((7, 35, 32, 36), fill=rgb("8cc8ec"))
    s.cara(12, 24, 24)
    s.guardar("biberin.png")

def huevo():
    """Huevo de tela con costura, corazón y botones."""
    s = Sprite(48, 58)
    m = Image.new("L", s.im.size)
    for y in range(3, 55):
        t = (y - 29) / 26
        r = 21 * math.sqrt(max(0, 1 - t * t)) * (1 + .16 * t)
        ImageDraw.Draw(m).line((round(24 - r * .92), y, round(23 + r * .92), y), fill=255)
    s.im.paste(TINTA, mask=m.filter(ImageFilter.MaxFilter(3)))
    s.im.paste(rgb("dccfff"), mask=m)
    banda = Image.new("L", m.size)
    ImageDraw.Draw(banda).rectangle((0, 27, 48, 42), fill=255)
    s.im.paste(rgb("ffe3a3"), mask=ImageChops.multiply(m, banda))
    corrida = Image.new("L", m.size)
    corrida.paste(m, (-4, -3))
    borde = ImageChops.subtract(m, corrida)
    s.im.paste(rgb("a992dc"), mask=borde)
    s.im.paste(rgb("e6b96f"), mask=ImageChops.multiply(borde, banda))
    for x in range(48):
        for y in (26, 43):
            if x % 4 < 2 and m.getpixel((x, y)):
                s.px(rgb("8c74c4"), (x, y))
    for f, fila in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for c, v in enumerate(fila):
            if v == "1":
                s.px(rgb("ee7f93"), (20 + c, 32 + f))
    d = ImageDraw.Draw(s.im)
    d.rectangle((15, 11, 17, 17), fill=(255, 255, 255, 255))
    d.rectangle((18, 9, 20, 11), fill=(255, 255, 255, 255))
    s.guardar("huevo.png")

def paisaje():
    """Pradera al amanecer, 180x320 (vertical)."""
    random.seed(7)
    w, h = 180, 320
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    cielo = [rgb(c) for c in ("9fd8e8", "b7e3e6", "d2ecdf", "ecefd4", "fde8c4", "fdd5b5")]
    for y in range(h):
        t = min(y / 200 * 5, 4.999)
        for x in range(w):
            # tramado en damero cerca del cambio de color
            i = int(t) + (1 if t % 1 > .75 and (x + y) % 2 else 0)
            im.putpixel((x, y), cielo[i])
    d.ellipse((112, 128, 156, 172), fill=rgb("fff6dc"))
    for cx, cy, k in ((34, 44, 1), (138, 78, 1.2), (52, 124, .8)):
        for dx, dy, r in ((-14, 3, 7), (-4, -2, 10), (9, 1, 8), (18, 4, 5)):
            r *= k
            d.ellipse((cx + dx * k - r, cy + dy * k - r, cx + dx * k + r, cy + dy * k + r), fill=rgb("fffdf5"))
        d.rectangle((cx - 24 * k, cy + 6 * k, cx + 26 * k, cy + 14 * k), fill=im.getpixel((2, int(cy + 10 * k))))
    for base, amp, onda, fase, color in ((188, 14, 38, 0, "a9cfd0"), (212, 10, 27, 2, "8cc7a8"), (238, 7, 33, 4, "72b58c")):
        for x in range(w):
            y = round(base + amp * math.sin(x / onda + fase))
            d.line((x, y, x, h), fill=rgb(color))
            d.line((x, y, x, y + 1), fill=rgb("d9f0c8"))
    for _ in range(150):
        x, y = random.randrange(3, w - 3), random.randrange(252, h - 3)
        d.point([(x - 1, y - 1), (x, y), (x + 1, y - 1)], fill=rgb("4f9473"))
    for _ in range(26):
        x, y = random.randrange(4, w - 4), random.randrange(256, h - 4)
        c = rgb(random.choice(("fff6dc", "f6b7c8", "dccfff")))
        d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=c)
        d.point((x, y), fill=rgb("f7a072"))
    im.convert("RGB").save(SALIDA / "paisaje.png")

SALIDA.mkdir(exist_ok=True)
for f in (sonajin, cobijin, biberin, huevo, paisaje):
    f()
