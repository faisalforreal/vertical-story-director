# Studio parts list

For giant enemies, aerial attacks and complete fight sequences, see [boss fights](bosses.md).

See [crew and beats](ensemble.md) for the four recurring leads, additional actions, expressions, sets, props, camera and voice timing options. See [parametric effects](vfx.md) for VFX. This page describes the original primitives, all of which remain available.

Use `python scripts/studio.py NAME OUTPUT --preview` with an example name (orbit, spring, party, harbor, visitor) or a JSON path. Run from the checkout or resolve the script path first. Write outside the checkout. --check validates the story without rendering. --preview produces a sheet, captions.json and master.wav. --draft produces a smaller movie. The output includes episode.json with blocks expanded. Use the original input for revisions.

## Choose a block

The [block library](../assets/blocks.json) contains fourteen reusable sequences. The eight original sequences are listed below. Each row is one object in shots. Pass cast names for who, a and b. Blocks can be used repeatedly with different parameters.

| use | Other keys | Result |
| --- | --- | --- |
| arrive | who | Running entrance and close reaction |
| argument | a, b, line, reply | Pointed accusation and dry reply |
| reveal | who, item, line | Object close-up, shimmer, response |
| give | a, b, item, line | Offer then cut to the receiver holding it |
| duel | a, b | Windup, impact, knockdown |
| spell | a, b | Wand lift, beam, sparks, block |
| rescue | a, b | Run toward a kneeling friend, hug |
| celebrate | a, b, title | Pullback, extras, confetti and caption |

For custom blocks put a blocks dictionary in your episode. Each key maps to a list of shots. Full strings beginning with $ are parameter slots including actor names used as dictionary keys. Expand a block with {"use":"yourName","who":"Nia"}. Keep blocks one level deep.

## Cast and wardrobe

Pick from [the catalog](../assets/catalog.jpg). The character types are pilot, witch, ranger, prince, robot, cat, knight, baker, scholar, pirate, farmer, medic, alien, explorer and fox. Several types share the same base silhouette. Give them different proportions, styles and reactions.

```json
{
  "Nia":{"type":"pilot","skin":"985039","hair":"251327","coat":"0d766e","accent":"ffd566","style":"goggles","size":1.1,"build":0.9,"head":1.02,"cape":true,"at":[-0.8,0],"voice":"Kore","direction":"wry, confident young mechanic"},
  "Zip":"robot"
}
```

Use this dictionary as cast. Sizes are relative to a two-unit tall body. Start near 1. A style selects headgear or hair from goggles, hat, hood, crown, visor, ears, helm, toque, glasses, patch, brim, cap, antenna and bob. Set mood for the default expression. Colors use six RGB hex digits without #. Coordinates are [x,z] on the floor or [x,y,z], Y up, +Z toward the camera at angle zero. Each actor persists at the last end position when they reappear. For a new location reset at if needed.

## Direct a shot

```json
{
  "world":"forest","sec":2.4,"cam":"track","focus":"Nia",
  "actors":{
    "Nia":{"do":"run","at":[-2,0],"to":[1,0],"mood":"scared","hold":"key"},
    "Zip":{"do":["wave",{"do":"point","mood":"shocked","weight":2}],"at":[1.9,-1]}
  },
  "speaker":"Nia","say":"The gate is closing!","delivery":"urgent, breathless",
  "fx":["rain",{"type":"sparks","from":"Zip","at":0.8,"sec":0.5}],
  "sounds":[[0.6,"latch",0.23,-0.3]]
}
```

