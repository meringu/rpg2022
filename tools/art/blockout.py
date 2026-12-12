"""Straight-on building blockouts in the palette, used as PixelLab init images to fix view and layout."""
from PIL import Image, ImageDraw
from palette import NAMED as P

def building(w, h, wall="timber", wall_dark="oak", roof="dusk", roof_light="sky", roof_h=None, door_w=8,
             windows=2, upper=False, chimney=True, sign=False):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    roof_h = roof_h or h // 2
    wall_top = roof_h - 2
    d.rectangle([1, wall_top, w - 2, h - 1], fill=P[wall], outline=P["ink"])
    d.rectangle([2, h - 3, w - 3, h - 2], fill=P["slate"])  # stone footing
    if upper:
        mid = wall_top + (h - wall_top) // 2
        d.line([1, mid, w - 2, mid], fill=P[wall_dark])
    d.polygon([(0, roof_h), (4, 3), (w - 5, 3), (w - 1, roof_h)], fill=P[roof], outline=P["ink"])
    d.line([5, 4, w - 6, 4], fill=P[roof_light])
    for y in range(7, roof_h, 4):
        d.line([2, y, w - 3, y], fill=P["night"])
    if chimney:
        d.rectangle([w - 12, 0, w - 8, 6], fill=P["brick"], outline=P["ink"])
    dx = w // 2 - door_w // 2
    d.rectangle([dx, h - 13, dx + door_w - 1, h - 3], fill=P["oak"], outline=P["ink"])
    rows = [wall_top + 4] + ([wall_top + 4 + (h - wall_top) // 2] if upper else [])
    for ry in rows[:1] if not upper else rows:
        for i in range(windows):
            wx = 5 + i * ((w - 16) // max(1, windows - 1)) if windows > 1 else 5
            if abs(wx + 3 - w // 2) < door_w and ry > h - 16:
                continue
            d.rectangle([wx, ry, wx + 5, ry + 5], fill=P["amber"], outline=P["ink"])
    if sign:
        d.rectangle([w // 2 - 5, wall_top + 2, w // 2 + 5, wall_top + 7], fill=P["straw"], outline=P["ink"])
    return im
