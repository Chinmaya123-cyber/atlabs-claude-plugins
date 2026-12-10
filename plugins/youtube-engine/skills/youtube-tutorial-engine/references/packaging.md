# Packaging: thumbnail, title, description, chapters, upload

The video is watched only if it is clicked. Offer this once the cut is approved, as a menu, and make what the person picks:

> The cut is approved. For publishing I can make: (1) three thumbnail concepts, (2) ten title options with my top three, (3) the description with chapters, (4) the captions file, (5) tags, a pinned comment and the upload checklist. All of it? Thumbnails built from the film's own frames are free; new art costs a few credits and I'd quote first.

If they already said which of these they want, do not send the menu: confirm in a line and start.

**Work from the cut, not the script.** Run `publish_kit.py` first and write from `publish/transcript.txt`, which is what is actually spoken. `SCRIPT.md` may be older than the cut (lines get trimmed after recording), and a title or description written from it can promise something the video no longer delivers. While reading the transcript, list everything the host promises ("linked in the description", "next time…") and make sure each is delivered.

A packaging-only session needs just the project folder: no setup check, and the connector only if art is generated or stills are fetched.

## Contents

0. Before anything: the cut, the film, the board
1. Title and thumbnail work as one
2. Titles
3. Thumbnails
4. Description
5. Chapters, captions, transcript
6. Tags, pinned comment, end screen
7. Upload checklist
8. After publishing: the learning loop

## 0. Before anything: the cut, the film, the board

- **Which file is the approved render?** Ask, and put its path or link on the card (`studio.py set <slug> video=…`). The captions for the film's own lines, the look of the thumbnails at small size and the last checks all need it; when it is not on this computer, say what cannot be finished until it is.
- **The film's prompt and lines.** `reference/page.txt` in the project, when the maker saved it; otherwise read the story through the connector (`get_story`, `get_screenplay`). An eight-character id does not resolve: search `list_stories` by the story's name to get the full id, and store the full id on the card.
- **The board.** `studio.py find` will match the episode you are finishing: that is expected. Set the name the cards use (`studio.py me`) before changing anything.
- **Changing an approved project.** Naming chapters in `episode.json` and writing into `publish/` is fine. Anything that changes the picture or sound is a new cut: ask.

## 1. Title and thumbnail work as one

They are read together in under two seconds. The thumbnail shows the result and raises a question; the title names the topic and makes the claim. Never repeat the same words in both: the claim words must differ (if the title says "one prompt", the thumbnail does not say "ONE PROMPT"). Plain topic words such as "AI", "film" or "video" may appear in both, though a thumbnail line is stronger without them. Decide them as pairs: each thumbnail concept comes with the title it is meant to sit beside. If the approved script fixed a title and a thumbnail idea that share words, keep the stronger one and rewrite the other.

## 2. Titles

Give ten, in different shapes, and mark a top three with one line of reasoning each.

| Shape | Example |
|---|---|
| Result from a small input | I wrote one prompt. AI made the whole animated film |
| How-to with the keyword first | AI animated short film: the full workflow from one prompt |
| Number and constraint | A 90-second animated film in four steps |
| Curiosity about one detail | The one edit that saved my AI film's ending |
| Mistake and fix | Why your AI characters keep changing (and the fix) |
| Comparison | Three AI video models, one script. Which held the character? |

Rules: under 60 characters where possible (YouTube allows 100, but longer titles are cut off on phones), one concrete claim, no all-caps words, no "insane" or "game-changing", nothing the video does not deliver, and no size word the material does not support (a 1,356-word prompt is "one prompt", not "one page"). Say the product name only if people search for it. A search-led title puts the phrase people type in the first 40 characters; a curiosity-led title may not contain it at all, and then the description's first line must. Offer both kinds and say which each is.

## 3. Thumbnails

