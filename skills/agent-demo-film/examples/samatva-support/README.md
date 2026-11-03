# example: samatva-support, a narrated product walkthrough

A job-application demo of samatva-support, a mental-health support assistant (repo: `lokeshrana9999/samatva-support`). Lokesh talks to camera, and the screen shows the real app, a diagram of the system and the sources for each point. It was made in October-November 2026, and most rules in `SKILL.md` come from this run.

## how it went

1. **Prep.** Three Sonnet agents in parallel: two on research (LLM-human behaviour effects, recent eval and architecture work), one on a repo fact sheet. One quirk from the fact sheet, a trace row that reads `final risk: none` on later turns of a handoff, set where a take had to stop.
2. **Capture.** Playwright drove the local dev server: a crisis conversation, a Hinglish conversation with suggestions, the "Under the hood" trace, and an `/evals` scroll. Each take saved `take.webm`, `marks.json` and the page text per turn. A Sonnet agent recorded the later batches of takes for a silent walkthrough, and Haiku agents checked their frames.
3. **Script.** The first drafts read as AI-written. They were rewritten to dialogue only, in plain words with no marketing fluff, for one sitting.
4. **Record.** The first cut came from one 6:47 take with 729 spoken words against 449 in the script, so it was full of retakes and ad-libs. The final film came from three takes (intro, architecture, improvements) plus one pickup line that replaced "AI psychosis" with "AI sycophancy".
5. **Cut.** Parakeet transcribed locally, and a Sonnet agent mapped the take to sections and kept the last full version of each restarted sentence. It also cut four lines that weren't accurate, eg a claim that the risk check depended on the chat model. Pauses over 0.35 s shrank to 0.25 s, with 0.4 s at section changes. A Haiku agent picked one square crop, `700:700:716:120`, that kept head and shoulders in all three takes and the bed and door out. Lip sync held within 0.02 s.
6. **Cue plan.** Seven Haiku agents, one per section, wrote the subtitles and the cue sheet (`sec-1.json` is one of them). The plan in `CUE-plan.md` went to Lokesh with four decisions only he could make, eg "112" was never said aloud, so it is shown as on-screen text.
7. **Build and verify.** A HyperFrames builder placed every visual on its cue word: the diagram lit up box by box as each part was named, and the app clips played beside it. The check passed with 0 errors. Haiku agents checked the frames that changed after each fix. The 1:23 line was fixed with the pickup.

The result was a 2:19 film at 1080p (62 MB) plus a 720p review copy (5.4 MB), and a separate 4:43 silent walkthrough.

## rules this run added

- **Subtitles show the correct word.** Mishearings are fixed silently. Only a real slip is marked, eg `*(Hinglish)` where "English" was said.
- **Flashes.** Names and numbers that are hard to catch (Jev, TypeSafe, 0.6, Roman Urdu) flash large above the subtitle. Flashes less than about a second apart merge ("LLM · Jev").
- **Webcam placement.** Large when talking about his own decisions, small in a corner over the diagram, and off when the screen is full of UI.
- **A speed-up costs clarity.** The first cut ran at 1.3x and needed 16 flashes. The final cut had tighter pauses and no speed-up.
- **Show, don't re-record.** A fact the take doesn't say aloud ("no clinician has reviewed it yet") went on screen as text instead of a new recording.

## files

- `CUE-plan.md`: the cue plan as approved: layout per section, line-by-line visuals with times, audio edits, and the decisions.
- `sec-1.json`: one Haiku agent's section file from the first cut, in the format `scripts/cues.py` checks. Its word ids are from before per-take ids (`w0`, not `t1-w0`).
