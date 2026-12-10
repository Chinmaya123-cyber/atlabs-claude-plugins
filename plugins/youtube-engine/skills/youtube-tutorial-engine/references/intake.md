# Intake and options

Two exchanges, then work. First you ask; then you research and come back with choices. People answer choices far faster and better than open questions.

## Round 1: the questions

Send one message. Give a default for each so a busy person can answer "defaults, go". Skip anything they already said.

> To set this up I need a few things. Defaults in brackets: say "defaults" for any you don't mind.
>
> 1. **What is the video about, and what should a viewer be able to do after it?** An idea, an Atlabs story link, or a feature name is enough.
> 2. **What can I work from?** The Atlabs project link (the link icon beside the project's title; the project needs to be in your account, or shared or cloned into it), screen recordings, a draft script, notes. With the link I show the project's real screens in the video; that needs one sign-in from you in a capture window.
> 3. **Who is watching?** [People new to AI video who have never used Atlabs. US English.]
> 4. **A reference video** whose script or pacing you like? A file works best. I only study its structure. [None]
> 5. **Length?** [5 to 6 minutes]
> 6. **Host?** [Riley, as she is, on camera at the start and end only.] I can also suggest a setting and outfit for this topic, or set up a new host.
> 7. **The first 10 seconds:** any idea you already like? [I'll propose three.]
> 8. **Credit cap, deadline, and where things are kept?** [I'll quote before spending anything; projects in `~/atlabs-tutorials`; the team's shared studio folder, if this computer has not joined it yet.]

If they already answered most of it ("defaults for everything else"), do not send the questions and wait. Send five lines saying what you are assuming, and go straight to research.

**The project link shows the real screens.** The same link that names the story also opens the project's editor in a browser. Plan the screens the script will show (storyboard, cast, a motion prompt, the editor) and capture them: [ui-capture.md](ui-capture.md). Tell the person at intake what that needs from them (Chrome with the Claude extension, signed in to Atlabs; without it, one small install and one sign-in in a capture window), so it is not a surprise later.

**A story link or id.** Confirm the connector can open it before anything else (`get_story` with the full id). People paste the first eight characters of an id, which the tools do not resolve: search `list_stories` by the film's name and use the full id it returns before concluding anything is missing. Only if the name search also finds nothing, say so plainly and ask them to share or clone the story into the signed-in account.

**Only a topic, no material.** Propose what to make as the example and price it separately; it is a production of its own. For a film breakdown that is a short Atlabs story. For an editor or product feature it is a clip that shows the feature off (for captions: speech, a pause, a name the captions get wrong).

**A product feature.** The connector cannot show you product screens, and the rule is real UI only. Get the click path one of these ways, in this order: the person's screen recording or screenshots; opening the real product in a browser yourself, if the session has one and they agree; the `product-tutorial` skill, which captures the real UI. Until then, write the script from what you know with every screen marked `[SCREEN: to confirm]` and a list of labels to check, and say at Gate 2 that the voice is not recorded until the click path is confirmed, because one changed label means a re-record.

## Research between the rounds

| Input | What to pull out |
|---|---|
| Atlabs story | The original prompt (save it to `reference/page.txt`, count its words), style, cast, props and voices, scene list, shot clips and stills (for b-roll and the trailer; `view_media` shows a still, and each clip names the still it was animated from), and real numbers (scenes, shots, length). Counts differ by call: the prompt and `get_screenplay` count scenes, `get_story` lists one entry per shot; say "shots" for the second number and check which one a line means before the host says it. `get_story_assets` is large and usually arrives saved to a file: summarise it with a few lines of script (count by role, list each clip's source still, read each clip's prompt, which also tells you which shots are lip-synced and what the music is) instead of reading it whole. Look at every still a spoken claim covers before the screenplay goes for approval. The connector does not hold edit history, cost, or a finished file unless the story was exported: ask the person |
| Product feature | The real screens and the real click path. Record or rebuild them faithfully; note every label as it appears |
| Draft script | Its promise, its order, where it drags; keep the person's phrases where they are good |
| Reference video | `scripts/analyze_reference.py`: time to first word, when the promise lands, speech rate, cut rhythm, what the first 15 seconds show |
| The last `EPISODE.md` (in the team studio under `episodes/<slug>/`, or with that episode's owner) | Notes the person already gave on an earlier episode. Apply them without being asked again |

Find the three things a tutorial needs: the **result** worth showing first, the **surprising decision** nobody expects, and the **honest fail** with its fix. The first two you can find yourself. The fail, the fix and the cost are in the maker's head: ask for them in "Needed from you", and do not write a "stay for what it cost" loop until you have the number.

Also check the team board (`studio.py find <subject or story id>`): an existing episode on the same subject changes the question to "new episode or revision?", and its card says who to ask. Read the board's lessons before proposing options.

## Round 2: the options page

One page, each choice with a recommendation and a one-line reason. Use a document or artifact if the session has one; otherwise a tidy message.

```markdown
# <Episode> · options

## What the reference does            (only if one was given)
<time to the host's first word, what fills the opening, speech rate, how often the picture changes, and what we take from it>

## 1. Angle (pick one)
| | Title | Promise | Thumbnail |
|---|---|---|---|
| A (recommended) | … | … | … |
| B | … | … | … |
| C | … | … | … |
Why A: …

## 2. Format and length
<format>, <m:ss>, steps: 1 … 2 … 3 … 4 …

## 3. The first 15 seconds (pick one)
A (recommended) … · B … · C …

## 4. Host
On camera: <beats and seconds, sized to the cap>. Look: <setting and outfit recommendation, and why it suits this topic>. Alternatives: …

## 5. Rough credits
<range>, what drives it (seconds on camera, new art, a trailer cue), and what the cap rules out.

## 6. Needed from you
- What went wrong while making it, and how you fixed it?
- What did it cost (credits)?
- The finished film file (or: shall I export the story? I cannot read that price in advance, so I would stop and tell you if it costs more than a few credits)
- <numbers and labels to confirm, access, files>
```

Then wait. Their picks become the brief at the top of `SCRIPT.md`.

## If the brief is thin

Do not stall. Make the sensible choice, say which choice you made, and move on. Stop only for things that are truly theirs to decide: the angle, anything that spends credits, a new host or look, and anything that will be public.
