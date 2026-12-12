"""Contact sheet of a batch folder: every PNG snapped to the palette, labelled, at 3x.

python3 contact.py art/pixellab/hearthvale docs/images/hearthvale-batch1.png
"""
import json, os, sys
from PIL import Image, ImageDraw
from palette import NAMED as P
from recolour import recolour
from sheets import BG

def sheet(folder, k=3, width=1500):
    spec = json.load(open(os.path.join(folder, "spec.json")))["items"]
    ims = [(n, recolour(Image.open(os.path.join(folder, n + ".png")))) for n in spec if os.path.exists(os.path.join(folder, n + ".png"))]
    rows, row, x = [], [], 0
    for n, im in ims:
        w = max(im.width * k, len(n) * 6) + 12
        if x + w > width and row:
            rows.append(row); row, x = [], 0
        row.append((n, im, w)); x += w
    rows.append(row)
    hs = [max(im.height for _, im, _ in r) * k + 28 for r in rows]
    out = Image.new("RGBA", (width, sum(hs) + 8), BG + (255,))
    d = ImageDraw.Draw(out)
    y = 4
    for r, h in zip(rows, hs):
        x = 6
        for n, im, w in r:
            big = im.resize((im.width * k, im.height * k), Image.NEAREST)
            out.alpha_composite(big, (x, y + h - 20 - big.height))
            d.text((x, y + h - 16), n, fill=P["ash"])
            x += w
        y += h
    return out

if __name__ == "__main__":
    sheet(sys.argv[1]).save(sys.argv[2])
