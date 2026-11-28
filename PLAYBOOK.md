# Diamond Pro Studio — weekly Instagram autopilot

Each run of the scheduled task follows this file from top to bottom. The goal is to keep **one ready-to-post carousel kit for each of the next 7 days** for Instagram **@_diamondprostudio**. Gavin posts each one himself at 8:30 AM America/New_York in the Instagram app, so he can add music. Instagram's API, and so Zernio, can't put music on carousels or send Instagram drafts.

**Never schedule or publish anything through Zernio.** Since 2026-11-28 the autopilot only builds kits. Zernio (account id `6b0a3c2e3bbd737cc7183d49`) is used read-only, to make sure nothing is also queued there.

Images and kits live in this repo (public): `https://github.com/GavinRM/dps-instagram-media/blob/main/posts/<date>-<slug>/KIT.md`.

## Morning post text (runs between 6:00 and 8:00 AM ET only; do this first, right after setup)

If today's date has a kit in `posts/log.json`, text Gavin the whole post over iMessage with the Inkbox connector, at the phone number given in the scheduled task's prompt. Never write that number into this repo. Reuse the existing conversation with that number (find it with `inkbox_conversations_list`, channel `imessage`). Send these messages one at a time, in this order:

1. Intro text: "Today's post (<Day M/D>): <Accent> <color combos|font pairings>. The 10 slides are coming next, in order. Save them, then post at 8:30 AM with music. Caption is at the end."
2. The 10 slides, **one image per message, 01 to 10 in order**. For each slide, `inkbox_media_stage` (source_type `url`, purpose `imessage`, url = the slide's raw.githubusercontent.com URL), then `inkbox_imessage_send` with that one media binding. Send each only after the previous send has returned. Staged handles expire after about 30 minutes, so stage just before sending.
3. "Song ideas: <the 3 songs from the log>. Caption (copy everything below):"
4. The caption by itself (from `KIT.md`), so it can be copied in one tap.

Afterwards, read the conversation (`inkbox_conversation_get`) and check that every message shows `delivered`. If Inkbox is unavailable or any send fails, send a push notification with the intro line and the kit link (`https://github.com/GavinRM/dps-instagram-media/blob/main/posts/<date>-<slug>/KIT.md`), and mention the failure in the summary. Don't resend messages that were already delivered.

## 0. Setup (every run starts fresh)

1. Attach and clone this repo (`add_repo` GavinRM/dps-instagram-media with push access, then `git clone --depth 1`).
2. `bash tool/setup.sh` from the repo root.
3. Read `posts/log.json`. It holds the series counters and every post made so far (date, slug, kind, accent, topic, photo id, Zernio post id).

## 1. Work out which days need a post

1. Get the current time in America/New_York.
2. The target days are the next 7 calendar days whose 8:30 AM slot is **more than 90 minutes away**.
3. A day is already covered if `posts/log.json` has an entry for that date and `posts/<date>-<slug>/KIT.md` exists. Also check Zernio `posts_list` (status `scheduled`). If anything is queued there, don't touch it, and mention it in the summary.
4. If no day is missing, stop (after the morning heads-up, if one is due). Say "Queue full" in one line.
5. **Build at most 3 posts per run**, earliest missing day first. Later runs fill the rest.

## 2. Image source (cloud, no Mac needed)

Photos come from the **Unsplash connector** (`mcp__Unsplash__*`). The workspace downloads the files directly from images.unsplash.com, which is allowed in the network settings. Gavin's Mac and the built-in browser are **not needed**. Use the browser capture in step 4.6 only as a fallback, if a direct download ever fails and the `Claude_Browser` tools happen to be available. If neither works, stop and report it in one line.

## 3. Pick the topic for each missing day

Weekly rhythm (by weekday of the target date):

| Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|
| color | font | color | color | font | color | font |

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

1. Caption template (keep it under ~600 characters):
   ```
   <Accent> <color combos|font pairings>, pulled from <one short phrase about the photo> <one fitting emoji>

   <8 palette pairs with hex codes | 8 heading + body pairings>, ready for your next website, brand or UI.

   Save this for your next build ✦ Follow @_diamondprostudio for weekly color + font drops.

   📷 Photo: <photographer> on Unsplash

   <8 relevant hashtags: always #webdesign #uidesign, then #colorpalette #colorcombos or #fontpairing #typography, plus 4 topic tags>
   ```
2. **Song ideas.** Once per run, use WebSearch to find what's trending on Instagram Reels this week. Read one or two current roundup pages (for example dashsocial.com, inmagic.ai or creatordb.app trending-audio lists) through a web-fetch agent. For each kit pick **3 songs** whose mood fits the photo and accent (calm and wintry for ice, bright for citrus, moody for dark fabric). Give each as title, artist and a two-to-three-word mood. Skip holiday songs before December 1 and after December 26. Never download or attach audio. Gavin picks the track in the Instagram app.
3. Write `posts/<date>-<slug>/KIT.md`, copying the layout of an existing kit (for example `posts/2026-11-30-citrus-colors/KIT.md`). It has a title with the posting day, "How to post" steps, the 3 song ideas plus the note that business accounts may not have every song, the caption in a code block, and the 10 slides as `![NN](NN.jpg)`.
4. Commit `01..10.jpg`, `spec.json` and `KIT.md`, and push to `main` (end the commit message with the session's attribution lines). Confirm `curl -s -o /dev/null -w "%{http_code}"` on `01.jpg`'s raw URL returns 200.
5. Never create, schedule or publish posts in Zernio, and never use `publish_now`. Never touch posts you didn't create.
6. Append to `posts/log.json`: date, slug, kind, accent, theme, cover_style, series_num, unsplash id/url, photographer, `"mode": "kit"`, songs, and headings for font posts. Bump the counter and `last_cover_style`. Commit and push the log.

## 7. Finish

End with a short summary: which days got kits (date, topic, accent), which are still missing, and anything that went wrong.
