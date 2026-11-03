# capture: real footage

Pick the method from what the project is. Each take goes in its own folder under `film/takes/<id>/` and is never overwritten: a rerun gets a new id, or the old folder is renamed `<id>-attempt-<n>`.

| project | method | what a take holds |
|---|---|---|
| web app | Playwright script driving the local dev server, with its built-in video recording | `take.webm`, `marks.json`, per-turn page text and DOM state |
| agent skill, plugin or prompt | `scripts/run_take.sh` (real `claude -p` runs, with and without the skill) | `turn-<k>.jsonl` stream-json per turn |
| CLI | a terminal recorder (asciinema, or ffmpeg screen capture) running a scripted command list | the recording plus the command output as text |
| live page (scorecard, docs) | Playwright scroll with timed stops | `take.webm`, `marks.json`, the page text |

## marks

Every take writes `marks.json`: a list of `{ "label": "send 1", "s": 4.845 }`, with seconds from the take's start, for each event the film may cut to (loaded, send, reply, scroll stop, trace opened). The builder cuts footage from marks, never by eye, and the film can state measured gaps such as "the handoff came 0.9 s after send".

## Playwright takes (web apps)

What held up in the samatva-support run (`examples/samatva-support/`):

- Drive the local dev server, not production, so takes don't spend rate limits or real data. Restart it between batches if it has a per-day cap, and count the conversations yourself so a take never hits the cap halfway.
- Sign in through an unrecorded browser context, save the storage state, then record in a fresh context that loads it. Read keys from the env file and never print them. Replace errors from that step with a generic message, because Playwright echoes URLs.
- Fix the viewport (eg 760x1000) and colour scheme, and hide dev overlays (`nextjs-portal`).
- Type the synthetic input from a script file (turns separated by `---`), then wait for a known element, not a fixed time.
- Save the page text and the DOM state after each turn. The build copies on-screen text from those files, and a check after each take compares them with what the outline expects.
- A Sonnet agent can run batches of takes and log them in `takes/SUMMARY.md`. Subagents may be refused file writes, so have them return the log as text for the main session to write.

## claude -p takes (agent behaviour)

`scripts/run_take.sh` runs each turn as a resumed `claude -p` session in an empty working directory.

| failure | what you see | fix (in run_take.sh) |
|---|---|---|
| `claude -p` reads stdin | turn 1's reply quotes turns 2-4 | `< /dev/null` on every call |
| print mode denies the Skill tool silently | the reply looks plausible, but `permission_denials` lists `Skill` | `--allowedTools "Skill" "Read"`, and the grader treats a denied call as not fired |
| user settings or CLAUDE.md shape the reply | replies follow the user's personal style rules | `--setting-sources project`, an empty working directory, `--strict-mcp-config` |
| a loop reruns into existing folders | the chosen take is replaced | the script refuses to write into an existing folder |

`--bare` needs `ANTHROPIC_API_KEY` and fails with a subscription login. Check one take by hand first: in `turn-1.jsonl`, `system/init` lists the loaded skills and the `result` event's `permission_denials` must be empty.

Grade takes with `scripts/grade.py <take> --rules rules.json` (start from `examples/samatva-vent/rules.json`), then read every reply yourself. Fix the pick rule before looking ("the first take that passes"), report pass counts per configuration, and keep failed and invalid takes with a note on why.

To recover an overwritten take: every `claude -p` session is also stored in `~/.claude/projects/<working-dir-slug>/<session-id>.jsonl`. Match sessions to takes by their replies, and copy the original back as `takes/<n>/session.jsonl` (grade.py reads it).

## checking a take (Haiku)

Extract frames at the marks (`ffmpeg -ss <s> -i take.webm -frames:v 1 f.png`) and give them to Haiku agents with the outline's expectations: the right screen is showing, text is readable at the film's crop, and no key, email, phone number or real name is visible. Fix and retake before scripting around a bad take.
