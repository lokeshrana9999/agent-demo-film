# building the film with HyperFrames

HyperFrames (Apache-2.0, heygen-com/hyperframes) renders HTML and a paused GSAP timeline to a deterministic MP4. It needs Node 22+ and ffmpeg. Tested with CLI 0.8.206 on Windows 11.

## setup

```bash
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_SKIP_SKILLS=1
npx -y hyperframes@0.8.206 init film --example blank --non-interactive --skip-skills
```

- Telemetry is on by default, and the two env vars turn it off. `--skip-skills` stops `init` installing agent skills into the user's tools.
- ffmpeg must be on PATH in the shell that renders. On Windows after `winget install Gyan.FFmpeg`, open a new shell or add `…/WinGet/Packages/Gyan.FFmpeg_…/ffmpeg-*/bin` to PATH. A render without ffmpeg exits quietly and writes no file.

## the contract (what cost renders)

- One scene per file in `compositions/`, with everything inside `<template>`. The scene root is `<div id="root" data-composition-id="<id>">`, styled as `#root { position: absolute; inset: 0; }`. The host in `index.html` has the same `data-composition-id`, plus `data-start`, `data-duration`, `data-width`, `data-height` and `data-track-index`.
- Each scene registers `window.__timelines["<id>"] = tl` after its tweens. A script error means the timeline never registers, so the render waits 45 s, then freezes that scene. JS comments are `//`: a Python-style `#` comment copied from a generator breaks the scene.
- Use `fromTo`, not `from`. Hide elements that appear later with CSS `opacity: 0`, not `tl.set(…, 0)`, which the lint flags. A second tween on the same property needs `to`, or the lint warns about a missing baseline.
- Animate `x`, `y`, `scale` and `opacity`, never `left`, `top`, `width` or `height`. Those snap to whole pixels and stutter, and the lint fails them (`gsap_non_transform_motion`).
- No `Date.now()`, no unseeded random, no `repeat: -1`. Finite yoyo pulses are fine.
- Text that holds on purpose gets `data-hold`. Small text that is texture, not reading (a footer, a label), gets `data-layout-ignore`, or the 28 px type-floor check warns.
- Fonts: bundled families resolve by name (Inter, JetBrains Mono, …). A system font needs `@font-face { font-family: "X"; src: local("X"); }` in every file that uses it.

## media

- Voiceover: `<audio src="assets/vo.wav" data-start="0" data-duration="<film length>" data-track-index="30">` in `index.html`.
- Video in a scene: `<video class="clip" src="assets/x.mp4" muted playsinline data-start="<scene s>" data-duration="<s>" data-media-start="<source s>">`. `data-start` is relative to the scene, and `data-media-start` is where in the file to start. The webcam runs as one video on its own track for the whole film, so it never jumps between scenes.
- Footage cut for a scene: trim pieces by marks, crop and scale with ffmpeg, then hold the last frame with `tpad=stop_mode=clone` to the scene length. Encode with `-g 15` so seeking is cheap.
- Subtitles and flashes: one `class="clip"` element each, with `data-start` and `data-duration` from `film.json`, all in a chrome composition above the scenes.

## layout patterns

- Pre-wrap monospace text in the build script (char width = 0.6 em) and give each line a fixed height. Then scroll offsets are computed in Python, not measured at runtime, which is deterministic and avoids font-load timing.
- `white-space: pre` goes only on line elements: on a container, the template's own newlines render as blank lines.
- Typing effect: one `<span>` per character with a staggered opacity tween. Streaming reply: one span per word.
- A scrolling flood of text: a fixed-height viewport with `overflow: hidden`, a mask gradient at the edge and a linear `y` tween, plus `data-layout-allow-overflow` on the viewport.
- A diagram that builds as it's named: draw every box dim from the start, then light the active one on its cue word (border colour and a glow), and leave visited ones half-lit.
- Scene windows start 0.35 s before the section's first word and overlap the next by 0.3 s, with a 0.3 s fade.
- Frame 0 is the thumbnail: centre the strongest line or the face.

## check, look, render

```bash
npx hyperframes@0.8.206 check --json
npx hyperframes@0.8.206 snapshot --at 0.6,3.82,7.87 --no-end -o ../snaps   # also writes contact-sheet.jpg
npx hyperframes@0.8.206 render -o ../out/film.mp4 --fps 30 --quality delivery --quiet
```

`--quality draft` renders faster for timing checks.

## verify the text after every build

Compare what the compositions will show against the source files, eg:

```python
import re, html
from pathlib import Path
shown = " ".join(html.unescape(w) for w in re.findall(r'<span class="vw">(.*?)</span>', Path("compositions/s2.html").read_text(encoding="utf-8")))
assert shown == expected_reply_from_take, shown
```

Drop only markdown markers (`**`) and masked digits before comparing. Anything else is a mismatch.

## GIF

```bash
ffmpeg -i film.mp4 -vf "fps=12,scale=960:-1:flags=lanczos,palettegen=max_colors=128:stats_mode=diff" pal.png
ffmpeg -i film.mp4 -i pal.png -lavfi "fps=12,scale=960:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" -loop 0 film.gif
```

A 30 s, 960 px text-on-navy film came out at 1.5-1.8 MB.
