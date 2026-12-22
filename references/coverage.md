# Reusable studio coverage

Baseline is Git commit 4753fe6. This is a planning assessment of breadth, not a production quality rating. Use the requested baseline of 10 as an anchor. Each of ten work areas starts at 1 for the previous workflow. Add one point per demonstrated capability in the middle column, up to six per area. The final three points in every area are reserved for broader evidence: varied end-to-end productions, automated failure detection across edge cases and an independently reviewed production library. Each score is judgment based. The counts below are separate inventory measurements.

| Area | Added evidence over baseline | Before → after | Remaining work |
|---|---|---|---|
| Recurring cast | stable IDs, per-lead wardrobe, scale and build, voice pairing, multi-angle sheet | 1 → 6 | No general character sculpting or wardrobe collision solver |
| Acting | hand placement, head/body offsets, directed blink, additional expression variants | 1 → 5 | Eyelines and shape blending are manual |
| Locomotion | planted sprint, travel-aware jump phase, landing compression, socket tests | 1 → 5 | No uneven ground IK or automatic momentum matching |
| Choreography | fight pairs, rescue poses, reusable pursuit/handoff blocks | 1 → 4 | Staged grips and hits, no paired constraint solver |
| Camera | compound moves, velocity lead, height following, scale pullback, strength controls | 1 → 6 | No occlusion avoidance or automatic reframing |
| World and scale | new set families, prop kits, crowd type and reaction timing, giant staging | 1 → 5 | Shared mannequin proportions and modular scenery |
| Effects | supplied preset port, moving sockets, sampled trails, force-scaled launches, fixed contact origin, ink wipe | 1 → 7 | No fluid simulation or persistent destruction |
| Speech | voice-first shot fit, optional beat rounding, keyed mouth overrides, recorded envelope | 1 → 5 | No automatic phoneme or accent check |
| Sound and text | contact foley, manual subtitle windows, quiet-boundary captions | 1 → 4 | Music loop and main SFX recordings unchanged |
| Beat planning | named cards, duration allocation, mixed blocks/cards, inspectable timed manifest | 1 → 5 | User or agent still writes plot and supplies staging |
| Total | 42 additional capability checks | **10 → 52** | Rerate from actual use across new episodes |

## Boss expansion

The 52-point milestone above predates the combat additions. Keep that planning estimate until more productions are reviewed. The inventory below includes the [boss expansion](bosses.md). The previous compact-character version of The Last Shield decoded 383 frames at 720 × 1280 and 30 fps with stereo audio, 12.77 seconds, −15.3 LUFS and −5.1 dB true peak. The separate check_battles.py sampled 75 shot midpoints across eight presets and five routes and checked skystrike foot heights at the start, midpoint and end. These checks do not measure weapon collision or guarantee continuity across cuts.

The adult revision includes a five-act [episode builder](architect.md), 16 additional presets, four titan cameras and three example episodes. The 75-second Midnight script checks at 2,250 frames before voice fitting. Visual review used sampled stills of adult poses and shots. Earlier full render measurements do not apply to the new proportions.

## Inventory

| Component | Before | After |
|---|---:|---:|
| Reusable named leads | 0 | 4 |
| Base looks | 15 | 15 |
| Humanoid action names | 32 | 53 |
| Monster presets / body plans | 0 | 8 / 5 |
| Monster actions excluding idle | 0 | 10 |
| Battle moves / routes | 0 | 22 / 5 |
| Mood names | 10 | 18 |
| Worlds | 10 | 14 |
| Props | 15 | 23 |
| Camera framings | 12 | 12 |
| Additive camera moves | 0 | 10 |
| Visual effects including six giant appearances | 11 | 51 |
| Titan camera modes | 0 | 4 |
| Sequence blocks | 8 | 14 |
| Beat card types | 0 | 14 |
| Example scripts | 5 | 14 |
| Processed sound cues | 14 | 14 |
| Bundled Gemini takes | 11 | 11 |

Names include variations on existing motions. The four leads combine existing base looks with new geometry. Score and inventory should be reported separately. Run `python scripts/coverage_check.py` for current counts and offline checks.

## Earlier integration evidence

Compared both nested archives with the extracted review folder. All seven files matched. git apply --check accepted the patch at 4753fe6. The proposed patch added 15 parametric effects and 7 moves to the existing shot compiler and a second glow pass. The integration ports those effects using the supplied parameters in assets/effect_presets.json, keeps the supplied Awakening example and adapts the drawing code locally. The original downloaded Python files were not run. Existing glow and anchor-based light replace the extra frame-wide bright-pixel pass. Ground cracks use stable random branches and the shield height parameter changes its shape. The available SFX bank supplies all preset sounds. The original reference videos are not needed for replay.

First, middle and last frame drawing streams of each shot in the five previous examples matched the old build byte for byte at mouth value 0.27 after restoring the default sway and mouth width. These are sampled commands, not full video comparisons. The four-lead sheet sampled 20 poses/views. The effects sheet sampled all 18 additions. Frame checks exercised eight examples and all blocks. One 1.6 s flat-ground sprint gave 20 adjacent planted pairs per foot, maximum sole-center delta below 1e-12 scene units. This tests analytic rig targets, not mesh collision. The seven-shot Intern demonstration decoded 352 frames, 720×1280 at 30 fps, stereo 48 kHz, 11.73 s with no near-black frames, −17.2 LUFS and −5.1 dB true peak. The original 303-frame estimate grew to fit the two cached takes. No live TTS call was needed.
