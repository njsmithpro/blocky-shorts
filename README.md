# Blocky Shorts: free Claude skill by Nick Smith On AI

Turns one idea into a finished vertical 3D story Short, two ways: in code, or in Blender.

**[Download the skill (zip)](https://github.com/njsmithpro/blocky-shorts/releases/latest/download/blocky-shorts.zip)**

## Start
1. Install the Claude desktop app and open the **Code** tab.
2. Make an empty folder for your films and choose it.
3. Drop the zip into the chat and type: **Install this skill and run it.**
4. If anything goes wrong, paste the error back and say: **Fix this.**

By hand: unzip it so you have `.claude/skills/blocky-shorts/SKILL.md` inside your folder.

## You need
- A paid Claude plan with Claude Code
- Google Chrome, Python 3.9+, Node 18+ (Claude checks these for you)
- A voiceover: Fish Audio, ElevenLabs or your own voice
- Blender, only for method 2. It's free: blender.org. You don't need the Blender MCP or any plug-ins: the skill runs Blender in the background

The storyboard never needs Blender. Claude writes the scene as code and Chrome takes one picture per camera.

Rendering happens on your own computer. Voice tools may charge you separately.

The first run downloads about 800 MB of free tools, once.

**Your own voice:** record yourself reading the script on your phone or computer, save it as `voice.mp3` and put it in the film's folder.

**Windows:** this was built and tested on a Mac. The Windows steps are in there but haven't been tested yet, so paste any error back to Claude.

## Good to know
- `examples/giant` is a complete shot list to learn from. Its voiceover isn't included, so it makes the storyboard but not the finished film.
- `examples/giant/sfx/snore.wav` is "Male Snore 2", Freesound 432996, trimmed (CC0, free to use).
- Not made by, or linked to, Roblox. Write your own stories and characters.
- The caption font is Poppins (SIL Open Font Licence, in `assets`).
- You're free to use the films you make, including on channels that earn money. Please don't resell the skill itself.
