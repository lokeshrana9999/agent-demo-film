# brief: one section's subtitles, cues and flashes

Fill in the <angle brackets>, then give one copy per section to a Haiku agent, all in parallel.

You handle section N of a cut voiceover for a demo film of <project>. Write only `<film>/cut/sec-N.json`, and touch nothing else.

## inputs

- `<film>/cut/sec-N.words.tsv`: the section's spoken words in the finished cut, one a line: id, start, end, text, in seconds of the film. The times are final. Speech recognition made them, and you can't hear audio.
- `<film>/outline.md`, section N: the visuals planned for it. It was written against the script and the person may have said it differently. Keep the planned visuals the spoken words still support, drop the ones they don't, and add one only when a spoken claim needs it and the fact is listed below.
- Footage marks you may cue to: <eg takes/W4/marks.json: "send 3" 74.32 s, "reply 3" 75.23 s>.
- Glossary of misheard words, to fix in subtitle text: <eg "Jeb" → Jev>.
- Real slips to mark: <eg w37 "English" should be Hinglish → show "*(Hinglish)" in place of it>. Fix nothing else, even when the grammar is off.
- Facts allowed on screen: <the facts list, each with its source>.

## what to produce

```
{
  "section": N,
  "subtitles": [ { "from": "<word id>", "to": "<word id>", "start": s, "end": s, "text": "<words, glossary-fixed>" } ],
  "cues": [ { "at": "<word id>", "time": s, "element": "<short id, eg app-clip-handoff>", "show": "<exact on-screen text or action>", "source": "<file, take or field it comes from>" } ],
  "flashes": [ { "at": "<word id>", "text": "<word or number to flash>" } ],
  "dropped": [ "<planned visual you dropped, and why>" ],
  "notes": [ "<anything a human should check>" ]
}
```

- **Subtitles:** break at sentence ends or natural pauses, 2 to 12 words each, at most two lines of 42 characters (join lines with `\n`, or leave it to the wrapper). `start` is the first word's start and `end` the last word's end. In order, no overlaps, covering every word.
- **Cues:** `time` is the `start` of the word the visual lands on, normally the first word of the phrase that names the thing. One cue per visual change, in time order. Use the outline's element names where they still apply.
- **Flashes:** names, numbers and terms a viewer could miss when spoken fast, especially words the recogniser got wrong. Skip any already large on screen at that moment.
- Keep it honest: nothing on screen claims more than the words and the facts above.

Check your file with `python scripts/cues.py <film>/cut` (it checks every section and reports only problems). Then reply with one line: the section number and how many subtitles, cues, flashes and notes.
