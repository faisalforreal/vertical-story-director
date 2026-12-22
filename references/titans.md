# Giant bosses

Any monster in bosses.json can now use `size` up to 24.
The two kings are animated effects. Use `{"type":"colossus_king","from":[0,-20],"size":14}` or `skeleton_king`.

Add `"titan"` to a shot so the camera fits the giant. It replaces the normal camera and `move`.

| titan | shot |
| --- | --- |
| reveal | starts behind the hero, then pulls back and tilts up |
| look_up | low and close, the boss overflows the frame |
| standoff | wide view of hero and giant |
| circle | standoff with a slow arc |

[See the camera sheet](../assets/titans.jpg). Titan shots use a distant ridge and sky in place of the foreground buildings so scenery cannot hide the giant. Keep a single large enemy visible for the whole shot. Camera selection uses the tallest specified enemy. Use the eight cast monsters for named sockets, combat and phase changes. The kings use preset animation without targetable joints. An adult lead is about three scene units tall before actor scale. A monster's size is a rig multiplier, not a hero count.

Keep the boss around z = -20 and the hero around z = 2.
Example: `python scripts/studio.py titans OUTPUT --captions`
