# cue plan: subtitles, cues and flashes

For each section N, write `<film>/cut/sec-N.json` from `cut/sec-N.words.tsv` (id, start, end, text, in film seconds) and section N of the outline. Keep the planned visuals the spoken words still support, drop the rest, and add one only when a spoken claim needs it and the fact is listed.

## what to produce

```
{
  "section": N,
  "subtitles": [ { "from": "<word id>", "to": "<word id>", "start": s, "end": s, "text": "<subtitle text>" } ],
  "cues": [ { "at": "<word id>", "time": s, "element": "<short id, eg app-clip-handoff>", "show": "<exact on-screen text or action>", "source": "<file, take or field it comes from>" } ],
  "flashes": [ { "at": "<word id>", "text": "<word or number to flash>" } ],
  "dropped": [ "<planned visual you dropped, and why>" ],
  "notes": [ "<anything a human should check>" ]
}
```

- **Subtitles:** break at sentence ends or natural pauses, 2 to 12 words each, at most two lines of 42 characters (join lines with `\n`, or leave it to the wrapper). `start` is the first word's start and `end` the last word's end. In order, no overlaps, covering every word.
- **Cues:** `time` is the `start` of the word the visual lands on, normally the first word of the phrase that names the thing. One cue per visual change, in time order. Use the outline's element names where they still apply.
- **Flashes:** names, numbers and terms a viewer could miss when spoken fast. Skip any already large on screen at that moment.
- Keep it honest: nothing on screen claims more than the words and the facts above.

- **Slips:** show a real slip as the correct word, `*(word)`, in place of what was said. Fix nothing else.

Run `python scripts/cues.py <film>/cut` and fix every error; it merges the sections into `film.json`. Then show the person the cue plan: section layout, line-by-line visuals, audio edits, and the decisions only they can make.
