---
name: vertical-story-director
description: Make, revise, voice, render and review 30-second vertical 3D fantasy comedy Reels using the Staring Contest runtime on Windows. Use for stylized characters, a crowd, Gemini speech, timed captions and a magical reversal. For arbitrary scenes or different lengths, adapt the supplied source before rendering.
---

# Vertical Story Director

Start with the bundled production. Keep the character acting, varied shots, location, sound design and comic timing unless the brief changes them. Do the editing and rendering yourself. Resolve the skill directory from this file. Run PowerShell in the user's project and put output outside the skill.

## One command

Set `$tool` to the absolute path of [scripts/reel.py](scripts/reel.py). For the standard install use the following commands.

```powershell
$tool = "$HOME/.codex/skills/vertical-story-director/scripts/reel.py"
python $tool ./episode-01
```

This rebuilds Staring Contest offline. It compiles the renderer, mixes the bundled Gemini takes, drives faces from speech, checks feet, renders 900 frames and inspects the MP4. No setup account is needed for this example. See [production notes](references/production.md) for dependencies, audio provenance and troubleshooting.

## Make a fresh episode

1. Run `python $tool --new episode.json`. Edit that JSON yourself. Name the episode, write 11 lines and keep the role numbers. The table below gives the order. Use concrete, short dialogue. Leave captions absent for automatic phrase splitting. Change clothes, hair, energy colors and cameraZoom as appropriate. Keep four different voices. Default to American accents. Only use a British voice when specifically requested for a British character.
2. Match the action. An anxious baker and an unbothered hero face an armored authority in a crowded square. The hero opens their eyes, fires a beam and acquires the giant's shadow. Make the first line explain why the last image is funny. A different example rule is “Every shadow here owes the king a tax.” The closing line could be “Bro, he owes you now.” Read [direction](references/direction.md) when changing the action. Text edits alone leave physical staging intact.
3. Run `python $tool ./episode-02 --story episode.json --check`. Fix errors. When authorized for Gemini, run `python $tool ./episode-02 --story episode.json --gemini`. Only changed lines go to Google. Use an existing GEMINI_API_KEY or the masked local prompt. Never put keys in chat, project files or command arguments. For offline recordings replace --gemini with `--takes ./recordings` containing changed slots named 0.wav to 10.wav.
4. Inspect reel.mp4, Review.jpg and Motion.jpg in the output. Verify the reveal, speaking faces, readability, timing and audio. Check the action against the brief. Correct problems and rerender to a fresh directory. Return the MP4 link, review sheet and limitations. Disclose whether audio was heard or only measured.

| Slots | Role | Performance |
| --- | --- | --- |
| 0 | 0 narrator | One rule, up to nine words |
| 1, 2 | 1 baker | Panic, then call to the hero |
| 3 | 2 hero | One-word refusal |
| 4 | 3 giant | Accuse over the boot impact |
| 5 | 2 hero | Exploit a loophole |
| 6 | 3 giant | Three terse escalating commands |
| 7 | 2 hero | One calm word before the blast |
| 8 | 3 giant | Stunned reaction |
| 9 | 2 hero | Underplay the victory |
| 10 | 1 baker | Point out the visual reversal |

Use --preview on a render command for a 35-frame sheet and audio first. Repeat without --preview in the same folder for the unchanged final. Save a new version when editing. Reuse unchanged custom speech via --takes with only matching recorded lines. For exact manual captions copy [the original](assets/story.json) instead of using --new. [Example contact sheet](assets/example.jpg).
