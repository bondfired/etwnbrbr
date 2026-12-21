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

## Bullet behaviour (confirmed, Bullets tutorial)
- **amount** = bullets fired at once; with spread 0 they overlap and look like one bullet.
- **aim**: center, player, or world (world: offset 0 = straight up, 90 = right; ignores arena spin).
- **par** (parallel): emitters fire parallel to each other instead of converging on the centre.
- **stream**: offset, speed and spread are start → end pairs over the duration; amount stays constant.
- **burst**: random spray. Speeds are random **between** the two speed values, inside the spread cone. Different every time.
- **arrow, bubble**: plain dodge bullets (bubble = big).
- **homing**: `life` = seconds it homes in on you (default 3).
- **plus**: a **boomerang**. It flies out and gets pulled back; `pep` = pull strength (low pep = flies far, slow return).
- **hug**: a bullet you **must touch**. If it leaves the arena untouched, it counts against your score.
- **bigHug**: you must stay inside it to fill a meter; `life` = seconds needed.
- **laser**: always a stream; **1 second harmless warm-up**, then it hurts. Amount + spread gives multiple beams; offset start→end sweeps.
- **heart**: a collectible that gives an extra hit. No penalty for missing it; its colour can't be changed.
- **error**: a legacy bullet from the first game.
- Up to 4 colours per bullet type (`col` 2-4 picks the extra ones).
- BPM and grid exist only for the editor; the game ignores them.

## Project setup (confirmed, Setting Up tutorial)
- The level folder name **must start with `[]`**; that's how the game spots a level. The XML name = the "working name" (one per difficulty; header.txt is shared).
- OGG recommended. Difficulty: easy / normal / advanced / difficult / impossible / challenge, or custom text.
- Challenges: clones (mirror, trail; amount), movement (normal, wrap, horizontal, vertical, progress, inside, outside), player size multiplier.
- Visuals: backgrounds classic, tess, trees, clouds, echo, none (none uses bg2 as a gradient). Floor/score opacity, arena glow, solid bullets.
- Locking: projects or difficulties can require grades, hearts or % from other levels.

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

## Prefabs (confirmed, Prefabs tutorial)
- Select a stretch of bullets (any layers) → "create prefab". The prefab repeats that pattern when dragged longer.
- Double-click to edit inside; a change applies to every repeat and every linked copy (same ID; linked copies turn purple).
- Ctrl+B breaks one back into its original layer; Ctrl+Shift+B breaks it back into all the layers it came from.
- XML: `<PrefabMaster ID dur>` holds the bullets (times relative to the pattern start); `<Prefab ID time offset totalDur lyr>` places a repeating instance.
- The dev builds most levels from prefabs. **Use them for repeating grooves: far less clutter, and edits to one bar update the whole section.**

## Playtest results (Test 1)
- rows = a straight line of bullets one behind another (confirmed by playtest).
- **Speed:** 8 and 10 felt **perfect**. Speeds 2-6 feel slow. Use about 8-10 as the main speed for regular patterns; slower bullets suit big or sustained shapes (bubbles, streams, spirals).
- **8-emitter single-bullet rings** (speed 4): offset 0, 30 and 60 all felt about the same, and all were fine. A ring of single bullets is not the danger. What made v1 impossible was the fans (amount 3-6 per emitter), high speed, and stacking patterns.

## Layer conventions (my generators)
- Layers are organisation only (confirmed: the game ignores them). Rule: **never two items at the same time on the same layer**, or the editor stacks their icons and you can only grab the top one. The generators auto-move collisions to the nearest free layer.
- Ya Mama bullet layers: 1 Kicks, 2 Kick fans, 3 Snares, 4 Hats, 5 Ghost hats, 6 Streams, 7 Lanes+bursts, 8 Spirals+rings, 9 Homing+rubber, 10 Hearts+hugs.
- Extra layers: 1 Filters (long), 2 Flash filters, 3 Countdowns, 4 Titles, 5 Domes, 6 Arena tilt, 7 Clears.
- Test levels: one test section per layer, named after the section; labels on extra layer 1.
