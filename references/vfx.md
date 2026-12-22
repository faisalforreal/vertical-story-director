# Parametric effects and camera moves

For danger_zone, weak_point, dragon_fire, fault_line, blade_arc and shatter see [combat effects](bosses.md).

Add to a shot: `"fx":[{"type":"aura_flame","from":"Ren","color":"7c4dff","height":3.6,"at":0.4,"sec":1.0}]`

- `from` is an actor name or a floor point. Always set it (the default is the set centre). `at` and `sec` are start and length within the shot.
- Colors are six hex digits without #. `color` is the main color and `color2` the accent.
- `speed` is 0-8 and `seed` 0-9999 changes the random layout.
- Each preset takes only the options listed below.

| type | options and defaults |
| --- | --- |
| aura_flame | color ff1744, color2 ff8a80, speed 1, seed 1, radius 0.75, height 3.2, count 34, width 0.099 |
| aura_spiral | color ff2a6d, color2 ffffff, speed 1, seed 1, radius 1.0, height 2.5, count 3, width 0.088 |
| aura_rings | color ffd23f, color2 fff3b0, speed 1, seed 1, radius 1.0, height 2.4, count 4, width 0.066 |
| shockwave | color 6fe8ff, color2 ffffff, speed 1, seed 1, radius 4.0, count 3, width 0.198 |
| ground_cracks | color ff7a18, color2 ffe08a, speed 1, seed 1, radius 2.8, count 9, width 0.11 |
| lightning_dome | color 5aa9ff, color2 ffffff, speed 1, seed 1, radius 1.5, count 10, width 0.066 |
| energy_orb | color 9b5cff, color2 e8d5ff, speed 1, seed 1, radius 0.5, height 1.3, count 14, width 0.055 |
| sky_pillar | color ffe27a, color2 ffffff, speed 1, seed 1, radius 0.6, height 9, count 10, width 0.11 |
| debris_rise | color b48a6a, color2 ffd566, speed 1, seed 1, radius 2.0, height 2.2, count 30, width 0.14 |
| speed_burst | color ffffff, color2 8fd8ff, speed 1, seed 1, radius 3.0, height 1.2, count 44, width 0.044 |
| shield_dome | color 36f1cd, color2 d6fff6, speed 1, seed 1, radius 1.25, height 1.0, count 6, width 0.04 |
| meteor | color ff5e1f, color2 ffd166, speed 1, seed 1, radius 0.35, height 5.0, count 1, width 0.198 |
| portal | color a855f7, color2 22d3ee, speed 1, seed 1, radius 1.1, height 1.3, count 5, width 0.088 |
| sword_rain | color cfe8ff, color2 ffba42, speed 1, seed 1, radius 2.2, height 5.0, count 16, width 0.06 |
| sigil | color ff3b6b, color2 ffd9e2, speed 1, seed 1, radius 1.7, count 6, width 0.062 |

## Motion and timing

Use [the rendered effect sheet](../assets/effects.jpg). These are the Claude bundle presets adapted to the project's world-space drawing calls. They share the studio compositor and automatic foley. The sound tags and defaults are in [effect_presets.json](../assets/effect_presets.json).

- Use react true on the episode or shot for movement triggers. Sprint, vault, long_jump, uppercut, whirlwind and lunge get hand trails. Stomp, land, jumps and vaults trigger shockwaves and ejecta. Actor force above 1.2 also triggers cracks. Attacks can trigger speed bursts. Each automatic effect starts relative to the action, including weighted stationary sub-actions. Length is bounded by the current shot. Leave recovery time after contact. A normal jump ends at the cut, so use vault or a separate land for a longer release.
- For explicit control, add {"type":"trail","from":"Zia","bone":"hand","width":0.05,"count":2} or {"type":"ejecta","from":"Brass","bone":"foot","force":1.8,"at":0.4}. Each trail samples the previous twelve frames within a shot. Ejecta uses source velocity, initial launch speed and downward acceleration. Ground cues pin to the trigger point. Force ranges from 0.1 to 3. Use height and radius where listed. There is no physics engine.
- Actor sockets are root, hand (right), left, foot (right), backfoot and head. Use bone for the source and targetBone for the destination of a beam or lightning. Example {"type":"beam","from":"Rune","bone":"hand","to":"Brass","targetBone":"head","sec":0.7}. The default aura root follows the jump. A coordinate source has no socket. Never put a target on a single-anchor preset.
- Use {"type":"ink_wipe","at":1.13,"sec":0.25,"color":"190e30","color2":"fff1d6"} for a jagged wipe. Use impact briefly for a high-contrast inversion. Omit flashes for sensitive audiences. Effects are drawn per shot. Match exits and entrances manually for continuity.

## Camera moves

Add `"move"` to any shot, on top of `cam`. `"power"` (0-2, default 1) sets the strength; `dutch` is a tilt.
Available moves are crash_zoom, whip, spin, rise, top_drop, dutch, handheld and three local additions. Use chase with focus for horizontal velocity lead, scale_reveal to pull back and tilt, and rack_in to push and change lens together. Use followHeight true with a named focus to follow an airborne character. Preview wide or tall subjects before finalizing.

Example: `python scripts/studio.py awakening OUTPUT --captions`
