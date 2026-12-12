"""Map an image onto the palette, nearest colour in OKLab, with optional per-colour overrides."""
import sys
from PIL import Image
from palette import COLOURS, NAMED

def oklab(c):
    r, g, b = [((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c[:3]]
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)

LAB = [oklab(c) for c in COLOURS]

def nearest(c):
    lc = oklab(c)
    i = min(range(len(LAB)), key=lambda i: sum((a - b) ** 2 for a, b in zip(lc, LAB[i])))
    return COLOURS[i]

def recolour(im, overrides=None):
    """overrides: {'rrggbb': 'palette name'} for colours the nearest match gets wrong."""
    overrides = {k.lower(): NAMED[v] for k, v in (overrides or {}).items()}
    im = im.convert("RGBA")
    cache = {}
    out = Image.new("RGBA", im.size)
    px = []
    for p in im.getdata():
        if p[3] < 128:
            px.append((0, 0, 0, 0))
            continue
        key = "%02x%02x%02x" % p[:3]
        if key not in cache:
            cache[key] = overrides.get(key) or nearest(p)
        px.append(cache[key] + (255,))
    out.putdata(px)
    return out

def colours(im):
    im = im.convert("RGBA")
    from collections import Counter
    return Counter("%02x%02x%02x" % p[:3] for p in im.getdata() if p[3] >= 128)

if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(f, colours(Image.open(f)).most_common())
