"""Cuts recorded takes into one voiceover track and one webcam track, by an edit list.

    python cut.py <edl.json> [--ffmpeg PATH] [--dry-run]

The edit list (assets/edl.example.json) names the takes, which word ranges to keep in each
section, which words to drop (fillers, false starts), and the pause rules. Word ids come from
<take-id>.words.tsv. The cut keeps lip sync: every cut point snaps to the source's frame grid, and audio and
video are trimmed with the same points from the container's own clock.

Writes to the edl's "out" folder:
- vo.wav       48 kHz mono
- cam.mp4      the camera track with the edl's "camera" filter (eg a crop), if "camera" is set
- timeline.json  every kept word, sentence and section in film seconds, plus the segments
- sec-<n>.words.tsv  each section's words in film seconds (id, start, end, text), for cue planning

--dry-run writes timeline.json and the section files without rendering, to check the cut first.
Needs ffmpeg 7 or later on PATH (or --ffmpeg, or the FFMPEG env var).
"""

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path


def read_words(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            wid, a, b, text = line.split("\t", 3)
            out.append({"id": wid, "start": float(a), "end": float(b), "text": text})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--ffmpeg", default=os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    edl_path = Path(a.edl).resolve()
    base = edl_path.parent
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    ff = a.ffmpeg
    fp = str(Path(ff).with_name(Path(ff).name.replace("ffmpeg", "ffprobe"))) if Path(ff).is_file() else "ffprobe"
    words_dir = base / edl.get("words", ".")
    out = base / edl.get("out", "cut")
    out.mkdir(parents=True, exist_ok=True)
    takes = {k: str((base / v).resolve()) if not Path(v).is_absolute() else v for k, v in edl["takes"].items()}
    grid, fps, speed = edl.get("grid", 60), edl.get("fps", 30), edl.get("speed", 1.0)
    pz = {"over": 0.35, "to": 0.25, "section": 0.4, "set": {}, **edl.get("pauses", {})}
    lead, tail, pre = edl.get("lead", 0.3), edl.get("tail", 0.5), edl.get("pre", 0.04)
    camera = edl.get("camera")
    tfx = edl.get("takeFilters", {})

    def snap(t):
        return round(t * grid) / grid

    # ---- words, with fixes ----
    words = {t: read_words(words_dir / f"{t}.words.tsv") for t in takes}
    index = {t: {w["id"]: i for i, w in enumerate(ws)} for t, ws in words.items()}
    for wid, fix in edl.get("fix", {}).items():
        take = wid.rsplit("-w", 1)[0]
        w = words[take][index[take][wid]]
        w.update({k: v for k, v in fix.items() if k in ("start", "end", "text")})

    # ---- kept words in film order ----
    kept = []  # (word, take, section n, range number, dropped_before)
    for r_no, (sec, rng) in enumerate((s, r) for s in edl["sections"] for r in s["keep"]):
        take, drop = rng["take"], set(rng.get("drop", []))
        i0, i1 = index[take][rng["from"]], index[take][rng["to"]]
        assert i0 <= i1, f"range {rng['from']}..{rng['to']} runs backwards"
        dropped = False
        for w in words[take][i0:i1 + 1]:
            if w["id"] in drop:
                dropped = True
                continue
            kept.append((w, take, sec["n"], r_no, dropped))
            dropped = False
    assert kept, "the edl keeps no words"

    # ---- segments in take-audio time ----
    segments = []  # [take, a, b, [ids]]
    w0, take0, *_ = kept[0]
    cur = [take0, w0["start"] - lead, None, [w0["id"]]]
    for (pw, ptake, psec, prng, _), (w, take, sec, rng, dropped) in zip(kept, kept[1:]):
        gap = w["start"] - pw["end"]
        if pw["id"] in pz["set"]:
            target = pz["set"][pw["id"]]
        elif rng != prng:
            target = pz["section"] if sec != psec else pz["to"]
        elif dropped and gap <= pz["over"]:
            target = None  # a dropped filler between close words: hard cut, word to word
        elif gap > pz["over"]:
            target = pz["section"] if sec != psec else pz["to"]
        elif dropped:
            target = pz["to"]
        else:
            cur[3].append(w["id"])
            continue
        if target is None:
            cur[2] = pw["end"]
            segments.append(cur)
            cur = [take, w["start"], None, [w["id"]]]
        else:
            cur[2] = pw["end"] + target - pre
            segments.append(cur)
            cur = [take, w["start"] - pre, None, [w["id"]]]
    cur[2] = kept[-1][0]["end"] + tail
    segments.append(cur)

    # ---- container time on the frame grid ----
    def probe_audio_start(path):
        r = subprocess.run([fp, "-v", "error", "-select_streams", "a", "-show_entries", "stream=start_time",
                            "-of", "csv=p=0", path], capture_output=True, text=True)
        try:
            return float(r.stdout.strip().splitlines()[0])
        except (ValueError, IndexError):
            return 0.0

    off = {t: (0.0 if a.dry_run and not Path(p).exists() else probe_audio_start(p)) for t, p in takes.items()}
    segs = [(t, max(0.0, snap(x + off[t])), snap(y + off[t]), ids) for t, x, y, ids in segments]

    # ---- timeline ----
    wmap = {w["id"]: (w, take, sec) for w, take, sec, _, _ in kept}
    film_words, seg_film, t0 = [], [], 0.0
    for take, x, y, ids in segs:
        for wid in ids:
            w, _, sec = wmap[wid]
            film_words.append({"id": wid, "take": take, "section": sec, "text": w["text"],
                               "start": round((t0 + w["start"] + off[take] - x) / speed, 3),
                               "end": round((t0 + w["end"] + off[take] - x) / speed, 3)})
        seg_film.append({"take": take, "src": [round(x, 4), round(y, 4)],
                         "film": [round(t0 / speed, 4), round((t0 + y - x) / speed, 4)], "first": ids[0], "last": ids[-1]})
        t0 += y - x
    total = round(t0 / speed, 3)

    sentences, cur_s = [], []
    for i, w in enumerate(film_words):
        cur_s.append(w)
        nxt = film_words[i + 1] if i + 1 < len(film_words) else None
        if w["text"].rstrip("\"')").endswith((".", "?", "!")) or nxt is None or nxt["section"] != w["section"]:
            sentences.append({"id": f"s{len(sentences)}", "section": w["section"], "from": cur_s[0]["id"], "to": w["id"],
                              "start": cur_s[0]["start"], "end": w["end"], "text": " ".join(x["text"] for x in cur_s)})
            cur_s = []
    sections = []
    for s in edl["sections"]:
        ws = [w for w in film_words if w["section"] == s["n"]]
        if ws:
            sections.append({"n": s["n"], "title": s.get("title", ""), "start": ws[0]["start"], "end": ws[-1]["end"],
                             "words": len(ws)})
        (out / f"sec-{s['n']}.words.tsv").write_text(
            "".join(f"{w['id']}\t{w['start']:.2f}\t{w['end']:.2f}\t{w['text']}\n" for w in ws), encoding="utf-8")
    (out / "timeline.json").write_text(json.dumps({
        "speed": speed, "duration": total, "audioOffset": off, "sections": sections, "segments": seg_film,
        "sentences": sentences, "words": film_words}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(segs)} segments, {len(film_words)} words, film {total:.2f} s at {speed}x")
    for s in sections:
        print(f"  section {s['n']} {s['title']}: {s['start']:.2f}-{s['end']:.2f} s, {s['words']} words")
    if a.dry_run:
        return

    # ---- render ----
    order = list(takes)

    def render(kind):
        parts, labels = [], []
        for i, (take, x, y, _) in enumerate(segs):
            n = order.index(take)
            extra = tfx.get(take, {}).get("audio" if kind == "a" else "video")
            extra = f",{extra}" if extra else ""
            if kind == "a":
                parts.append(f"[{n}:a]atrim={x:.6f}:{y:.6f},asetpts=PTS-STARTPTS{extra},"
                             f"afade=t=in:d=0.01,afade=t=out:st={max(0.0, y - x - 0.01):.4f}:d=0.01[a{i}]")
            else:
                cam = f",{camera}" if camera else ""
                parts.append(f"[{n}:v]fps={grid},trim={x:.6f}:{y:.6f},setpts=PTS-STARTPTS{cam}{extra}[v{i}]")
            labels.append(f"[{kind}{i}]")
        if kind == "a":
            tempo = f",atempo={speed}" if speed != 1.0 else ""
            parts.append(f"{''.join(labels)}concat=n={len(labels)}:v=0:a=1{tempo},"
                         f"aformat=sample_rates=48000:channel_layouts=mono[out]")
            dst = ["-map", "[out]", "-c:a", "pcm_s16le", str(out / "vo.wav")]
        else:
            tempo = f",setpts=PTS/{speed}" if speed != 1.0 else ""
            parts.append(f"{''.join(labels)}concat=n={len(labels)}:v=1:a=0{tempo},fps={fps}[out]")
            dst = ["-map", "[out]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out / "cam.mp4")]
        script = out / f"filter-{kind}.txt"
        script.write_text(";\n".join(parts), encoding="utf-8")
        ins = [x for p in takes.values() for x in ("-i", p)]
        subprocess.run([ff, "-v", "error", "-y", *ins, "-/filter_complex", str(script), *dst], check=True)

    def dur(p):
        return float(subprocess.run([fp, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                    capture_output=True, text=True, check=True).stdout.strip())

    render("a")
    da = dur(out / "vo.wav")
    msg = f"vo.wav {da:.3f} s, timeline {total:.3f} s"
    assert abs(da - total) < 0.05, msg
    if camera is not None:
        render("v")
        dv = dur(out / "cam.mp4")
        msg += f", cam.mp4 {dv:.3f} s, drift {abs(da - dv):.3f} s"
        assert abs(da - dv) < 0.05, msg
    print(msg)


if __name__ == "__main__":
    main()
