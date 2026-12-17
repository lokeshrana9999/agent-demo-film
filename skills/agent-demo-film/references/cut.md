# cut: from the raw take to a timed voiceover

## 1. timed words

Listen to each take and write `vo/<take-id>.words.tsv`: one word a line, no header, tab-separated id (`<take-id>-w0`, `-w1`, ...), start seconds, end seconds, text. Include fillers, repeats and false starts. Never take a time from the script. Check word edges against the real silences:

```bash
ffmpeg -i take.mp4 -af silencedetect=noise=-35dB:d=0.3 -f null -
```

## 2. the edit list

Write `edl.json` in the format of `assets/edl.example.json`:

- one or more `keep` ranges per script section, as word ids. A range is consecutive words of one take;
- `drop`: fillers and stray words inside a range;
- of each restarted sentence, keep the last complete version;
- `fix`: a word's start or end moved, or its text corrected. Never change what they said.

Before cutting, tell the person which repeated lines you cut, and ask about every kept line the facts don't support (cut, keep, or re-record).

## 3. the camera track

- **Crop:** pick one square crop that holds head and shoulders in every take, and set `"camera": "crop=W:H:X:Y,scale=480:480"`. Leave `camera` out for an audio-only film.
- **Blur:** `scripts/blur_bg.py` (setup in its header). Run it on the raw take before cutting.
- **Matching takes:** `"takeFilters": {"t1": {"video": "eq=brightness=-0.04", "audio": "volume=-2dB"}}`.

## 4. cut

```bash
python scripts/cut.py edl.json --dry-run    # check sections and length
python scripts/cut.py edl.json
```

It writes `vo.wav`, `cam.mp4`, `timeline.json` and a words file per section, on one frame grid so lip sync holds. Pauses over `over` shrink to `to`, section changes get `section`, `set` gives a pause after a named word, and `speed` changes tempo with pitch kept. `timeline.json` is the only clock the cue plan and the builder use.

## pickups

Record the line in the same setup, time it as its own take (eg `p1`), and add its range where the old words were.
