# Diamond Pro Studio: Instagram autopilot

The scheduled task runs **every evening**. Each run follows this file from top to bottom. It learns from how recent posts did, builds new carousels and schedules them. The goal is **two finished carousels a day** for Instagram **@_diamondprostudio**, at **8:30 AM** (the `am` slot) and **2:30 PM** (the `pm` slot) America/New_York, plus a third at **11:30 AM** (the `mid` slot) on **Tuesdays, Thursdays and Saturdays**, and a **promo** post at 11:30 AM (`mid`) every **Sunday** (Gavin, 2026-12-03), scheduled in Zernio and always kept **3 days ahead**. Since 2026-12-01 every post uses the **v3 look** (`tool/v3.py`). Comments get answered by a separate hourly task (see `COMMENTS.md`).

Zernio: Instagram account id `6b0a3c2e3bbd737cc7183d49`, profile id `6b0a3be626074616421afcdb`. Only ever create, edit or delete Zernio posts and comment automations this autopilot created (their ids are in `posts/log.json`). Never use `publish_now`.

Images and kits live in this repo (public): `posts/<date>[-mid|-pm]-<slug>/`. Raw image URLs for Zernio: `https://raw.githubusercontent.com/GavinRM/dps-instagram-media/main/posts/<dir>/NN.jpg`.

Only text Gavin (Inkbox iMessage, number in the task prompt) when something is broken and needs him, in one short line. Never write that number into this repo.

## 0. Setup

1. Attach and clone this repo (`add_repo` GavinRM/dps-instagram-media with push access, then `git clone --depth 1`).
2. `bash tool/setup.sh` from the repo root.
3. Read `posts/log.json` (every post: date, slot, type, Zernio post id, DM automation id) and `posts/post_types.json` (the 31 post types and when each was last used).

## 1. Which slots need a post

