"""Recolour the game's sprites and the 2012 art onto the palette.

Reads originals from art/ (2012 art from the shared Drive folder, and the pre-palette 2022 sprites) and
writes palette-only PNGs under assets/textures/. Run from anywhere: python3 tools/art/import_.py
"""
import os
from PIL import Image
from recolour import recolour
from sheets import ROOT

HERO = {"ffff00": "gold", "fefe00": "gold", "ffebb6": "skin", "aa5500": "timber", "413000": "bark",
        "412000": "bark", "000000": "ink", "202020": "shadow", "141414": "ink", "4bb0ff": "sky",
        "43b927": "leaf", "cbcbcb": "ash", "828282": "stone", "929292": "stone", "ffffff": "bone"}
TEEPEE = {"36372a": "bark", "3a3a1a": "bark", "303017": "bark", "373618": "bark", "242410": "ink",
          "20200d": "ink", "323115": "bark", "292912": "ink", "1d1c0b": "ink", "2e2d14": "bark",
          "181809": "ink", "c5bc86": "sand", "d7d3a7": "sand", "eaeac8": "bone"}
HOUSE = {"000093": "dusk", "000040": "night", "3e3eff": "sky", "00006a": "night", "6a6aff": "ice",
         "3737ff": "sky", "000000": "ink"}
TREE = {"004337": "pine", "006b46": "pine", "2f8136": "moss", "499231": "grass"}
ROCK = {"878557": "stone", "6c6732": "slate", "5c5429": "slate", "453e1a": "shadow", "2b2710": "ink",
        "b9b882": "ash"}
ROCK_HOUSE = {"717171": "stone", "616161": "stone", "515151": "slate", "454545": "slate",
              "242410": "ink", "20200d": "ink", "387100": "leaf", "1c7100": "moss", "00711c": "moss",
              "36372a": "shadow", "323115": "shadow", "292912": "ink", "828282": "ash"}
WATER = {"156c99": "dusk", "0098b2": "sky", "00cfdf": "ice"}
CLIFF = {"59ff42": "grass", "4eda3b": "leaf", "43af33": "moss", "503511": "oak", "362917": "bark",
         "402a0d": "bark", "291b09": "ink", "281e10": "ink"}

JOBS = [  # (source under art/, destination under assets/textures/, overrides)
    ("2022/player.png", "player.png", HERO),
    ("2022/teepee.png", "teepee.png", TEEPEE),
    ("2022/double_teepee.png", "double_teepee.png", TEEPEE),
    ("2022/house.png", "house.png", HOUSE),
    ("2022/oak_tree.png", "oak_tree.png", TREE),
    ("2022/tiles/grass.png", "tiles/grass.png", {"499231": "leaf"}),
    ("2022/tiles/tuft.png", "tiles/tuft.png", {"006b46": "moss"}),
    ("2012/MC_updated_animfixed.png", "characters/hero_2012.png", HERO),
    ("2012/EyeBall.png", "enemies/eyeball.png", {}),
    ("2012/Rock1.png", "objects/rock.png", ROCK),
    ("2012/RockHouse1.png", "objects/rock_house.png", ROCK_HOUSE),
    ("2012/water_1.png", "tiles/water.png", WATER),
    ("2012/Cobblestone.png", "tiles/cobblestone.png", {}),
    ("2012/CliffFace_Frontal.png", "tiles/cliff_face.png", CLIFF),
    ("2012/Cliffleft.png", "tiles/cliff_left.png", {}),
    ("2012/Cliffmiddle.png", "tiles/cliff_middle.png", {}),
    ("2012/Cliffright.png", "tiles/cliff_right.png", {}),
    ("2012/Sword.png", "items/sword.png", {}),
    ("2012/Bow.png", "items/bow.png", {}),
    ("2012/Coins_Gold.png", "items/coins.png", {}),
    ("2012/Potion_Red.png", "items/potion_red.png", {}),
    ("2012/Potion_Blue.png", "items/potion_blue.png", {}),
]

def run():
    for src, dst, over in JOBS:
        out = os.path.join(ROOT, "assets", "textures", dst)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        recolour(Image.open(os.path.join(ROOT, "art", src)), over).save(out)

if __name__ == "__main__":
    run()
