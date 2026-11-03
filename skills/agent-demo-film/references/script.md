# script: the person's dialogue

The script is only what the person says, in a file they can read in one sitting. On-screen notes live in the outline and the cue plan, not in the script.

## format

```
# <film title> - script

## 1. intro
Hi, I'm Lokesh. This is samatva-support, a support assistant I built for ...

## 2. how it's built
The main idea is that code decides what happens, and the LLM only writes the words.
```

- `## N. title` headings, one per outline section, in order. The cut and the cue agents use these numbers.
- One sentence a line. The sentence breaks are where the person pauses.
- Word budget: about 150 words a minute of target length. Note at the top which lines to cut first if the take runs long.

## voice

Write how this person talks, not how a product page reads. Read their messages, README or earlier scripts for their phrasing. Then have a fresh Sonnet agent, given only the script, flag anything that reads as machine-written, and fix those lines yourself.

- Short sentences, everyday words, first person ("I built", "I'd change").
- Say a number only if it's on the facts list, and only as precisely as the person would say it aloud.
- No marketing fluff: "powerful", "seamless", "robust", "game-changing", "revolutionise".
- No AI tells: "not just X but Y", "it's worth noting", "let's dive in", "in today's world", triplets of adjectives, rhetorical questions answered at once, em-dash asides, closing summaries.
- Technical terms get one plain gloss the first time ("sycophancy, the tendency to agree with the user").

Expect the person to rewrite lines. Keep their edits word for word in later drafts.

## recording guide (send it with the script)

- **One file, webcam and mic together**, so the inset can't drift from the voice. OBS (record MKV, then File → Remux to MP4), the Windows Camera app or a phone all work if the audio is clean.
- **Room:** small and soft (curtains, bed, clothes), door shut, fan and AC off, phone silent. Record 10 s of silence first.
- **Mic:** a USB or wired headset mic 15-20 cm from the mouth, slightly to the side, not the laptop's or webcam's. Peaks around -12 dBFS.
- **Framing:** head and shoulders, face centred, light in front, nothing bright behind. Lock the webcam's exposure and white balance. The background can be cropped or blurred afterwards.
- **Eyeline:** the script in a window right under the webcam, in large text.
- **Mistakes:** pause, then say the whole sentence again. The cut keeps the last complete version, so don't stop the recording.
- **Read it as written.** Ad-libbing makes the take longer and can say things the footage doesn't support. A dropped word is fine.
- **Pickups:** a single line can be re-recorded later in the same setup and spliced in. Match the distance and the light.
