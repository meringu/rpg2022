"""One mood image per area: palette-only paintings at 240x135, shown at 2x.

These set colour, light and shapes for each area. They are not level layouts.
"""
import math, os, random
from PIL import Image, ImageDraw
from palette import NAMED as P
from sheets import ROOT, OUT, scale, BG

W, H = 240, 135
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

def canvas(c="ink"):
    im = Image.new("RGB", (W, H), P[c])
    return im, ImageDraw.Draw(im)

def gradient(im, y0, y1, names, x0=0, x1=W):
    """Vertical ordered-dither gradient through the named colours."""
    px = im.load()
    n = len(names) - 1
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1) * n
        i = min(int(t), n - 1)
        f = t - i
        for x in range(x0, x1):
            px[x, y] = P[names[i + 1]] if f * 16 > BAYER[y % 4][x % 4] + 0.5 else P[names[i]]

def dither_rect(im, box, a, b, level=8):
    px = im.load()
    x0, y0, x1, y1 = box
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            px[x, y] = P[b] if BAYER[y % 4][x % 4] < level else P[a]

def tree(d, x, y, r, dark="pine", mid="moss", light="leaf", trunk="bark"):
    d.rectangle([x - 2, y, x + 2, y + r + 6], fill=P[trunk])
    d.ellipse([x - r, y - r * 1.6, x + r, y + r * 0.4], fill=P[dark])
    d.ellipse([x - r + 2, y - r * 1.6, x + r - 3, y + r * 0.1], fill=P[mid])
    d.ellipse([x - r + 4, y - r * 1.5, x + r // 3, y - r * 0.6], fill=P[light])

def pine(d, x, y, h, c="pine", c2=None):
    for i in range(4):
        w = h * (0.15 + 0.12 * i)
        top = y - h + i * h * 0.22
        d.polygon([(x, top), (x - w, top + h * 0.35), (x + w, top + h * 0.35)], fill=P[c])
        if c2:
            d.polygon([(x, top), (x - w * 0.5, top + h * 0.3), (x, top + h * 0.3)], fill=P[c2])
    d.rectangle([x - 1, y - 2, x + 1, y + 3], fill=P["bark"])

def house(d, x, y, w=36, h=18, wall="timber", roof="dusk", roof2="sky", lit=None):
    d.rectangle([x, y, x + w, y + h], fill=P[wall])
    for yy in range(y + 3, y + h, 4):
        d.line([x, yy, x + w, yy], fill=P["oak"])
    d.polygon([(x - 4, y), (x + 4, y - 10), (x + w - 4, y - 10), (x + w + 4, y)], fill=P[roof])
    d.line([x + 4, y - 9, x + w - 4, y - 9], fill=P[roof2])
    d.rectangle([x + w // 2 - 3, y + h - 9, x + w // 2 + 3, y + h], fill=P["oak"])
    for wx in (x + 5, x + w - 10):
        d.rectangle([wx, y + 5, wx + 5, y + 9], fill=P[lit or "ice"])

def teepee(d, x, y, s=14, c="brick", c2="bone"):
    d.polygon([(x, y - s * 1.4), (x - s, y), (x + s, y)], fill=P[c])
    d.polygon([(x, y - s * 1.4), (x - s * 0.4, y), (x + s * 0.4, y)], fill=P[c2])
    d.polygon([(x, y - s * 0.5), (x - 3, y), (x + 3, y)], fill=P["bark"])
    d.line([x - 3, y - s * 1.6, x + 3, y - s * 1.2], fill=P["oak"])
    d.line([x + 3, y - s * 1.6, x - 3, y - s * 1.2], fill=P["oak"])

def person(d, x, y, body="timber", hair="gold", skin="skin", tall=0):
    """A 6x12 map-scale figure, feet at y."""
    d.rectangle([x - 2, y - 12 - tall, x + 2, y - 8 - tall], fill=P[skin])
    d.rectangle([x - 2, y - 13 - tall, x + 2, y - 11 - tall], fill=P[hair])
    d.rectangle([x - 3, y - 8 - tall, x + 3, y - 3], fill=P[body])
    d.rectangle([x - 2, y - 3, x - 1, y], fill=P["bark"])
    d.rectangle([x + 1, y - 3, x + 2, y], fill=P["bark"])

def cow(d, x, y):
    d.rectangle([x, y - 7, x + 13, y - 2], fill=P["bone"])
    d.rectangle([x + 3, y - 6, x + 6, y - 4], fill=P["ink"])
    d.rectangle([x + 13, y - 9, x + 17, y - 4], fill=P["bone"])
    for ex in (x + 14, x + 16):  # four eyes, two rows
        d.point([(ex, y - 8), (ex, y - 6)], fill=P["ink"])
    for lx in (x + 1, x + 4, x + 9, x + 12):
        d.line([lx, y - 2, lx, y], fill=P["shadow"])

def stars(d, n, y1, seed, colours=("bone", "ash", "mist")):
    r = random.Random(seed)
    for _ in range(n):
        d.point((r.randrange(W), r.randrange(y1)), fill=P[r.choice(colours)])

def scatter(d, n, box, colours, seed, size=1):
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = r.randrange(x0, x1), r.randrange(y0, y1)
        d.rectangle([x, y, x + size - 1, y], fill=P[r.choice(colours)])

# ---------------------------------------------------------------- areas

def hearthvale():
    im, d = canvas("leaf")
    gradient(im, 0, 30, ["sky", "ice", "mist"])
    d.rectangle([0, 30, W, H], fill=P["leaf"])
    scatter(d, 120, (0, 32, W, H), ["grass", "moss"], 1)
    d.polygon([(0, 112), (W, 96), (W, 116), (0, 135)], fill=P["straw"])  # main road
    d.polygon([(0, 116), (W, 100), (W, 102), (0, 118)], fill=P["sand"])
    for i, x in enumerate((20, 75, 130)):
        house(d, x, 60 + i * 2, lit="ice")
    for x in (185, 215):
        teepee(d, x, 82)
    tree(d, 175, 50, 12)
    tree(d, 8, 50, 10)
    d.rectangle([60, 90, 64, 104], fill=P["oak"])  # quest board
    d.rectangle([55, 86, 69, 94], fill=P["straw"])
    person(d, 110, 108)
    person(d, 125, 104, body="dusk", hair="oak")
    cow(d, 200, 120)
    return im

def fields():
    im, d = canvas()
    gradient(im, 0, 55, ["dusk", "sky", "ice", "mist"])
    d.ellipse([190, 8, 206, 24], fill=P["gold"])
    for i, (y, c) in enumerate([(55, "grass"), (68, "straw"), (80, "spring"), (95, "straw"), (112, "sand")]):
        d.rectangle([0, y, W, H], fill=P[c])
        scatter(d, 60, (0, y, W, y + 13), ["amber" if c in ("straw", "sand") else "leaf"], 10 + i)
    for x in range(0, W, 12):
        d.rectangle([x, 88, x + 1, 98], fill=P["timber"])
    d.line([0, 91, W, 91], fill=P["sand"])
    d.line([0, 95, W, 95], fill=P["sand"])
    for x, y in ((30, 80), (70, 84), (150, 78)):
        cow(d, x, y)
    d.rectangle([200, 40, 230, 66], fill=P["brick"])
    d.polygon([(196, 40), (215, 26), (234, 40)], fill=P["wine"])
    person(d, 118, 125)
    return im

def boarback():
    im, d = canvas("pine")
    gradient(im, 0, H, ["pine", "moss", "pine"])
    r = random.Random(3)
    for _ in range(18):
        tree(d, r.randrange(W), r.randrange(10, 60), r.randrange(10, 18), "pine", "moss", "leaf")
    for _ in range(10):  # dappled light
        x, y = r.randrange(W), r.randrange(70, H)
        dither_rect(im, (x, y, x + r.randrange(8, 20), y + 4), "moss", "grass", 6)
    for x, y in ((150, 110), (60, 95)):  # boars
        d.ellipse([x, y - 9, x + 18, y], fill=P["oak"])
        d.rectangle([x + 15, y - 8, x + 21, y - 3], fill=P["bark"])
        d.point((x + 21, y - 4), fill=P["bone"])
    person(d, 110, 124)
    return im

def millrun():
    im, d = canvas("leaf")
    gradient(im, 0, 35, ["sky", "ice", "mist"])
    d.rectangle([0, 35, W, H], fill=P["leaf"])
    d.polygon([(0, 70), (W, 60), (W, 100), (0, 112)], fill=P["dusk"])
    gradient(im, 66, 104, ["sky", "dusk"], 0, W)
    d.polygon([(0, 35), (W, 35), (W, 60), (0, 70)], fill=P["leaf"])
    d.polygon([(0, 112), (W, 100), (W, H), (0, H)], fill=P["leaf"])
    scatter(d, 70, (0, 70, W, 104), ["ice", "mist"], 4, 3)
    d.rectangle([150, 30, 190, 66], fill=P["ash"])
    d.polygon([(146, 30), (170, 14), (194, 30)], fill=P["brick"])
    d.ellipse([186, 44, 214, 72], outline=P["oak"], width=3)
    for a in range(0, 360, 45):
        d.line([200, 58, 200 + 14 * math.cos(math.radians(a)), 58 + 14 * math.sin(math.radians(a))], fill=P["timber"])
    d.rectangle([60, 66, 90, 106], fill=P["timber"])  # bridge
    for y in range(66, 106, 4):
        d.line([60, y, 90, y], fill=P["oak"])
    person(d, 75, 90)
    return im

def old_mine():
    im, d = canvas("ink")
    gradient(im, 0, H, ["ink", "shadow", "slate"])
    for x in (20, 90, 160, 225):
        d.rectangle([x, 0, x + 5, H], fill=P["oak"])
        d.rectangle([x - 4, 10, x + 9, 14], fill=P["timber"])
    for y in range(100, H, 8):
        d.line([0, y, W, y], fill=P["bark"])
    d.line([0, 104, W, 104], fill=P["stone"])
    d.line([0, 124, W, 124], fill=P["stone"])
    for x, y in ((55, 40), (200, 50)):  # lantern pools
        for rr, c in ((22, "shadow"), (12, "oak"), (5, "amber"), (2, "gold")):
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=P[c])
    d.ellipse([110, 60, 150, 96], fill=P["slate"])  # drone
    d.ellipse([118, 66, 142, 90], fill=P["stone"])
    d.rectangle([126, 74, 134, 80], fill=P["glow"])
    d.line([110, 78, 98, 98], fill=P["oak"], width=2)
    d.line([150, 78, 162, 98], fill=P["oak"], width=2)
    scatter(d, 30, (100, 55, 160, 100), ["timber", "oak"], 5)
    person(d, 70, 120)
    return im

def wyrmwood():
    im, d = canvas("bruise")
    gradient(im, 0, H, ["ink", "bruise", "pine"])
    r = random.Random(6)
    for _ in range(14):
        x = r.randrange(W)
        pts = [(x + r.randrange(-6, 6), y) for y in range(0, H, 15)]
        d.line(pts, fill=P["shadow"], width=r.randrange(4, 9))
    for i in range(3):  # fog bands
        y = 70 + i * 18
        dither_rect(im, (0, y, W, y + 6), "pine", "wyrm", 4)
    for _ in range(9):  # eyes
        x, y = r.randrange(W), r.randrange(20, 90)
        d.point([(x, y), (x + 3, y)], fill=P["orchid"])
    scatter(d, 40, (0, 110, W, H), ["wyrm", "moss"], 7)
    person(d, 120, 126)
    return im

def iron_door():
    im, d = canvas("night")
    gradient(im, 0, 60, ["ink", "night", "dusk"])
    stars(d, 40, 40, 8)
    d.rectangle([0, 60, W, H], fill=P["pine"])
    scatter(d, 80, (0, 60, W, H), ["moss", "night"], 9)
    for x in range(0, W, 16):
        pine(d, x, 64, 30, "ink")
    d.rectangle([95, 25, 145, 100], fill=P["slate"])
    d.rectangle([99, 29, 141, 100], fill=P["stone"])
    d.line([120, 29, 120, 100], fill=P["slate"])
    for i, c in enumerate(("glow", "flame", "glow")):
        d.rectangle([104 + i * 12, 34, 108 + i * 12, 36], fill=P[c])
    dither_rect(im, (85, 100, 155, 118), "pine", "glow", 2)
    d.ellipse([30, 95, 70, 125], fill=P["moss"])  # hiding bush
    d.ellipse([36, 98, 62, 116], fill=P["leaf"])
    d.point([(46, 108), (52, 108)], fill=P["bone"])
    person(d, 120, 112, body="dusk", skin="ice", hair="night", tall=4)
    person(d, 135, 112, body="dusk", skin="ice", hair="night", tall=4)
    return im

def burning():
    im, d = canvas("wine")
    gradient(im, 0, 75, ["ink", "wine", "brick", "flame"])
    d.rectangle([0, 75, W, H], fill=P["bark"])
    scatter(d, 80, (0, 75, W, H), ["oak", "ink"], 10)
    for i, x in enumerate((15, 80, 150)):
        house(d, x, 50 + i * 3, wall="shadow", roof="ink", roof2="wine", lit="amber")
    r = random.Random(11)
    for _ in range(26):
        x, y = r.randrange(W), r.randrange(30, 80)
        h = r.randrange(6, 18)
        d.polygon([(x, y - h), (x - 4, y), (x + 4, y)], fill=P[r.choice(["flame", "amber", "gold"])])
    scatter(d, 50, (0, 0, W, 60), ["amber", "gold"], 12)  # embers
    d.rectangle([110, 110, 124, 114], fill=P["slate"])  # Bram, fallen
    d.rectangle([108, 109, 112, 113], fill=P["skin"])
    person(d, 120, 108)
    return im

def corridor():
    im, d = canvas("ash")
    cx, cy = W // 2, 60
    d.polygon([(0, 0), (W, 0), (cx + 8, cy - 6), (cx - 8, cy - 6)], fill=P["bone"])
    d.polygon([(0, H), (W, H), (cx + 8, cy + 6), (cx - 8, cy + 6)], fill=P["stone"])
    d.polygon([(0, 0), (cx - 8, cy - 6), (cx - 8, cy + 6), (0, H)], fill=P["ash"])
    d.polygon([(W, 0), (cx + 8, cy - 6), (cx + 8, cy + 6), (W, H)], fill=P["ash"])
    for k in range(1, 9):  # ceiling light strips, receding
        t = 1 - 0.55 ** k
        y = int(t * (cy - 6))
        x0 = int(t * (cx - 8))
        d.line([x0, y, W - x0, y], fill=P["mist"])
        d.line([x0, H - int(t * (H - cy - 6)), W - x0, H - int(t * (H - cy - 6))], fill=P["slate"])
    d.rectangle([cx - 8, cy - 6, cx + 8, cy + 6], fill=P["mist"])
    person(d, cx, 118)
    return im

def observation_ring():
    im, d = canvas("ink")
    gradient(im, 0, H, ["night", "ink"])
    d.ellipse([40, 60, 200, 150], fill=P["moss"])  # the dome below
    d.ellipse([48, 66, 192, 146], fill=P["leaf"])
    for k in range(4):  # glass glints on the dome
        d.arc([52 + k * 6, 64 + k * 4, 188 - k * 6, 150], 200, 250, fill=P["mist"])
    for x, y in ((90, 100), (110, 96), (130, 102), (150, 98)):
        d.rectangle([x, y, x + 5, y + 3], fill=P["timber"])
        d.point((x + 2, y - 1), fill=P["dusk"])
    d.arc([40, 60, 200, 150], 180, 360, fill=P["mist"])
    for x in range(0, W, 48):  # window mullions
        d.rectangle([x, 0, x + 5, H], fill=P["shadow"])
    d.rectangle([0, 0, W, 8], fill=P["shadow"])
    d.rectangle([0, 118, W, H], fill=P["slate"])
    d.line([0, 118, W, 118], fill=P["glow"])
    person(d, 60, 132)
    person(d, 72, 132, body="brick", hair="oak")
    return im

def undercroft():
    im, d = canvas("shadow")
    gradient(im, 0, H, ["ink", "shadow", "oak"])
    for y in (10, 22):
        d.rectangle([0, y, W, y + 5], fill=P["slate"])
        d.line([0, y + 1, W, y + 1], fill=P["stone"])
    for x in (40, 120, 200):
        d.line([x, 27, x, 40], fill=P["stone"])
        for rr, c in ((16, "oak"), (8, "timber"), (4, "amber"), (1, "gold")):
            d.ellipse([x - rr, 44 - rr, x + rr, 44 + rr], fill=P[c])
    teepee(d, 60, 110, 16, c="slate", c2="ash")  # made from scrap
    teepee(d, 180, 112, 14, c="dusk", c2="straw")
    cow(d, 100, 125)
    cow(d, 130, 122)
    person(d, 30, 128, body="stone", hair="ash")
    person(d, 220, 126, body="brick", hair="bark")
    return im

def vats():
    im, d = canvas("ink")
    gradient(im, 0, H, ["ink", "night"])
    for i, x in enumerate((25, 80, 135, 190)):
        d.rectangle([x, 20, x + 30, 115], fill=P["slate"])
        gradient(im, 26, 108, ["glow", "vat", "night"], x + 3, x + 28)
        d.rectangle([x + 10, 50, x + 20, 95], fill=P["night"])  # figure inside
        d.ellipse([x + 10, 40, x + 20, 52], fill=P["night"])
        scatter(d, 6, (x + 4, 30, x + 26, 100), ["mist"], 20 + i)
        d.rectangle([x - 2, 112, x + 32, 120], fill=P["stone"])
        d.rectangle([x - 2, 16, x + 32, 22], fill=P["stone"])
    d.rectangle([0, 120, W, H], fill=P["shadow"])
    d.line([0, 121, W, 121], fill=P["vat"])
    person(d, 120, 133)
    return im

def archive():
    im, d = canvas("night")
    gradient(im, 0, H, ["ink", "night", "dusk"])
    for x in range(0, W, 20):
        d.rectangle([x + 2, 0, x + 16, H], fill=P["shadow"])
        for y in range(4, H - 20, 6):
            on = (x * 7 + y * 3) % 11 < 3
            d.rectangle([x + 4, y, x + 14, y + 3], fill=P["glow" if on else "slate"])
    d.rectangle([0, 112, W, H], fill=P["night"])
    d.line([0, 112, W, 112], fill=P["ice"])
    d.rectangle([150, 85, 160, 112], fill=P["brick"])  # Vess, unmasked
    d.rectangle([150, 80, 160, 88], fill=P["ice"])
    d.point([(153, 83), (157, 83)], fill=P["flame"])
    person(d, 90, 125)
    return im

def surface():
    im, d = canvas()
    gradient(im, 0, 80, ["ink", "bruise", "wyrm", "orchid", "mist"])
    stars(d, 50, 45, 13)
    d.ellipse([30, 14, 48, 32], fill=P["mist"])
    d.ellipse([36, 14, 52, 30], fill=P["wyrm"])  # crescent
    d.ellipse([180, 30, 188, 38], fill=P["ice"])
    d.polygon([(118, 80), (122, 6), (126, 80)], fill=P["night"])  # distant spire
    d.point((122, 10), fill=P["glow"])
    d.polygon([(0, 80), (40, 66), (90, 76), (150, 64), (200, 74), (W, 62), (W, H), (0, H)], fill=P["ash"])
    d.polygon([(0, 100), (70, 90), (160, 98), (W, 88), (W, H), (0, H)], fill=P["mist"])
    d.ellipse([-40, 105, 120, 175], fill=P["slate"])  # the archive's hull
    d.ellipse([-36, 109, 116, 171], fill=P["stone"])
    scatter(d, 30, (0, 100, W, H), ["ice", "bone"], 14)
    for x in (130, 140, 152):
        person(d, x, 120, body=["timber", "brick", "dusk"][(x // 10) % 3],
               hair="gold" if x == 130 else "oak", skin="ice" if x == 152 else "skin", tall=3 if x == 152 else 0)
    return im

def spire():
    im, d = canvas("bone")
    gradient(im, 0, H, ["mist", "bone", "ash"])
    for x in (40, 200):
        d.rectangle([x - 6, 0, x + 6, H], fill=P["ash"])
        d.line([x, 0, x, H], fill=P["glow"])
    d.ellipse([70, -60, 170, 40], outline=P["stone"], width=2)
    d.ellipse([90, -40, 150, 20], outline=P["glow"], width=1)
    d.rectangle([60, 100, 180, 104], fill=P["stone"])
    d.rectangle([112, 52, 128, 100], fill=P["night"])  # the Director, tall
    d.rectangle([113, 38, 127, 54], fill=P["ice"])
    d.point([(117, 45), (123, 45)], fill=P["flame"])
    d.rectangle([0, 104, W, H], fill=P["stone"])
    for x in (100, 114, 128):
        person(d, x, 130, body=["timber", "brick", "dusk"][(x // 14) % 3])
    return im

AREAS = [  # (number, name, act, painter, ramps, note)
    (1, "Hearthvale", 1, hearthvale, "leaf, wood, ember, sky", "Bright noon. Warm wood, red teepees, blue sky. Everything a little too tidy."),
    (2, "Hearthvale Fields", 1, fields, "wood, leaf, sky", "Gold crops in bands. A big sky. Four-eyed cows."),
    (3, "Boarback Woods", 1, boarback, "leaf, wood", "Green shade with patches of sun. The first real enemies."),
    (4, "Millrun River", 1, millrun, "sky, leaf, wood", "Blue water with mist-white glints. The mill wheel."),
    (5, "Old Mine", 1, old_mine, "ink, wood, ember, tech", "Dark, with amber lantern light. The drone's glow is the first tech colour in the game."),
    (6, "The Wyrmwood", 2, wyrmwood, "rot, leaf (dark end), ink", "Greens slide into purple. Fog bands. Eyes in the dark."),
    (7, "The Iron Door", 2, iron_door, "sky (dark end), ink, tech", "Night clearing. A grey door with glow lights. Blue-skinned figures."),
    (8, "Hearthvale Burning", 2, burning, "ember, ink", "Area 1 redrawn in ember and ink. No sky blue at all."),
    (9, "The Long Corridor", 2, corridor, "ink (light end), sky (light end)", "White and grey, sterile, one vanishing point. The shift from the old world to the new."),
    (10, "Observation Ring", 3, observation_ring, "ink, sky, tech; the dome in leaf", "Dark ring, and the whole green dome below through the windows."),
    (11, "The Undercroft", 3, undercroft, "ink, wood, ember", "Warm lamps under cold pipes. Scrap teepees. Home for the Discards."),
    (12, "The Vats", 3, vats, "tech, sky (dark end), ink", "Teal glow in dark tanks, shapes floating inside."),
    (13, "Archive of Iterations", 3, archive, "sky, tech, ink", "Endless shelves of glowing logs. Blue and cold."),
    (14, "The Surface", 4, surface, "rot, sky (light end), ink (light end)", "A violet sky with two moons and pale ground. Cold, strange and beautiful."),
    (15, "The Spire", 4, spire, "ink (light end), tech, sky", "Bright white halls. The Director stands out as the only dark shape."),
]

def contact_sheet():
    from PIL import ImageDraw
    cols, sw, sh, cap = 3, W * 2, H * 2, 34
    rows = math.ceil(len(AREAS) / cols)
    out = Image.new("RGB", (cols * (sw + 8) + 8, rows * (sh + cap + 8) + 8), BG)
    d = ImageDraw.Draw(out)
    for i, (n, name, act, painter, ramps, note) in enumerate(AREAS):
        x = 8 + (i % cols) * (sw + 8)
        y = 8 + (i // cols) * (sh + cap + 8)
        out.paste(scale(painter(), 2), (x, y))
        d.text((x, y + sh + 4), f"{n}. {name}  (Act {act})", fill=P["bone"])
        d.text((x, y + sh + 18), f"ramps: {ramps}", fill=P["ash"])
    return out

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    contact_sheet().save(os.path.join(OUT, "moods.png"))
