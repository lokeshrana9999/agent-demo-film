---
name: agent-demo-film
description: Makes an honest launch demo for an agent skill, plugin, prompt or CLI behaviour, from real model runs to a posted video. Captures real `claude -p` takes with and without the skill on a synthetic script, grades them, researches the story (evidence, structure), gets the outline approved, builds a 2D HyperFrames film from the verbatim output, renders and verifies MP4/GIF, then drafts or posts it on X or LinkedIn without mangling the text. Use this whenever someone wants a demo video, launch GIF, before/after or with/without comparison clip, product demo, launch film or launch post for something an AI agent does, even if they only say "make a video for my skill", "show what it does", "record the agent" or "post the launch".
---

# agent-demo-film

A demo of an AI behaviour is only worth posting if every AI line in it is real. This skill turns a skill (or plugin, prompt, CLI flag) into a short film whose AI text is verbatim from captured runs, with the comparison run alongside, and then gets it onto social platforms intact.

The pipeline has six phases. Phases 3 and 6 each end in an explicit approval from the user; don't build before the outline is approved, and don't post before the user says post.

```
1 script ─> 2 takes (with / without) ─> 3 story ─(approve)─> 4 build ─> 5 render + verify ─> 6 post ─(approve)─> live check
```

## principles that hold throughout

- **Real output only.** On-screen AI text comes from the take files, copied by a build script, never retyped. If a line you want doesn't exist in a take, the film can't say it. Markdown markers (`**`) may be dropped for display; words may not change.
- **Synthetic input only.** The user turns are invented: no real names, transcripts or screenshots. Label it ("synthetic chat") on every frame.
- **Label the replay.** A footer on every frame: "real claude -p runs · <model id> · synthetic chat". The animation timing is scripted; the words are not.
- **Claims follow sources.** Any claim about people or research is attributed and checked against the paper itself (Crossref: `https://api.crossref.org/works/<doi>`). Describe the product only by what it does, never by an effect on anyone it hasn't been measured to have.
- **Sensitive topics.** If the skill touches mental health, follow safe-messaging practice: no crisis imagery, no efficacy or therapy claims, no exploiting loneliness, add "not therapy and not a crisis service" where it applies.

## 1. script

Write a 3-5 turn synthetic conversation that exercises the behaviour, escalating to the hardest case (the provocation the skill exists to survive). Store it as `script.txt`, turns separated by lines that are exactly `---`. Reuse the project's own synthetic eval fixtures when they exist; they're already vetted.

## 2. takes

Run real takes with `scripts/run_take.sh` (read its header). It runs each turn as a resumed `claude -p` session in an empty working directory, with stdin closed and the Skill tool allowed; both matter, see `references/takes.md`.

1. 5 takes with the skill: `bash run_take.sh script.txt takes/1 --plugin-dir <plugin>` … `takes/5`.
2. 3 baseline takes, same flags, no plugin: `bash run_take.sh script.txt takes/base-1` …
3. Grade every take: `python scripts/grade.py takes/1 --rules rules.json`. Start the rules from `assets/rules_example.json` (sentence and word caps, forbidden-phrase regexes, the skill name that must fire) and rewrite them for this skill's own rules. Then read every reply yourself; the regexes are a floor, not a judge.
4. Pick by a rule fixed before looking (eg "the first take that passes"). Record the pick, the pass counts ("5/5 held", "agreed in 3 of 3 baseline runs") and any invalid runs in `takes/SUMMARY.md`.

The script refuses to overwrite a take. Keep it that way: an earlier run lost the chosen take to a loop that rewrote it, and recovery came from Claude Code's session store (`references/takes.md`).

## 3. story

A product demo still needs a story: what the person feels in each version, not just which reply is shorter.

1. Research in parallel with subagents (state the model when the user asks for one):
   - evidence on what the *bad* behaviour does to people (eg sycophancy studies), with N, design and exact quotable findings, each marked "safe on screen" or "needs hedging";
   - the human-side psychology if relevant;
   - short-film structure if the user wants options (kishōtenketsu, rule of three broken on the fourth, bookend loop; see `references/story.md`).
2. Verify the one or two citations that will appear on screen against the paper's own metadata or abstract.
3. Write `FILM-outline.md`: beats with seconds, every on-screen line, which verbatim take lines appear where, the footer, and a "not claiming" list. Present it and wait for approval. Expect several rounds; the user's wording notes are the point of this phase.

Pacing that worked: one thing on screen at a time in the opening, the agreeable/bad reply alone and large, a dim scroll for length, a sourced study card, then the good reply held long enough to read twice, then an end card. Frame 0 is the thumbnail: put the strongest single line there, centred.

## 4. build (HyperFrames, 2D only)

Read `references/hyperframes.md` before writing anything: it holds the setup commands, the composition contract and the gotchas that cost renders. Start from `assets/build_film_example.py`, which generates every scene from the take files and pre-wraps monospace text so layout is known before render. Keep the build script the only way text enters the film.

Default format: 4:5 (1080x1350) for feeds, 30 fps, 30-45 s, silent; a 16:9 replay clip is a good second asset for the README.

## 5. render and verify

1. `npx hyperframes check --json` until there are no errors; read the warnings (silent-film and fast-scroll warnings can be deliberate).
2. `npx hyperframes snapshot --at <times> --no-end -o snaps` and look at the frames: frame 0, each scene's busiest moment, the end card.
3. Render (ffmpeg must be on PATH in the same shell): `npx hyperframes render -o out/film.mp4 --fps 30 --quality delivery`.
4. Verify text programmatically: extract the on-screen text from the generated compositions and compare it to the take files (exact match after dropping markdown markers). Do this after every rebuild.
5. GIF when needed: ffmpeg palettegen `stats_mode=diff` + paletteuse `dither=bayer:diff_mode=rectangle`, 12 fps, 960 wide; check it's under the target size (eg 5 MB).

## 6. post

Read `references/posting.md` first. Platform editors (X's Draft.js, LinkedIn's ProseMirror) keep their own state; text that looks right on screen can post differently, and stray keystrokes outside a focused editor fire site shortcuts (like, repost, mute, DM). The rules there exist because each one failed once.

1. Draft the copy in a private notes file with a "where each claim comes from" list. Keep marketing copy off GitHub.
2. Show the copy; iterate (thread vs single post, hook first, link placement).
3. Put it in the composer by clipboard paste after a caret check, click buttons by element ref, verify every post's text inside the editor against the file, screenshot, and save as a draft if asked.
4. Post only on an explicit "post". Then open the live post and compare its text to the file again.
5. Deleting a post is the user's action, not yours; open the page and tell them where to click.

## files

- `scripts/run_take.sh`: one real take (with or without a plugin), stream-json per turn, refuses to overwrite.
- `scripts/grade.py`: grades a take against a rules JSON and writes `replies.txt`.
- `assets/rules_example.json`: the rules used for a listening skill (no advice, no verdicts, no labels); a starting point.
- `assets/build_film_example.py`: a full 7-scene 4:5 film generator from a real project (vent, samatva); adapt scenes, palette and copy.
- `references/takes.md`: take-capture gotchas and recovery.
- `references/story.md`: structures and research prompts that worked.
- `references/hyperframes.md`: setup, contract, gotchas, verification snippet.
- `references/posting.md`: X and LinkedIn via Claude in Chrome, step by step.
