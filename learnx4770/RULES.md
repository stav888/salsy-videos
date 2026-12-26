# Working rules of the learnx4770 agent

The standing rules behind the procedure in [`skill/SKILL.md`](skill/SKILL.md). Shared rules are in [`../WORKFLOW.md`](../WORKFLOW.md).

## Content
- Niche: SEO, Google and AI for local businesses. Practical, specific, free information. English, with our own character.
- Every video must match the niche; off-niche ones are removed.
- Original content only: our own drawings, wording and voice.
- Exactly 3 videos a day, never more, each at a different time, for the best hours of the US and Canada audience.
- Every fact is verified on the web before use. No promises we cannot keep.

## Cover titles
- For new videos and editable drafts, aim for 3–5 English words and at most two lines. Name the tool and a specific problem or action. Keep the explanation for the video.
- Put the title in the first spoken phrase and set `lines[0].card.cover` to `true`. Check frame 0 at profile-grid size with sound off. The topic must be clear at a glance. See [Batch 02](titles-batch-02.md).
- Leave published and scheduled videos unchanged.

## Rotation from video 16
- **Sync all four engine files** before production, including `audio.py` alongside `content.json`, `anim.html` and `render.js`. Rebuild timing and audio before rendering. Do this even when a saved routine lists only three files.
- Use consecutive numeric IDs. Start with a `ui` card, `cover: true`, 4–5 English words before the first pipe, and at most three short demo rows. Keep the example label. Optional `card.icon` values are `check`, `lens` or `graph` when relevant.
- The number selects the presenter and score. A top-level `style` override changes the presenter, voice and music together. Check the previous post before choosing it. The music dips under speech.
- Use a female voice whenever a woman presents. Mint uses Emma (`en-US-EmmaNeural`). Midnight, Apricot and Classic keep Andrew (`en-US-AndrewNeural`). Assign a voice explicitly when adding a presenter. If synthesis fails, retry with the same voice.
- After changing the presenter, rerun `python audio.py <id>` to rebuild the mix, captions and mouth timing. Check `style` and `voice` in `build/<id>/timing.json` and listen to the opening of the final MP4 with the presenter on screen. Cover previews have no narration.

| IDs | Style | Presenter and cover | Music |
|---|---|---|---|
| 16, 19, … | mint | High bun, green highlight | Wood percussion, 108 BPM |
| 17, 20, … | midnight | Blue cap, left side, dark background | Soft keys, 82 BPM |
| 18, 21, … | apricot | Original host, violet banner | Plucked notes, 122 BPM |

