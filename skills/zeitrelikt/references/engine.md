# Engine

`film.py` in the project:

```python
import sys; sys.path.insert(0, '<skill>/scripts')
from core import *; from gfx import *; from open_fx import *
defmap('nile', 31.2, 27.5, 14)                       # name, centre lon, lat, width in degrees. Rendered once from real terrain
S(1, 'Wenn hier', opening_shot, None, 0, ('cave', .012))
S(1, 'versinken Teile', ph('S1_02', (.5,.5,.98), (.45,.45,.72)), lambda o,t,d: cap(o,t,'Gizeh','um 1890'), .8, ('wind', .009))
S(2, 'Der Nil', route_map('nile', (31,27,1.05), (31.3,29,1.5), [((32.9,24.1),(31.1,29.9),.5,2.5,.1)], [('Assuan',32.9,24.1,.3),('Gizeh',31.1,29.9,2.4)], ('Granit aus Assuan','800 Kilometer')))
HOOK.append(lambda: EV.append(('boom', tm(5,'Der Stein fällt'), .3)))
main()
```

`S(part, cue, picture, overlay=None, tr=.7, amb=None, after='', at=None)`: the shot begins at the spoken words `cue`. `tr` seconds of dissolve, 0 = cut, or `(tr_water, 1.0)`. Wrap a picture that needs spoken times in `dyn(lambda R: lights_map(..., R('achtzehnhundert'), R('drei Millionen'), ...))`; R gives seconds since the shot began. A picture is any function `f(t, d)` returning a float32 BGR frame 1080x1920; an overlay is `f(o, t, d)`. Colours are written `C(r, g, b)`.

Pauses inside a part: `split_voice(1, (0,4.70,2.0), (4.70,10.64,8.2), ...)` = (from, to, film second). Cut only between words; see `cache/words/S1.json`. Defaults: START, GAP, LEAD, TAIL in core.py.

## Pictures (eng.py)
- `ph(key, r0, r1, par=.05, dx=0, sat, con, gain, tint)` full-frame move; r = (centre x, centre y, width) as fractions. Black-and-white archive: `sat=0, tint=SEP`.
- `pr(key, board_colour_BGR, side, hfit)` print on a coloured board, for small or upright pictures. `film(key, t0, crop, board)` very old film.
- `vd(key, t0, r0, r1, speed, sat, gain)` footage, crops with r0/r1 hide modern things. `ramp=lambda t,d:` own timing (a wheel that comes to rest).
- `cap(o,t,main,sub,t0,t1)`, `title(o,t,'Name' or ['two','lines'])`, `text(o,s,x,y,'AX'|'AM',size,colour,alpha,align)`.

## Maps and numbers (gfx.py)
route_map, sea_map, area_map with `borders(1880,'german')`, pin_map, lights_map, flow_map, people, dim_out, numbers, fade_out, shake, end_title. On a map keep labels at least 120 px from the edge, and check a frame near the end of the shot: that is where they collide. Write new scenes in the same manner when the topic asks for them (a pyramid growing course by course, a cross-section with its chambers); `references/ruhrgebiet/gfx.py` has a ground section, bank notes, steel rings, a night flight and a brass plate to learn from.

## Opening (open_fx.py)
- `word(lines, x, y, fit)` mask of capitals; `ink(o, m, colour, a, shade)` lets it take the light of the surface; `behind(o, m, front, colour)` hides it behind something; `lie(m, quad)` puts it on a wall or on the ground along the vanishing lines; `reveal(m, u)`.
- What stands in front: `depth_front` for photographs, a brightness mask for sky, and for footage depth per frame (`references/ruhrgebiet/opening.py`, function miner3, plus prep in opening_base.py). Check that the hidden letters still leave the word readable.
- `water(o, level, t)`; transitions tr_water, tr_down (strata colours can be changed), tr_exit, tr_dive, tr_fog, tr_light.
- The sinking square with a house: functions pit and aerial in opening.py / opening_base.py.

## Traps met before
- `scipy`/`cv2` maps must be float32; a stray float64 stops cv2.remap.
- Water, noise and fog textures wrap with `tri()`, not `%`, or a seam runs through the picture.
- Any mask that switches on at the start of a transition jumps by one frame. Ramp it with `sm(0,.3,u)`. `film.py check` finds such jumps.
- Do not lower brightness inside grade() to fade out; multiply the finished frame.
- Low-resolution faces become masks when enlarged: `nosr.json`.
- Rendering is slow in long commands: run it in the background and use the time to look at stills. It resumes after an interruption.
- Speech-to-text writes numbers as digits; that is not an error of the recording.
