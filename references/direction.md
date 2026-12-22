# Directing an episode

This is the actual Staring Contest production engine. The completed version used a Windows CPU renderer, Python compositing and FFmpeg. Earlier Blender explorations, Flux and Aura tests are outside the runtime. No armature, downloaded motion library, account switching, other skills or Blender helper is required.

## Story recipe

Write the rule, the loophole and the last joke first. Make the audience see the punchline before the baker finishes saying it. Keep one strong emotion per shot. The world stays populated even when only two characters speak. Show the tower of armor from below and Bram's face almost motionless. The contrast sells the victory.

| Frames at 30 fps | Acting, camera and sound |
| --- | --- |
| 0–51 | Push into the threat. Give the narrator a single rule. |
| 52–85 | Escort insert with wisp and distant guards shows the consequence. |
| 86–149 | Worried baker reaches up. Show tears and avoid a smile between syllables. |
| 150–224 | Whip to closed eyes. Let the plea play off camera. Leave a beat before the curt refusal. |
| 225–269 | Boot insert, arrested motion, stomp on 246. Ground cracks, dust, debris and stone sounds share the hit. |
| 270–342 | Tilt from boot to helmet. Warden leans in. |
| 343–417 | Music drops away. Shrug, lowered eyelids and an absurdly literal answer. |
| 418–492 | Threat escalates, light from the orb spills over both characters. Accent 437. |
| 493–554 | Close-up, tiny nod, breath of silence, eyes snap open at 522. |
| 555–563 | High-contrast speed lines, one inversion at 560, bass and burst. Flash warning. |
| 564–659 | Beam, sparks, expanding ground ring, backward skid and kneel. Crane up to show scale. |
| 660–734 | Helmet reaction, crooked angle, visor blinks. |
| 735–794 | Hero deliberately blinks, lowers bread and delivers the mundane exit. |
| 795–897 | Baker points. Tilt down. Horned shadow rises at 823–841 and crosses toward the hero at 839–879. Footsteps every eight frames. Last bass hit at 878. |
| 898–899 | Clean black tail. |

## Controls and limits

Use integer start frames and exclusive end frames. Manual captions are lists of [start,end,text]. Use a vertical bar for a two-line break. The renderer fits Georgia to the width, uses outlined capitals for emphasis and animates scale on entry. Automatic captions divide by words. For accuracy compare speech onsets and adjust manually. Preserve the delivery instructions for lines you want reused. If the printed tempo factor is above 1.3, check intelligibility, shorten the line or widen its slot. The original Warden command reached 1.5.

The ten hex colors map to materials in scripts/square.cpp. cameraZoom multiplies every focal length. Check close-ups at both extremes. For a genuinely different action, copy the skill to a working version, then edit these functions together.

- face, hero and knight control pupils, tears, brows, jaw, shoulder motion, asymmetric hands, scarf, head follow-through and planted targets. Keep the torso moving over the feet. Test silhouettes at phone size.
- town, floorSky and lamp draw the square. shadow and fx attach the reversal and effects to the scene. render sets shot boundaries, framing, crowds and draw order. Preserve the Y-up convention.
- film.py finishes glow, depth falloff, haze, ink frames and captions. Use the same frame for the contact pose, dust origin, sound transient and shake. Change mix.py alongside visual timing.
- contacts.py checks sole centres for the two friends, Warden and six guards. It excludes airborne pairs, the Warden transition and the escort insert. It cannot detect every mesh penetration. review.py assumes 900 frames and samples specific shots. Update both tests when changing choreography.

A new story with different blocking, running, sets or an alternative payoff requires source work. The JSON controls performance, speech, captions, materials and zoom within this choreography. Never promise that changing dialogue will create unseen movements.
