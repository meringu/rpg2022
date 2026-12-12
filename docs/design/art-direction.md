# Art direction

Status: **draft for checkpoint 2**. Questions for Henry are at the end.

The look stays what it was in 2010–2022: chunky hand-placed pixels, flat colour, a cartoon cast. What changes
is that every pixel now comes from one fixed palette, and every sprite follows the size rules below, so art
from three eras and several people reads as one game.

## 1. Palette: Wyrmwood 32

![The palette](../images/palette.png)

32 colours in 8 ramps. Every pixel in the game is one of these, including the interface and text.

| Ramp | Colours | Used for |
|---|---|---|
| ink | ink, shadow, slate, stone, ash, bone | Outlines, stone, metal, interface, the Corridor and the Spire |
| leaf | pine, moss, leaf, grass, spring | Grass, trees, crops |
| wood | bark, oak, timber, straw, sand | Wood, dirt paths, leather, darker skin |
| ember | wine, brick, flame, amber, gold | Teepees, roofs, fire, lamps, gold, blond hair |
| skin | skin | Lightest skin tone; shades into straw and timber |
| sky | night, dusk, sky, ice, mist | Sky, water, Curator skin, night |
| tech | vat, glow | Curator machines only, plus the Old Mine drone as the first hint |
| rot | bruise, wyrm, orchid | The Wyrmwood, magic, the Surface's sky |

Rules:

- **Tech colours are a clue.** Teal (`vat`, `glow`) never appears in Act 1 except on things the Curators
  made: the drone in the Old Mine, the iron door's lights, and the odd hidden detail. A player who notices
  that is on the right track (pillar 2).
- **Areas are set by ramps, not new colours.** Each area uses a few ramps (see §4). Darkness, dusk and fire
  are made by swapping colours along a ramp (a lookup table per area), never by tinting or blending, so the
  screen stays on palette.
- **Outlines.** Characters, enemies, items and anything you can tap get a 1 px `ink` outline. Terrain and
  buildings don't; they use the darkest colour of their own ramp at the edges. This makes tappable things
  stand out on a small screen.
- **Light comes from the top left.** At most 4 tones per material.
- **Dithering** only on large areas (sky, fog, cliffs, glow), with a regular 2×2 or 4×4 pattern. No
  anti-aliasing and no noise.
- Files for drawing tools: [`art/palette/`](../../art/palette) has `.gpl` (Aseprite, GIMP), `.hex`
  (Lospec) and a 32×1 PNG.

## 2. Current sprites, recoloured

Top row of each pair: before. Bottom row: after. This covers all the 2022 sprites and the 2012 art from the
Drive folder (hero, eyeball, rock, rock house, water, cobblestone, cliffs and item icons).

![Before and after](../images/recoloured.png)

The recoloured files are in `assets/textures/` and the game already uses them. Originals are kept in
[`art/2012`](../../art/2012) and [`art/2022`](../../art/2022). `python3 tools/art/import_.py` redoes the
mapping (nearest colour, with hand fixes where it chose wrong, such as the olive rock becoming grey stone).

What changed:

- The saturated 2012 blue roofs, lime grass and cyan water become muted `dusk`/`sky` roofs, `leaf` grass and
  `sky`/`ice` water.
- Black outlines become `ink`, a very dark purple, which is softer on screen.
- Tree canopies use the dark end of the green ramp so they stand out from the grass.

The 2012 path and fence tiles (about 60 files, one per joining case) are left on Drive. LDtk's auto-tile
rules need a different layout, so step 3 redraws them in the palette.

## 3. Size rules

The game draws to a **virtual screen 270 px tall**, and 480 to 600 px wide depending on the screen's
shape. It is scaled up by a whole number only (×2, ×3, ×4), with any leftover border in `ink`. A typical
phone held sideways (1080 px tall) shows it at ×4. Pixels are never scaled by fractions, rotated or mixed
with pixels of another size. (The camera currently allows ×1.5; step 4 changes that.)

![A mock screen at 480×270 on the 16 px grid, shown at ×2](../images/screen-mock.png)

The mock uses today's sprites at their real sizes, and it shows what's wrong: doors are shorter than the
hero, the eyeball is as big as a house, and the hero is hard to see on cobblestone. The rules fix that.

