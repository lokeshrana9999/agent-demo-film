# building the film with HyperFrames

HyperFrames (Apache-2.0, heygen-com/hyperframes) renders HTML + a paused GSAP timeline to a deterministic MP4. Needs Node 22+ and ffmpeg. Tested with CLI 0.8.206 on Windows 11.

## setup

```bash
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_SKIP_SKILLS=1
npx -y hyperframes@0.8.206 init film --example blank --non-interactive --skip-skills
```

- Telemetry is on by default; the two env vars turn it off. `--skip-skills` stops it installing agent skills into the user's tools.
- ffmpeg must be on PATH in the shell that renders. On Windows after `winget install Gyan.FFmpeg`, a new shell is needed, or add `…/WinGet/Packages/Gyan.FFmpeg_…/ffmpeg-*/bin` to PATH. A render without ffmpeg exits quietly with no file.

## the contract (what cost renders)

- One scene per file in `compositions/`, everything inside `<template>`. The scene root is `<div id="root" data-composition-id="<id>">`, styled as `#root { position: absolute; inset: 0; }`. The host in `index.html` has the same `data-composition-id`, plus `data-start`, `data-duration`, `data-width`, `data-height`.
- Each scene registers `window.__timelines["<id>"] = tl` after its tweens. A script error means the timeline never registers: the render waits 45 s, then freezes that scene. JS comments are `//`; a Python-style `#` comment copied from a generator breaks the scene.
- Use `fromTo`, not `from`. Hide elements that appear later with CSS `opacity: 0`, not `tl.set(…, 0)` (lint flags it). A second tween on the same property needs `to`, or the lint warns about a missing baseline.
- No `Date.now()`, no unseeded random, no `repeat: -1`. Finite yoyo pulses are fine.
- Text that holds on purpose gets `data-hold` to silence "dead stretch" warnings.
- Fonts: bundled families resolve by name (JetBrains Mono, Inter, …). A system font needs `@font-face { font-family: "X"; src: local("X"); }` in every file that uses it.

## layout patterns

- Pre-wrap monospace text in the build script (char width = 0.6 em) and give each line a fixed height. Then scroll offsets are computed in Python, not measured at runtime, which is deterministic and avoids font-load timing.
- `white-space: pre` only on line elements: on a container, the template's own newlines render as blank lines.
- Typing effect: one `<span>` per character with a staggered opacity tween. Streaming reply: one span per word.
- A scrolling flood of text: a fixed-height viewport with `overflow: hidden`, a mask gradient at the edge, and a linear `y` tween; add `data-layout-allow-overflow` to the viewport.
- Frame 0 is the thumbnail: centre the first line vertically, then glide it up as the next element arrives.

## check, look, render

```bash
npx hyperframes@0.8.206 check --json                 # fix errors; weigh warnings
npx hyperframes@0.8.206 snapshot --at 0,4.6,13.5,30 --no-end -o ../snaps   # contact-sheet.jpg
npx hyperframes@0.8.206 render -o ../out/film.mp4 --fps 30 --quality delivery --quiet
```

Expected warnings you can keep: `film_silent` (feeds are muted), `line_unread` on a deliberately fast flood.

## verify the text after every build

Compare what the compositions will show against the take files, eg:

```python
import re, html, json
from pathlib import Path
shown = " ".join(html.unescape(w) for w in re.findall(r'<span class="vw">(.*?)</span>', Path("compositions/vent.html").read_text(encoding="utf-8")))
assert shown == expected_reply_from_take, shown
```

Drop only markdown markers (`**`) before comparing the baseline; anything else is a mismatch.

## GIF

```bash
ffmpeg -i film.mp4 -vf "fps=12,scale=960:-1:flags=lanczos,palettegen=max_colors=128:stats_mode=diff" pal.png
ffmpeg -i film.mp4 -i pal.png -lavfi "fps=12,scale=960:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" -loop 0 film.gif
```

A 30 s, 960 px text-on-navy film came out at 1.5-1.8 MB.
