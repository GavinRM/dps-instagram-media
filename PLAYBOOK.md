# Diamond Pro Studio — weekly Instagram autopilot

Each run of the scheduled task follows this file from top to bottom. The goal is to keep **one carousel scheduled for 8:30 AM America/New_York on each of the next 7 days** on Instagram **@_diamondprostudio** (Zernio account id `6b0a3c2e3bbd737cc7183d49`).

Images are hosted in this repo (public). Zernio pulls them from `https://raw.githubusercontent.com/GavinRM/dps-instagram-media/main/<path>`.

## 0. Setup (every run starts fresh)

1. Attach and clone this repo (`add_repo` GavinRM/dps-instagram-media with push access, then `git clone --depth 1`).
2. `bash tool/setup.sh` from the repo root.
3. Read `posts/log.json`. It holds the series counters and every post made so far (date, slug, kind, accent, topic, photo id, Zernio post id).

## 1. Work out which days need a post

1. Get the current time in America/New_York.
2. The target days are the next 7 calendar days whose 8:30 AM slot is **more than 90 minutes away**.
3. A day is already covered if `posts/log.json` has an entry for that date with a Zernio post id. Cross-check with Zernio `posts_list` (status `scheduled`, limit 50). If Zernio shows a post as failed, treat that day as missing.
4. If no day is missing, stop. Say "Queue full" in one line.
5. **Build at most 3 posts per run**, earliest missing day first. Later runs fill the rest.

## 2. Check the Mac / browser is reachable

Searching works through the Unsplash connector, but the photo file itself can usually only be captured through the **built-in browser** (the `Claude_Browser` tools that run in the Claude desktop app on Gavin's Mac). Load them with ToolSearch (`mcp__remote-devices__Claude_Browser__`).

If those tools are missing or the browser can't be reached, **stop quietly**: end the run with "Mac offline — will retry next run". Don't notify, don't use any other image source, and don't reuse old photos.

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
2. To compare candidates, open a page in the built-in browser and replace `document.body` with a numbered grid of the candidates' `https://images.unsplash.com/photo-<ID>?w=300&h=375&fit=crop` thumbnails. Take one screenshot.
   On the browser search page you can collect candidates with:
   `[...document.querySelectorAll('figure img[srcset]')].filter(i=>i.src.includes('images.unsplash.com/photo-')).slice(0,12).map(i=>i.src.split('?')[0])`.
3. Pick one with a clear subject, strong color, and some calm area at the bottom for the title. Avoid photos with people's faces or logos/brands as the focus.
4. Once picked, call `mcp__Unsplash__download_asset` with its id. This records the download, as Unsplash's guidelines require, and gives the download URL plus the photographer's name for the credit.
5. **Shortcut:** if `curl -sfo /tmp/p.jpg "<download url>"` works from the workspace (images.unsplash.com allowed), use that file as `raw.jpg` and skip step 6. Normally it's blocked, so the capture happens in the built-in browser.
6. Capture at full resolution:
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

## 6. Publish the images and schedule

1. Commit `posts/<date>-<slug>/01..10.jpg` plus the spec, and push to `main` (end the commit message with the session's attribution lines). Wait ~10 s, then confirm `curl -sI` on `01.jpg`'s raw URL returns 200.
2. Caption template (keep it under ~600 characters):
   ```
   <Accent> <color combos|font pairings>, pulled from <one short phrase about the photo> <one fitting emoji>

   <8 palette pairs with hex codes | 8 heading + body pairings>, ready for your next website, brand or UI.

   Save this for your next build ✦ Follow @_diamondprostudio for weekly color + font drops.

   📷 Photo: <photographer> on Unsplash

   <8 relevant hashtags: always #webdesign #uidesign, then #colorpalette #colorcombos or #fontpairing #typography, plus 4 topic tags>
   ```
3. `validate_post` with `platforms=[{platform:"instagram", accountId:"6b0a3c2e3bbd737cc7183d49", customMedia:[]}]` and the 10 image URLs as `media_items`.
4. `posts_create`: `platform="instagram"`, `account_id="6b0a3c2e3bbd737cc7183d49"`, `media_urls` = the 10 raw URLs in order, comma-separated, and `schedule_minutes` = whole minutes from now until 8:30 AM America/New_York on the target date. Compute it with Python `zoneinfo`; don't guess DST.
5. Never use `publish_now`. Never touch posts you didn't create.
6. Append to `posts/log.json`: date, slug, kind, accent, theme, cover_style, series_num, unsplash id/url, photographer, zernio_post_id. Bump the counter. Commit and push the log.

## 7. Finish

End with a short summary: which days were filled (date, topic, accent), which are still missing, and anything that went wrong.
