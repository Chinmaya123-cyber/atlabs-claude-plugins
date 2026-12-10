# Scriptwriting for a tutorial people finish

A tutorial earns its views in three places: the title and thumbnail (will they click), the first 30 seconds (will they stay), and the minute-by-minute pace (will they finish). Write for those three in that order.

## Contents

1. Packaging first
2. Formats to offer
3. The shape of the video
4. Retention tools
5. Pacing numbers
6. Writing the lines
7. The picture column
8. The screenplay template
9. Using a reference video
10. Checklist before sharing the script

## 1. Packaging first

Before any line, write three things at the top of the script. If they are weak, no script saves the video.

- **Working title** plus two alternates. Under 60 characters, the keyword people search near the front, one concrete claim. "I wrote one prompt. AI made the whole animated film." beats "How to use Atlabs for animation".
- **Thumbnail idea** in one sentence: the single strongest image from the result, one supporting object, two to four words.
- **The promise:** what the viewer will have seen by 0:30 and will be able to do by the end.

The title and thumbnail make a promise; the first 30 seconds prove it is real; the rest delivers it in the order promised. They are read together, so they never repeat each other's words: if the title says "one prompt", the thumbnail says something else.

The examples in this guide come from one past episode. Borrow the shape and check every claim against your own material: an early draft of that title said "one page" for what was in fact a 1,356-word prompt: three pages, and too long to paste into a description. The size word had to change after recording.

## 2. Formats to offer

Offer two or three that fit the material and recommend one.

| Format | Best when | Spine |
|---|---|---|
| **How this was made** | There is a finished Atlabs film or story | Result first, then the real inputs and steps, the fail and its fix, the cost |
| **Feature walkthrough** | One product feature to teach | The outcome, then three to five clicks on the real UI, one common mistake |
| **Technique lesson** | A craft idea (prompting, camera, consistency) | A before and after, the rule, two more examples, a variation |
| **Challenge or experiment** | A constraint is the story ("one page", "100 credits", "in an hour") | The bet, the attempts with the counter running, the verdict |
| **Comparison** | Models or settings side by side | The same input through each, judged on named criteria, a pick per use |

Host use is a second choice with a price: bookends only (start and end, about 40 seconds on camera; the default), bookends plus one mid-video check-in, or frequent returns (costs scale with seconds on camera).

## 3. The shape of the video

| Part | Time | Job |
|---|---|---|
| **Hook** | 0:00–0:15 | Show the result or the stakes at once. No logo sting, no "welcome back". See the hook guide. |
| **Proof and promise** | 0:15–0:40 | The host's claim in one breath, who they are in five words, exactly what is coming, and one or two open loops |
| **Steps** | the body | Three to five numbered steps, each one idea with a before and after |
| **The turn** | about two thirds in | What went wrong and the fix. Honest fails keep people and build trust |
| **Payoffs** | near the end | Close each open loop in the order it was opened; play the result: in full if it is under 30 seconds, otherwise its best 8 to 12 seconds with the full film linked on the end screen |
| **Sign-off** | last 15–20 s | Where the material is, the next episode as a question, the sign-off line. No long goodbye: people leave when they hear one |

Open loops are specific promises with a time attached in the viewer's head: "the one edit that saved the ending", "stay for what it cost". Open no more than two, and close every one.

## 4. Retention tools

- **A progress chip** ("Step 2 / 4") through the body, so the viewer always knows how far along they are. `episode.json` `steps` draws it.
- **A new picture every three to five seconds.** In a motion-graphics tutorial that means something enters, moves or changes on a spoken word, not that the scene is replaced.
- **A pattern break every 30 to 40 seconds:** the film playing full frame, the host returning, a chapter card, a joke, a number counting up.
- **Front-load the unusual.** Put the tip nobody expects in the first third.
- **Name the next thing before you leave the current one** ("Style is set. Now the cast.").
- **Write a retention plan** as a small table in the script: time, and what holds the viewer there. If a 40 second stretch has no entry, fix the script.

## 5. Pacing numbers

Measured on finished episodes with Riley's voice at 1.15×:

- Speech rate: about **3.2 words per second** while speaking (use it for one line or one take). With the pauses between sentences and beats the same voice averages **3.05** across a whole script, which is what `beats_to_timing.py` uses.
- Speech fills about **80%** of the runtime (the hook, film inserts and breaths are the rest).
- So plan about **154 spoken words per minute of finished video**: words = minutes × 154.

| Target length | Spoken words |
|---|---|
| 3 min | about 460 |
| 5 min 30 s | about 850 |
| 8 min | about 1,230 |

A beat is one to three sentences, 4 to 14 seconds. On-camera beats stay under about 35 words and at least 2 seconds long (the host model takes 2 to 15 seconds of audio and syncs best under 12; see the H3 guide). A different host has a different rate: measure it from the first voice take and re-plan.

