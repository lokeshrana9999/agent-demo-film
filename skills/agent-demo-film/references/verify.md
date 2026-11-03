# verify: before the person sees it

Run these after every build, and again after every fix.

1. **Lint and runtime:** `npx hyperframes@0.8.206 check --json` from the project folder, until 0 errors. Read the warnings: `line_unread` on a subtitle is expected when the person speaks fast. A warning on a card or label usually isn't.
2. **Frames at every cue:** `npx hyperframes@0.8.206 snapshot --at <times> --no-end -o ../snaps`, with the times from the builder's `cues.json`. Batch them (about 20 per call) and give each batch to a Haiku agent with the cue plan rows for those times. It reports, per frame: the planned visual is showing, nothing overlaps the subtitle or the webcam, text is readable, and no key, email, phone number or real name is visible.
3. **Text against sources:** extract every on-screen string from the generated compositions and compare it with its source file (take text, eval result, config). It must match exactly, apart from markdown markers and masked digits. See `references/hyperframes.md`.
4. **Sync:** play the master at three points (start, middle, end) and check the lips against the voice. `cut.py` already asserts the track lengths agree within 0.05 s.
5. **Render:** a 1080p master (`--quality delivery`) and a 720p review copy (`ffmpeg -i film.mp4 -vf scale=-2:720 -c:v libx264 -crf 24 -c:a aac film-720.mp4`).

## the review loop

Send the 720p copy. When the person names a moment, find the word in `timeline.json`, then fix it at the source:

| note | fix |
|---|---|
| a wrong or misspoken word in the audio | a pickup (`references/cut.md`), or cut the clause and show the fact as on-screen text |
| a subtitle word is wrong | the section's `sec-N.json`, then `cues.py` again |
| a visual comes too early or late | move the cue to another word id |
| a repeated line was left in | its range in `edl.json`, then `cut.py` again |

After a fix, snapshot and Haiku-check only the frames that changed, then render again.
