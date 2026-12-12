"""Size rules: a mock game screen at the virtual resolution, plus the size classes."""
import os
from PIL import Image, ImageDraw
from palette import NAMED as P
from sheets import ROOT, OUT, BG, scale

T = lambda p: Image.open(os.path.join(ROOT, "assets", "textures", p)).convert("RGBA")
VW, VH, GRID = 480, 270, 16

def screen(grid=True):
    im = Image.new("RGBA", (VW, VH))
    grass, tuft, water, cobble = T("tiles/grass.png"), T("tiles/tuft.png"), T("tiles/water.png"), T("tiles/cobblestone.png")
    for x in range(0, VW, 32):
        for y in range(0, VH, 32):
            im.alpha_composite(grass, (x, y))
            if (x * 7 + y * 3) % 5 == 0:
                im.alpha_composite(tuft, (x, y))
    for x in range(0, VW, 32):
        im.alpha_composite(cobble, (x, 160))
        im.alpha_composite(water, (x, 240))
    for x in range(0, 192, 32):
        im.alpha_composite(cobble, (192, 192 + 0 * x))
    put = lambda s, x, y: im.alpha_composite(s, (x, y - s.height))  # y = bottom edge
    put(T("house.png"), 32, 144)
    put(T("house.png"), 128, 144)
    put(T("oak_tree.png"), 224, 152)
    put(T("teepee.png"), 304, 144)
    put(T("double_teepee.png"), 368, 144)
    put(T("objects/rock.png"), 400, 232)
    put(T("objects/rock_house.png"), 32, 240)
    hero = T("player.png").crop((0, 0, 14, 25))
    put(hero, 241, 186)
    npc = T("characters/hero_2012.png").crop((0, 0, 16, 23))
    put(npc, 272, 185)
    put(T("enemies/eyeball.png"), 336, 232)
    if grid:
        d = ImageDraw.Draw(im)
        for x in range(0, VW, GRID):
            for y in range(0, VH, 2):
                if y % 4 == 0:
                    im.putpixel((x, y), P["ink"] + (255,))
        for y in range(0, VH, GRID):
            for x in range(0, VW, 4):
                im.putpixel((x, y), P["ink"] + (255,))
    return im

def size_classes():
    classes = [("tile", 16, 16), ("icon", 16, 16), ("hero", 16, 32), ("Curator", 16, 32),
               ("small foe", 24, 24), ("medium foe", 32, 32), ("large foe", 48, 48), ("boss", 96, 96),
               ("touch target", 36, 36)]
    k = 3
    w = sum(c[1] * k + 24 for c in classes) + 16
    out = Image.new("RGBA", (w, 96 * k + 40), BG + (255,))
    d = ImageDraw.Draw(out)
    x = 16
    hero = scale(T("player.png").crop((0, 0, 14, 25)), k)
    for name, cw, ch in classes:
        y = 96 * k + 8 - ch * k
        d.rectangle([x, y, x + cw * k - 1, y + ch * k - 1], outline=P["ash"])
        if name == "hero":
            out.alpha_composite(hero, (x + k, y + 7 * k))
        if name == "icon":
            out.alpha_composite(scale(T("items/sword.png"), k), (x, y))
        if name == "tile":
            out.alpha_composite(scale(T("tiles/grass.png").crop((0, 0, 16, 16)), k), (x, y))
        if name == "Curator":
            d.rectangle([x + 4 * k, y + 2 * k, x + 11 * k, y + 8 * k], fill=P["ice"])
            d.rectangle([x + 3 * k, y + 8 * k, x + 12 * k, y + 32 * k - 1], fill=P["dusk"])
            d.rectangle([x + 5 * k, y + 4 * k, x + 6 * k - 1, y + 5 * k - 1], fill=P["flame"])
            d.rectangle([x + 9 * k, y + 4 * k, x + 10 * k - 1, y + 5 * k - 1], fill=P["flame"])
        if name == "medium foe":
            e = scale(T("enemies/eyeball.png").resize((24, 32), Image.NEAREST), 1)
            out.alpha_composite(scale(T("enemies/eyeball.png").crop((0, 0, 49, 64)).resize((25, 32), Image.NEAREST), k), (x + 3 * k, y))
        d.text((x, 96 * k + 14), name, fill=P["bone"])
        d.text((x, 96 * k + 26), f"{cw}x{ch}", fill=P["ash"])
        x += cw * k + 24
    return out

if __name__ == "__main__":
    scale(screen(), 2).save(os.path.join(OUT, "screen-mock.png"))
    size_classes().save(os.path.join(OUT, "sizes.png"))
