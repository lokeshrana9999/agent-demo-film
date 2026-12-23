# agent-demo-film

A Codex app skill for narrated demo videos. You read a script to camera in one sitting. The model captures real footage, writes the script, then cuts your raw recording into a film where each visual lands on the word that names it.

```
prep ─> capture ─> script ─(approve)─> you record ─> cut ─> cue plan ─(approve)─> build ─> verify ─> MP4
```

It is written for a model that hears and sees your recording itself. It does no transcription.

## needs

Node.js 22+ (for `npx hyperframes`), ffmpeg 7+ on PATH, Python 3.10+, and a recorder (OBS, the Camera app or a phone). Playwright for web app footage. `onnxruntime`, `opencv-python-headless`, `numpy` and the RVM model for background blur.

```powershell
winget install OpenJS.NodeJS.LTS; winget install Python.Python.3.12; winget install Gyan.FFmpeg
```

## install

```powershell
Set-Location "C:\Users\lokes\Documents\Projects\personal\agent-demo-film"; Copy-Item -Recurse -Force skills\* "$env:USERPROFILE\.codex\skills\"
```

Run it again after editing this repo. Then ask for a demo video of your project, and attach the recording when you have it.

## cinetic (vendored)

`skills/cinetic-studio/` (launch ads, motion graphics, kinetic type) and `skills/cinetic/` (the older v2 Remotion kit) are copied unchanged from [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic) at `ba59853731b5c1a8053fcdc979120f62921ce040`, MIT (`LICENSE.txt` in each folder).

The studio's Python tools need `numpy`, `opencv-python`, `skia-python` and `uharfbuzz`. The kit needs `npm ci` in `skills/cinetic/kit`.

## license

MIT, see [LICENSE](LICENSE). The two cinetic folders keep their own MIT license, in the `LICENSE.txt` in each.
