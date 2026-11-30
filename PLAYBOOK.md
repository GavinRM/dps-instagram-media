# Diamond Pro Studio — Instagram autopilot

The scheduled task runs **every Sunday and Wednesday evening** and follows this file from top to bottom. Each run first learns from how recent posts did, then builds new carousels and schedules them. The goal is to keep **one finished carousel for each of the next 7 days** for Instagram **@_diamondprostudio**, each **scheduled in Zernio for 8:30 AM America/New_York**. Since 2026-11-28 posting is fully automatic: nothing is texted to Gavin and he doesn't post by hand. Instagram's API can't add music to carousels, so carousels go out without music.

Zernio account id: `6b0a3c2e3bbd737cc7183d49` (Instagram). Only ever create, edit or delete Zernio posts that this autopilot created (their ids are in `posts/log.json`). Never use `publish_now`; always schedule.

Images and kits live in this repo (public): `https://github.com/GavinRM/dps-instagram-media/blob/main/posts/<date>-<slug>/KIT.md`. Raw image URLs (for Zernio): `https://raw.githubusercontent.com/GavinRM/dps-instagram-media/main/posts/<date>-<slug>/NN.jpg`.

Only text Gavin (Inkbox, number in the task prompt) when something is broken and needs him, for example a post failed in Zernio or the Instagram account disconnected. Never write that number into this repo.

## 0. Setup (every run starts fresh)

1. Attach and clone this repo (`add_repo` GavinRM/dps-instagram-media with push access, then `git clone --depth 1`).
2. `bash tool/setup.sh` from the repo root.
3. Read `posts/log.json`. It holds the series counters and every post made so far (date, slug, kind, accent, topic, photo id, Zernio post id).

## 1. Work out which days need a post

1. Get the current time in America/New_York.
2. The target days are the next 7 calendar days whose 8:30 AM slot is **more than 90 minutes away**. (Runs are only on Sundays and Wednesdays, so every run must leave the whole next 7 days built and scheduled.)
3. A day is **built** if `posts/log.json` has an entry for that date and `posts/<date>-<slug>/KIT.md` exists. It is **scheduled** if that entry has a `zernio_post_id` that Zernio `posts_list` (status `scheduled`) still shows.
4. **Schedule check first (every run):** for every built day in the next 7 days whose 8:30 AM slot is more than 15 minutes away and that isn't scheduled, schedule it now (step 6.5). Also check Zernio `posts_list` with status `failed`: if one of our posts failed, retry it once (`posts_retry`); if it fails again, text Gavin one short line and mention it in the summary. Posts queued in Zernio that aren't ours: never touch them, just mention them.
5. If no day is missing a build, stop. Say "Queue full" in one line.
6. **Build at most 5 posts per run**, earliest missing day first. If more than 5 are missing, build the earliest 5 and say so in the summary.

## 1b. Learn from recent posts (every run, before picking topics)

1. Get analytics from Zernio for account `6b0a3c2e3bbd737cc7183d49` (`analytics_get_analytics`, source `all`) for the last 30 days, sorted by saves and then by reach; also follower stats if available. If the data is stale, wait briefly and try once more. If there are no posts with metrics yet, skip to step 2 of this file's "Pick the topic" section and keep the existing `posts/insights.md` (if any).
2. Match each Instagram post to its entry in `posts/log.json` (date, kind, theme, accent, specific colors/fonts, cover style, trend, caption hook).
3. Work out what's doing well: top 3 and bottom 3 posts by saves, saves per reach and reach; which kinds (color vs font), themes, accents, cover styles, trends used and hook styles did best; and the week-over-week change in followers, reach and saves. Base conclusions only on the numbers, and say when the sample is too small to tell.
4. Rewrite `posts/insights.md` (under about 60 lines): date range, a short metrics table, "Do more of", "Do less of", "Experiments to try" (1 or 2 small tests, e.g. a different hook style, so the autopilot keeps learning), and a log of what each past experiment showed. Never write phone numbers or private details into this public repo. Commit and push it.

## 2. Image source (cloud, no Mac needed)

Photos come from the **Unsplash connector** (`mcp__Unsplash__*`). The workspace downloads the files directly from images.unsplash.com, which is allowed in the network settings. Gavin's Mac and the built-in browser are **not needed**. Use the browser capture in step 4.6 only as a fallback, if a direct download ever fails and the `Claude_Browser` tools happen to be available. If neither works, stop and report it in one line.

## 3. Pick the topic for each missing day

