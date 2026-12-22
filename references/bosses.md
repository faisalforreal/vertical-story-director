# Direct a boss fight

[Cast and bosses](../assets/monsters.jpg) · [Action frames](../assets/battle.jpg) · [Rune and Kest vs Cinderwing](../assets/examples/breach.json) · [Zia vs Kiln](../assets/examples/colossus.json) · [Hydra ambush](../assets/examples/ambush.json)

## Start with one command

From the checkout, use Python with NumPy, SciPy, Pillow and OpenCV, g++ with OpenMP, FFmpeg and FFprobe. The existing studio dependencies also supply the caption renderer. No Blender session, external models or network calls are needed for the three battle examples.

```powershell
python scripts/studio.py breach ../fight01 --captions
```

Choose a fresh output sibling each time. Use --draft for 360 × 640. The normal output is 720 × 1280, 30 fps with a stereo soundtrack. Watch reel.mp4, then use Review.jpg and timing.json to inspect the hits. Edit the original JSON. The generated episode.json shows expanded shots for precise adjustments.

## Direct a different story

Copy this to a new file and run `python scripts/studio.py myfight.json ../fight02 --captions`. Change the hero, monster and location independently. For the least editing use a route name as combo.

```json
{
  "title":"Hold the Gate",
  "world":"castle",
  "cast":{"S":"Kest","Guardian":{"boss":"Nightcoil","size":3.8}},
  "battle":{"hero":"S","boss":"Guardian","weapon":"axe","tempo":1.06,
            "force":1.7,"color":"80faff","combo":"hunt"}
}
```

| Route | What happens | Roles |
|---|---|---|
| duel | Sweep, chase, double cut, rage, ground split and reversal | Hero, boss |
| hunt | Slide under the attack, draw, flurry, heavy blow and breath counter | Hero, boss |
| siege | Cross the fractured floor, block the blast and take the core | Hero, boss |
| raid | Telegraph, dodge, shield, partner assist and core strike | Add ally |
| ambush | Pounce, narrow escape and partner rescue | Add ally |

Default route is raid with an ally and duel without one. Cast keys bind to hero, boss and optional ally. Adjust tempo from 0.65 to 1.6 and force from 0.1 to 3. Tempo rescales built-in shot lengths and their sound and effect cues together. Force scales selected bursts, debris, crack spread and impact audio. Weapon accepts held prop names. Sword, axe and hammer work best. Color sets the hero's trail and attack light. Use six hex digits without #. Top-level masterGain attenuates the final mix from 0 to 1, default 0.63 for battles.

### Custom order and dialogue

Use a list for combo to interleave action names, move overrides and regular shots. This example assumes S and Guardian from the recipe above.

```json
["arrival", "mark",
 {"moveId":"resolve","speaker":"S","say":"Get behind me.","fitVoice":true},
 "crush", {"moveId":"draw","sec":1.3,"angle":-25},
 "rage", "breath", "counter", "break_core", "fall",
 {"cam":"close","focus":"S","actors":{"S":{"do":"nod","mood":"relieved"}},"caption":"GATE SECURED"}]
```

A moveId object overrides top-level shot fields. Setting sec rescales built-in events. Replacing actors, fx or sounds replaces the entire corresponding field. Custom shots keep their own durations. Use reaction inserts for voiced lines so voice fitting cannot change contact timing. See [speech and captions](ensemble.md) for recorded takes and Gemini. Battle uses its own top-level entry, so omit shots and storyBeats. Normal block calls can go directly inside combo.

| Choose from 22 moves | Direction |
|---|---|
| arrival, mark, resolve | Pull back for scale, expose a target and cut to the hero |
| crush, sweep, pounce, fissure | Sidestep a fist, vault a tail, evade a jump or escape a traveling rupture |
| breath, rage | Raise a shield, or escalate the boss and switch remaining moves to phase 2 |
| rush, slide, draw, flurry, breaker | Track a sprint, duck low, slash once or twice, drive a heavy blow down |
| rescue, assist | Ally intercepts a blast or fires into the core |
| counter, vault, riposte | Return a beam, leap with an arc or lunge |
| break_core, fall, relief | Aerial weapon strike, monster collapse and quiet reaction |

## Direct a single attack

[Boss definitions](../assets/bosses.json) store body plan, skin, armor, emission and scale. Use Cinderwing or Wintermaw for wings, Gravetide for three heads, Nightcoil for coils, Vesper or Thorn for long claws, Kiln or Breakwater for heavy fists. Cast with a name or override skin, coat, accent, rage and size. Default sizes of 3.1–4.1 suit the camera templates. For sizes over 6 and up to 24 use [titan shots](titans.md) with explicit staging. The close combat templates assume ordinary boss sizes. Phase 2 changes the emission color, not the monster shape.

Use normal studio shots for frame-specific direction. In this example B and R are the cast IDs in breach.

```json
{
  "sec":1.5,"cam":"wide","aim":[0,2.8,0],
  "actors":{"B":{"do":"breathe","at":[0,-2],"phase":2},
            "R":{"do":"brace","at":[1,1],"hold":"shield"}},
  "fx":[{"type":"dragon_fire","from":"B","bone":"head","to":"R","targetBone":"hand","at":0.45,"sec":0.96,"color":"ff255b"},
        {"type":"shield_dome","from":"R","at":0.6,"radius":1.3}],
  "sounds":[[0.68,"strike",0.42]]
}
```

Monster actions include idle plus bellow, windup, crush, sweep, breathe, staggered, enrage, crumble, pounce and stagger_back. For crush, specify target as a floor point [x,z] or [x,y,z], side as -1 for left or 1 for right and raised as true to continue a windup. Contact is around 52% of the shot. Use stagger_back for delayed recoil. Available attachment points are head (central jaw), hand, left, core, tail, root, foot and backfoot. The two foot markers are approximate for non-bipedal monsters.

Hero actions skystrike, draw_cut, cross_slash, breaker and low_slide can be used outside battles with any humanoid. Set hold and use height up to 4 for skystrike. Key the blade arc to hand near the middle of the action. The blade follows the wrist, so inspect the contact pose for custom weapons.

| Combat effect | Placement and controls |
|---|---|
| danger_zone | Contracting rings on the ground. Use a fixed impact point |
| weak_point | Rotating brackets around a socket such as core |
| blade_arc | Tapered slash around a moving hand |
| shatter | Radial fragments with gravity, usually at the core or shield |
| dragon_fire | Moving jet from jaw to target hand, also suitable for ice or venom with color overrides |
| fault_line | Traveling spikes along a ground segment |

Use from and optional bone for origins. The last two effects support to and targetBone. Use at and sec in shot seconds. Presets accept color, color2, radius, width, count and force. Speed affects time-based swirl and seed affects random distribution where present. See [other effects](vfx.md).

## Where to extend

encounters.py compiles fight sequences. beasts.py handles monsters, melee.py the hero attack curves, anime.py faces, combat_fx.py combat drawing and kinetics.py socket sampling. The stage.cpp triangle command supports sharp hair and armor. Use `python scripts/roster.py ../roster.jpg` to view designs and `python scripts/check_battles.py` for a focused offline smoke check after changing rigs.

The fights are directed cuts. Actor placement can reset on a cut. The system does not solve collisions, aim every blade tip, preserve fractures across shots or simulate damage. Inspect contact and framing when changing sizes or mixing moves. The eight presets share five silhouettes and a common upper-body rig. Audio uses the existing bank. Confirm source rights before commercial distribution.
