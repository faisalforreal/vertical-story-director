---
name: vertical-story-director
description: Write, animate, voice, render and review original vertical 3D shorts and Reels on Windows. Assemble stories from reusable anime-style leads, giant monster battles, worlds, action sequences, props, camera moves, Gemini voices, captions and effects. Use for new episodes or faithful replay of Staring Contest.
---

# Vertical Story Director

Turn the brief into a finished MP4. For a new story use **studio.py**. Resolve its absolute path beside this file under scripts. Keep the story and output in the user's workspace outside this skill. Use the old [replay workflow](references/replay.md) only for Staring Contest.

## Write and stage a new story

Read the [episode builder](references/architect.md) and run `python scripts/architect.py --stock` for the live library. For a voiced action comedy, default to 60–90 seconds with two escalating reversals unless the brief specifies another length. Adapt [the brief](assets/midnight.json) and run `python scripts/architect.py ../plan --brief ../my-brief.json --seconds 75`. Check the generated episode, beat sheet and timing before rendering. For an immediate example use `python scripts/studio.py midnight --check`. The script does not generate speech or require API access.

Rune, Kest, Zia and Brass now use [adult proportions](assets/leads.jpg). For monumental scale, use [titan cameras and kings](references/titans.md), [boss effects and health bars](references/bosspack.md) or [the titan example](assets/examples/titans.json).

## Monster battles

Start with [the roster](assets/monsters.jpg), [the fight guide](references/bosses.md) and [example frames](assets/battle.jpg). Run `python scripts/studio.py breach ../fight01 --captions` from the checkout for a complete offline fight. For a new episode copy [breach](assets/examples/breach.json), change the cast and world, then pick a combo or put dialogue shots between attacks. Use [colossus](assets/examples/colossus.json) for a duel or [ambush](assets/examples/ambush.json) for a rescue. Inspect contact and scale before delivery.

## New episodes

For reusable heroes and beat-driven direction, read [the ensemble guide](references/ensemble.md). Start with [four leads](assets/leads.jpg) and [effects sheet](assets/effects.jpg). For the smallest working voiced example run `python scripts/studio.py intern ../first-day` from the skill root with a fresh output path. It uses cached Gemini takes and works offline. Copy [the recipe](assets/examples/intern.json), change the plot and remove sampleTake for new dialogue. Keep the same lead IDs across stories. [Coverage and limitations](references/coverage.md) distinguish new components from variants.

## Fast path

1. Decide what someone wants, what gets in the way and what the audience sees change. Give the last shot a visual payoff. Choose characters from the [picture catalog](assets/catalog.jpg).
2. Write episode.json. The minimal version below uses reusable blocks. Each use expands into multiple shots. Change names, lines and objects to fit the brief. Use [the parts list](references/library.md) for other actions, sets, timing and effects.
3. Validate and render. Inspect the pictures yourself, fix the story file as needed and deliver the result.

```json
{
  "title":"A small apology",
  "world":"forest",
  "cast":{"Fern":"ranger","Sun":"fox"},
  "shots":[
    {"use":"arrive","who":"Fern"},
    ["Sun","cry","sad","You forgot my birthday.","close",2],
    {"use":"give","a":"Fern","b":"Sun","item":"cake","line":"You remembered!"},
    {"use":"celebrate","a":"Fern","b":"Sun","title":"JUST IN TIME"}
  ]
}
```

Short shots use [name, action, emotion, line, camera, seconds, held prop]. Only the first two are required. Use null to skip optional values. Use object shots for more than one person or a moving camera target. Only listed actors appear. A location stays active until changed.

```powershell
$studio = "$HOME/.codex/skills/vertical-story-director/scripts/studio.py"
python $studio episode.json --check
python $studio episode.json ./preview-01 --preview
python $studio episode.json ./final-01 --gemini
```

For a checkout, set $studio to that checkout's scripts/studio.py instead. A quick offline demo is `python $studio orbit ./demo --captions`. Do not run new Gemini requests without authorization. Use GEMINI_API_KEY or the masked local dialog. No keys in JSON, chat or shell commands. Use --takes ./recordings with 0.wav, 1.wav and so on in spoken shot order for supplied speech. Use --captions for an explicit no-speech version. A preview is offline by default. A normal render includes sound, captions, mouth animation when voiced and automatic checks.

## Make it good

- Start with movement. Cut between context, face, detail, action and consequence. Preserve eye direction. Use silence before a turn. Let the reaction land.
- Use the smallest changes that fit. Mix blocks with simple shots. Leave the renderer alone for supported stories. Make large visual changes by switching the set and cast. Use different voices per character and General American delivery unless the brief explicitly calls for a British character and accent.
- Inspect Preview.jpg before a costly final. After encoding inspect Review.jpg and review.json. Check cropped hats, handoffs, feet, who is speaking, sound levels, caption timing and the final joke. Review audio when possible. Report honestly when only measured.
- Fix issues in a fresh output folder. Reuse only matching voice takes. Return the MP4 and review links. Preserve prior versions.
- Read [runtime and asset notes](references/production.md) for Windows dependencies and rights. The bank contains processed reference audio. Use cleared replacements for publishing. No automatic installs.

## Recipes

[Space adventure](assets/examples/orbit.json) · [Magic and changing seasons](assets/examples/spring.json) · [Birthday comedy](assets/examples/party.json) · [Rainy harbor with reusable blocks](assets/examples/harbor.json) · [Alien encounter with chained actions](assets/examples/visitor.json)

The studio uses 30 fps and 720 × 1280. It accepts 1–300 seconds. Use --draft for 360 × 640. New geometry, physics and entirely new motions outside the parts library require extending components. Never claim exact motion capture, phoneme alignment or guaranteed physical contact.
