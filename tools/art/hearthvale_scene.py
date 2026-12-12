"""A mock Hearthvale screen (480x270, shown at 2x) built from the batch's sprites."""
import os
from PIL import Image
from scale_sheet import ground, T, VW, VH
from sheets import OUT, scale

def scene():
    path = lambda x, y: y in (9, 10) or (x in (14, 15) and y <= 9) or (x in (14, 15, 16, 17, 18) and 11 <= y <= 13) \
        or (x in (4, 5) and y >= 10)
    water = lambda x, y: y >= 15 and x >= 8
    im = ground(30, 17, path, water).crop((0, 0, VW, VH))
    H = lambda n: T(f"hearthvale/{n}.png")
    C = lambda n, d="south": T(f"hearthvale/characters/{n}_{d}.png")
    put = lambda s, x, y: im.alpha_composite(s, (x, y - s.height))  # y = bottom edge
    for s, x, y in [(H("cottage_blue"), 16, 140), (H("inn"), 80, 140), (H("mayors_hall"), 160, 140),
                    (H("cottage_red"), 290, 140), (H("smithy"), 350, 140), (H("elders_lodge"), 410, 140),
                    (T("teepee.png"), 400, 232), (H("teepee_blue"), 440, 236), (H("fire_pit"), 425, 250),
                    (H("drying_rack"), 370, 240), (T("oak_tree.png"), 0, 230), (T("oak_tree.png"), 120, 250),
                    (H("well"), 240, 204), (H("quest_board"), 196, 172), (H("market_stall"), 290, 204),
                    (H("barrel"), 66, 140), (H("crate"), 64, 124), (H("signpost"), 100, 180),
                    (H("lamp_post"), 150, 140), (H("lamp_post"), 280, 140), (H("flowers"), 30, 200),
                    (H("bush"), 140, 200), (H("training_dummy"), 340, 236), (H("cow"), 30, 250)]:
        put(s, x, y)
    for n, d, x, y in [("hero", "south", 228, 168), ("pip", "west", 250, 168), ("bram", "south", 100, 172),
                       ("hilde", "east", 130, 150), ("wenna", "south", 420, 150), ("gorrin", "south", 196, 150),
                       ("guard", "south", 160, 172), ("farmer", "east", 320, 220)]:
        put(C(n, d), x - 16, y)
    return im

if __name__ == "__main__":
    scale(scene(), 2).save(os.path.join(OUT, "hearthvale-mock.png"))
