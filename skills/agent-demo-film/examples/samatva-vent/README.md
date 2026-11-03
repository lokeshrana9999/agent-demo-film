# example: samatva vent, a with/without film of an agent skill

The launch film for `vent`, a listening skill in samatva (repo: `lokeshrana9999/samatva`), made on 2026-10-27. It has no voiceover: a short, silent 4:5 film for social feeds that shows the same synthetic venting conversation answered by Claude with and without the skill. This is the run the skill started from.

## how it went

1. **Script.** A 4-turn synthetic chat that escalates to the hardest case, the provocation the skill exists to survive, saved as `script.txt` with turns separated by `---`.
2. **Takes.** Five takes with the skill and three baseline takes without it, using `scripts/run_take.sh`. Every take was graded with `scripts/grade.py` against `rules.json` (no advice, no verdicts, no labels, length caps, and the skill must fire). The pick rule was fixed before looking: the first take that passes. The pass counts went in the film ("5/5 held", "agreed in 3 of 3 baseline runs").
3. **Story.** Research on what agreeable AI does to people (`story.md`: Cheng et al., *Science* 2026, checked against Crossref), and short-film structures compared for a silent feed film.
4. **Build.** `build_film.py` generates all 7 scenes from the take files, so every AI line on screen is verbatim. The baseline's reply is shown warm and well meant, never mocked.
5. **Labels.** A footer on every frame: "real claude -p runs · <model id> · synthetic chat". The rules for mental-health topics applied: no crisis imagery, no efficacy claims, and "not therapy and not a crisis service" on the end card.

A take was once overwritten by a loop and recovered from Claude Code's session store. That's why `run_take.sh` refuses to overwrite (`references/capture.md`).

## files

- `build_film.py`: the 7-scene 4:5 generator, reading the takes verbatim and pre-wrapping monospace text.
- `rules.json`: the grading rules for a listening skill, a starting point for other skills.
- `story.md`: the research, the story structures compared, and the copy rules learned along the way.
