# From a premise to timed scenes

Start by reading SKILL.md, the brief and one or two examples. Run `python scripts/architect.py --stock` for IDs from the current renderer, blocks and registries. Check [cast](ensemble.md), [shots](library.md), [fight moves](bosses.md), [titan cameras](titans.md), [effects](vfx.md), [extra presets](bosspack.md) and any new registries before inventing substitutes. The old replay has a separate [direction guide](direction.md).

## Quick route

From the checkout, use a fresh directory for each generation. No TTS request is made by the builder.

```powershell
python scripts/architect.py ../plan --seconds 75
python scripts/studio.py ../plan/episode.json --check
python scripts/studio.py ../plan/episode.json ../stills --preview
python scripts/studio.py ../plan/episode.json ../cut --takes ../dialogue
```

Or use --captions for a music and effects cut without voices. Only use --gemini when the user authorizes new speech. Supply recorded WAVs in spoken order starting at 0.wav. The output includes stock.json, beats.txt with selected stock and timings, and episode.json. [Example brief](../assets/midnight.json) → [beat sheet](midnight.txt) → [executable episode](../assets/examples/midnight.json).

## Change the story

Copy assets/midnight.json to a working folder. Rewrite title, logline, the five act summaries and the dialogue map together. Change hero, partner, boss, world, finalWorld, prop, payoffProp, weapon, power and finalSize. The power field takes a single origin-based effect such as time_stop or halo_blades. Set voices by role if needed. Use `python scripts/architect.py ../new-plan --brief ../my-brief.json --seconds 65`. Optional noFlashes removes impact and ink wipes from the template. Bright or fast effects may remain.

This is a deterministic action-comedy template. It does not infer a new plot from free text. The writing agent supplies the rule, loophole, visual payoff and dialogue. For a different premise, replace entire acts with a scenes field, or edit the generated shots directly. Each replacement has a weight for timing and a self-contained shot. Cue times are relative to the supplied shot sec or weight. Example replacing act 1 of a short cut follows.

```json
{"scenes":{"1":[
  {"weight":3,"shot":{"cam":"wide","move":"scale_reveal","crowd":8,"actors":{"partner":{"do":"sprint","at":[-2,0],"to":[2,0]}},"speaker":"narrator","say":"In this town, couriers race the sun."}},
  {"weight":1.5,"shot":{"cam":"close","focus":"hero","actors":{"hero":"nod"},"speaker":"hero","say":"We have ten seconds."}}
]}}
```

Use actor IDs hero, partner, boss and giant. The latter is the enlarged phase-two body of the boss. Keep dialogue assigned to boss, using offscreen when needed. Use objects for replacement shots and preserve long-cut coverage. A peak shot uses peak 1 in act 3 or peak 2 in act 5. For custom timing outside the 15–120 second generator range use the main studio's 1–300 second timeline.

## Direction checklist

Default to 60–90 seconds unless asked otherwise. Start with the rule in the first three seconds over motion. Make the protagonist calm and the partner reactive. Populate the set with silent bystanders. For a 75-second episode use roughly these timings.

| Act | Time | Story job |
|---|---|---|
| 1 | 0–12 | Demonstrate a strange rule and who risks breaking it |
| 2 | 12–28 | Trap the partner. Drop music for a deadpan turn of up to eight words |
| 3 | 28–44 | Aerial impact, practical effect, rescue and reversal |
| 4 | 44–61 | Allow 5–8 seconds of banter. Reveal phase two. Drop music for a tiny counter |
| 5 | 61–75 | Larger second impact, visual consequence and a 3–6 second callback of two to seven words |

Aim for 30–50 shots averaging 1.4–2.5 seconds. Include six eyes, feet or hands inserts, ten close or medium reactions, four low or wide views and aerial coverage in both peak acts. Move the camera on longer medium shots. Keep lines below ten words and use up to four speaking characters plus narrator. Use distinct voices with General American delivery by default. Short cuts under 55 seconds condense the escalation to one payoff. Check the story still makes sense after trimming.

Use exactly one of shots, storyBeats or battle. Use one speaker per shot. Avoid sampleTake for new dialogue. Use seconds or beats per shot. Keep fitVoice and syncCaptions enabled for new voices. Recheck timing.json after speech fitting, since a longer take may change runtime. Stage throws as release, flying prop and catch. Do not assume collision detection. Return the selected stock, beat sheet, working episode and validation result to the user.
