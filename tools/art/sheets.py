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
    """Old sprites (top of each pair) and what replaced them (bottom)."""
    A = lambda p: Image.open(os.path.join(ROOT, "art", p)).convert("RGBA")
    B = lambda p: Image.open(os.path.join(ROOT, "assets", "textures", p)).convert("RGBA")
    pairs = [
        [("2022/player.png", "player.png"), ("2022/house.png", "house.png"), ("2022/teepee.png", "teepee.png"),
         ("2022/double_teepee.png", "double_teepee.png"), ("2022/oak_tree.png", "oak_tree.png")],
        [("2012/Rock1.png", "objects/rock.png"), ("2012/RockHouse1.png", "objects/mine_entrance.png"),
         ("2012/EyeBall.png", "enemies/eyeball.png"), ("2012/Sword.png", "items/sword.png"),
         ("2012/Bow.png", "items/bow.png"), ("2012/Coins_Gold.png", "items/coins.png"),
         ("2012/Potion_Red.png", "items/potion_red.png"), ("2012/Potion_Blue.png", "items/potion_blue.png")],
    ]
    rows = []
    for g in pairs:
        rows.append(row([scale(A(a), 3) for a, _ in g]))
        rows.append(row([scale(B(b), 3) for _, b in g]))
    return column(rows, gap=8)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    swatch().save(os.path.join(OUT, "palette.png"))
    before_after().save(os.path.join(OUT, "recoloured.png"))
