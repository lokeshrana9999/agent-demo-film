# brief: split the recorded take into an edit list

Fill in the <angle brackets>, then give this to one Sonnet agent.

You turn a raw voiceover recording of <person> for a demo film of <project> into an edit list. You can't hear the audio. You work from the speech recogniser's words, which carry timings.

## inputs

- `<film>/script.md`: the script they read, in `## N. title` sections.
- `<film>/outline.md`: what each section shows, and the facts list with sources.
- For each take `<id>`: `<film>/vo/<id>.phrases.txt` (phrases with the pause before each) and `<film>/vo/<id>.words.tsv` (one word a line: id, start, end, text).
- Glossary of words the recogniser gets wrong: <eg "Jeb", "J" → Jev; "Samatwa" → samatva>.

## what to produce

Write only `<film>/edl.json`, in the format of `assets/edl.example.json`:

- `sections`: for each script section in order, `keep` ranges `{take, from, to, drop}`. A range is consecutive words of one take. Start a new range where you skip a false start or switch takes.
- Where a sentence was started and restarted, keep the last complete version and skip the earlier attempts.
- `drop` holds fillers (uh, um, a stray "okay") and stray words inside a range.
- `fix` holds `{start}` or `{end}` changes where a word's timing is clearly wrong (eg the first word starting inside a silence), and `{text}` where the glossary or plain sense corrects a misheard word. Never change what they actually said.
- Keep `takes`, `camera`, `pauses` and `speed` as given: <takes and camera crop>.

## then reply with

1. The section ranges in one line each, with the kept duration.
2. Every repeated or restarted line you cut, quoted, with its ids.
3. Every kept line that says something the facts list doesn't support, quoted, with its ids and the fact it conflicts with. Don't cut these; the person decides.
4. Words the recogniser may have got wrong that the glossary doesn't cover.
