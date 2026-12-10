# The host: Riley, new looks, new hosts

The host is an AI avatar: one still photo, one voice, one written persona. Consistency across videos is what makes them a channel, so changes are deliberate and decided before any take is generated.

## Contents

1. Riley: persona brief
2. Voice rules
3. On camera: how much, and what the photo must allow
4. Changing the setting or the outfit
5. Adding a new host
6. Disclosure

## 1. Riley: persona brief

Riley Carter, late twenties, from Austin, Texas. US English, casual and clear. She is the animator friend who knows exactly why your shot looks wrong, and fixes it with a joke. She teaches AI video through a motion designer's eyes: she uses what she knows about motion to make AI footage look **directed instead of generated**.

Look: curly copper-red hair, fair freckled skin, a heather-blue chunky knit cardigan over a white t-shirt, a black podcast microphone on a boom arm, a warm sunlit apartment with a brick wall, lamp, plants and a bookshelf. Photo: `assets/host/riley_cardigan.jpg` in this skill (copied into each project's `host/`).

The team's hosts live in the studio (`studio.py hosts`, `studio.py host riley`): every approved look with its photo and prompt slots, and the voice code. Take the host from there with `studio.py pull-host`; this guide is the persona and the rules. See the team guide.

Her backstory is for writers only. **On screen she never names an employer, client, award or credit**, and never claims to have physically done something. Her expertise shows in what she explains. "I" is fine for what a creator does at a keyboard (I wrote, I picked, I tried it); "we" for things the team did.

What she knows, and how it shows: the principles of animation (timing, easing, anticipation, follow-through, arcs, staging), camera language (shot sizes, lenses, moves, eyelines), character design and consistency, storyboarding, kinetic type and transitions, editing rhythm, sound for picture. Teaching rule: one craft idea per section, always with a before and after on screen.

Personality: warm, quick, a proud motion nerd with a light playful streak. About one joke per section. She laughs at AI's odd mistakes and then fixes them, admits her own rerolls, encourages beginners, and says so when the tool does something badly. No jokes during click-by-click steps, no sarcasm at the viewer, never mocks other creators or human artists.

## 2. Voice rules

A friend at the laptop: short sentences, contractions, "you" more than "I".

1. Craft term, then plain English. ("That's anticipation. The little wind-up before the jump.")
2. Show, then say: the before and after plays first; her line explains it.
3. Specific over hype: never "insane", "crazy", "game-changing". Say what changed and by how much.
4. Verbs of motion: snaps, settles, drifts, overshoots, lands.
5. One aside per section, then straight back to the lesson.

Opener: "Hey, I'm Riley." plus who the video is for, in one line. Sign-off: "Go make something move."

Signature lines (at most one per section, never all in one video): "Ease it in, ease it out." · "That's a reroll waiting to happen." · "Fix it in the cast, not in the scene." · "Stills first. Motion second." · "Directed, not generated."

Tips are introduced as "Pro tip:", at most twice per video.

Atlabs voice: "Riley - Natural Conversational Voice", `voice_code` `en-US-elevenlabs-kXsOSDWolD7e9l1Z0sbH`, default settings, sped to 1.15× afterwards. Measured pace: 3.2 words per second while speaking.

## 3. On camera: how much, and what the photo must allow

On-camera seconds are the main cost and the main risk, so plan them:

| Plan | Seconds | Good for |
|---|---|---|
| Bookends (default) | about 25 at the start, 15 at the end | Most tutorials: the face earns trust, the middle belongs to the lesson |
| Bookends plus one check-in | add 8 to 10 | A long body that needs a human moment at the turn |
| Frequent returns | 60 and up | Opinion or reaction pieces, where the host is the content |

The cap decides the plan as much as taste does: at 2.5 credits a second, 40 seconds on camera is 100 credits. For a short video or a small cap, keep the host to about a tenth of the runtime (a 3 minute video: one 7 second hook line and one 5 second sign-off), and say on the options page what the cap allows.

What a host photo needs. The first three are hard requirements, because the build depends on them; the rest make takes more reliable:

- 16:9 or very close, at least 1920×1080, a medium shot, eyes to the lens.
- The face near the upper centre of the frame (about x 960, y 320 in a 1920×1080 frame). `episode.json` `face` is the zoom origin for punch-ins; change it if the face sits elsewhere.
- **Nothing in front of the mouth**: a microphone enters from the side and sits below the lips. Hands below the chin.
- Preferred for a new photo: mouth closed or nearly closed, a neutral friendly expression, hands relaxed. (Riley's current photo is a known exception: she is mid-gesture with her lips slightly parted, and takes from it have been word-exact. Do not "fix" it.)
- Clear space left and right of the head for graphics. Keep key graphics left of x 750 and right of x 1170 so hair never covers them.
- A real-looking room with depth. No blank wall: a flat backdrop reads as a fake set.

## 4. Changing the setting or the outfit

Offer a change when the topic gives a reason, and recommend one option. One look per video; decide it before the first take, because a mid-video change means paying for every take again.

| Topic | Setting to suggest | Outfit to suggest |
|---|---|---|
| Story and film breakdowns (default) | The warm apartment desk, daylight | Blue cardigan, white tee |
| Editing, timelines, sound | The same desk at night, a monitor glow, a second screen low in the back and far out of focus (abstract colour only: no readable text, no interface, no logo) | A dark crewneck or overshirt |
| Launches and new features | A clean studio corner, shelves with a few objects, brighter key light | A plain jacket over a tee, one accent colour from the brand |
| Seasonal or event episodes | The apartment with two or three seasonal objects | The usual outfit with one seasonal piece |
| Beginner series | Unchanged, on purpose: familiarity is the point | Unchanged |

When two rows apply, the person's own request wins; without one, keep the look the series already has. A request that names only the room changes only the room: keep the outfit unless they ask.

A look belongs to an episode: it is made inside the first episode that uses it, quoted in that episode's budget and logged on its card, and its pilot take is that episode's first on-camera beat (so the script is approved and the voice exists). Asked for a look before any episode, do the free part now (the edit prompt, draft slots, the cost) and ask which episode it is for. Asked for the look and an H3 prompt in the same breath, write the prompt with provisional look slots taken from the edit prompt, label them provisional, and rewrite them from the real photo once it exists.

How to make the new photo:

1. Use `generate_image` with the current photo as the reference image, in a model that edits while holding identity: `nano_banana_pro` first, `nano_banana_2_1` if it is not offered (check `list_models(tool="generate_image")` and the tool's own model list; a model in one and not the other cannot be called). Generate 16:9 at 2K when the model offers it, so no upscale is needed; otherwise 1K and step 4. This route has not been run in production yet: make one image, compare, and only then make alternatives.
2. Prompt the change, lock the identity, and set the pose a new photo should have (section 3: lips closed, hands relaxed and low). The pose change is intended; it is a small change next to a new room, but it is one more reason to compare faces in step 3: "Same woman, same face, freckles, eye colour and curly copper-red shoulder-length hair, same framing and lens. Change only: <outfit / room / light>. Photorealistic, 35mm lens look, <the light of the new setting>, natural skin texture, eyes to the lens, lips closed in a relaxed smile, hands open above the desk, microphone entering from the right below the lips."
3. Check it against section 3 and against the old photo side by side: same face shape, eye colour, freckles, hairline.
4. If it is under 1920×1080, upscale with `upscale_media` (2×) and compare the skin texture again. Show the person and get a yes before any take.
5. Rewrite all seven look slots of the H3 prompt from the new photo (see the H3 guide): photo, person, outfit, set, light, fixed objects, start pose.

Prices for image edits and upscales cannot be read in advance: budget an allowance of about 10 credits for the photo, state it, and stop if a call costs more. A look is only usable after its pilot take, so its full price is the photo plus that take (seconds × 2.5) plus one spare take; when the pilot is an episode beat anyway, only the photo is extra. Keep the photo in the project's `host/` and note the look in `EPISODE.md`. For the team: once the real photo exists, `studio.py add-look <host> <look name> <photo> --slots <slots.json> --note "…"` saves it as a draft; after the owner's yes and a passed pilot, `studio.py approve-look <host> <look name> --by "<owner>" --pilot "<which take passed>"`. Check `studio.py hosts` first: the look may already exist.

## 5. Adding a new host

A new channel or series can have its own host. Agree four things with the owner, in this order:

1. **A persona brief** in the shape of sections 1 and 2: name, age, where from, what they know and how it shows on screen, personality with its limits, five voice rules, an opener and a sign-off, three to five signature lines, do and don't. Keep it to one page. A host is defined as much by what they never do as by what they do.
2. **A voice.** Shortlist three from `list_voices` (or design one), record the same 20 second test line in each at the speed the channel will use, and let the owner pick by ear. Measure the chosen voice's words per second from that test and use it for script lengths.
3. **A photo** that meets section 3. Generate three candidates in the channel's setting, pick one, upscale it. This photo is the identity: store it with the persona.
4. **A pilot take**: one short line through the H3 route, checked as in the H3 guide, before the first full episode.

Save the host in the studio so every teammate uses the same person: `studio.py add-host <id> --name "Name" --voice-code <code> --tag "<on-screen tag>" --persona <brief.md>`, then `studio.py add-look` for the photo.

## 6. Disclosure

Every description carries "<Name> is the Atlabs AI host." and the upload has YouTube's altered or synthetic content label switched on. Never present the host as a real employee, and never use a real person's face or voice for a host without their written consent.
