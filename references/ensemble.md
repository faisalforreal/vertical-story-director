# Studio expansion

For a tested voiced short, run `python scripts/studio.py intern ../first-day` from the checkout. Use a new output each time. No credentials are needed. [Intern](../assets/examples/intern.json) uses two cached Gemini lines. [Evacuation](../assets/examples/evacuation.json) combines a giant, a rescue and a portal. [Awakening](../assets/examples/awakening.json) is the supplied effects demo.

## Make the next episode

Use the same lead ID in every shot. Edit the story JSON, leave the rig code alone. Choose a recurring location, a single problem and a visual consequence. Write one short sentence per spoken beat. An example with no external calls follows.

```json
{
  "title":"Last train home",
  "world":"grove",
  "cast":{"Zia":"Zia","Kest":"Kest"},
  "storyBeats":[
    {"beat":"alarm","who":"Kest","caption":"THE LAST TRAIN!"},
    {"use":"lift_out","a":"Zia","b":"Kest"},
    {"use":"gate","who":"Kest","place":"station"},
    {"beat":"return","who":"Zia","with":{"Kest":"cheer"},"caption":"JUST IN TIME"}
  ]
}
```

Save it as episode.json. Run `python scripts/studio.py episode.json --check`, then use `python scripts/studio.py episode.json ../proof --preview`. Inspect faces, hand placement, the first and last pose of each shot and crowded wide shots. Use `python scripts/studio.py episode.json ../final --captions` or supply authorized Gemini speech with --gemini. Do not send sample lines or keys to other providers.

## Adult bodies

All four named leads default to adult proportions, including the armored Brass design. Legs, neck, shoulder span, hands, clothing, gaze framing and jump clearance change together. Set {"lead":"Rune","adult":false} for compact proportions or {"type":"ranger","adult":true} for a taller base character. Size is a separate uniform scale. Automatic eyes, close and hands framing follow the adult sockets. Manual aim overrides tracking. Recheck old manual shots.

## Four leads

See the [turnaround sheet](../assets/leads.jpg) and [design data](../assets/leads.json). Each signature is built in head and torso coordinates. These are original characters with stable colors, proportions, wardrobe and voice assignments.

| ID | Design | Dramatic role | Gemini |
| --- | --- | --- | --- |
| Zia | Amber braid tie, star headband, red jacket, satchel and gold scarf | Impulsive courier | Kore |
| Kest | Teal face stripes, crystal earring, pointed ears and tipped tail | Anxious, fast scout | Puck |
| Rune | Swept violet spikes, bamboo sprig, gold star and cape | Deadpan inventor | Iapetus |
| Brass | Copper ear cups, armor and glowing chest core | Protective automaton | Algenib |

Rune is the default narrative lead and Kest the scout in [the boss example](bosses.md). All four use sharp brows, expressive eyes and dimensional hair or armor. Set {"lead":"Rune","anime":false} to use the earlier head style without bamboo.

Use {"lead":"Brass","size":2.5} in cast to stage a giant. Keep size constant across cuts unless transformation is deliberate. Do not change style or costume overrides shot by shot. Use a different voice if casting a second instance of the same lead. Run `python scripts/lineup.py ../lineup.jpg` to compare across five poses and angles per lead.

## Beat cards and reuse

Use storyBeats instead of shots. Entries can be standard shots, block uses, or cards. A card supplies beat and who. Optional pose overrides the actor action object, with adds other actors, and say makes who the default speaker. For example {"beat":"vault","who":"Zia","pose":{"at":[-1,0],"to":[1,0],"height":1.4,"force":1.6},"followHeight":true}. Explicit actors, sec, cam or focus override defaults. Each card becomes one shot. The planner allocates beats according to word count and tempo. Default 168 BPM. The music file does not time-stretch to a custom BPM.

| Goal | Cards |
| --- | --- |
| Setup and motion | establish, pursuit, alarm, decision |
| Physical change | vault, clash, protect, giant, rescue |
| Payoff | aftermath, question, answer, reveal, return |

Extra multishot blocks in [blocks.json](../assets/blocks.json) use the same syntax as the [original eight](library.md). Use relay with a, b and item for a running handoff. Use intercept or counter with a and b for a staged fight. Use lift_out for the rescuer a and stranded b. Use gate with who and place to change worlds. Use pursuit with runner a and pursuer b. Each block directs poses and cuts. The actors do not autonomously solve grips, hits or collision paths.

## Direct the rig

- New motion names are sprint, vault, long_jump, land, skid, lunge, uppercut, parry, dodge, stagger, haul, brace, salute, guard, kneel_reach and whirlwind. Supply at and to for travel. Vault and long_jump use anticipation, an airborne arc and recovery. height is 0.2–4. force is 0.1–3. Use steps for full gait cycles. Avoid excessive speed for small actors.
- New mood variants are furious, terrified, hopeful, skeptical, relieved, wink, determined and stunned. Several reuse an existing facial base. Use gaze between -1 and 1. Use pose at the cast, action or stationary sub-action level to add offsets. Example actor {"do":"guard","mood":"skeptical","pose":{"left":[-0.32,0.74,0.46],"right":[0.35,0.85,0.4],"lean":11,"turn":-16,"roll":-6,"sink":0.09,"blink":false}}. Hands use local torso coordinates. Lean, roll, nod and turn are degrees from -70 to 70. Sink lowers the hips up to 0.23. Omit blink for automatic blinking. With a beat card these fields are nested under pose.pose.
- Other settings include temple, grove, rift and arena. New props are axe, hammer, staff, compass, potion, scroll, torch and parcel. Crowd shots accept crowdType (base preset), crowdMood, crowdAction, reactAt in seconds and crowd up to 30. Extras respond with staggered timing. Use [VFX and camera notes](vfx.md) for moves and sockets.

## Voice-first timing

Set fitVoice and syncCaptions true at episode or shot level. Supply --takes with numbered WAV files or authorize --gemini. The first pass numbers speech, then fitVoice lengthens shots to cover recorded duration, delay and 130 ms of release. Set snapVoice true on a shot to round speech coverage up to a beat. Leave room for pauses. The initial --check duration precedes audio fitting. Inspect timing.json for final frame offsets. No new speech is generated for a matching sampleTake index from the original story. Remove sampleTake when changing text or voice.

Speech drives jaw opening per frame from the smoothed waveform. syncCaptions shifts phrase boundaries toward quiet frames. For manual accents place subtitles and mouthKeys on a shot as lists of [start second, end second, value] measured from shot start. For example {"speaker":"Rune","say":"Go!","subtitles":[[0,0.8,"GO!"]],"mouthKeys":[[0,0.09,"teeth"],[0.09,0.32,"round"],[0.32,0.5,"rest"]]}. Values include rest, open, round, wide and teeth. Audio drives gaps between overrides. mouth.txt contains the automatic envelope. Visors react with light instead of lips. No automatic phoneme recognizer is included.

## Tests and source map

From the skill root run `python scripts/coverage_check.py ../effects.jpg` for offline checks and a rendered sheet. Omit the path for command-stream tests. ensemble.py owns costume and travel, players.py the local rig, parts.py the set and props, score.py beat and speech timing, timeline.py frame compilation, kinetics.py event sockets and forces, vfx.py effects, studio.py the mix and film. The C++ backend also draws triangle facets for the leads and monsters. See [coverage](coverage.md) for evidence and known gaps.
