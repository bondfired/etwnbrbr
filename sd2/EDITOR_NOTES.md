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
- Confirmed: rows = a column of bullets in a line (start/end offset, spread, size across the column). Laser = beam across the arena (duration, offset, amount, spread; no speed).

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

## Events (confirmed, Events tutorial)
- Each event type is a row of **anchors** (keyframes). The value moves in a straight line between anchors. Two anchors at the same time = an instant snap ("stop on a dime"). Editor glitch: two identical anchors exactly on top of each other make the line disappear in the editor; avoid duplicates.
- **time** (time warp): 1 = normal, 3 = fast, 0 = bullets stop dead, negative = bullets run backwards.
- **spin** (spin rate): default 0; ±5 is a solid spin; passing through 0 reverses direction. Snapping between values makes a "ticking clock".
- **grav**: default 0; pulls bullets toward the bottom, or the top when the sign is flipped. Easiest to see with spin on.
- **size** (arena size, %): default 100; 25 is claustrophobic; above 100 the camera follows the player.
- **dist**: -100..100; positive = fisheye, negative = squeeze.
- **chrom**: 0..100; around 20-25 is a nice subtle level, 100 is way too much.
- **spot**: 0..100; a spotlight around the player; low values = a soft vignette.
- **blur**: makes the level blurry; use sparingly.
- **twist**: bullets curve as if spinning. twist = spin rate makes bullets fly straight in a spinning arena; twist alone makes hurricane curves.
- R reverses selected anchors' values; anchors copy and paste between event rows.

## Advanced bullet options (confirmed)
- Per pattern: obey **twist** (`twst`), obey **time warp** (`timew`), obey **gravity** (`grav`), **out of bounds** (`oob`: whether it disappears when leaving the arena), obey **clears** (`clear`). In XML, `="False"` turns that one off.
- **size = start,end bullet scale** (not width×height). Default 1,1. Normal pattern with amount: scales across the fan; rows: front-to-back; stream: over the duration. **Hitboxes scale with it.**
- Selecting several bullets and changing one field changes only that field on all of them.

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

## Community levels (studied from soundodger-community.com, SD2 category)
Techniques seen in popular levels (Endless Abyss, Brain Damage/Eclipse, Grains of Sand, Recovery, Ghost,
Big Shot, Purge My Existence, Odyssey). Studied for technique only.
- **Centre emitter:** `center="True"` in Settings adds emitter **0** in the middle. `en="0"` + `aim="center"` +
  `spread="360,0"` fires a ring outward; a stream with `spread="0,720"` spirals out.
- **deco="True"**: a harmless decorative bullet. Used as a wider, coloured "glow" twin under lasers.
- **Lasers as a main pattern:** often `par="True"` (parallel beams), short durations, `size="1,0"` (beam thins
  out over its life), fans whose spread opens slowly over many seconds (`spread="0,180"`).
- **Moving obstacles:** many small **soft** domes (size 10-15) placed radially with `oTwist="True"`, so they orbit
  when twist is on. Rings of them stepped 30 degrees apart, each a little later, make a marching circle.
  Domes also take `oGrav`.
- **Big text art:** hundreds of always-on, big (40+) text items as visuals, in many fonts: alfa slab one,
  goth, roboto mono, rubik glitch, anton, fredoka one, chopin script, courgette, press start 2P
  (suffix ` none` / ` white` = outline).
- **Settings seen:** `power` (forced power, e.g. blast), `moveType` (e.g. hori), `cloneType="trail"`,
  `playerSize` 0.75 / 1.5, `hidden` emitters.
- **Extreme events are normal in hard levels:** time warp -10..6, spin up to ±50 for flashes.
- **More filter names:** moonlight (very popular), polar, pastel, shift_left, iso_blue.
- Typical speeds stay around 4-8 even in hard levels; the difficulty comes from patterns, not raw speed.

## Timing / offset (measured)
- Cross-correlating bullet times with each level's own audio onsets: the official reference levels sit anywhere from -165 to +60 ms (no fixed convention). Biscuit and All Spice sit at +25 ms (bullets ~15 ms after the attack start), i.e. aligned in the audio.
- If a level *feels* off in game, it's playback latency on the player's setup: use the offset test level (`gen_offset_test.py`), then set `SHIFT_MS` in the generator.
- **Playtest result (confirmed):** on the user's setup, +50 ms (section G of the offset test) felt most in time. Biscuit ships with `SHIFT_MS = 50` (header firstBeat moved by the same 50 ms so the editor grid matches). **Default for new levels: build on the measured audio hits, then shift everything +50 ms.**
