# agent-demo-film

A Claude Code skill that makes an honest demo film for an agent skill, plugin, prompt or CLI behaviour. It records real `claude -p` runs with and without the skill, grades them, gets a story outline approved, builds a 2D film with HyperFrames from the verbatim output, renders MP4 or GIF, and can post it to X or LinkedIn.

The skill itself is in `skills/agent-demo-film/`. Its `SKILL.md` has the full pipeline; this README covers what it needs and how to set it up on a new machine.

```
script ─> takes (with / without) ─> story ─(approve)─> build ─> render + verify ─> post ─(approve)
          claude -p, bash           research           HyperFrames  ffmpeg            Claude in Chrome
```

## dependencies

Versions are the ones this setup runs on (Windows 11, 2026-11).

| dependency | version here | used for |
|---|---|---|
| Claude Code CLI | 2.1.289 | runs the skill; `claude -p` records the takes |
| Node.js | 24.19.0 (needs 22+) | runs `npx hyperframes` |
| HyperFrames CLI | 0.8.206, via `npx`, no global install | HTML + GSAP scenes to MP4; `check`, `snapshot`, `render` |
| ffmpeg | 9.0.2 (Gyan full build) | rendering and GIF palettes; must be on PATH |
| Git for Windows (Git Bash) | git 2.49.0, bash 5.2.37 | runs `scripts/run_take.sh` |
| Python | 3.10.6 | `scripts/grade.py`, `assets/build_film_example.py`; standard library only |
| Claude in Chrome | browser extension | phase 6, posting to X and LinkedIn |

GSAP comes with the HyperFrames scene template, so there is nothing separate to install. HyperFrames is Apache-2.0 (`heygen-com/hyperframes`).

Optional, used for app walkthrough films (not part of the skill's own pipeline):

| dependency | used for |
|---|---|
| Playwright (`npm i -D playwright`, then `npx playwright install chromium`) | recording a web app as footage |
| `npx hyperframes@0.8.206 transcribe --engine parakeet` | transcribing a voiceover to time captions |
| a desktop-control MCP (eg windows-mcp) | native file dialogs, eg uploading a video over 10 MB to YouTube |

## set up a new machine

Run each in Windows PowerShell 5.1.

1. Install the tools with winget:

   ```powershell
   winget install OpenJS.NodeJS.LTS; winget install Python.Python.3.12; winget install Git.Git; winget install Gyan.FFmpeg
   ```

2. Open a new PowerShell window so PATH picks up the new tools, then install Claude Code:

   ```powershell
   npm install -g @anthropic-ai/claude-code
   ```

3. Turn off HyperFrames telemetry for your user (applies to new shells):

   ```powershell
   setx HYPERFRAMES_NO_TELEMETRY 1; setx DO_NOT_TRACK 1; setx HYPERFRAMES_SKIP_SKILLS 1
   ```

4. Install the skill into your personal skills folder (run from this repo's folder):

   ```powershell
   Set-Location "C:\Users\lokes\Documents\Projects\personal\agent-demo-film"; Copy-Item -Recurse -Force skills\agent-demo-film "$env:USERPROFILE\.claude\skills\"
   ```

5. Install the Claude in Chrome extension and connect it to Claude Code, if you want the skill to post for you.

6. Check everything in a new window. Each line should print a version, and none should say "not recognized":

   ```powershell
   node -v; python --version; git --version; ffmpeg -version | Select-Object -First 1; claude --version; npx -y hyperframes@0.8.206 --version
   ```

If `ffmpeg` isn't found after a new window, add its `bin` folder to PATH: winget puts it under `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_…\ffmpeg-*\bin`. A HyperFrames render without ffmpeg exits quietly and writes no file.

## use it

In Claude Code, ask for a demo of something an agent does, eg "make a launch video for my skill" or "record a with/without clip of this plugin". The skill asks you to approve the story outline before it builds, and asks again before it posts anything.

`run_take.sh` needs bash, so on Windows Claude runs it through Git Bash. Takes default to `claude-opus-5-5`; pass `--model` to change it.

## what's in the skill

| file | what it does |
|---|---|
| `SKILL.md` | the six-phase pipeline and its rules |
| `scripts/run_take.sh` | one real take, with or without a plugin; refuses to overwrite |
| `scripts/grade.py` | grades a take against a rules JSON, writes `replies.txt` |
| `assets/rules_example.json` | starting rules (sentence caps, forbidden phrases, skill must fire) |
| `assets/build_film_example.py` | a full 7-scene 4:5 film generator from the samatva launch |
| `references/hyperframes.md` | setup, composition contract, render gotchas |
| `references/takes.md` | take-capture gotchas and recovery |
| `references/story.md` | film structures and research prompts |
| `references/posting.md` | posting to X and LinkedIn through Claude in Chrome |

## keeping the copy in sync

The live copy Claude Code loads is `%USERPROFILE%\.claude\skills\agent-demo-film`. This repo was copied from it on 2026-11-03. After editing either one, copy it over the other (step 4 goes repo to live).
