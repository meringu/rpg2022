"""Quality checks for a batch of sprites. Prints one line per problem; exit code 1 if any.

python3 tools/art/qc.py art/pixellab/hearthvale   (run on the raw PixelLab images)
- cropped: opaque pixels on the top, left or right edge of the canvas (the bottom edge is the ground line)
- small: on canvases of 32 px and up, the drawing fills less than 85% of the canvas height
- colours: more than 24 distinct colours (busy)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image

def check(path):
    from recolour import recolour
    im = recolour(Image.open(path))
    w, h = im.size
    a = im.getchannel("A")
    box = a.getbbox()
    if not box:
        return ["empty"]
    problems = []
    edges = {"top": [(x, 0) for x in range(w)], "left": [(0, y) for y in range(h)],
             "right": [(w - 1, y) for y in range(h)]}
    touched = [n for n, pts in edges.items() if sum(1 for p in pts if a.getpixel(p) > 0) > 1]
    if touched:
        problems.append("cropped " + "/".join(touched))
    bw, bh = box[2] - box[0], box[3] - box[1]
    if min(w, h) >= 32 and bh < 0.85 * h:
        problems.append(f"small {bw}x{bh} in {w}x{h}")
    n = len({p[:3] for p in im.getdata() if p[3]})
    if n > 24:
        problems.append(f"colours {n}")
    return problems

if __name__ == "__main__":
    bad = 0
    for root, _, files in os.walk(sys.argv[1]):
        for f in sorted(files):
            if f.endswith(".png") and "/characters" not in root:
                for p in check(os.path.join(root, f)):
                    print(f"{os.path.relpath(os.path.join(root, f), sys.argv[1])}: {p}")
                    bad += 1
    sys.exit(1 if bad else 0)
