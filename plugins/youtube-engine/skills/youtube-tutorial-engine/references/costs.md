# Credits: prices and the budget table

Prices are Atlabs credits **as measured in December 2026** (checked again on a paid run on 2026-12-10: a 37-word voice 0.8, a 6 second host take 15, a music cue 2). They cannot be read in advance: `list_models` gives limits but no prices, and the generation tools charge when they run. So quote from this table, say in the quote that the figures are the last measured ones, and stop if a call costs noticeably more. Read the balance with `get_account`. Nothing is generated before the person says yes to the total.

## Unit prices

| Item | Tool and model | Price |
|---|---|---|
| Voice | `generate_voice` (ElevenLabs voice) | about 2 credits per 100 words (866 words cost about 17) |
| Host take | `generate_video`, MiniMax H3 Max (`minimax_h3_max_reference_to_video`) at 1080p: the default model and resolution for lip sync | 2.5 credits per second |
| Music cue | `generate_music`, `lyria_3_5` | about 2 credits |
| Sound effect | `generate_sound_effect` | 0.1 credit per second with a set length; 0.5 flat without one |
| New host look | `generate_image` edit (2K, or 1K then `upscale_media`) | not measured yet: allow about 10 credits for the photo. The look is usable only after a pilot take: when that take is not an episode beat anyway, add its seconds × 2.5 and one spare |
| Exporting an Atlabs story to get the film file | `export_story` | not measured: say so, and stop if it costs more than a few credits |
| Thumbnail key art | `generate_image`, 1K | a few credits each, only if the film's own stills will not do |
| Rendering, checks, captions, chapters | local | free |

## Estimating before the voice exists

The budget is agreed before the voice is recorded, so take lengths are estimates:

```
speech seconds ≈ words ÷ 3.2 + 0.3 for each sentence break after the first
take duration  = ceil(speech + 1.3)          (4 at least, 15 at most)
credits        = duration × 2.5
```

A 15-word, three-sentence hook line: 15 ÷ 3.2 + 0.6 = 5.3 s of speech, a 7 second take, 17.5 credits. Round up, and re-check the table once the real clips exist; if the measured takes cost more than the estimate, say so before generating them.

## The budget table (fill it for every episode)

Name the lip-sync model and resolution in the host-takes row, as below, and say them again in the sentence that asks for the yes. The person is approving those settings as well as the total; a price for any other model or resolution has not been measured, so quote it as unmeasured.

```markdown
| Item | Quantity | Credits |
|---|---|---|
| Voice, whole script | <n> words | <n × 0.02> |
| Line re-records | allowance | 1 |
| Host takes, MiniMax H3 Max at 1080p | <R1 10 s, R2 8 s, …> = <total> s | <total × 2.5> |
| Retake allowance | one spare take of the longest | <…> |
| Music | bed (+ trailer cue) | 2 (4) |
| Sound effects | <which, seconds> | <…> |
| New host look | if chosen | 10 |
| **Total** | | **<sum>** |
Balance now: <n>. After: about <n>. Prices are the last measured ones.
```

Say what is not included: a new example film is a separate production with its own quote, and thumbnails are quoted at the packaging stage (most cost nothing, because they are built from the film's own stills).

## Two worked budgets

| | 5 to 6 minutes, trailer hook | 3 minutes, small cap |
|---|---|---|
| Voice | 850 words: 17 | 460 words: 9 |
| Host on camera | 40 s in four takes: 100 | 12 s in two takes: 30 |
| Retake allowance | 35 | 17.5 |
| Music | bed + trailer cue: 4 | bed: 2 |
| Effects, re-records | 5 | 2 |
| **Total** | **about 160 with the allowance, 125 without** | **about 60, 43 without** |

## Fitting a cap

On-camera seconds are most of the bill. When the cap is tight, cut in this order:

1. The mid-video check-in, then the length of the sign-off (one short line is enough).
2. The hook line on camera: open on the result with voice-over instead, and bring the host in for one line after it.
3. The trailer cue and its extra effects (use a result-first hook).
4. A new host look (keep the current photo).

Keep the retake allowance: dropping it is how budgets get broken. A useful floor is one 5 to 7 second take; a video with no host at all is a different format, so ask before going there.

## Spending rules

- The agreed total is a cap. Before going past it, stop and ask with the new number and the reason.
- One pilot take before a batch of takes.
- Three paid attempts at the same thing is the limit without asking.
- Record every spend in `EPISODE.md` as it happens: what, how many credits, kept or discarded.
- Other paid services (HeyGen credits for reverse-any-video or style sampling, fal, ElevenLabs direct) are not part of this pipeline. Use them only if the person asks, with their own quote.

## Real screens and shorts

Capturing product screens and cutting vertical shorts from the finished render are local and free. A short only costs credits when it gets something new that is generated: a spoken hook that is not in the long video (voice, plus a host take when the host says it on camera). Quote that like any other take.
