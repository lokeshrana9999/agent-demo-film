"""Starting point for a voiceover film's builder. Copy it next to the HyperFrames project and edit.

    python build_film.py <cut-dir> <project-dir>

<cut-dir> holds what cut.py and cues.py wrote: timeline.json, film.json, vo.wav and cam.mp4.
<project-dir> is a project made with `npx hyperframes init` (references/hyperframes.md).

As it stands it builds an animatic: one scene per section, each cue's `show` text appearing on its
word, the webcam inset, subtitles and flashes. Render that first to check the timing with the
person, then replace each section's body with the real footage, diagrams and cards. Keep every
time coming from `at()` or `wt()`, never typed in, so a re-cut moves the visuals with the voice.

Writes <project-dir>/index.html, compositions/*.html, assets/vo.wav, assets/cam.mp4 and
cues.json (one snapshot time per cue, for `hyperframes snapshot --at`).
"""

import html
import json
import shutil
import sys
from pathlib import Path

CUT, PROJ = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
GROUND, SURFACE, INK, MUTED, ACCENT = "#14171a", "#1c2024", "#e8e6e1", "#a4abb3", "#5cc2ba"
W, H = 1920, 1080
END_HOLD = 3.0
FOOT = "real recordings · synthetic inputs"  # what the viewer must know about where the footage comes from
# webcam layout per section: "large" (talking to camera), "corner" (over the screen), "off" (full-screen UI)
CAM = {}  # eg {1: "large", 3: "off"}; sections not listed get "corner"
CAM_BOX = {"large": (160, 240, 560), "corner": (1640, 760, 240)}  # left, top, diameter

tl = json.loads((CUT / "timeline.json").read_text(encoding="utf-8"))
film = json.loads((CUT / "film.json").read_text(encoding="utf-8"))
words = {w["id"]: w for w in tl["words"]}
AUDIO_LEN = tl["duration"]
TOTAL = round(AUDIO_LEN + END_HOLD, 2)
snaps = []


def wt(wid):
    """Film time of a word's start."""
    return words[wid]["start"]


def at(element):
    """Film time of the cue for this element (film.json, from the cue agents)."""
    hits = [c["time"] for c in film["cues"] if c["element"] == element]
    assert hits, f"no cue for {element!r}"
    return hits[0]


def show(sel, t, y=10, d=0.4):
    return f'    tl.fromTo("{sel}", {{ opacity: 0, y: {y} }}, {{ opacity: 1, y: 0, duration: {d} }}, {t:.2f});\n'


def hide(sel, t, d=0.3):
    return f'    tl.to("{sel}", {{ opacity: 0, duration: {d} }}, {t:.2f});\n'


def clip(el_id, src, start, length, media_start=0.0, style=""):
    """A muted video from <project>/assets placed in a scene: start is scene time, media_start source time."""
    return (f'    <video id="{el_id}" class="clip" src="assets/{src}" muted playsinline data-start="{start:.2f}" '
            f'data-duration="{length:.2f}" data-media-start="{media_start:.2f}" style="{style}"></video>')


# ---- scene windows: each section starts 0.35 s before its first word and overlaps the next by 0.3 s ----
secs = tl["sections"]
starts = [0.0] + [round(s["start"] - 0.35, 2) for s in secs[1:]]
windows = {}
for i, s in enumerate(secs):
    end = starts[i + 1] + 0.3 if i + 1 < len(secs) else TOTAL
    windows[s["n"]] = (starts[i], round(end - starts[i], 2))


def scene(n, css, body, js):
    start, length = windows[n]
    first, last = n == secs[0]["n"], n == secs[-1]["n"]
    fade_in = "" if first else '    tl.fromTo("#root", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 0);\n'
    fade_out = "" if last else f'    tl.to("#root", {{ opacity: 0, duration: 0.3 }}, {length - 0.3:.2f});\n'
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Inter", sans-serif; color: {INK}; }}
    .mono {{ font-family: "JetBrains Mono", monospace; }}
{css}
  </style>
  <div id="root" data-composition-id="s{n}" data-width="{W}" data-height="{H}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{fade_in}{js}{fade_out}    window.__timelines["s{n}"] = tl;
  </script>
