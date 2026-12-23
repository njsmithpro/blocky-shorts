---
name: blocky-shorts
description: Makes a finished vertical 3D story Short with blocky, Roblox-style characters from one idea. Writes the story, times it to a voiceover, builds the cast, sets and storyboard, then renders the film in code or in Blender. Use for "make a Roblox-style Short", "blocky story video", "3D story Short", or "run the blocky shorts skill".
---

# Blocky Shorts

One idea in, one finished 9:16 film out, with captions, voice and sound. No Roblox Studio and no hand animation.

The person approves four things: the idea, the script, the voice and the storyboard. **Stop and wait at each one.** Talk in plain, short sentences. They may never have used a tool like this.

Below, SKILL = this folder. On Windows, use `py` or `python` wherever this says `python3`, and keep the films in a short folder such as `C:\Films`. Make each film in its own project folder inside the person's working folder, never inside SKILL.

## 0. Set up (first time only)
Run `python3 SKILL/scripts/setup.py`. It installs what it can and says what is missing. If something fails, fix it yourself where you can and explain the rest in one line. Blender is only needed for method 2, never for the storyboard. If it isn't installed, don't push it: use method 1 unless they ask for Blender, then send them to blender.org (free, installs like any app). No Blender MCP or plug-ins are needed: the scripts run Blender in the background.

## 1. Idea
Read `references/story.md`. Offer 8 ideas as a numbered list: a title and one line each. Every idea needs one place, one strange rule and one huge thing you can see with the sound off. All original: never reuse a story, character or title from an existing channel or game. Ask which one, and how long (default 60 to 75 seconds).

## 2. Script
Write it to the recipe in `references/story.md`, save it as `script.txt`, and show all of it. Check the word count (about 3 words a second) and that each line follows from the last. Ask for changes or "approved".

## 3. Voice
The person makes the voiceover, or you do if they have a voice tool connected. Say what it costs first and wait for a yes.
- **Fish Audio** or **ElevenLabs** both work: pick a storyteller voice, paste the script, generate, download the mp3. Auto-tag adds acting notes in [brackets]. Try one plain take and one tagged take and keep the better one.
- Save it as `voice.mp3` in the project. If the tool gave word timings, save them as `timings.json`.

Then: `python3 SKILL/scripts/make.py words PROJECT` (add the path to `timings.json` if there is one). Read `words.json` against the script and correct misheard words, keeping the times. If a word is missing from the voice, change the shot list, not the voice.

## 4. Cast and storyboard
Read `references/story-json.md`, then write `story.json`: the cast, then one shot for each sentence or half sentence.
- About one new shot every 2 seconds. Change the size or side of the camera on every cut.
- Each picture must prove its line. If the voice says the giant is gone, show the empty space.
- Put the cue on the word that matters: the face changes on "woke", not at the start of the shot.
- Mark only the person speaking as `talks`.
- Something must change inside each shot: a face, a turn, an object. Show before and after with a cut (full plates, then empty plates).
- Save the reveal. Don't let the background give it away one shot early.

Run `python3 SKILL/scripts/make.py board PROJECT code` and **look at the sheet yourself first**: `build/sheet_code.jpg`. Fix black frames (the camera is inside something), cut-off heads, blocked views, empty shots and wrong faces. If they want Blender, also run `board PROJECT blender`: it looks greyer than the finished film, because the colour is added at the end, and it shows black where a camera sits inside an object, which code can hide.

Each still is taken 75% of the way through its shot, so check faces that change early in the finished film.

Show the sheet. Ask them to name anything that looks wrong by its number. Fix, run it again, repeat until they say "render".

## 5. Render: ask which method
| | Method 1: code | Method 2: Blender |
|---|---|---|
| Needs | Google Chrome | Blender (free) |
| Speed | Fast | Much slower |
| You also get | The film | The film, and `build/film.blend`: the whole world with one camera per shot, to open, change and reuse |
| Pick it for | Posting often | Softer light, or changing things by hand |

Tell them you can also do both. Then `python3 SKILL/scripts/make.py render PROJECT code` (or `blender`, or `both`). Run it in the background. If a Blender render stops halfway, add `--resume`.

For the Blender world only, use `make.py world PROJECT`. If they edit `film.blend` by hand, save it under a new name: rendering again rebuilds the original.

## 6. Check and hand over
Look at frames from every part of the film, including the first and last second, and check the sound is there. Then give them the mp4 and a title. Remind them to say it's made with AI where the platform asks, and that channels full of near-identical template videos can be refused pay, so every film needs its own idea.

Optional music: put a track they have the right to use in the project as `music.mp3`. Sounds go in `PROJECT/sfx/` as wav files. Only use ones they have the right to use.
