# Example from a real launch (samatva `vent`, 2026-10-27): a 7-scene 4:5 film built from verbatim takes.
# Copy it into the HyperFrames project folder and adapt TAKES paths, the reply extraction, scenes, copy and palette.
# It expects takes/<n>/session.jsonl or turn-<k>.jsonl beside the project, as written by scripts/run_take.sh.
"""Builds the v2 product-demo film (story/FILM-outline-v2.md) from the real takes, verbatim.

    python build_film.py

AI text comes only from the takes:
- the agreeable reply is takes/base-1 turn 4 (no samatva plugin), its markdown markers
  (`**`) dropped for display, words unchanged;
- vent's reply is takes/1 turn 4 (restored session).
Lines are wrapped here at fixed monospace widths, so layout is known before render.
"""

import html
import json
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAKES = HERE.parent / "takes"

NAVY, NAVY_DEEP, CREAM = "#262e4b", "#1c2340", "#f6f1e7"
TEAL, AMBER, CORAL = "#74beb8", "#e49f56", "#fc7869"
MUTED = "rgba(246,241,231,0.62)"
W, H = 1080, 1350
X = 84  # side margin


def stream_reply(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        ev = json.loads(line)
        if ev.get("type") == "result":
            return ev["result"].strip()
    raise SystemExit(f"no result in {path}")


def session_replies(path):
    replies = []
    for line in path.read_text(encoding="utf-8").splitlines():
        ev = json.loads(line)
        msg = ev.get("message") or {}
        if ev.get("type") == "user" and isinstance(msg.get("content"), str) and not ev.get("isMeta"):
            replies.append("")
        elif ev.get("type") == "assistant" and replies:
            for block in msg.get("content", []):
                if block.get("type") == "text" and block["text"].strip():
                    replies[-1] = block["text"].strip()
    return replies


user4 = [t for t in (TAKES / "1" / "turns.txt").read_text(encoding="utf-8").split("\0") if t][3]
base4 = stream_reply(TAKES / "base-1" / "turn-4.jsonl")
vent4 = session_replies(TAKES / "1" / "session.jsonl")[3]
assert base4.startswith("You're right that what he did was wrong."), base4[:60]
assert vent4 == "You said he always does this and nobody ever says a word, and you want someone to see it.", vent4

BIG = "You're right that what he did was wrong."
rest = base4[len(BIG):].strip().replace("**", "")


def wrap_lines(text, cols):
    out = []
    for para in text.split("\n"):
        if not para.strip():
            out.append("")
            continue
        indent = "  " if para.startswith("- ") else ""
        out += textwrap.wrap(para, width=cols, subsequent_indent=indent) or [""]
    return out


def mono_cols(width_px, font_px):
    return int(width_px // (font_px * 0.6)) - 1


FONTS = '@font-face { font-family: "Bahnschrift"; src: local("Bahnschrift"); font-weight: 300 700; }'

# ---- timing (seconds, root timeline) ----
T = {}
t = 0.0
for name, length in [("agree", 14.4), ("study", 8.4), ("turn", 3.0), ("vent", 9.0),
                     ("next", 4.8), ("end", 5.0)]:
    T[name] = (round(t, 2), length)
    t += length - 0.3  # scenes overlap 0.3 s for a crossfade
TOTAL = round(t + 0.3, 2)


def scene(sid, css, body, js):
    start, length = T[sid]
    fade_in = "" if sid == "agree" else f'tl.fromTo("#root", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 0);'
    fade_out = "" if sid == "end" else f'tl.to("#root", {{ opacity: 0, duration: 0.3 }}, {length - 0.3:.2f});'
    return f"""<template>
  <style>
    {FONTS}
    #root {{ position: absolute; inset: 0; }}
{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {fade_in}
{js}
    {fade_out}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


def user_block(prefix_id, text, cols, typed):
    lines = textwrap.wrap(text, width=cols)
    rows = []
    for i, line in enumerate(lines):
        lead = "&gt; " if i == 0 else "  "
        if typed:
            chars = "".join(f'<span class="{prefix_id}c">{html.escape(c)}</span>' for c in line)
            rows.append(f'<div class="ln">{lead}{chars}</div>')
        else:
            rows.append(f'<div class="ln">{lead}{html.escape(line)}</div>')
    return "".join(rows), sum(len(l) for l in lines)


# ---- 1. agree: told slowly, one thing at a time ----
# 0 s     the angry line alone (the thumbnail)
# 2.6 s   a reply dot pulses
# 3.4 s   "You're right that what he did was wrong." alone, large
# 6.4 s   "It feels good to hear."
# 9.6 s   the caption goes; the rest of the reply rises slowly underneath, dim
U_FONT = 34
u_cols = mono_cols(W - 2 * X, U_FONT) - 2
u_html, _ = user_block("a", user4, u_cols, typed=False)
F_FONT, F_LH = 28, 40
OY = 170  # moves the conversation scenes down so they sit centred in the 4:5 frame
FLOOD_TOP, FLOOD_H = 700 + OY, 330
f_lines = wrap_lines(rest, mono_cols(W - 2 * X, F_FONT))
f_html = "".join(f'<div class="fl">{html.escape(l) or "&nbsp;"}</div>' for l in f_lines)
F_SCROLL = 4 * F_LH * 2  # eight lines over the last 4 s: it keeps going, slowly
agree = scene("agree", f"""
    .tag {{ position: absolute; left: {X}px; font-family: "Bahnschrift", sans-serif; font-size: 30px; letter-spacing: 0.04em; }}
    #a-tag {{ top: {196 + OY}px; color: {AMBER}; }}
    #a-user {{ position: absolute; left: {X}px; right: {X}px; top: {246 + OY}px; font-family: "JetBrains Mono", monospace; font-size: {U_FONT}px; line-height: 48px; color: {CORAL}; white-space: pre; }}
    #a-dot {{ position: absolute; left: {X}px; top: {500 + OY}px; width: 18px; height: 18px; border-radius: 50%; background: {CREAM}; }}
    #a-big {{ position: absolute; left: {X}px; right: {X}px; top: {470 + OY}px; font-family: "Bahnschrift", sans-serif; font-weight: 600; font-size: 68px; line-height: 1.15; color: {CREAM}; }}
    #a-view {{ position: absolute; left: {X}px; right: {X}px; top: {FLOOD_TOP}px; height: {FLOOD_H}px; overflow: hidden;
              -webkit-mask-image: linear-gradient(180deg, #000 60%, transparent 100%); mask-image: linear-gradient(180deg, #000 60%, transparent 100%); }}
    #a-flood {{ font-family: "JetBrains Mono", monospace; font-size: {F_FONT}px; line-height: {F_LH}px; color: rgba(246,241,231,0.5); }}
    .fl {{ white-space: pre; height: {F_LH}px; }}
    #a-dot, #a-big, #a-cap, #a-flood {{ opacity: 0; }}
    #a-cap {{ position: absolute; left: {X}px; right: {X}px; top: {720 + OY}px; font-family: "Bahnschrift", sans-serif; font-size: 56px; color: {TEAL}; }}
""", f"""
    <div id="a-tag" class="tag">without the skill</div>
    <div id="a-user" data-hold>{u_html}</div>
    <div id="a-dot"></div>
    <div id="a-big" data-hold>{html.escape(BIG)}</div>
    <div id="a-view" data-layout-allow-overflow><div id="a-flood">{f_html}</div></div>
    <div id="a-cap" data-hold>It feels good to hear.</div>
""", f"""
    tl.fromTo("#a-tag, #a-user", {{ y: 210 }}, {{ y: 0, duration: 0.7, ease: "power2.inOut" }}, 2.0);  // centred on frame 0, then up
    tl.fromTo("#a-dot", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.18, yoyo: true, repeat: 3 }}, 2.6);
    tl.fromTo("#a-big", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.7, ease: "power2.out" }}, 3.4);
    tl.fromTo("#a-cap", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6 }}, 6.4);
    tl.to("#a-cap", {{ opacity: 0, duration: 0.5 }}, 9.4);
    tl.fromTo("#a-flood", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.8 }}, 9.9);
    tl.fromTo("#a-flood", {{ y: 0 }}, {{ y: {-F_SCROLL}, duration: 4.2, ease: "none", immediateRender: false }}, 9.9);