Use the `youtube-thumbnail` skill when it is installed, for the images themselves: give it the approved render (or the film file and the host photo) and the chosen words; it builds variants from the video's own shots and checks them the way YouTube shows them. Written concepts need no skill. Without it, follow the same rules:

- **Three concepts that differ in idea**, not in colour: for example a hero shot of the result, input to result (the page and the film frame), and the host reacting beside the result.
- **One focal subject** that reads at 168 px wide, the size of "Up next". Test at that size before showing anything.
- **Two to four words**, large, high contrast, not repeating the title. Keep the bottom-right corner clear: the timestamp sits there.
- **Use the film's best frame** as the base (the scene's still is sharper than a video frame; fetch stills through the connector with `get_story_assets` and `view_media` if the project does not have them). This costs nothing. New key art, if needed: Seedream 5.5 at 1K on Atlabs, a few credits; quote first.
- **The host on a thumbnail** is the same approved host photo or a matching one; do not invent a new face.
- Export 1280×720 JPEG under 2 MB. Check on a light and a dark background.

Recommend one pair to publish and one thumbnail to keep as the A/B alternative. YouTube's "Test and compare" swaps thumbnails only (up to three), so the alternative must also work beside the published title without repeating its words.

## 4. Description

The first two lines show above "more" and in search: put the promise and the keyword there.

```text
<One sentence: what this video shows and the result.> <One sentence: who it is for or what you get.>

Make your own: <link>
The full page I used: <link or "below">

Chapters
0:00 Intro
0:36 The page
…

What's in this video
<3 to 5 short lines in plain words, with the search phrases a person would type>

<The reusable material: the prompt, the settings, the checklist. Paste it in full if it is short.>

<Host> is the Atlabs AI host. This video was made with Atlabs.

#aivideo #animation #atlabs
```

Rules: no wall of keywords, links that work, three hashtags at most, the AI-host line always present, no reference creator named.

- A description holds 5,000 characters. The reusable material (the prompt is in `reference/page.txt`) is pasted in full only if everything fits; otherwise give its outline and link the full text. Check this before the host says "it's in the description": the safe line is "linked in the description".
- **A promise already recorded that cannot be kept as said** ("the full page is in the description" for a page that does not fit; "next time: episode two" with no episode two planned): do not re-record on your own. Keep the promise in the nearest honest form (the outline in the description plus a link to the full text counts as "in the description"; the end screen points to the best existing video), tell the person exactly which line it is, and save a lesson.
- Count characters with a tool, not by eye, and count characters, not bytes (`python3 -c "print(len(open('f').read()))"`; `wc -c` and `wc -m` in some locales count bytes).
- Links you do not have are left as `<link>` and listed for the person. Channel-standard links ("Make your own") belong in the channel's notes so they are not asked for each time.

## 5. Chapters, captions, transcript

```bash
python3 <skill>/scripts/publish_kit.py --project <folder>
```

writes `publish/chapters.txt`, `publish/captions.srt` and `publish/transcript.txt`, and prints what needs attention. Run it after the final build (`build/beats.json` is what it reads; if the project was rebuilt since the approved render, say so).

The rest of the kit is written by hand into the same `publish/` folder, with these names so every episode's folder in the studio looks the same: `titles.md` (the ten, top three marked), `thumbnails.md` (concepts, each with its title; the images go in `publish/thumbnails/`), `description.txt` (paste-ready, chapters included: paste them again when chapter names change), `tags.txt`, `pinned_comment.txt`, `upload_checklist.md`. `studio.py sync` copies everything in `publish/` under 8 MB.

