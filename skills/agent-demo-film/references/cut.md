# cut: from the raw take to a timed voiceover

```
take.mp4 ─> transcribe ─> words.py ─> phrases ─> Sonnet: edl.json ─> (ask the person) ─> cut.py
                          (silences)                                                    │
            Haiku: crop or blur_bg.py ──────────────────────────────────────────────────┘
                                                      vo.wav · cam.mp4 · timeline.json · sec-N.words.tsv
```

## 1. transcribe (local)

```bash
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
npx -y hyperframes@0.8.206 models install parakeet      # once
npx -y hyperframes@0.8.206 transcribe take1.mp4 --engine parakeet --json > take1.transcribe.json
```

It writes `transcript.json` (word list with start and end) into the current folder, so run it from a folder per take. Parakeet ran a 14 s take in about 7 s on CPU. Whisper (`--engine whisper --model medium.en`) is the fallback.

## 2. number the words

```bash
python scripts/words.py transcript.json t1 vo --media take1.mp4
```

Ids are `<take>-w<n>`, unique across takes, so pickups and several files mix freely. `--media` trims each word to the silences ffmpeg finds, since Parakeet stretches word ends across pauses. Without it, retakes and pauses don't show. `vo/t1.phrases.txt` lists phrases with the pause before each. A false start reads as a phrase followed by the same phrase again.

## 3. the edit list (one Sonnet agent)

Give it `assets/SPLIT-BRIEF.md`, the script, the outline, the facts list and every take's `phrases.txt` and `words.tsv`. It writes `edl.json` (format: `assets/edl.example.json`) and returns its notes:

- one or more keep ranges per section, as word ids. A range is consecutive words of one take;
- `drop`: fillers and stray words inside a range;
- the last complete version of each restarted sentence is kept;
- `fix`: a word's start or end moved (eg a start inside silence), or its text corrected for the subtitles;
- lines that say something the facts don't support, quoted with their ids, for the person to decide (cut, keep, or re-record as a pickup).

Before cutting, tell the person which repeated lines were found and cut, and ask about every flagged claim.

## 4. the camera track

- **Crop:** sample frames from every take (`ffmpeg -i take.mp4 -vf fps=1/10 f%03d.png`) and have a Haiku agent pick one square crop that holds head and shoulders in all of them, with the room out of frame. Set it in the edl as `"camera": "crop=W:H:X:Y,scale=480:480"`.
- **Blur:** `scripts/blur_bg.py` blurs the background locally with RobustVideoMatting on CPU, about 11.6 fps at 768x432 (so roughly 8 minutes for a 3-minute take). Setup is in its header. Run it on the raw take before cutting, and check the hair edge on 20 s first.
- **Matching takes:** if takes differ in brightness or loudness, measure them and set per-take filters in the edl (`"takeFilters": {"t1": {"video": "eq=brightness=-0.04", "audio": "volume=-2dB"}}`).

## 5. cut

```bash
python scripts/cut.py edl.json --dry-run    # timeline only: check sections and length
python scripts/cut.py edl.json
```

- Pauses over `over` (0.35 s) shrink to `to` (0.25 s), section changes get `section` (0.4 s), and `set` gives a pause after a named word. A dropped filler between close words is a hard cut with 10 ms fades.
- Every cut point snaps to a 60 fps grid, in the container's own clock (the audio stream's start offset is added), and audio and video use the same points. Lip sync held within 0.02 s on the samatva-support takes.
- `speed` above 1 speeds the whole film with pitch kept (`atempo`). 1.3x worked for a take that ran long, but hard-to-catch words then need flashes.
- The script checks that `vo.wav`, `cam.mp4` and the timeline agree within 0.05 s.

`timeline.json` holds every kept word in film seconds, plus sentences, sections and segments, and is the only clock the cue agents and the builder use. Leave `camera` out of the edl for an audio-only film, or set it to `""` to keep the camera uncropped.

## pickups

Record the line in the same setup, transcribe it as its own take (eg `p1`), and put it in the edl where the old words were: end the earlier range before them, add a range from `p1`, then resume. Match its loudness with `takeFilters`. Listen to the splice: put the cut points in a short `checks/*.mp3` for the person to hear.