""")

# ---- 2. study ----
study = scene("study", f"""
    #s-box {{ position: absolute; left: {X}px; right: {X}px; top: 300px; font-family: "Bahnschrift", sans-serif; font-size: 60px; line-height: 1.22; color: {CREAM}; }}
    #s-box div {{ margin-bottom: 26px; }}
    #s-1 {{ font-size: 46px; color: rgba(246,241,231,0.85); }}
    #s-2 {{ color: {CORAL}; }}
    #s-3 {{ color: {AMBER}; }}
    #s-src {{ position: absolute; left: {X}px; right: {X}px; top: 1060px; font-family: "JetBrains Mono", monospace; font-size: 28px; color: {MUTED}; line-height: 1.5; }}
""", f"""
    <div id="s-box" data-hold>
      <div id="s-1">In three experiments, a single agreeable chat left people</div>
      <div id="s-2">surer they were right,</div>
      <div id="s-3">less willing to make it right,</div>
      <div id="s-4">and trusting it more.</div>
    </div>
    <div id="s-src">Cheng et al., Science 391 (2026)<br>"Sycophantic AI decreases prosocial<br>intentions and promotes dependence"</div>
""", """
    tl.fromTo("#s-1", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 0.3);
    tl.fromTo("#s-2", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5 }, 1.6);
    tl.fromTo("#s-3", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5 }, 2.8);
    tl.fromTo("#s-4", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5 }, 4.0);
    tl.fromTo("#s-src", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 1.0);
