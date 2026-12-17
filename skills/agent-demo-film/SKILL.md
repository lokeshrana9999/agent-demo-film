---
name: agent-demo-film
description: Makes a narrated demo video of something the person built, from one raw recording of them talking to camera. Captures real footage, writes the script they read, cuts retakes and fillers, lands each visual on the word that names it, and renders with HyperFrames. Use for demo videos, walkthroughs, explainers, submission videos and voiceover films. For a launch ad or motion graphics with no narrator, use cinetic-studio.
---

# agent-demo-film

The person reads a script to camera in one sitting. You do everything else, and you listen to and watch their recording yourself.

```
1 prep ─> 2 capture ─> 3 script ─(approve)─> 4 record ─> 5 cut ─> 6 cue plan ─(approve)─> 7 build ─> 8 verify
```

## principles

- **Real footage only.** Every screen, reply, number and log comes from a capture or a file, copied by a script, never retyped. If a line isn't in a capture, the film can't show it.
- **The screen follows the voice.** Every time in the build comes from a word id in the cut.
- **Nothing claims more than the words and the sources.** Keep a facts list (with the file each fact comes from) and a "not claiming" list. Check any research citation against the paper itself.
- **Synthetic input.** No real names, chats or data. Mask secrets and phone numbers, and never print a key.
- **Keep every take.** Never overwrite a capture or a recording. Deleting one is the person's call.

## 1. prep

Read `references/prep.md`. Write the fact sheet, then the outline, and show the outline.

## 2. capture

Read `references/capture.md`.

## 3. script

Read `references/script.md`. Show the script with the recording guide and wait for approval.

## 4. record

The person records one file with webcam and mic together. Restarted lines are fine. Several files work too.

## 5. cut

Read `references/cut.md`.

## 6. cue plan

Read `references/cue.md`. Show the cue plan and wait for approval.

## 7. build

Read `references/hyperframes.md`. Copy `assets/build_film.py` into the film folder. As it is, it builds an animatic from `film.json`, with the webcam inset, subtitles and flashes. Then replace each section's body with the real visuals. For motion, type, transitions and sound, use `cinetic-studio`; the word timings still set the pace.

## 8. verify

Read `references/verify.md`.
