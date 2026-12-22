# Extra boss pack

See [the extra preset data](../assets/extra_fx.json) and [the two kings](titans.md). The first four entries below are animated scene effects. Choose a cast boss from [the battle guide](bosses.md) for controllable attacks and socket targeting. All entries use the existing sound bank. Use a shot fx item such as `{"type":"phoenix_wings","from":"Ren","color":"00c2ff"}`.

| type | options and defaults |
| --- | --- |
| demon_king | color 8b1e3f, color2 ffd23f, speed 1, seed 1, size 1.6 |
| spider_queen | color 2b2140, color2 ff2244, speed 1, seed 1, size 1.5 |
| mech_titan | color 56627a, color2 1fb6e0, speed 1, seed 1, size 1.5 |
| shadow_giant | color 0d0a14, color2 c04bff, speed 1, seed 1, size 1.8 |
| binding_chains | color 9aa4b2, color2 c04bff, speed 1, seed 1, radius 2.6, height 2.8, count 4, width 0.05 |
| domain_eye | color ff003c, color2 ffffff, speed 1, seed 1, radius 2.4, height 2.2, count 1, width 0.1 |
| halo_blades | color ffd23f, color2 fff7c2, speed 1, seed 1, radius 1.3, height 1.6, count 7, width 0.08 |
| time_stop | color f8fafc, color2 a78bfa, speed 1, seed 1, radius 2.0, height 2.6, count 26, width 0.1 |
| lava_arena | color e63000, color2 ff8c00, speed 1, seed 1, radius 3.4, count 30 |
| rune_pillars | color 6b6478, color2 4dd8ff, speed 1, seed 1, radius 3.0, height 2.8, count 6 |
| phoenix_wings | color ff6a00, color2 ffe27a, speed 1, seed 1, radius 2.3, height 1.6, count 9, width 0.09 |
| black_hole | color a855f7, color2 ff8a3d, speed 1, seed 1, radius 0.8, height 3.4, count 70, width 0.035 |
| blood_moon | color c0102a, color2 ff6b6b, speed 1, seed 1, radius 1.8, height 7.0, count 18 |
| throne | color 3b2a4d, color2 ffc24b, speed 1, seed 1, size 1.2 |

## Boss name card and health bar
Add to any shot: `"hud":{"name":"VORAX","title":"KING WITHOUT A SHADOW","hp":[1,0.3],"color":"e11d48"}`.
The bar drops from the first to the second hp value halfway through the shot.

Run the example with `python scripts/studio.py last_throne OUTPUT --captions`