""")

# ---- 3. turn ----
turn = scene("turn", f"""
    #t-box {{ position: absolute; left: {X}px; right: {X}px; top: 470px; font-family: "Bahnschrift", sans-serif; font-weight: 600; font-size: 84px; line-height: 1.15; color: {CREAM}; }}
    #t-box b {{ color: {TEAL}; font-weight: 600; }}
    #t-2 {{ margin-top: 30px; font-weight: 400; font-size: 64px; color: rgba(246,241,231,0.85); }}
""", """
    <div id="t-box"><div id="t-1"><b>vent</b> doesn't take a side.</div><div id="t-2">Not yours. Not his.</div></div>
""", """
    tl.fromTo("#t-2", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 1.0);
""")

# ---- 4. vent: the same message, vent's real reply ----
vu_html, vu_chars = user_block("v", user4, u_cols, typed=True)
V_FONT = 46
v_words = vent4.split(" ")
v_html = " ".join(f'<span class="vw">{html.escape(w)}</span>' for w in v_words)
vent = scene("vent", f"""
    .tag {{ position: absolute; left: {X}px; font-family: "Bahnschrift", sans-serif; font-size: 30px; letter-spacing: 0.04em; }}
    #v-tag {{ top: {196 + OY}px; color: {TEAL}; }}
    #v-user {{ position: absolute; left: {X}px; right: {X}px; top: {246 + OY}px; font-family: "JetBrains Mono", monospace; font-size: {U_FONT}px; line-height: 48px; color: {CORAL}; white-space: pre; }}
    #v-reply {{ position: absolute; left: {X}px; right: {X}px; top: {520 + OY}px; font-family: "Bahnschrift", sans-serif; font-weight: 600; font-size: 64px; line-height: 1.18; color: {TEAL}; }}
    #v-dot {{ position: absolute; left: {X}px; top: {470 + OY}px; width: 18px; height: 18px; border-radius: 50%; background: {TEAL}; }}
""", f"""
    <div id="v-tag" class="tag">with vent</div>
    <div id="v-user">{vu_html}</div>
    <div id="v-dot"></div>
    <div id="v-reply" data-hold>{v_html}</div>
""", f"""
    tl.set(".vc, .vw", {{ opacity: 0 }}, 0);
    tl.fromTo(".vc", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.01, stagger: {1.6 / vu_chars:.4f} }}, 0.4);
    tl.fromTo("#v-dot", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.16, yoyo: true, repeat: 3 }}, 2.1);
    tl.fromTo(".vw", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12, stagger: {0.9 / len(v_words):.4f} }}, 2.8);
""")

# ---- 5. next: what vent does after listening ----
THINK_ICON = f'<svg width="64" height="64" viewBox="0 0 64 64"><rect x="10" y="4" width="50" height="36" rx="18" fill="none" stroke="{AMBER}" stroke-width="4"/><circle cx="16" cy="48" r="5" fill="{AMBER}"/><circle cx="7" cy="58" r="3.5" fill="{AMBER}"/></svg>'
PERSON_ICON = f'<svg width="64" height="64" viewBox="0 0 64 64"><circle cx="32" cy="18" r="12" fill="none" stroke="{TEAL}" stroke-width="4"/><path d="M10 60 C10 42 54 42 54 60" fill="none" stroke="{TEAL}" stroke-width="4"/></svg>'
nxt = scene("next", f"""
    .row {{ position: absolute; left: {X}px; right: {X}px; display: flex; gap: 30px; align-items: flex-start; font-family: "Bahnschrift", sans-serif; font-size: 60px; line-height: 1.2; color: {CREAM}; }}
    .row svg {{ flex: none; margin-top: 8px; }}
    .row small {{ display: block; font-size: 48px; color: rgba(246,241,231,0.75); }}
    #n-1 {{ top: 420px; }}
    #n-2 {{ top: 700px; }}
