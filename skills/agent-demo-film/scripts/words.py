"""Turns a take's transcript into numbered words and a phrase listing the split agent can read.

    python words.py <transcript> <take-id> <out-dir> [--media <take.mp4>] [--ffmpeg PATH]

<transcript> is the transcript.json that `npx hyperframes transcribe <take>` writes, or its
--json log: a JSON list of words, an object with "words", or JSON lines where one has
"type": "words". Each word needs text, start and end in seconds of the take's audio.

Speech recognition stretches a word's end over the silence after it, so pauses and retakes don't
show. With --media, ffmpeg's silencedetect finds the real silences and each word is trimmed to
them: an end that runs into a silence stops where it starts, and a start inside a silence moves to
where it ends.

Writes:
- <out-dir>/<take-id>.words.tsv  one word a line: id, start, end, text (ids <take-id>-w0, -w1, ...)
- <out-dir>/<take-id>.phrases.txt  words grouped into phrases at sentence ends and pauses over
  0.3 s, each line "<first id>..<last id>  <start>-<end>  <text>" after the pause before it.
  Retakes show up here as the same phrase twice in a row.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

PHRASE_GAP = 0.3
SILENCE = "silencedetect=noise=-35dB:d=0.2"


def silences(media, ff):
    err = subprocess.run([ff, "-hide_banner", "-nostats", "-i", media, "-vn", "-af", SILENCE, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(starts, ends + [float("inf")] * (len(starts) - len(ends))))


def trim_to_silences(words, sil):
    for w in words:
        for s0, s1 in sil:
            if w["start"] + 0.05 < s0 < w["end"]:
                w["end"] = round(s0, 2)
            if s0 <= w["start"] < s1 - 0.02 and s1 < w["end"]:
                w["start"] = round(s1, 2)


def load_words(path):
    raw = Path(path).read_text(encoding="utf-8").strip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = None
        for line in raw.splitlines():
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict) and obj.get("type") == "words":
                data = obj
        if data is None:
            raise SystemExit(f"no words found in {path}")
    if isinstance(data, dict):
        data = data.get("words", data.get("segments"))
    words = [{"text": str(w["text"]).strip(), "start": float(w["start"]), "end": float(w["end"])} for w in data]
    return [w for w in words if w["text"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript")
    ap.add_argument("take")
    ap.add_argument("out")
    ap.add_argument("--media")
    ap.add_argument("--ffmpeg", default=os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    words = load_words(a.transcript)
    for i, w in enumerate(words):
        w["id"] = f"{a.take}-w{i}"
    if a.media:
        sil = silences(a.media, a.ffmpeg)
        trim_to_silences(words, sil)
        print(f"{len(sil)} silences found in {a.media}")
    (out / f"{a.take}.words.tsv").write_text(
        "".join(f"{w['id']}\t{w['start']:.2f}\t{w['end']:.2f}\t{w['text']}\n" for w in words), encoding="utf-8")

    phrases, cur = [], []
    for w in words:
        if cur and (w["start"] - cur[-1]["end"] > PHRASE_GAP or cur[-1]["text"].endswith((".", "?", "!"))):
            phrases.append(cur)
            cur = []
        cur.append(w)
    if cur:
        phrases.append(cur)
    lines, prev_end = [], 0.0
    for p in phrases:
        gap = p[0]["start"] - prev_end
        lines.append(f"[pause {gap:.2f}s]\n{p[0]['id']}..{p[-1]['id']}  {p[0]['start']:.2f}-{p[-1]['end']:.2f}  "
                     + " ".join(w["text"] for w in p))
        prev_end = p[-1]["end"]
    (out / f"{a.take}.phrases.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    dur = words[-1]["end"] if words else 0
    print(f"{a.take}: {len(words)} words, {len(phrases)} phrases, {dur:.1f} s of speech")


if __name__ == "__main__":
    main()
