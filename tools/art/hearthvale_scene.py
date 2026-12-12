"""A mock Hearthvale screen (480x270, shown at 2x) built from the batch's sprites, with placement checks."""
import os, sys
from PIL import Image
from scale_sheet import ground, T, VW, VH
from sheets import OUT, scale

PATH = lambda x, y: y in (9, 10) or (x in (18, 19) and y <= 9) or (x in (4, 5) and 10 <= y <= 14) \
    or (x in (19, 20, 21, 22, 23) and 11 <= y <= 12)
WATER = lambda x, y: y >= 15 and x <= 12

def footprint(s, x, y):
    """Opaque columns of the sprite's bottom row, in screen pixels: (x0, x1, y)."""
    a = s.getchannel("A")
    cols = [i for i in range(s.width) if any(a.getpixel((i, s.height - 1 - k)) for k in range(2))]
    return x + cols[0], x + cols[-1], y

def check(placed):
    problems = []
    for name, s, x, y in placed:
        x0, x1, by = footprint(s, x, y)
        for px in range(x0, x1 + 1, 4):
            if WATER(round(px / 16), round(by / 16)) or WATER(px // 16, by // 16):
                problems.append(f"{name} stands in water at ({px}, {by})")
                break
    boxes = [(n, x, y - min(s.height, 12), x + s.width, y) for n, s, x, y in placed]
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                problems.append(f"{a[0]} and {b[0]} overlap at the base")
    return problems

def scene():
    im = ground(30, 17, PATH, WATER).crop((0, 0, VW, VH))
    H = lambda n: T(f"hearthvale/{n}.png")
    C = lambda n, d="south": T(f"hearthvale/characters/{n}_{d}.png")
    objects = [("cottage_blue", 0, 142), ("barrel", 66, 142), ("inn", 86, 142), ("lamp_post", 168, 142),
               ("mayors_hall", 186, 142), ("quest_board", 268, 140), ("lamp_post", 306, 142), ("cottage_red", 322, 142),
               ("smithy", 396, 142), ("well", 232, 214), ("market_stall", 150, 214), ("crate", 132, 214),
               ("signpost", 104, 196), ("flowers", 40, 200), ("bush", 60, 214),
               ("elders_lodge", 404, 262), ("teepee_red", 352, 262), ("teepee_blue", 250, 236), ("fire_pit", 400, 222),
               ("drying_rack", 312, 262), ("training_dummy", 288, 262), ("cow", 236, 262)]
    trees = [(200, 262), (464, 180)]
    placed = [(n, H(n), x, y - H(n).height) for n, x, y in objects]
    placed += [("oak_tree", T("oak_tree.png"), x, y - T("oak_tree.png").height) for x, y in trees]
    placed = [(n, s, x, y + s.height) for n, s, x, y in placed]  # (name, sprite, left, bottom)
    problems = check(placed)
    for n, s, x, y in sorted(placed, key=lambda p: p[3]):
        im.alpha_composite(s, (x, y - s.height))
    for n, d, x, y in [("hero", "south", 300, 168), ("pip", "west", 322, 168), ("bram", "south", 140, 172),
                       ("hilde", "east", 100, 168), ("wenna", "south", 392, 244), ("gorrin", "south", 226, 168),
                       ("guard", "south", 200, 172), ("farmer", "east", 360, 200)]:
        im.alpha_composite(C(n, d), (x - 16, y - 32))
    return im, problems

if __name__ == "__main__":
    im, problems = scene()
    scale(im, 2).save(os.path.join(OUT, "hearthvale-mock.png"))
    print("\n".join(problems) or "placement ok")
    sys.exit(1 if problems else 0)