- Headline starts at 62 px on a 540 px canvas (previously 46). The fit check stops below 52 px. Shorten the title if it fails. Check the centre 3:4 crop and the full 9:16 frame.
- [Scripts 16–18](titles-batch-02.md#videos-16-to-18) were approved on 2026-12-25. See the [production log](batch-02.json). Check live Studio and the latest repo before producing or claiming a slot. Never duplicate a topic or a time another operator has taken.

## Cover frame (HOOK)
- Pick the cover frame by the **HOOK**, not by a fixed second. The reference look is the 3 Batch 02 covers (`13-missing`, `14-hours`, `15-photos`): the full short title, the character with eyes open and the demo screen together read instantly with sound off.
- Extract a 6-8 frame contact sheet across the opening hook (frame 0, 0.333 s, and the strongest hook beats), view it at profile-grid 3:4 size, and choose the frame that stops the scroll best while keeping the whole headline, character and demo screen inside the centre 3:4 crop (y 240-1680 on 1080x1920), with readable text, the example label visible and no production labels.
- Frame 0 and 0.333 s are candidates only, never a fixed rule. If a later hook frame has a stronger, clearer cover, choose it and upload that frame as a 1080x1920 PNG in `Edit cover` before scheduling.
- Log the chosen second and why that hook frame won in `batch-02.json` and in the report.

## Per video
1. Research the hashtags for the topic (measure the audience of each tag).
2. Make the voiceover clear and matching the on-screen words.
3. Check script, audio, subtitles and timing before scheduling.
4. After each batch, use the results to improve the next one.

## Learning from results
- Always learn from the channel data (hashtags, views per day, retention, hooks, topics, posting times) and apply it to new videos.
- Always look for more tags that could help, free ways only: TikTok search suggestions and Creator Search Insights, related tags on tag pages, tags used by top niche videos, and our own results.
- Test 1-2 new tags per new video as the 5th tag, mark them in the README tag table, and keep or drop them after the 24 h check.
- Tag colours: 🟦 excellent and consistent (2+ posts, median at least 25% above the channel median, no post below the channel median), 🟩 good, 🟥 weak, ⬜ in between or no data. Keep 🟦 tags in rotation.
- Do not change all tags at once: keep the proven tags as the core, add 1-2 test tags per video, and keep looking until there is a good set of tags known to bring views.
- Every 24 h, refresh the views chart and hashtag tables in [`README.md`](README.md) and the tag lists below (see [`ROUTINE.md`](ROUTINE.md)).

- Tags that bring no results (light red twice, or median below the floor over 2+ posts) are removed from the tags of future videos. Posted and scheduled videos stay unchanged.

### Tag lists
Updated 2026-12-26 (9 posts at least 24 h old, channel median = 97 views, floor = 97 views).
- **Proven tags (🟦, keep in rotation):** #aiseo (median 131, 2 posts, no post below the floor).
- **Good tags (🟩, keep as core):** #seotips (median 128, 7 posts), #chatgpt (median 128, 1 post), #googlemybusiness (median 134, 1 post).
- **Tags in between (⬜, keep using, watch):** #marketingtips (median 115.5, 6 posts), #websitetips (median 115.5, 6 posts), #googlebusinessprofile (median 102, 2 posts), #smallbusinessowner (median 97, 3 posts), #localbusiness (median 89, 1 post).
- **Tags to drop (🟥 twice, or median below the floor over 2+ posts):** #smallbusinesstips (median 2, 5 posts, below floor), #googlemaps (median 0, 2 posts, below floor). Single-post red tags to watch (need more data, do not drop on one post alone): #searchconsole, #googlereviews, #localseo.
- **New tags to watch (<24 h):** #keywordresearch, #googlesearchconsole, #servicebusiness (first seen 25-26 Dec posts).

## Notes from the 2026-12-26 check
- What worked: #aiseo turned 🟦 (128 and 134 views across 2 posts, no low post). #seotips is the steady core (median 128 over 7 posts). The 24 Dec posts kept climbing: 145, 204, 89 views; 25 Dec posts are at 134, 114, 114.
- What did not: #smallbusinesstips stayed weak (median 2 over 5 posts) and #googlemaps at 0 over 2 posts; both stay out of future videos. #searchconsole (2), #googlereviews (0) and #localseo (0) are single-post red, still on watch.
- Analytics lag: the Overview chart goes up to 24 Dec (565 views that day), while the Posts list already shows 25-26 Dec posts, so the chart and the post table cover slightly different windows.

## Tables
- Every dated table in the repo is sorted newest first, never oldest first. Charts keep time left to right.
- In Day date cells (for example `12‑24`), use a non-breaking hyphen U+2011 so GitHub does not wrap the date onto two lines.

## Account and safety
- Nothing is posted, published or changed on the account without the owner's approval.
- The owner chooses the display name.
- The agent works in its own browser profile. Passwords are typed into the browser or the OpenBot Vault, never into chat or this repo.
- A missing sign-in is completed by the owner in the browser.
- The channel bio stays in the same niche.

## Decisions
- Important questions are checked by a council of several AI models; no paid tools without approval.

## TikTok Studio notes
- A scheduled video cannot be edited, only deleted. Changing its tags or cover means delete and re-upload.
- A published video allows editing caption and cover once a day during the first 7 days.
- Custom cover: Edit cover, upload an image. To replace one, hover the uploaded cover image, delete it, then upload again.
- The profile grid crops covers to 3:4 (on 1080x1920, y 240 to 1680 is visible).
- TikTok shows no view count per hashtag: search the tag and take the median views of the top 10 results.
- A deleted video can be restored for 30 days.
- A username can be changed once in 30 days.

## Repo
- Pull before any work; commit and push every change to code, scripts or procedures in the same run.
- If something is outdated or conflicting, ask the owner or the other collaborator.
