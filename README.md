# Blender Starter Kit by Tacdel

Make your own cinematic 3D video with free software and a bit of Python.
Your word drops in, explodes, **time stops**, and the camera flies around it.

![Preview](preview.gif)

**[Download the ZIP](https://github.com/Tacdelgineer/blender-starter-kit/releases/latest/download/blender-starter-kit.zip)** (free, no account needed)

## AI Quick Start

Open Claude Code or Codex in an empty folder. Paste this, with your own idea at the end:

```
Make me a short Blender animation with https://github.com/Tacdelgineer/blender-starter-kit. Read its AGENTS.md first and follow it. My idea: the word BOOM in gold letters, with purple lights.
```

Your agent downloads the kit, checks that you have Blender (and helps you get it if you don't), makes a quick preview, checks it, and tells you where the video is saved. It asks before it installs anything or renders the full-size video.

No AI agent? Follow the steps in [Make the video](#make-the-video-no-coding) below.

## What's inside

| File | What it is |
|---|---|
| `freeze_frame.py` | The whole animation in one file |
| `PROMPT.txt` | A prompt to copy into Claude Code or Codex, to change it or make something new |
| `AGENTS.md` | Instructions your AI agent reads by itself |
| `preview.mp4`, `preview.gif` | What you should get |

You need **Blender 4.2 or newer**, free from [blender.org](https://www.blender.org/download/). No paid tools, add-ons or downloads. The AI helper is optional.

## Make the video (no coding)

1. Unzip the kit. Install and open Blender.
2. **Start with a fresh Blender file:** choose **File > New > General**. If you have a project open, save it first.
3. Click the **Scripting** tab at the top.
4. In the text area in the middle, click **Open** and choose `freeze_frame.py`.
5. Near the top, change `HELLO` to your own word. Keep the quote marks.
6. Press the **Run** button (▶). The scene appears after a few seconds.
7. In the top menu, choose **Render > Render Animation**, then wait.

Your video is `my_freeze_frame.mp4`, next to the script. If that folder is read-only, it's in your home folder. If a video with that name already exists, the new one is called `my_freeze_frame_2.mp4`, and so on.

This makes a quick half-size video. For full size (1080 x 1920), set **Resolution %** to 100 in the Output tab on the right before you render.

**Good first changes:** `WORD`, `LETTER_COLOR`, `LIGHT_COLOR`, `ORBIT_TIME` (length of the freeze), `SEED` (a different explosion). Press Run again after each change.

## Your work stays safe

- The script makes its own scene. It never deletes a scene unless it can check that the kit made it and that nothing of yours is in it.
- Pressing **Run** again replaces the kit's scene, including changes you made to it by hand. To keep a version, rename the scene first.
- If you save the Blender file and open it later, press **Run** again before you render. That turns the new-file-name protection back on.

## Change it with AI

The [AI Quick Start](#ai-quick-start) is the shortest way. For more control, open Claude Code or Codex in this folder, write your idea under MY IDEA in `PROMPT.txt`, and paste the prompt in.

Then look at the test pictures and say what you'd change, like you would to a person: "closer", "darker", "make it heavier". AI results differ every time, so expect a few rounds. These tools may need a paid plan.

## Faster way, with a command

Open a terminal in this folder. If `blender` isn't found, use its full path.

```
blender -b -P freeze_frame.py
blender -b -P freeze_frame.py -- final
```

The first line makes the quick half-size video. The second makes the full-size one.

On Mac the full path is usually `/Applications/Blender.app/Contents/MacOS/Blender`.

## How long does it take?

| Computer | Quick video | Full size |
|---|---|---|
| Ordinary laptop, no separate graphics card (Intel i5, 16 GB) | about 4 minutes | about 35 minutes (estimated from 5 frames) |
| Gaming PC (RTX 5080) | under 30 seconds | a bit over 1 minute |

Tested on Windows with Blender 5.2 and 4.3. It should also work on Mac and Linux, but I haven't tested those.

## If something goes wrong

- **Too slow:** lower `SHARDS`, or make the quick video only.
- **Blender closes when rendering:** update your graphics driver. In Blender 5, you can also try the command `blender -b --gpu-backend vulkan -P freeze_frame.py`.
- **Anything else:** copy the error into Claude Code or Codex and ask for a fix.

## How the trick works

There are two clocks. The camera runs on real time. The letters and shards run on "story time", which pauses for a few seconds. That's the whole effect: look for `story_time` in the script.

## Free to use

MIT License (see `LICENSE.txt`). Use it, change it and share it, also for paid work.

## Made by Tacdel

I make short videos about AI and technology, built in Blender with Python. If you make something with this kit, tag me. I'd love to see it.

[Instagram](https://www.instagram.com/tacdel.official/) · [YouTube](https://www.youtube.com/@Tacdel) · [TikTok](https://www.tiktok.com/@tacdel0) · [X](https://x.com/Tacdel0)
