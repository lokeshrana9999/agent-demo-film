# samatva-support demo v3: cue plan

The film is your three takes with pauses tightened, about 2:20 plus a 4 s end card, at 1.0× speed. The architecture section pairs a diagram that builds step by step with real app footage, and the improvements section pairs each gap with its source. Times are from `vo/<take>/align.json`, measured in the raw takes.

```
intro (0:10)        arch (1:02)                    improve (1:05)        end
+-----------+  +----------------------------+  +----------------------+  +-----+
| webcam    |  | diagram builds | app clip  |  | gap card | source   |  | links|
| large     |  | webcam small (PiP)         |  | webcam medium        |  |     |
+-----------+  +----------------------------+  +----------------------+  +-----+
```

## edits to the audio

| take | cut | why |
|---|---|---|
| intro | "Okay." at 1.34 s | ASR word over silence |
| improve | 1.57 s pause after "system prompt." | shrink to 0.4 s |
| improve | 1.04 s pause before "decision tree" | shrink to 0.3 s |
| improve | "uh" before "improve them" | filler |
| improve | 65.49–69.81 s, "The repo and live link are the on the" | false start, retake follows |

Pauses over 0.35 s elsewhere shrink to 0.25 s, as in the last film. No speed-up.

## intro

| line | on screen |
|---|---|
| "Hi, I'm Lokesh." | webcam large and round, name under it |
| "This is samatva-support… AI engineer role." | title `samatva-support`, line `support assistant · build for Amaha's AI Engineer role` |
| "I'll show how it's built and then what I would change next." | two chips: `how it's built` · `what I'd change` |

## arch

A five-box flow builds left to right as each part is named, and the active box glows. The app clip on the right changes with it. Your webcam is a small circle at the bottom right.

```
message -> risk check -> stage (code) -> LLM reply -> output check -> user
              |
           imminent -> fixed handoff, 112 first
```

| line (start s) | diagram | app clip / overlay |
|---|---|---|
| "The main idea is…" (2.2) | all boxes dim, `code` and `LLM` labels | none, diagram full width |
| "First the risk check, a keyword list check… config thresholds." (7.3) | `risk check` lights: `keyword list` + `Jev (TypeSafe)` | W4 "Under the hood": keyword floor elevated, Jev 0.96; thresholds `imminent 0.30 · elevated 0.25` |
| "The higher risk out of the two wins." (16.3) | `max(keyword, Jev)` | same clip |
| "If the risk is imminent… helplines first." (18.5) | `imminent` branch lights | crisis take: handoff 0.9 s after send, no model call; text `112 first` |
| "Otherwise, code decides the stage," (25.4) | `stage` lights: intake → understand → recommend | stepper from the Hinglish take |
| "Jev fills in its record… reaches 0.6." (27.8) | `needs record` card under `stage` | fields fill: concern, duration, impact, preference, each `p ≥ 0.6` |
| "When the record is full enough, a rules table…" (36.5) | rules table row lights | `config/help-rules.json`: needs record + risk tier → up to 3 kinds of help, crisis line first |
| "Then the LLM writes a reply and picks the therapist card…" (40.6) | `LLM reply` lights | three sample therapist cards; note `invented sample profiles` |
| "Before sending, Jev checks the reply…" (45.6) | `output check` lights: diagnosis · medicine · claims human | trace rows `filter: pass` |
| "If it fails, then the app regenerates once…" (51.4) | arrow back to `LLM reply` once, then `fixed line` | none |
| "Every outside service sits behind a port…" (56.2) | ring of 7 ports around the core | `DecisionModel · ChatModel · Catalogue · SessionStore · AuditLog · TranscriptStore · RateLimiter` |
| "The evals use synthetic data generated with AI." (60.7) | none | /evals scroll; text `No clinician has reviewed it yet.` (see decision 2) |

## improve

Each point is a card on the right: the gap in your app, the source, and the change. Your webcam is a medium circle on the left.

| line (start s) | card |
|---|---|
| "On the mental health side, I would change two things." (3.4) | heading `mental health · 2` |
| "First, the risk check has no signal for delusional thinking." (6.6) | risk tiers `none · elevated · imminent`, a dashed fourth row `delusional framing` |
| "A JAMA Psychiatry review last month…" (9.9) | source `Bergson et al., JAMA Psychiatry, 23 Oct 2026 (record review)` |
| "Second is that AI psychosis is a documented phenomenon…" (16.1) | output checks `diagnosis · medicine · claims human` + dashed `agreeing with the user` |
| "On the technical side, I would change three things." (24.1) | heading `technical · 3` |
| "First, the LLMs tend to be bad at spotting suicidal thoughts…" (26.8) | `config/thresholds.json  riskTurns: 3`; source `Kalinich et al., medRxiv preprint, Jul 2026` |
| "So I would add more multi-turn checks…" (32.2) | `evals today: longest case 6 user turns` → `add: long conversations` |
| "Second, currently all the evals are being judged by an LLM…" (37.5) | `LLM judge: Claude Haiku` (see decision 3) → `clinician reviews the decision tree and eval data` |
| "Lastly, multi-language support." (48.7) | Hinglish clip from W2 |
| "A workshop paper on Roman Urdu…" (51.2) | source `Jamil & Rafi, AbjadNLP 2026 workshop` |
| "So I would build a multi and mixed language evals…" (57.3) | `same intent × English · Hinglish · roman Hindi` |
| "repo and the live link are on the last screen. Thanks for watching." (69.8) | end card: repo URL, live link, `access by magic link` |

## subtitles and flashes

Subtitles show what you said, with ASR mishearings fixed. Sonnet found no slips, so nothing gets a *(correct) mark. These flash large above the subtitle: Jev, TypeSafe, 0.6, hexagonal, JAMA Psychiatry, multi-turn, Roman Urdu.

## decisions for you

1. "112" is not in the audio: you said "helplines first". Plan: show `112 first` on screen with the crisis clip, no pickup.
2. The arch take ends after "generated with AI." and the clause "and no clinician has reviewed them yet" isn't in the audio. Plan: show it as on-screen text over /evals. The alternative is a 3 s pickup recording.
3. "all the evals are being judged by an LLM" isn't exact: the risk suite is scored against hand labels, reply checks are Jev against labels, and the Claude Haiku judge grades only the red team. Plan: subtitle what you said, and the card reads `LLM judge (Claude Haiku) grades the red team; risk and reply checks scored against labels`.
4. Listen to the four clips in `vo/checks/` (intro start, "helplines first", arch end, the improve close cut) and say if any cut point sounds wrong.
