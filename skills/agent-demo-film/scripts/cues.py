"""Checks the cue agents' section files against the cut, then merges them into film.json.

    python cues.py <cut-dir> [--out film.json]

Reads <cut-dir>/timeline.json (from cut.py) and every <cut-dir>/sec-<n>.json, one per section,
written by the cue agents (assets/CUE-BRIEF.md has the format). Checks that:
- every subtitle starts on its first word's start and ends on its last word's end, in order, with
  no overlaps, and that together they cover every word of the section;
- each subtitle fits two lines of 42 characters (text without a line break is wrapped here);
- every cue and flash lands on a word that exists, and a cue's time is that word's start.

On success writes film.json: subtitles (held until the next one when the gap is under 0.6 s),
flashes (merged when less than 1.15 s apart, eg "LLM · Jev"), and all cues in time order. The
builder reads only film.json and timeline.json. Exits 1 and lists every problem otherwise.
"""

import argparse
import json
import textwrap
from pathlib import Path

WIDTH, LINES = 42, 2
HOLD_GAP, FLASH_LEN, FLASH_MERGE = 0.6, 1.1, 1.15


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cut")
    ap.add_argument("--out")
    a = ap.parse_args()
    cut = Path(a.cut)
    tl = json.loads((cut / "timeline.json").read_text(encoding="utf-8"))
    words = {w["id"]: w for w in tl["words"]}
    order = {w["id"]: i for i, w in enumerate(tl["words"])}
    errors, subs, flashes, cues = [], [], [], []

    for sec in tl["sections"]:
        n = sec["n"]
        path = cut / f"sec-{n}.json"
        if not path.exists():
            errors.append(f"sec-{n}.json is missing")
            continue
        try:
            d = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"sec-{n}.json does not parse: {e}")
            continue
        sec_ids = [w["id"] for w in tl["words"] if w["section"] == n]
        covered, last_end = set(), -1.0

        def known(wid, what):
            if wid not in words:
                errors.append(f"sec-{n}: {what} names {wid!r}, which is not in the cut")
                return False
            if words[wid]["section"] != n:
                errors.append(f"sec-{n}: {what} names {wid}, which is in section {words[wid]['section']}")
                return False
            return True

        for i, s in enumerate(d.get("subtitles", [])):
            what = f"subtitle {i} ({s.get('text', '')[:30]!r})"
            if not (known(s.get("from"), what) and known(s.get("to"), what)):
                continue
            a0, b0 = words[s["from"]]["start"], words[s["to"]]["end"]
            if abs(s.get("start", a0) - a0) > 0.011 or abs(s.get("end", b0) - b0) > 0.011:
                errors.append(f"sec-{n}: {what} times {s.get('start')}-{s.get('end')} should be {a0}-{b0}")
            if a0 < last_end - 0.001:
                errors.append(f"sec-{n}: {what} overlaps the one before it")
            last_end = b0
            covered.update(sec_ids[sec_ids.index(s["from"]):sec_ids.index(s["to"]) + 1])
            text = s["text"].strip()
            lines = text.split("\n") if "\n" in text else textwrap.wrap(text, width=WIDTH, break_on_hyphens=False)
            if len(lines) > LINES or any(len(x) > WIDTH for x in lines):
                errors.append(f"sec-{n}: {what} doesn't fit {LINES} lines of {WIDTH} characters")
            subs.append([a0, b0, "\n".join(lines)])
        missing = [wid for wid in sec_ids if wid not in covered]
        if missing:
            errors.append(f"sec-{n}: {len(missing)} words have no subtitle, first {missing[0]} "
                          f"({words[missing[0]]['text']!r} at {words[missing[0]]['start']} s)")

        prev_t = -1.0
        for i, c in enumerate(d.get("cues", [])):
            what = f"cue {i} ({c.get('element')})"
            if not known(c.get("at"), what):
                continue
            t = words[c["at"]]["start"]
            if abs(c.get("time", t) - t) > 0.011:
                errors.append(f"sec-{n}: {what} time {c.get('time')} should be {t}, the start of {c['at']}")
            if t < prev_t:
                errors.append(f"sec-{n}: {what} is out of time order")
            if not c.get("element") or not c.get("source"):
                errors.append(f"sec-{n}: {what} needs an element and a source")
            prev_t = t
            cues.append({"time": t, "section": n, **{k: c.get(k) for k in ("at", "element", "show", "source")}})
        for f in d.get("flashes", []):
            if known(f.get("at"), f"flash {f.get('text')!r}"):
                flashes.append((words[f["at"]]["start"], f["text"]))

    if errors:
        print(f"{len(errors)} problems:")
        for e in errors:
            print(" -", e)
        raise SystemExit(1)

    subs.sort()
    for i in range(len(subs) - 1):
        if subs[i + 1][0] - subs[i][1] < HOLD_GAP:
            subs[i][1] = subs[i + 1][0]
        subs[i][1] = min(subs[i][1], subs[i + 1][0])
    if subs:
        subs[-1][1] = min(subs[-1][1] + 0.4, tl["duration"])
    merged = []
    for t, text in sorted(flashes):
        start = max(0.0, t - 0.05)
        if merged and start < merged[-1][0] + FLASH_MERGE:
            s0, _, t0 = merged[-1]
            merged[-1] = (s0, start + FLASH_LEN, t0 if text in t0.split(" · ") else f"{t0} · {text}")
        else:
            merged.append((start, start + FLASH_LEN, text))
    cues.sort(key=lambda c: (c["time"], order[c["at"]]))
    film = {"duration": tl["duration"],
            "subtitles": [{"start": round(x, 3), "end": round(y, 3), "text": t} for x, y, t in subs],
            "flashes": [{"start": round(x, 3), "end": round(y, 3), "text": t} for x, y, t in merged],
            "cues": cues}
    dst = Path(a.out) if a.out else cut / "film.json"
    dst.write_text(json.dumps(film, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"ok: {len(subs)} subtitles, {len(merged)} flashes, {len(cues)} cues -> {dst}")


if __name__ == "__main__":
    main()