| Thing | Size | Notes |
|---|---|---|
| Grid | 16 px | Maps, collisions and paths snap to it. 15 rows tall on screen. |
| Ground tiles | 16×16 | Drawn as LDtk auto-tile sets. The 32 px tiles become 2×2 blocks. |
| People | 16×32 frame | Body about 24 px tall, feet on the bottom row. Curators fill the full 32: they are tall. 4 directions × 4 walking frames. |
| Doors | 16×24 or 32×24 | Taller than people, always. |
| Houses | 64–96 wide, 64–80 tall | Footprint a multiple of 16. |
| Trees | 32–48 wide, 48–80 tall | Trunk base one tile. |
| Items and icons | 16×16 | The 2012 icons are already this size. |
| Small enemies | 24×24 | Rats, cats, slimes. |
| Medium enemies | 32×32 | Boars, the eyeball (redrawn from 49×64). |
| Large enemies | 48×48 | Golems, Curator guards in armour. |
| Bosses | 96×96 or more | Fill a third of the screen height. |
| Touch targets | at least 36×36 | 36 virtual px is about 48 phone points at ×4 (the brief's minimum). Small things get an invisible larger hit area. |
| Text | 8 px pixel font, plus a 16 px one for titles | Both in `bone` on `shadow` panels. Chosen in step 3. |

![Size classes at ×3](../images/sizes.png)

**Combat** uses the same pixel size as the map, never a zoomed-in view. Heroes stand on the right in their
16×32 sprites with extra action frames (attack, cast, hurt, guard); enemies stand on the left at their size
class. Intents (§6 of the brief) appear as 16×16 icons with a number above each enemy.

## 4. Mood per area

One image per area, painted only in the palette. They set colour, light and the main shapes, not layouts.

![Mood images for all 15 areas](../images/moods.png)

| # | Area | Ramps | Mood |
|---|---|---|---|
| 1 | Hearthvale | leaf, wood, ember, sky | Bright noon. Warm wood, red teepees, blue sky. Everything a little too tidy. |
| 2 | Hearthvale Fields | wood, leaf, sky | Gold crops in bands, a big sky, four-eyed cows. |
| 3 | Boarback Woods | leaf, wood | Green shade with patches of sun. |
| 4 | Millrun River | sky, leaf, wood | Blue water with white glints, the mill wheel. |
| 5 | Old Mine | ink, wood, ember, tech | Dark with amber lanterns. The drone's glow is the first tech colour. |
| 6 | The Wyrmwood | rot, dark leaf, ink | Greens slide into purple. Fog bands, eyes in the dark. |
| 7 | The Iron Door | dark sky, ink, tech | Night clearing, a grey door with glowing lights, blue-skinned figures. |
| 8 | Hearthvale Burning | ember, ink | Area 1 in ember and ink only. No sky blue. |
| 9 | The Long Corridor | light ink, light sky | White and grey, one vanishing point. The break between the two halves of the game. |
| 10 | Observation Ring | ink, sky, tech | A dark ring, and the whole green dome below. |
| 11 | The Undercroft | ink, wood, ember | Warm lamps under cold pipes, teepees made of scrap. |
| 12 | The Vats | tech, dark sky, ink | Teal tanks with shapes floating inside. |
| 13 | Archive of Iterations | sky, tech, ink | Endless shelves of glowing logs. Blue and cold. |
| 14 | The Surface | rot, light sky, light ink | A violet sky, two moons, pale ground. Cold, strange and beautiful. |
| 15 | The Spire | light ink, tech, sky | Bright white halls; the Director is the only dark shape. |

The game's colour runs warm to cold: Act 1 is warm and green, Act 2 goes purple, then red, then white, Act 3
is dark blue and teal, and Act 4 is violet and white. The Undercroft is the one warm place after the purge.

## 5. Checkpoint 2 questions

1. **Palette:** keep Wyrmwood 32 as is, or change any colours? (A ramp can be added later, but each one
   added makes the whole game a little less unified.)
2. **Tech teal as a clue:** keep teal out of Act 1 apart from Curator-made things?
3. **Scale:** 16 px grid, people in 16×32 frames, 270 px tall screen. This keeps the 2012 hero's size and
   means houses and the eyeball get redrawn. Alright?
4. **Outlines** on tappable things only?
5. **Moods:** any area that feels wrong?