</template>
"""


# ---- sections: an animatic of the cues; replace each body with the real visuals ----
scenes = {}
for s in secs:
    n, (s0, _) = s["n"], windows[s["n"]]
    cs = [c for c in film["cues"] if c["section"] == n]
    left = 900 if CAM.get(n, "corner") == "large" else 160
    css = (f"    #ttl{n} {{ position: absolute; left: {left}px; top: 120px; font-size: 30px; letter-spacing: 0.08em; "
           f"text-transform: uppercase; color: {MUTED}; }}\n"
           f"    .cue {{ position: absolute; left: {left}px; right: 160px; font-size: 40px; line-height: 52px; opacity: 0; }}\n"
           f"    .cue small {{ display: block; font-size: 20px; line-height: 28px; color: {MUTED}; }}\n")
    body = f'    <div id="ttl{n}">{html.escape(s["title"] or f"section {n}")}</div>\n'
    js = ""
    for i, c in enumerate(cs):
        top = 220 + (i % 8) * 92
        body += (f'    <div class="cue" id="c{n}-{i}" style="top: {top}px">{html.escape(c["show"] or c["element"])}'
                 f'<small data-layout-ignore>{html.escape(c["element"])}</small></div>\n')
        js += show(f"#c{n}-{i}", c["time"] - s0)
        if i >= 8:
            js += hide(f"#c{n}-{i - 8}", c["time"] - s0 - 0.3)
        snaps.append((round(min(c["time"] + 0.6, TOTAL - 0.05), 2), f"s{n} {c['element']}"))
    scenes[f"s{n}"] = scene(n, css, body, js)

# ---- webcam: one track for the whole film, moved between layouts at section starts ----
# The circle is drawn at the largest size and placed with transforms (x, y, scale): left/top/width
# tweens snap to whole pixels and stutter in the frame-by-frame capture.
DMAX = max(d for _, _, d in CAM_BOX.values())


def cam_pose(mode):
    x, y, d = CAM_BOX[mode]
    return f"x: {x}, y: {y}, scale: {d / DMAX:.4f}"


first_mode = CAM.get(secs[0]["n"], "corner")
cam_js = ""
for s in secs[1:]:
    mode = CAM.get(s["n"], "corner")
    t = windows[s["n"]][0]
    if mode == "off":
        cam_js += f'    tl.to("#camw", {{ opacity: 0, duration: 0.3 }}, {t:.2f});\n'
    else:
        cam_js += f'    tl.to("#camw", {{ {cam_pose(mode)}, opacity: 1, duration: 0.5, ease: "power2.inOut" }}, {t:.2f});\n'
cam_js += f'    tl.to("#camw", {{ opacity: 0, duration: 0.4 }}, {AUDIO_LEN - 0.45:.2f});\n'
start_pose = cam_pose(first_mode if first_mode != "off" else "corner")
start_opacity = 0 if first_mode == "off" else 1
cam_js = f'    tl.fromTo("#camw", {{ {start_pose}, opacity: {start_opacity} }}, {{ {start_pose}, opacity: {start_opacity}, duration: 0.01 }}, 0);\n' + cam_js
cam = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    #camw {{ position: absolute; left: 0; top: 0; width: {DMAX}px; height: {DMAX}px; border-radius: 50%;
             overflow: hidden; border: 3px solid #2c3238; transform-origin: 0 0; }}
    #camw video {{ width: 100%; height: 100%; object-fit: cover; }}
  </style>
  <div id="root" data-composition-id="cam" data-width="{W}" data-height="{H}">
    <div id="camw">
{clip("camv", "cam.mp4", 0, AUDIO_LEN)}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{cam_js}    window.__timelines["cam"] = tl;
  </script>
</template>
"""

# ---- chrome: footer, subtitles, flashes ----
sub_html = "\n".join(
    f'    <div class="sb clip" id="sb{i}" data-start="{s["start"]:.2f}" data-duration="{s["end"] - s["start"]:.2f}">'
    f'<span>{"<br>".join(html.escape(x) for x in s["text"].split(chr(10)))}</span></div>'
    for i, s in enumerate(film["subtitles"]))