`beats_to_timing.py` applies the same rate to the actual lines and prints both the voice length and the finished length. If its figure and your target disagree by more than about ten seconds, the script is the wrong length: fix the words, not the estimate.

## 6. Writing the lines

Write for the ear and for the host's persona (the host guide has Riley's voice rules).

- Short sentences, contractions, "you" more than "I". Read each line aloud; if you run out of breath, split it.
- Say the craft term, then say it in plain words.
- Specific beats hype. Not "insanely good": say what changed and by how much.
- One aside or joke per section, never during click-by-click steps.
- **Write numbers as words** so the voice says them the way you expect: "thirty-six", "ninety seconds", "sixteen by nine" (16:9), "ten eighty p" (1080p), "Seedream five point five". Keep the digits in the picture column.
- **First person:** the host may say "I" for what a creator does at a keyboard (I wrote, I picked, I tried it and it drifted). Never for a physical act, a job or a client. "We" is fine for what the team did.
- Do not write a line that promises a number, name or result you have not confirmed. Look it up first.
- "Pro tip:" at most twice in a video.
- No dead air by design: no "so", "okay so", "now let's move on to". Start each beat on its content.
- US English unless the channel says otherwise.

## 7. The picture column

Every beat says what is on screen, because the picture carries the lesson and the line only names it.

- One subject on screen at a time, at most one short line of text. Never a slide of bullet points.
- Real UI, the real prompt, the real film. Rebuild UI faithfully or record it; do not invent screens.
- Named things enter on their word: write the cue words in the script ("on *secret*: the sticky note").
- While the host is on camera, graphics sit beside and behind them, never over the face.
- Mark where the film plays full frame with its own sound, and for how long.

## 8. The screenplay template

Save as `SCRIPT.md` in the project. This is what the person approves.

```markdown
# <Episode> · script v1

Host: <name>. Subject: <story or feature>. Target length: <m:ss> (<n> spoken words).
Status: draft for approval. Nothing generated yet.

## Brief
<the picks from the options page: angle, format, hook, host plan and look, cap>

## Packaging
**Working title:** …
Alternates: … / …
**Thumbnail idea:** …
**The promise (first 30 s):** …

## Why people stay
| Time | What holds the viewer |
|---|---|
| 0:00 | … |

## Hook (0:00–0:15)
| Time | Picture | Sound |
|---|---|---|

## Opening · host on camera
**R1** — <what sits behind the host>
> <spoken line>

**R2** — …
> Hey, I'm Riley. …

## Step 1 · <name>
**b03** — <picture: what is on screen; cues: on *word*, thing enters>
> <spoken line>

**[film: reveal, shots 14–15, about 9 s]** — the film plays full frame with its own sound

…

## Sign-off · host on camera
**R3** — …
> …

## Production notes
On-camera beats: R1, R2, R3 (<seconds> s total). Film inserts: … Still to confirm: …
```

Beat ids: on-camera beats are `R1`, `R2`, `R3`… in order. Voice-over beats are `b` plus their position in the whole script, two digits: if the video opens with R1 and R2, the first voice-over beat is `b03`. Only spoken beats count: a trailer or film insert takes no number, so a video that opens film insert, voice-over, host is `b01`, `R1`, `b03`. Ids are labels: after an edit, keep them rather than renumbering, and give an inserted beat a letter (`b07a`). The same ids go in `vo/beats.txt`, `episode.json` and `build/scenes.mjs`. A film insert is written with shot numbers in the script; `episode.json` needs seconds (`from`, `to`) for the animatic to hold its time, so until the finished film file exists use the story's own timeline (add up the shot lengths from `get_story`) and correct them against the real file later.

## 9. Using a reference video

Run `scripts/analyze_reference.py` on the file and read the report and both frame sheets. Take from it:

- how many seconds pass before the host's first word (the report counts every voice, so read the transcript), and what is shown in them
- when the promise is spoken and when the host first appears
- speech rate, and how much of the runtime is speech
- average shot length in the first 15 seconds, the first minute and overall
- where the pace changes

Then write a new script to that shape. Do not reuse its sentences, its jokes, its shots or its branding, and do not name its creator anywhere.

## 10. Checklist before sharing the script

- [ ] Title, thumbnail idea and promise are at the top, and the first 30 seconds prove the promise
- [ ] The result is visible in the first 5 seconds
- [ ] No more than two open loops, each one closed
- [ ] Every 40 second stretch has something in the retention plan
- [ ] Word count matches the target length
- [ ] Every beat has a picture and cue words; no beat is a text slide
- [ ] Every number and name is confirmed, or listed under "still to confirm"
- [ ] On-camera lines are under about 35 words and written as the host speaks
- [ ] Title and thumbnail idea do not repeat each other's words
- [ ] `beats_to_timing.py` agrees with the target length
- [ ] The description note "… is the Atlabs AI host." is planned, and no reference creator is named
