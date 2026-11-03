# agent-demo-film

A Claude Code skill for narrated demo videos of anything you've built. You read a script to camera in one sitting. Agents do the rest: research the project, capture real footage, write the script, then cut your raw recording into a film where each visual lands on the word that names it.

The skill is in `skills/agent-demo-film/`. Its `SKILL.md` has the full pipeline. This README covers what it needs and how to set it up.

```
prep ─> capture ─> script ─(approve)─> you record ─> cut ─> cue plan ─(approve)─> build ─> verify ─> MP4
Sonnet  Playwright,  dialogue only      one take,     Parakeet, Haiku swarm,      HyperFrames  Haiku
        claude -p                       webcam + mic  Sonnet    cues.py                        frame checks
```

What the agents handle after you record:

- **Cut.** Local transcription, silence-trimmed word timings, retakes and fillers removed (the last complete version of each line wins), and audio and webcam cut together on the same frame grid so lip sync holds.
- **Cue plan.** One Haiku agent per section writes the subtitles and ties each visual to a word. A script checks every one against the cut.
- **Build.** A webcam inset that moves between large, corner and off. Subtitles show the correct word, with real slips marked `*(word)`, and hard-to-catch names and numbers flash large.
- **Verify.** Frame checks at every cue, and on-screen text compared with its source files.

The work is split by model: Sonnet for bulk reading and research, Haiku for anything that reads video or frames, and the main session for every call you approve. Two real runs are in `skills/agent-demo-film/examples/`: a 2:19 narrated product walkthrough and a silent with/without film of an agent skill.

## dependencies

Versions are the ones this setup runs on (Windows 11, 2026-11).

| dependency | version here | used for |
|---|---|---|
| Claude Code CLI | 2.1.289 | runs the skill and its subagents; `claude -p` records agent takes |
| Node.js | 24.19.0 (needs 22+) | runs `npx hyperframes` and Playwright |
| HyperFrames CLI | 0.8.206, via `npx`, no global install | `transcribe` (Parakeet, local), `check`, `snapshot`, `render` |
| ffmpeg | 9.0.2 (needs 7+) | the cut, silence detection, clips; must be on PATH |
| Python | 3.10.6 | `scripts/*.py` and the builder; standard library only |
| Git for Windows (Git Bash) | git 2.49.0, bash 5.2.37 | runs `scripts/run_take.sh` |
| a recorder | OBS Studio, the Windows Camera app, or a phone | your take: webcam and mic in one file |

Needed only for some films:

| dependency | used for |
|---|---|
| Playwright (`npm i -D playwright`, then `npx playwright install chromium`) | recording a web app as footage |
| `onnxruntime`, `opencv-python-headless`, `numpy` and the RVM model | `scripts/blur_bg.py`, local background blur (setup in its header) |

GSAP comes with the HyperFrames scene template. HyperFrames is Apache-2.0 (`heygen-com/hyperframes`).

## set up a new machine

Run each in Windows PowerShell 5.1.

1. Install the tools with winget:

   ```powershell
   winget install OpenJS.NodeJS.LTS; winget install Python.Python.3.12; winget install Git.Git; winget install Gyan.FFmpeg; winget install OBSProject.OBSStudio
   ```

2. Open a new PowerShell window so PATH picks up the new tools, then install Claude Code:

   ```powershell
   npm install -g @anthropic-ai/claude-code
   ```

3. Turn off HyperFrames telemetry for your user (applies to new shells):

   ```powershell
   setx HYPERFRAMES_NO_TELEMETRY 1; setx DO_NOT_TRACK 1; setx HYPERFRAMES_SKIP_SKILLS 1
   ```

4. Install the local speech model once:

   ```powershell
   npx -y hyperframes@0.8.206 models install parakeet
   ```

5. Copy the skill into your personal skills folder. Run this from this repo's folder:

   ```powershell
   Copy-Item -Recurse -Force skills\agent-demo-film "$env:USERPROFILE\.claude\skills\"
   ```

6. Check everything in a new window. Each line should print a version, and none should say "not recognized":

   ```powershell
   node -v; python --version; git --version; ffmpeg -version | Select-Object -First 1; claude --version; npx -y hyperframes@0.8.206 --version
   ```

If `ffmpeg` isn't found in a new window, add its `bin` folder to PATH: winget puts it under `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_…\ffmpeg-*\bin`. A HyperFrames render without ffmpeg exits quietly and writes no file.

## use it

In Claude Code, ask for a demo of your project, eg "make a 2-minute demo video of this app, I'll record the voiceover" or "turn my recording into a demo film". The skill asks you to approve the outline and script before you record, and the cue plan before it builds. When you send the take, give the path to the file. Mistakes in it are fine.

## what's in the skill

| file | what it does |
|---|---|
| `SKILL.md` | the pipeline, its rules and which model does what |
| `scripts/words.py` | transcript to numbered words and a phrase listing, trimmed to real silences |
| `scripts/cut.py` | edit list to `vo.wav`, `cam.mp4` and `timeline.json`, in sync |
| `scripts/cues.py` | checks the cue agents' section files, merges them into `film.json` |
| `scripts/blur_bg.py` | local webcam background blur |
| `scripts/run_take.sh`, `scripts/grade.py` | real `claude -p` takes of agent behaviour, and grading them |
| `assets/build_film.py` | the HyperFrames builder to start from: animatic, webcam inset, subtitles, flashes |
| `assets/SPLIT-BRIEF.md`, `assets/CUE-BRIEF.md`, `assets/edl.example.json` | the two agent briefs and the edit list format |
| `references/` | prep, capture, script, cut, hyperframes, verify |
| `examples/samatva-support/` | a narrated product walkthrough: how it went, its cue plan, a cue sheet |
| `examples/samatva-vent/` | a silent with/without film: builder, grading rules, story research |

## keeping the copy in sync

Claude Code loads the copy in `%USERPROFILE%\.claude\skills\agent-demo-film`. After editing this repo, copy it over again (step 5).