- **Chapters** start at 0:00 and then at the second each step's first word is spoken. Their names come from `episode.json` `chapters` (`intro`, `names`, `outro`), falling back to the step names. Name them for what the viewer gets ("Fix the ending" beats "Step 4") by editing `episode.json`, not the output file, which the next run overwrites.
- **Captions** keep the script's own words and punctuation, one line of at most 42 characters per cue (single lines follow fast speech better than two-line blocks), a second each where the next line allows it. The script reports how many cues are shorter or faster than that; a handful in a five-minute video is normal. Timing follows the word timings and is accurate to about a quarter of a second: say that, not "exact", and watch three places after upload.
- **The transcript** lists every spoken line with its time and beat id, on-camera beats marked. Use it to list what the host promises and when.
- **Speech the voice timings do not cover:** the trailer and film inserts. The script lists those spans every time one is still empty. To fill them, the lines must be heard, not guessed: `publish_kit.py --project <folder> --listen <the approved render>` transcribes just those spans and writes timed lines to `publish/film_lines.heard.txt`. Correct each against the story's screenplay (the recogniser gets names and odd words wrong, and a re-cut trailer may not match the script), copy the right ones into `publish/film_lines.txt` (`0:03.2-0:05.0|the line`, times in the finished video) and run it again. Without the render, leave those spans out, say the captions are incomplete and why, and never ship guessed times. Opening captions matter most: that is where muted viewers decide.
- Upload the `.srt` as English captions rather than relying on automatic ones.

## 6. Tags, pinned comment, end screen

- **Tags:** eight to twelve (500 characters in total), mostly the phrases already in the title and description plus common misspellings. They matter little; do not spend time here.
- **Pinned comment:** one question that is easy to answer ("Which step would you like a full video on?") plus the main link. It seeds comments and tells you what to make next.
- **End screen:** the sign-off leaves about 15 seconds with the next video and subscribe elements over a calm frame. Say the next episode as a question, then stop talking. When the next episode does not exist yet, point to the closest published one on the team board.
- **A Short or teaser** is a separate deliverable. Offer it; make it only on a yes.

## 7. Upload checklist

This is the one checklist for publishing (the QA guide's "before publishing" list points here). Write it into `publish/upload_checklist.md` with the episode's own values filled in.

- [ ] File: the approved render, 1080p
- [ ] Every number said or shown matches its source; no personal details visible in recorded screens
- [ ] Thumbnail 1280×720, under 2 MB, readable at 168 px wide
- [ ] Title and thumbnail pair chosen; alternates saved for a test
- [ ] Description with chapters, links checked, the AI-host line
- [ ] **Altered or synthetic content: Yes** (the host is an AI avatar with a synthetic voice)
- [ ] Captions `.srt` uploaded, language set
- [ ] Not made for kids (a lesson for adult creators is not "made for kids" even when the film it shows is a children's story), category Education or Science & Technology
- [ ] Everything promised on camera is in the description or on the end screen
- [ ] End screen and cards added, playlist chosen
- [ ] Pinned comment posted after publishing
- [ ] Visibility as the person decides. Uploading and publishing are their click, or yours only on their explicit yes for that video. The Atlabs connector can publish to a connected channel (`list_youtube_channels`, `publish_to_youtube`); use it only on that yes, with the title, description and settings from this kit, not from `suggest_youtube_details`
- [ ] After publishing: `studio.py set <slug> youtube=<link> title="<the published title>"`, then `status <slug> published`

## 8. After publishing: the learning loop

This is what turns single videos into a channel. After 48 hours and again after 7 days, ask for (or read, if you have access) four numbers and add them to `EPISODE.md`. Write the two dates into `EPISODE.md` at upload and offer the person a reminder; nothing else will prompt it:

| Number | What it tells you | What to change next time |
|---|---|---|
| Click-through rate | Whether the title and thumbnail worked | Swap in the alternate pair; note which shape won |
| Viewers still watching at 0:30 | Whether the hook held | Change the hook type or shorten it |
| Average percentage viewed, and where the retention graph drops | Where the middle drags | Cut or restage that kind of beat |
| Top comments and questions | What people want next | The next topic and the pinned question |

Before starting a new episode, read the last two or three logs and carry their lessons into the options you propose.
