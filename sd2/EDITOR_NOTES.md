# Soundodger 2 editor notes

Built up from the dev's videos and from studying real community levels.
**Confirmed** = stated in a video or shown in the editor UI. **Inferred** = deduced from level files, not yet tested.

## Files
- Level folder = `header.txt` (`key|value`: title, artist, url, length, bpm, firstBeat) + `music.ogg`/`.mp3` + `thumb.png` + one `.xml`.

## Emitters (enemies)
- Confirmed: numbered clockwise from the top (1 = top). With 8: 1 top, 3 right, 5 bottom, 7 left.
- Settings: amount (`en`), exclude list (`hidden`), animation (`enDisplay`), flare.
- Confirmed: aimed emitters show a cone/wedge telegraph while paused in the editor (green = start, red = end).

## Bullets (pattern panel)
- Confirmed: **normal** pattern has single sliders: rows, offset, amount, speed, spread.
- Confirmed: **stream** adds duration + rate and every slider becomes a pair = **start → end over the stream**.
- Inferred: in XML, normal patterns still store pairs; the 2nd value is unused.
- Confirmed: rows = a column of bullets in a line. Laser = beam across the arena (duration, offset, amount, spread; no speed).

## Extras
- **Dome** (confirmed): a circle the **player cannot pass through**. Size 100 = the whole arena. Size is a pair: start → end, animated over the duration.
  - hard = bullets can't pass either; soft (dotted outline) = bullets pass, the player still can't.
  - placement radial = distance + angle from centre; coord = x,y. Can obey gravity/twist.
  - Caution: a big off-centre dome takes away most of the arena. v2's 100-size "half-arena" domes are risky.
- **Text** (confirmed): start/end size pair, position x,y, duration, outline, colour, fade (in,out), angle, animate by letters/words with an end %, onTop draws over everything (stays sharp during blur).
  - purpose: lyrics / commentary / always-on. Players can toggle lyrics and commentary, so gameplay-critical text must be always-on.
- **Filter** (confirmed): intensity 0-100, duration, fade in/out. **Only one filter shows at a time**: the most recently started one wins, and when it ends the previous still-active filter comes back (so short flashes over a long base filter work).
  - Known names: accent, air, bleak, exposed, invert, grayscale, grayscale_invert, poster, redder, glare, honey, bleach, maritime, cinewarm, shift_right, shift_behind, iso_* (isolate one colour).
- **Clear**, **ArenaAngle** (reset/tilt arena) exist as extras.

## Events (inferred from files, to be tested)
- Keyframe tracks per type; value interpolates between consecutive keyframes; two keyframes at the same time = instant jump. `in`/`out` = easing flags.
- time: 1 normal, 0 freeze, negative = rewind (used by the community).

## Challenges / settings
- forced power (slow, shield, zip), clones, movement types (e.g. outside), player size, mirror/wrap etc. show as icons on the level ticket.
- Level notes and artist website appear in level select.