**Trend scan (once per run, before picking topics).** Spend a few WebSearch calls on what's trending in design right now and write 3 to 6 short bullets into the run's notes (not the repo). Look for: the current and newly announced colors of the year (Pantone and others), color and font trends designers are posting about this month, newly popular Google Fonts, seasonal moments in the next 7 days (holidays, events, seasons changing), and what kinds of design carousels are getting saved on Instagram. Prefer sources from the last 30 days.

**Performance insights.** Read `posts/insights.md` (written in step 1b). Favor its "Do more of" list and suggestions and avoid its "Do less of" list.

Put at most one experiment from "Experiments to try" into each run's batch and record it in the log entry as `experiment`, so the next run can see how it did. Use both to choose each day's theme, accent word, colors or fonts, and the caption's hook line. Trends and insights steer **what** the post is about; they never change the slide layouts, cover styles or brand look, and never override the rules below (weekly rhythm, no repeats, free photos only). When a trend is used, say so briefly in the caption's first line when it fits naturally (for example "Pantone's color of the year, as 8 palettes"). Skip trends that are tied to a brand you'd have to show, to politics or to tragedy.

Weekly rhythm (by weekday of the target date):

| Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|
| color | font | color | color | font | color | font |

**Mix it up: color and font aren't the only post types.** The table above is the default. Up to **2 days a week** (3 in holiday weeks) can swap in a different kind of post when trends, the calendar or `posts/insights.md` point to it. Never post the same special kind two days in a row, and keep at least one color and one font post every week. Good kinds for a web design studio:
- **Seasonal and holiday:** palettes and font pairings for a moment (Christmas, Hanukkah, New Year, Valentine's Day, spring, summer, back-to-school, Halloween, Black Friday and so on). Built with the normal color/font kinds, with a seasonal photo and accent and hashtags. Post them in the run-up, not after. Keep them inclusive and brand-safe.
- **Color of the year:** when Pantone or others announce one, turn it into palettes built around it.
- **Gradients:** 8 gradient pairs sampled from a photo, with hex stops.
- **UI details:** button styles, card styles, nav bars or hero layouts, shown as 8 small mockups with a one-line tip each.
- **Web design tips:** "8 things that make a site feel premium", hero section do's and don'ts, website launch checklist, small-business site mistakes, speed and SEO basics, accessibility contrast tips.
- **Studio posts (at most 1 a week):** a soft "need a website? DM us" carousel or a "what goes into a $499 site" breakdown. Never pushy, and prices only if they're already shown on diamondprostudio.com (check the site first).

Use `kind` values like `color`, `font`, `gradient`, `ui`, `tips`, `studio` in the log, and set `occasion` for seasonal posts. Seasonal posts keep `kind` `color` or `font`.

**Building a new kind.** Color and font (and so seasonal) work with `tool/make_post.py` as it is. The first time a new kind is needed, add it to the tool: a `<kind>_slide` function in `tool/gen_v2.py`, built from the existing `header`, `footer`, `dark` and `photo` helpers, and a branch in `make_post.py` that reuses the same covers (`styleA` / `styleB`, with new top/bottom words such as "Web" / "Tips"), the same outro, the same brand fonts (Inter, Instrument Serif, Geist Mono) and the 1080×1350 size. Add the spec format to the docstring. Content slides: one idea each, a short headline and at most about 25 words. Facts in tips must be correct and current; no made-up statistics. Check the contact sheet against an existing color post: it must look like the same brand. If a new kind isn't ready and clean within the run, build a normal color or font post for that day and try again next run. Commit tool changes with a clear message. Add at most one new kind per run.

**Captions for other kinds** follow the same human-voice rules in step 6.1: a specific opening, one real opinion, a short call to action, the photo credit (if there's a photo) and 8 hashtags that fit the kind.

- **Cover style** alternates A/B, continuing from the last post in the log. A uses a tilted serif accent word; B uses the serif-italic second word plus a sticker.
- **Photo themes rotate.** Never repeat a theme or an Unsplash photo used in the last 8 weeks (check the log). Theme pool: architecture/facades, desert, ocean/beach aerials, forest, mountains/lakes, flowers, neon city night, food/fruit/citrus, interiors, fashion/fabric texture, cars/retro, abstract gradients/glass, snow/ice, autumn, tropical, street markets, sky/clouds, minimal concrete. Pick themes that suit the season.
- **The accent word** is one evocative word that matches the photo's mood: Soft, Dusk, Coastal, Electric, Citrus, Frost, Retro, Bold, Calm, Velvet, Sunset, Tropic, Moody and so on. It must not repeat any accent in the log.

## 4. Find and capture the photo

1. **Search with the Unsplash connector first.** Use `mcp__Unsplash__search_photos` with a short query, `orientation: "portrait"` and `plus: "none"` (free photos only, never Unsplash+). If the connector errors (for example an unconfirmed email, or it isn't connected), fall back to the browser search: `https://unsplash.com/s/photos/<query>?license=free&orientation=portrait`.
2. To compare candidates, download each one's `urls.small` (400 px) with curl, make a numbered contact sheet with PIL, and Read it.
   On the browser search page you can collect candidates with:
   `[...document.querySelectorAll('figure img[srcset]')].filter(i=>i.src.includes('images.unsplash.com/photo-')).slice(0,12).map(i=>i.src.split('?')[0])`.
3. Pick one with a clear subject, strong color, and some calm area at the bottom for the title. Avoid photos with people's faces or logos/brands as the focus.
4. Once picked, call `mcp__Unsplash__download_asset` with its id. This records the download, as Unsplash's guidelines require, and gives the download URL plus the photographer's name for the credit.
5. **Download it directly** (the normal path): `curl -sfo raw_full.jpg "<download url>&w=2400"` and check that it's a real JPEG of at least 1600 px wide. Use it as `raw.jpg`; prep_photo.py crops it to 4:5. To check the photo visually, Read a downscaled copy.
6. *(Fallback only, if step 5 fails)* Capture at full resolution in the built-in browser:
   1. Navigate to `https://images.unsplash.com/photo-<ID>?w=1600&h=2000&fit=crop&q=90`.
   2. Take a `scale: 0.1` screenshot only to read the **coordinate frame** size (sw × sh, e.g. 800×1440).
   3. Run this JS (fill in sw, sh). It replaces Chrome's image viewer with its own element, so pane resizes don't reset it:
      ```js
      document.documentElement.style.overflow='hidden';document.body.innerHTML='';document.body.style.cssText='margin:0;background:#000;overflow:hidden';
      const im=new Image();im.src=location.href;document.body.appendChild(im);await im.decode();
      const sw=SW,sh=SH,k=sw/innerWidth,W=1600/k,H=2000/k;im.style.cssText=`position:fixed;left:0;top:0;width:${W}px;height:${H}px;max-width:none`;
      const cols=Math.ceil(1600/sw),rows=Math.ceil(2000/sh);window.TL=[];
      for(let r=0;r<rows;r++)for(let c=0;c<cols;c++)TL.push([cols>1?Math.round(c*(1600-sw)/(cols-1)):0,rows>1?Math.round(r*(2000-sh)/(rows-1)):0]);
      window.go=async i=>{im.style.left=-TL[i][0]/k+'px';im.style.top=-TL[i][1]/k+'px';await new Promise(r=>setTimeout(r,500));return [innerWidth,TL[i]]};
      JSON.stringify(TL)
      ```
   4. For each tile, run `await go(i)` and then take a **full-scale** screenshot. Batch these steps with `browser_batch`.
   5. Each screenshot result prints `Image source: /tmp/.../xxx.jpg`. Check that every tile is sw×sh. If the frame size changed mid-way (the pane was resized), redo all tiles.
   6. Stitch the tiles: `python3 tool/stitch.py raw.jpg '<TL json>' tile0.jpg tile1.jpg ...`.
   7. Look at the stitched image (Read it, downscaled) to confirm there are no seams or duplicate tiles.
7. Prepare the photo: `python3 tool/prep_photo.py raw.jpg photo.jpg`. Add `--strong` if the bottom 40% of the photo is light or busy.
8. Save the photo for the log: Unsplash photo ID, photographer name (shown on the photo page), and the photo URL.

## 5. Build the carousel

**Gradient posts** (`kind: "gradient"`, added 2026-11-30): 8 pairs of `[["From name", "#HEX"], ["To name", "#HEX"]]` sampled from the photo, optional `angle` (default 160). Each slide shows the gradient, both stops and the CSS line. Pick stops that blend nicely (no muddy gray midpoints).

**Color posts:**
1. Run `python3 tool/palette.py raw.jpg` for dominant colors and contrast hints.
2. Choose **8 pairs**, each a Primary + Accent (light + dark). Rules:
   - Contrast **≥ 3:1**; check the pairs the tool prints.
   - Colors genuinely sampled from the photo. You may nudge brightness or saturation slightly so they look like the photo does on screen.
   - Short evocative names (Blush, Dune Glow, Sea Glass, Ivy Night) with uppercase hex.
   - Reuse a few anchor colors across pairs, as earlier sets did.
3. Set `accent_color` to a light, saturated color from the photo. It must read on the dark bottom scrim.

**Font posts:**
1. Choose **8 heading + body pairs** that fit the accent mood, using Google Fonts that exist on fontsource (`@fontsource/<slug>`).
2. Don't reuse a heading font from the last 4 font posts (check the log).
3. Avoid ultra-wide display fonts (Unbounded, Krona One, Syncopate, Orbitron, Monoton); they overflow the slide.
4. For each pair give `[heading, weight, italic, body]`, e.g. `["Fraunces", 700, false, "Inter"]`.
5. Pick `light` (pale tint) and `dark` (very dark shade) panel colors from the photo.

**Then:**
1. Write the spec JSON as described in `tool/make_post.py`. `series_num` = next counter from the log, zero-padded to 2 digits.
2. Run `python3 tool/make_post.py spec.json posts/<YYYY-MM-DD>-<slug>`.
3. It must print `OK: ...`. If it reports overflow or a missing font, change the spec (shorter name, different font) and rebuild.
4. **Look at the result.** Make a 5×2 contact sheet and Read it. Check readability: is the cover title legible, and does the accent word stand out? Fix and rebuild if not.

## 6. Write the kit and publish it

1. **Captions must sound like Gavin wrote them, not like AI** (his feedback, 2026-11-30: the old template read as "way too AI generated"). Write each one fresh, under ~600 characters, like a designer talking to other designers:
   - Open with something specific and human: a trend in plain words ("Benjamin Moore, Sherwin-Williams and Behr all picked greens for 2027"), the mood of the photo in a short scene ("Lamp on, curtains drawn, coffee going"), or what it's for ("Holiday cards, gift guides, a December sale banner").
   - Give one real opinion: name a favorite pair and say where you'd use it (a cafe site, a hero section, big headlines only).
   - Then a short, plain call to action ("Save it for later", "Which one would you use?"). Vary it; don't repeat the same line every day.
   - Credit as `Photo by <photographer> on Unsplash`, then 8 hashtags (always #webdesign #uidesign, then #colorpalette #colorcombos or #fontpairing #typography, plus 4 topic tags).
   - Avoid the AI tells: "pulled from", "ready for your next website, brand or UI", "elevate", "vibes", "drop", stacked emojis, ✦ or 📷 symbols, em dashes, and the same sentence shape every day. Zero or one emoji. Facts must be true (e.g. "all free on Google Fonts" only if they are).
2. *(Retired: song ideas aren't needed now that carousels post automatically without music. Skip this.)* Old step: once per run, use WebSearch to find what's trending on Instagram Reels this week. Read one or two current roundup pages (for example dashsocial.com, inmagic.ai or creatordb.app trending-audio lists) through a web-fetch agent. For each kit pick **3 songs** whose mood fits the photo and accent (calm and wintry for ice, bright for citrus, moody for dark fabric). Give each as title, artist and a two-to-three-word mood. Skip holiday songs before December 1 and after December 26. Never download or attach audio. Gavin picks the track in the Instagram app.
3. Write `posts/<date>-<slug>/KIT.md`, copying the layout of an existing kit (for example `posts/2026-11-30-citrus-colors/KIT.md`). It has a title with the posting day, a "Status" line ("Scheduled automatically in Zernio for 8:30 AM ET"), one line on which trend or insight shaped it (if any), the caption in a code block, and the 10 slides as `![NN](NN.jpg)`. No "How to post" steps and no song ideas.
4. Commit `01..10.jpg`, `spec.json` and `KIT.md`, and push to `main` (end the commit message with the session's attribution lines). Confirm `curl -s -o /dev/null -w "%{http_code}"` on `01.jpg`'s raw URL returns 200.
5. **Schedule it in Zernio.** First run `validate_post` (platform `instagram`, accountId above, the caption, and the 10 raw image URLs `01..10.jpg` in order as image media items) and fix anything it reports. Then `posts_create` with platform `instagram`, `account_id` above, `content` = the caption, `media_urls` = the 10 raw URLs comma-separated in order, and `schedule_minutes` = whole minutes from now until 8:30 AM America/New_York on the post's date (work it out from the current time; never 0 and never `publish_now`). Then `posts_get` the new post and check it shows status scheduled, 10 images and the right time. Save its id as `zernio_post_id`. Never touch posts you didn't create.
6. Append to `posts/log.json`: date, slug, kind, accent, theme, cover_style, series_num, unsplash id/url, photographer, `"mode": "auto"`, `zernio_post_id`, `trend` (a few words, or null), `experiment` (or null), `hook` (the caption's first line), and headings for font posts. Bump the counter and `last_cover_style`. Commit and push the log.

## 7. Finish

End with a short summary: which days were built and scheduled (date, topic, accent, trend used), which are still missing, and anything that went wrong.
