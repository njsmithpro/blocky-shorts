# story.json

`examples/giant/story.json` is a complete, working film. Copy its patterns.

Space is in metres. **x** = right, **y** = away from the viewer, **z** = up. A normal person is about 1.8 tall. `turn`: 0 faces the viewer, 90 faces right, 180 faces away, 270 faces left.

```json
{"title": "...", "names": ["Nell"], "cast": {...}, "shots": [...]}
```
`names` keep their capital letter in the captions. Optional: `hold` (frames after the last word, 30), `width`, `height`, `voice`.

## Cast
```json
"kid": {"size": 0.8, "head": 1.12, "skin": "#e8b48c", "shirt": "#e8582a", "sleeve": 0.85, "pants": "#2b3a67",
        "shoes": "#f2f0ee", "hair": "messy", "hair_color": "#4a2a18", "wears": ["backpack"]}
```
- `hair`: messy, spiky, long, ponytail, puff, beanie, bald
- `wears`: chain, hat, crown, moustache, backpack
- `pattern` (shirt): plaid, stripes
- `size`: 1 = adult, 0.8 = child, 7 = giant. `sleeve`: 0 to 1. `wide`: body width
- Give everyone one strong shirt colour, so they're easy to tell apart when small.

## Shots
```json
{"id": "woke", "says": "I woke up", "set": "street", "mood": "night",
 "actors": [{"who": "kid", "at": [-2.6, 4.5], "turn": 300, "pose": "sit",
             "faces": [{"face": "sleep"}, {"face": "shock", "on": "woke"}]}],
 "props": [], "camera": {"on": "kid", "shot": "medium", "side": 15, "move": "push"}}
```
**`says`** = the exact first words spoken in this shot. The cut lands on them. Shots go in the order they're spoken.

**`on`** (faces, poses, sounds, shake, camera keys) = spoken words inside this shot, or seconds from its start.

- `set`: street, bedroom, field, beach, empty. Street options: `{"name": "street", "width": 12.5, "houses": 7, "low": 2}`. Its houses start about 3 m beyond the road edge, and lamp posts stand just off the road at y = -15, 4, 24 and 44.
- `mood`: day, sunset, night, storm

- `caption_y`: move the words for one shot if they cover a mouth. 0 is the top, 1 is the bottom, 0.705 is normal, 0.77 is a good lower spot

### Actors
- `at`: [x, y] or [x, y, z]. `to`: walk or run there during the shot (`"go": "walk"` or `"run"`; `go_from`, `go_until` set when)
- `pose`, or `poses` with cues: stand, point, point_up, hands_up, shrug, wave, scared, hips, carry, look_up, look_down, sit, crossed, lie
- `face`, or `faces` with cues: neutral, smile, happy, laugh, smug, worried, scared, shock, angry, shout, sad, sleep, suspicious, evil
- `talks`: true moves the mouth on every word in the shot. For "He said eat you?", use `"talks": "eat you"` so the mouth starts on the quote, not on the narrator's words. To stop the mouth before the shot ends, start a new shot
- `turns`: `[{"turn": 270, "on": "turned"}]` spins them round on that word
- `look`: [turn head, tilt head] in degrees. `breathe`: 0.05 for a sleeping chest. `blink`: false for a stare

`lie` puts them on their back with their feet at `at` and their head further away.

### Camera
Easy way: `{"on": "kid", "shot": "close", "side": 20, "move": "push"}`
- `shot`: extreme, close, medium, full, wide. `move`: push, pull, orbit, rise, still
- `side`: degrees round from the front of the face. `height`: raise or lower. `fov`: 50 is normal, 60+ is wide

Exact way: `{"from": [x,y,z], "look": [x,y,z], "to": [x,y,z], "look_to": [x,y,z]}`.
Several moves in one shot: `{"keys": [{"from": [...], "look": [...], "u": 0}, {"from": [...], "look": [...], "on": "word"}, ...]}` (`u` = 0 to 1 through the shot).

The picture is tall and narrow, so keep people near the middle.

A slow push of 5 to 15% is enough. To make something look huge, put the camera near the ground, close to a small person, with the huge thing behind.

### Props
`{"kind": "box", "size": [w,d,h], "pos": [x,y,z], "color": "#8a5a36", "texture": "wood", "bevel": 0.03, "rot": [0,0,20]}`
- Props stay still. Show movement with a cut
- Colours are six digits, like `#ffffff`
- `pos` is the middle of the object. `kind`: box; cyl `[radius, height, top radius]`; sphere `[radius]`
- `texture`: wood, brick, plaster, stone, cobble, roof, grass, sand, stripes, plaid
- `glow`: 1 to 5 makes it shine. A lamp also needs `{"kind": "light", "pos": [...], "color": "#ffb765", "power": 16, "reach": 6}`

### Extras
- `"sounds": [{"name": "snore", "on": "sleeps", "gain": -8}]` plays `sfx/snore.wav`. Quieter = lower number. Add `"dur": 0.85` to cut it short. Keep sounds under the voice: -10 to -19 is normal
- `"shake": {"on": "breathed", "amount": 0.1}`

## When it goes wrong
| You see | Do this |
|---|---|
| A black frame, only in Blender | The camera is inside something. Move it 1 to 2 m |
| "the words ... are not in the voiceover" | `says` or `on` doesn't match `words.json`, or shots are out of order |
| Head cut off | Larger `shot`, or raise `look` |
| A post across the picture | Move the camera inside the road |
| A night shot too dark | Add a `light` prop near the face, power 40 to 60 for a child, 1700 for a giant |
| A shot is too short | Join it to the next one |