- Timing uses seconds within the shot. Use sec or beats (default 168 BPM), never both. Beat counts set length. A different bpm does not stretch the included music. Use a matching custom bank for another tempo. Omitted lengths use word count. For long speeches split on a breath. Only one speaker talks in each shot. Use speaker narrator or offscreen true for an unseen voice. With only speaker and say the actor appears automatically. Optional delay postpones speech. caption overrides the displayed line. Music ranges from 0 to 1, default 0.22.
- Cameras are wide, low, high, close, eyes, medium, push, orbit, track, feet, hands and pull. Use focus with an actor or aim with a point. Set zoom between 0.45 and 2, angle and roll in degrees. Use aim on prop inserts. Wide and high shots assume the group is near the origin.
- Actions are idle, walk, run, sneak, jump, dash, wave, cheer, cry, point, talk, bow, sit, kneel, sleep, fall, recoil, punch, kick, cast, throw, catch, offer, hug, dance, spin, nod, shake, stomp, block, lift and reach. Use at and to to travel. Set steps to control stride cycles. A do array chains stationary actions in one shot, with relative weight per part. Use separate travel shots. Poses can change abruptly between unrelated actions. Direct orientation with yaw in degrees, gaze between -1 and 1. A repeated sit, kneel, sleep or fall continues settled by default. Override settled to replay the transition.
- Moods are calm, happy, sad, angry, scared, shocked, sleepy, smug, crying and focused. Use a new mood at the reaction. Use crowd from 0 to 30 plus crowdAction for staggered extras.
- Hold a crystal, lantern, key, gift, sword, flower, wand, coin, book, heart, star, planet, cup, shield or cake. Set tint and propSize. For a throw, cut from the throw pose to an insert with props containing {"type":"gift","at":[-1,1,0],"to":[1,1,0],"arc":0.6,"spin":4,"size":1.2,"color":"f45768"}. Then show catch with hold. Object transfers are directed cuts. There is no collision solver.

## Build a set

Choose forest, snow, desert, harbor, station, city, castle, bakery, lab or meadow. Set world once at the top or switch in any shot. Named sets reuse the built-in geometry with different sky, zenith, floor, seed, props, crowd, music and fx. See [harbor](../assets/examples/harbor.json). Props and effects from the location combine with shot-specific lists. Use a new name for each recurring location.

## Effects and audio

- Effects are beam, sparks, dust, snow, confetti, ring, lightning, impact, rain, fireflies and magic. Use strings for defaults or objects with type, at, sec, color, from and to. Endpoints can be an actor or coordinates. Actor targets follow chest height. Rings start best at ground coordinates. Impact is a brief high-contrast flash with shake. Omit it for flash-sensitive work.
- The mixer adds action sounds and footsteps. Set foley false to disable automatic cues on a shot. Extra sounds take [seconds, name, gain, pan]. Gain and pan are optional. Names are pulse, bell, swish, sweep, rattle, slam, strike, gust, rise, ping, burst, foot, air and latch. Pan ranges from -1 to 1. --bank DIR uses another bank in the same layout. Check rights before publishing.
- Use --gemini only when authorized. Voices are assigned per speaker in order of first speech. Explicit voice and direction fields lock identity across episodes. New audio is requested for spoken shots without recordings. Number WAVs from zero in spoken order for --takes. A changed story needs a fresh folder. Reuse approved lines by copying only matching clips into a recordings folder. --takes and --gemini can be combined to supply some and synthesize the rest. --captions skips dialogue.
- Check review.json for frame count, shot starts, black frames and FFmpeg loudness. The studio checks decoding and audio streams. It does not certify acting, foot intersections, or visibility. Review.jpg shows first, middle, final and FX onset frames. Preview.jpg is numbered by sample. The [legacy production notes](production.md) describe dependencies, rights and optional Whisper review.

## Extend without editing the rasterizer

Save new JSON sequences under blocks. Add named locations under sets. For a new 3D mesh component change parts.py, for a new pose change players.py, and for new camera curves or effects change timeline.py. stage.cpp only consumes geometric drawing commands and uses the original shared rasterizer. studio.py handles speech, audio mixing, final composition and verification. Run python scripts/check_studio.py for offline regression checks. Add --catalog PATH.jpg to rebuild the catalog.
