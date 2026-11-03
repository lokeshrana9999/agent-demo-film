# capturing takes

## what breaks a take, and how run_take.sh avoids it

| failure | what you see | fix (in run_take.sh) |
|---|---|---|
| `claude -p` reads stdin | turn 1's reply quotes turns 2-4 | `< /dev/null` on every call |
| print mode denies the Skill tool silently | the reply looks plausible, but `permission_denials` lists `Skill` and the tool_result says `is_error: true` | `--allowedTools "Skill" "Read"` (and the grader treats a denied call as not fired) |
| user settings or CLAUDE.md shape the reply | replies follow the user's personal style rules | `--setting-sources project`, an empty working directory, `--strict-mcp-config` |
| a loop reruns into existing folders | the chosen take is replaced by a new run | the script refuses to write into an existing folder |

`--bare` looks tempting for isolation but needs `ANTHROPIC_API_KEY`; with a subscription login it fails.

Check one take by hand before running the rest: in `turn-1.jsonl`, the `system/init` event lists the loaded skills, and the `result` event's `permission_denials` must be empty.

## recovering a take you overwrote

Every `claude -p` session is also stored in `~/.claude/projects/<working-dir-slug>/<session-id>.jsonl`. List that folder by time, match sessions to takes by their replies, and copy the original back as `takes/<n>/session.jsonl` (grade.py reads either format). Rebuild the film from the restored take and diff the generated compositions against the previous ones: byte-identical means the published film still matches its source.

## picking and reporting

- Fix the pick rule before looking ("the first take that passes").
- Report pass counts per configuration ("with: 5/5 held; without: agreed in 3/3") and keep every take, including failed and invalid ones, with a note on why they're invalid.
- Baseline lines can be quoted on screen only verbatim and labelled as the same model without the skill. It's the user's call whether to show them and whether to name the model.