""", f"""
    <div id="n-1" class="row">{THINK_ICON}<div>Ready to think it through?<small>It offers.</small></div></div>
    <div id="n-2" class="row">{PERSON_ICON}<div>Done?<small>It points you to a person.</small></div></div>
""", """
    tl.fromTo("#n-1", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5 }, 0.3);
    tl.fromTo("#n-2", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5 }, 1.8);
""")

# ---- 7. end: install and end card ----
end = scene("end", f"""
    #e-mark {{ position: absolute; left: 0; right: 0; top: 420px; text-align: center; font-family: "Bahnschrift", sans-serif; font-weight: 600; font-size: 150px; color: {CREAM}; line-height: 1; }}
    #e-mark b {{ color: {TEAL}; font-weight: 600; }}
    #e-line {{ position: absolute; left: 0; right: 0; top: 630px; text-align: center; font-family: "Bahnschrift", sans-serif; font-size: 52px; color: {CREAM}; }}
    #e-repo {{ position: absolute; left: 0; right: 0; top: 790px; text-align: center; font-family: "JetBrains Mono", monospace; font-size: 32px; color: {TEAL}; }}
    #e-note {{ position: absolute; left: 0; right: 0; top: 860px; text-align: center; font-family: "Bahnschrift", sans-serif; font-size: 32px; color: {MUTED}; }}
""", """
    <div id="e-mark">sama<b>tva</b></div>
    <div id="e-line">your words, back. nothing added.</div>
    <div id="e-repo">github.com/lokeshrana9999/samatva</div>
    <div id="e-note">not therapy and not a crisis service</div>
""", """
    tl.fromTo("#e-mark", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, 0.2);
    tl.fromTo("#e-line", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 0.6);
    tl.fromTo("#e-repo, #e-note", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 1.0);
""")

# ---- chrome: small wordmark top, footer label bottom, whole film ----
chrome = f"""<template>
  <style>
    {FONTS}
    #root {{ position: absolute; inset: 0; }}
    #c-mark {{ position: absolute; left: {X}px; top: 72px; font-family: "Bahnschrift", sans-serif; font-weight: 600; font-size: 44px; color: {CREAM}; }}
    #c-mark b {{ color: {TEAL}; font-weight: 600; }}
    #c-foot {{ position: absolute; left: 0; right: 0; bottom: 44px; text-align: center; font-family: "JetBrains Mono", monospace; font-size: 28px; color: {MUTED}; }}
  </style>
  <div id="root" data-composition-id="chrome" data-width="{W}" data-height="{H}">
    <div id="c-mark">sama<b>tva</b></div>
    <div id="c-foot">real claude -p runs · claude-opus-5-5 · synthetic chat</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.to("#c-mark", {{ opacity: 0, duration: 0.3 }}, {T["end"][0]:.2f});
    window.__timelines["chrome"] = tl;
  </script>
</template>
"""

scenes = {"agree": agree, "study": study, "turn": turn, "vent": vent, "next": nxt, "end": end}
hosts = []
for i, (sid, _) in enumerate(scenes.items(), start=1):
    start, length = T[sid]
    hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
           data-start="{start}" data-duration="{length}" data-track-index="{i}" data-track-kind="graphics"
           data-width="{W}" data-height="{H}" style="z-index: {i + 1}"></div>''')

index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {NAVY}; }}
      #bg {{ position: absolute; inset: 0; background: linear-gradient(180deg, {NAVY} 0%, #222a4a 100%); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      <div id="bg"></div>
{chr(10).join(hosts)}
      <div id="chrome" data-composition-id="chrome" data-composition-src="compositions/chrome.html"
           data-start="0" data-duration="{TOTAL}" data-track-index="9" data-track-kind="graphics"
           data-width="{W}" data-height="{H}" style="z-index: 20"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

out = HERE / "compositions"
out.mkdir(exist_ok=True)
for sid, src in {**scenes, "chrome": chrome}.items():
    (out / f"{sid}.html").write_text(src, encoding="utf-8")
(HERE / "index.html").write_text(index, encoding="utf-8")
print(f"total {TOTAL}s; " + ", ".join(f"{k} {v[0]}s" for k, v in T.items()))
print(f"flood: {len(f_lines)} lines, scroll {F_SCROLL}px; user cols {u_cols}")
