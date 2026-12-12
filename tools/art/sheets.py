"""Build the art-direction images in docs/images/."""
import os, sys
from PIL import Image, ImageDraw
from palette import RAMPS, NAMED, hex_rgb
from recolour import recolour

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "docs", "images")
BG = NAMED["shadow"]

def swatch():
    cell, pad = 48, 8
    w = pad + 6 * (cell + 4)
    rows = list(RAMPS.items())
    img = Image.new("RGB", (w + 150, pad + len(rows) * (cell + 22) ), BG)
    d = ImageDraw.Draw(img)
    for r, (ramp, cols) in enumerate(rows):
        y = pad + r * (cell + 22)
        for i, (name, h) in enumerate(cols):
            x = pad + i * (cell + 4)
            d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=hex_rgb(h))
            d.text((x, y + cell + 2), name, fill=NAMED["ash"])
        d.text((w + 10, y + cell // 2 - 6), ramp, fill=NAMED["bone"])
    return img

def scale(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)

def row(images, gap=4, bg=BG):
    w = sum(i.width for i in images) + gap * (len(images) + 1)
    h = max(i.height for i in images) + 2 * gap
    out = Image.new("RGBA", (w, h), bg + (255,))
    x = gap
    for i in images:
        out.alpha_composite(i.convert("RGBA"), (x, h - gap - i.height))
        x += i.width + gap
    return out

def column(images, gap=4, bg=BG):
    w = max(i.width for i in images) + 2 * gap
    h = sum(i.height for i in images) + gap * (len(images) + 1)
    out = Image.new("RGBA", (w, h), bg + (255,))
    y = gap
    for i in images:
        out.alpha_composite(i.convert("RGBA"), (gap, y))
        y += i.height + gap
    return out

def tile(im, n=3):
    out = Image.new("RGBA", (im.width * n, im.height * n))
    for x in range(n):
        for y in range(n):
            out.paste(im, (x * im.width, y * im.height))
    return out

def before_after():
    from import_ import JOBS
    A = lambda p: Image.open(os.path.join(ROOT, "art", p))
    B = lambda p: Image.open(os.path.join(ROOT, "assets", "textures", p))
    groups = [JOBS[:7], JOBS[7:11], JOBS[11:17], JOBS[17:]]
    rows = []
    for g in groups:
        prep = lambda im, dst: tile(im, 2) if dst.startswith("tiles/") and im.width <= 32 else im
        rows.append(row([scale(prep(A(s), d), 3) for s, d, _ in g]))
        rows.append(row([scale(prep(B(d), d), 3) for s, d, _ in g]))
    return column(rows, gap=8)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    scale(swatch(), 1).save(os.path.join(OUT, "palette.png"))
    before_after().save(os.path.join(OUT, "recoloured.png"))