flash_html = "\n".join(
    f'    <div class="fl clip" id="fl{i}" data-start="{f["start"]:.2f}" data-duration="{f["end"] - f["start"]:.2f}">'
    f'<span>{html.escape(f["text"])}</span></div>'
    for i, f in enumerate(film["flashes"]))
flash_js = "".join(
    f'    tl.fromTo("#fl{i} span", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.18, ease: "back.out(2)" }}, {f["start"]:.2f});\n'
    f'    tl.to("#fl{i} span", {{ opacity: 0, duration: 0.2 }}, {f["end"] - 0.25:.2f});\n'
    for i, f in enumerate(film["flashes"]))
chrome = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Inter", sans-serif; }}
    #foot {{ position: absolute; left: 0; right: 0; bottom: 22px; text-align: center; font-family: "JetBrains Mono", monospace; font-size: 18px; color: {MUTED}; }}
    .sb {{ position: absolute; left: 360px; right: 360px; bottom: 70px; text-align: center; }}
    .sb span {{ display: inline-block; font-size: 30px; line-height: 40px; color: #fff; background: rgba(10, 12, 14, 0.78); padding: 6px 18px; border-radius: 10px; }}
    .fl {{ position: absolute; left: 0; right: 0; bottom: 178px; text-align: center; z-index: 5; }}
    .fl span {{ display: inline-block; font-size: 60px; line-height: 72px; font-weight: 700; color: {ACCENT}; background: {GROUND}; border: 2px solid {ACCENT}; padding: 2px 34px; border-radius: 16px; }}
  </style>
  <div id="root" data-composition-id="chrome" data-width="{W}" data-height="{H}">
    <div id="foot" data-hold data-layout-ignore>{html.escape(FOOT)}</div>
{sub_html}
{flash_html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{flash_js}    window.__timelines["chrome"] = tl;
  </script>
</template>
"""

# ---- index ----
hosts = "\n".join(
    f'      <div id="h{s["n"]}" data-composition-id="s{s["n"]}" data-composition-src="compositions/s{s["n"]}.html" '
    f'data-start="{windows[s["n"]][0]}" data-duration="{windows[s["n"]][1]}" data-track-index="{i + 1}" '
    f'data-width="{W}" data-height="{H}" style="z-index: {i + 1}"></div>'
    for i, s in enumerate(secs))
index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {GROUND}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      <audio id="vo" src="assets/vo.wav" data-start="0" data-duration="{AUDIO_LEN}" data-track-index="30"></audio>
{hosts}
      <div id="camh" data-composition-id="cam" data-composition-src="compositions/cam.html" data-start="0" data-duration="{AUDIO_LEN}" data-track-index="28" data-width="{W}" data-height="{H}" style="z-index: 40"></div>
      <div id="chromeh" data-composition-id="chrome" data-composition-src="compositions/chrome.html" data-start="0" data-duration="{TOTAL}" data-track-index="29" data-width="{W}" data-height="{H}" style="z-index: 50"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

(PROJ / "assets").mkdir(exist_ok=True)
for f in ("vo.wav", "cam.mp4"):
    shutil.copy2(CUT / f, PROJ / "assets" / f)
comp = PROJ / "compositions"
comp.mkdir(exist_ok=True)
for old in comp.glob("*.html"):
    old.unlink()
for name, src in {**scenes, "cam": cam, "chrome": chrome}.items():
    (comp / f"{name}.html").write_text(src, encoding="utf-8")
(PROJ / "index.html").write_text(index, encoding="utf-8")
snaps.sort()
(PROJ / "cues.json").write_text(json.dumps([{"snap": t, "cue": c} for t, c in snaps], indent=1), encoding="utf-8")
print(f"total {TOTAL} s; scenes " + ", ".join(f"s{n}@{a}+{b}" for n, (a, b) in windows.items()))
print(f"{len(film['subtitles'])} subtitles, {len(film['flashes'])} flashes, {len(snaps)} cues")
print("snapshot times: " + ",".join(f"{t}" for t, _ in snaps))