1. Get the current time in America/New_York.
2. Target slots: every `am` (8:30 AM) and `pm` (2:30 PM) slot, and every `mid` (11:30 AM) slot on a Tuesday, Thursday, Saturday or Sunday (Sunday's is always the promo, see 3b), in the next 3 days whose time is **more than 90 minutes away**.
3. A slot is **built** if `posts/log.json` has an entry for that date + slot and its `KIT.md` exists. It is **scheduled** if its `zernio_post_id` still shows in Zernio `posts_list` (status `scheduled`).
4. **Schedule check first, every run:** schedule any built but unscheduled slot whose time is more than 15 minutes away (step 6). Check `posts_list` status `failed`: retry one of ours once (`posts_retry`); if it fails again, text Gavin one short line. Never touch posts that aren't ours; just mention them.
5. If nothing is missing, stop and say "Queue full".
6. **Build at most 4 posts per run**, earliest slot first.

## 1b. Learn from recent posts (every run)

1. Zernio `analytics_get_analytics` for the account, last 30 days, sorted by saves, then by reach. Also get follower stats and the comment automations' stats (how many people commented a keyword).
2. Match posts to `posts/log.json` and compare by **type**, slot (am vs pm), CTA style (comment keyword vs save vs share), cover style and caption hook. Use the numbers only, and say when the sample is too small.
3. Rewrite `posts/insights.md` (under about 60 lines): metrics table, Do more of, Do less of, 1–2 experiments, experiment log. Commit and push.

## 2. Trend and calendar scan (once per run)

A few WebSearch calls on what's trending now: colors of the year, design and dev tools people are talking about, new open-source releases, seasonal moments in the next 3 days. Write 3–6 bullets in the run notes (not the repo). Prefer sources from the last 30 days. Skip anything tied to politics or tragedy.

## 3. Pick the post type for each slot

- Use `posts/post_types.json`. Pick the **least recently used type** that fits the slot (`am` leans visual, `pm` leans tools/dev/business, `mid` is whichever the other two slots that day aren't, usually tips, myths, design rules or process; any slot can use any type), the season and `posts/insights.md`.
- Never reuse a type within 10 days. Exception: color and font each appear **at least once a week**.
- Never post the same type twice in one day.
- Append the date to that type's `used` list when you log the post.
- **Remake queue (Gavin, 2026-12-03):** the three pre-v3 carousels must be remade in the v3 look so their content isn't lost: `2026-11-29-frost-fonts` (Frost fonts), `2026-11-30-citrus-colors` (Citrus colors), `2026-12-01-velvet-fonts` (Velvet fonts). Use the next free color or font slot for each, oldest first, before inventing a new color/font theme. Keep the same theme and the same pairings/palette (read the old folder's `spec.json`/`KIT.md` and the log entry), but a new v3 spec, stack cover, cyan brand grade, a fresh human caption and a new photo or the same Unsplash photo (the 8-week repeat rule doesn't apply to remakes). Log it with `"remake_of": "<old slug>"` and remove it from this list when it's scheduled. The 3 manual single images from Nov 28 aren't in the repo; ignore them.
- Add a new slide type to `tool/v3.py` only when a post type truly needs one, at most one per run, reusing the same frame (meta row, footer, backgrounds, fonts).

## 3b. Sunday promo (Gavin, 2026-12-03)

Every Sunday's 11:30 AM `mid` slot is a promo for Diamond Pro Studio (type `promo` in `post_types.json`; exempt from the 10-day rule).
- **Goal for now: the waitlist.** diamondprostudio.com says it isn't taking new builds and bookings reopen soon, so promos say exactly that and never "book now". Check the site with a web fetch each time; if it changes (open for builds, prices published), tell Gavin in the run summary and keep the waitlist message until he updates this section.
- 6 slides: stack cover + 4 `tip` slides on what he offers + `cta` with `verb: "comment"`, `word: "site"`, `sub: "to get on the waitlist"`, `hand: "I'll DM you ↗"`, ink texture background. Only true claims: custom websites for small businesses built from scratch, mobile-first, booking/quote/contact forms, works with businesses anywhere, everything over messages (Gavin doesn't do calls). No prices, timelines, stats, reviews or guarantees. Rotate the angle and photo each week (a shop window, a local storefront, a laptop on a counter) so promos don't repeat.
- Caption: one honest line about bookings reopening and the waitlist, then `Comment "SITE" to get on it.`, credit, 8 small-business hashtags.
- Create the comment automation (step 6.4) with keywords `site`, `sites`, DM: thanks, they're on the waitlist, Gavin will message them first when bookings reopen, and ask what their business does, where they're based and whether they have a site now. Never promise a date or price.

**Facts.** Every tool, repo, site, CSS property or claim must be real and correct today. Check anything you aren't sure of with WebSearch. No made-up statistics, star counts, prices or user numbers; only include a number when a current source says it, and keep it rounded ("40k+ stars"). Prices only if they're on diamondprostudio.com. This cloud sandbox can't open most websites or the GitHub API, so research through WebSearch (and a web-fetch agent for a specific page).

## 4. Photos and backgrounds

- **Unsplash connector only, free photos only** (`plus: "none"`). Search, compare candidates on a contact sheet, pick, then call `mcp__Unsplash__download_asset` with the id (this records the download) and `curl` the returned URL with `&w=2000`. Never repeat a photo used in the last 8 weeks.
- Each post needs **1 main photo** (cover, CTA and darkened crops on the dark slides) and can use **1 extra photo** (for the CTA or a polaroid). Credit every photographer used in the caption.
- No faces as the subject, no logos or brands as the focus.
- Textures (`paper`, `paper-warm`, `kraft`, `ink`, `teal`, `plum`, `navy`, `olive`, `rust`) are generated by `tool/textures.py` and need no credit.

## 5. Build with `tool/v3.py`

Read the docstring at the top of `tool/v3.py` for the spec format and slide types (`cover`, `item`, `color`, `font`, `gradient`, `code`, `tip`, `versus`, `cta`).

1. **Structure:** 10 slides = cover + 8 content slides + CTA. Shorter (6–8) is fine for a `pm` post if the topic is tighter.
2. **Cover (since 2026-12-02, Gavin's pick):** the editorial `"layout": "stack"` cover, not the old centred one. Two blocks: a small lead-in line tucked against one huge lowercase word at the top (optional small tag line under it, right-aligned), and another lead-in + huge word at the bottom, so the headline reads across both ("8 gradients from the **northern** ... **lights**", "8 website **mistakes** ... on small business **sites**"). Keep big words short (one word, two short ones at most) and leave the middle of the photo clear. Check that descenders (g, p, y) don't hit the tag line; drop the tag if they do.
   **Brand colours (Gavin, 2026-12-02):** cyan, white and black only. The tool's brand lock (on by default) grades every photo into the cyan duotone, makes every accent brand cyan and uses only paper / ink / teal textures. Never set another accent colour, and never add pink, orange, gold, green or purple design accents. The only other colours allowed are the content itself (palette chips, gradient swatches).
3. **Content slides:** one idea each, a short name or title, and a body of at most about 25 words written like Gavin talks. Add **1–3 handwritten `note`s** per post (short, opinionated: "my go-to", "do it today", "two. max.").
4. **Backgrounds:** leave the defaults (paper on odd slides, cyan-graded crops of the photo or ink/teal textures on even slides) unless a slide reads badly. Set `"photo_crops": false` when the photo has nothing nice to crop (then dark slides use textures).
5. **CTA (last slide):** alternate between
   - a **comment keyword** (`verb: "comment"`, `word: "tools"`): only when there's something useful to DM (links, code, a list). Then create a Zernio comment automation for that post (step 6.4);
   - **save** (`verb: "save"`, `word: "this"`);
   - **share** (`verb: "send this to"`, `word: "a friend"`, `word_size: 220`).
   Use a different keyword on posts that run on the same day, and on 3-post days use a different CTA style on each post.
6. Run `python3 tool/v3.py spec.json posts/<dir>`. It must print `OK`. Fix any overflow or `unsafe` line (shorter name or word, `name_size`, `big_size`, `note_pos`).
   - **Thumbnail safety (Gavin, 2026-12-02):** the profile grid shows a centred 3:4 crop of the 4:5 cover (about 34 px cut off each side), and the feed puts the "1/10" counter over the top-right corner of every slide. The tool auto-shrinks the cover words to fit, keeps all cover text between x 60 and 1020, leaves the top-right corner empty, and reports anything that breaks this as `unsafe`.
7. **Look at it:** 5×2 contact sheet, Read it. Check readability, that notes don't collide with text, that every slide looks like the same brand, and that the cover reads at thumbnail size. Also make a **grid preview** of the cover (centre 3:4 crop, shrunk to about 360 px wide) and Read it: the big word, script and sub line must be whole and readable there, and the main subject of the photo must not sit behind the text. Fix and rebuild if needed.
8. Copy `spec.json` into the post folder (its photo paths point at the scratchpad; that's fine).

## 6. Caption, kit, schedule

1. **Captions must sound like Gavin wrote them, not AI, and stay short.** Exactly this shape (Gavin, 2026-12-02):
   - **One opening line**, specific and human: what the list is ("Eight free tools I keep open when I'm building a site"), a trend in plain words, or the mood of the photo in a short scene. One sentence, no follow-up sentence explaining the list.
   - **No personal-opinion paragraph** (no "my favorite is...", "if you only try one...").
   - **The call to action, plain and short**, matching the last slide: `Comment "KEYWORD" for <the thing>` (e.g. `Comment "ICONS" for all 8 links.`, `Comment "FONTS" for the full list.`), or `Save this for later.`, or `Send this to a friend who <fits the topic>.`
   - `Photo by <name> on Unsplash` (or `Photos by A and B on Unsplash`), then 8 hashtags that fit the topic.
   - Avoid AI tells: "pulled from", "ready for your next website, brand or UI", "elevate", "unlock", "dive in", "game-changer", "in today's fast-paced world", "whether you're a beginner or a pro", "that's not X, that's Y", rhetorical "Ever wondered...", em dashes, stacked emojis, ✦ or 📷. Zero or one emoji. Read it out loud; cut anything Gavin wouldn't say.
2. Write `posts/<dir>/KIT.md`: title with day and time, Status line, Type line, the caption in a code block, the slides.
3. Commit the images, `spec.json` and `KIT.md`; push to `main` (attribution lines in the commit message). Check that `01.jpg`'s raw URL returns 200. If you **replaced** images at an existing path, check the raw file's md5 matches the local one before scheduling (the CDN can serve the old file for a few minutes).
4. **Schedule in Zernio:**
   1. `validate_post` (platform instagram, accountId above, caption, 10 raw image URLs as image media items). Fix anything it reports.
   2. `posts_create` (platform instagram, `account_id`, `content`, `media_urls` comma-separated in order, `schedule_minutes` = minutes until the slot, never 0).
   3. Then **`posts_update` with `scheduled_for` set to the exact slot in UTC** (8:30 AM ET is 13:30Z, 11:30 AM ET is 16:30Z and 2:30 PM ET is 19:30Z in winter; 12:30Z, 15:30Z and 18:30Z during daylight time). `schedule_minutes` drifts by a few minutes.
   4. `posts_get` to confirm it's scheduled at the right time. If `posts_create` says duplicate content, an old post with the same caption is still queued; only delete it if it's ours.
   5. For a comment-keyword CTA, create the automation with Zernio `call_tool` `comment_automations_create_comment_automation`: `profile_id`, `account_id`, `trigger: "comment"`, `post_id` (the Zernio post id, so it arms when the post goes live), `keywords` (the word plus its plural), `match_mode: "word"`, `typo_tolerance: true`, a `dm_message` in Gavin's voice with the actual links/code/list (plain URLs, numbered), `comment_reply` plus 4 `comment_reply_variations` (short and casual: "Check your DMs!", "Sent 👍"), `public_reply_policy: "after_dm"`, `repeat_policy: {"mode": "once"}`, `link_tracking: false`. Save its id in the log.
5. Append to `posts/log.json`: date, slot, slug, kind/type, look `v3`, photographer(s), unsplash id(s), `zernio_post_id`, `dm_automation_id`, `cta_keyword`, `hook` (first caption line), trend, experiment, mode `auto`. Update `posts/post_types.json`. Commit and push.

## 7. Finish

A 2–4 line summary: posts built and scheduled (date, slot, type, trend or occasion), the main lesson from the analytics, and anything that needs Gavin. If nothing was built, say "Queue full".
