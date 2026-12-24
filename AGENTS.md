# Instructions for AI agents

The user wants a short Blender animation based on this kit. They may be a beginner, so use plain words.

1. **Get the kit.** Clone this repository, or download and unzip it, into a new folder in the user's current folder. Read `freeze_frame.py` before you run it. It is the only code here.
2. **Find Blender.** Check the PATH and the usual places: `C:\Program Files\Blender Foundation\` on Windows, `/Applications/Blender.app/Contents/MacOS/Blender` on Mac, `/usr/bin` or `/snap/bin` on Linux. You need version 4.2 or newer. If it is missing or too old, send the user to https://www.blender.org/download/ with short steps for their system, then wait. Do not install it without their yes.
3. **Follow `PROMPT.txt`** from "THE RESULT" down. Use the user's own request in place of MY IDEA. If they gave no idea, ask for a word and a mood.
4. **Work on a copy.** Leave `freeze_frame.py` as it is. Copy it to a new file such as `boom.py`, and change the settings at the top first. Change more only if the idea needs it. In the copy, also change the name `my_freeze_frame.mp4`.

Useful commands (use Blender's full path if needed):

```
blender -b -P boom.py -- test 10 26 60 100 180     5 still pictures (frame numbers, 180 is the last)
blender -b -P boom.py                              quick half-size video
blender -b -P boom.py -- final                     full-size video, only after the user says yes
```

If Blender crashes when it starts to render, which can happen over a remote connection, add `--gpu-backend vulkan` (Blender 5).

5. **Check the video, not only the stills.** Blender can read it back:

```
blender -b --python-expr "import bpy; c = bpy.data.movieclips.load(r'FULL PATH TO THE MP4'); print('VIDEO', c.size[0], 'x', c.size[1], c.frame_duration, 'frames')"
```

Expect 540 x 960 and 180 frames for the quick video, unless you changed the length.

6. **Finish** with the full path of the video on its own line, how to open it, and how long the full-size version will take.
