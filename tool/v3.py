"""Diamond Pro Studio carousel generator, v3 ("editorial + texture" look, Dec 2026).

Every slide has its own background (a photo, a crop of the post's photo, or a procedural texture),
big editorial type (heavy Inter + Instrument Serif italic), a meta row on top
(month · @_diamondprostudio · topic) and the brand footer. Size 1080x1350.

Usage:  python3 tool/v3.py spec.json OUT_DIR       -> OUT_DIR/01.jpg ... NN.jpg, prints OK or problems

spec.json:
{
  "topic": "Free Tools",              # right side of the meta row
  "month": "Dec 2026",                # left side of the meta row
  "accent": "#49E3F2",                # serif accent colour on dark slides (default brand cyan)
  "accent_light": "#0E6F7A",          # accent on light (paper) slides
  "photo": "/abs/raw.jpg",            # optional: the post's main photo (cover, polaroids, crops)
  "slides": [ {slide}, ... ]          # 5-10 slides, first is usually a cover, last a cta
}
Every slide may set "bg": {"photo": "/abs/x.jpg", "dim": 0.55} | {"crop": [cx, cy, zoom], "dim": 0.45, "blur": 0}
                                    | {"tex": "paper|paper-warm|kraft|ink|teal|plum|olive|rust|navy"}
(default: covers/cta use the photo, content slides alternate paper and a dark texture), and "note": handwritten text.

Slide types:
  cover    {"script": "free", "big": "TOOLS", "sub": "8 I actually use on client sites"}
  item     {"n": "01", "name": "Squoosh", "tags": ["Free", "Open source"], "body": "...", "url": "squoosh.app", "polaroid": true}
  color    {"n": "01", "a": ["Mist", "#C9CFC2"], "b": ["Deep Pine", "#121B11"]}      (contrast ratio is computed)
  font     {"n": "01", "heading": ["Cinzel", 700, false], "body": "Raleway", "use": "holiday cards, menus"}
  gradient {"n": "01", "a": ["Aurora Green", "#B3D589"], "b": ["Polar Night", "#16193F"], "angle": 160}
  code     {"n": "01", "title": "Balance your headings", "body": "...", "code": "h1 { text-wrap: balance; }"}
  tip      {"n": "01", "title": "...", "body": "..."}                                  (also myth/fact, mistakes, checklist items)
  versus   {"a": ["Figma", "Paid"], "b": ["Penpot", "Free + open source"], "body": "..."}
  cta      {"verb": "comment", "word": "tools", "sub": "and I'll DM you all 8 links"}   or {"verb": "save", "word": "this", ...}
"""
import json, os, re, sys, asyncio, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_post import ensure_fonts, font_css, css_family
import textures

CY = '#49E3F2'
DIA = f'<svg width="20" height="30" viewBox="0 0 16 24"><path d="M8 1 15 12 8 23 1 12Z" fill="{CY}"/></svg>'
CACHE = os.path.join(HERE, 'node', '_tex')
CSS = '''
*{box-sizing:border-box;margin:0}
.s{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:Inter,sans-serif}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.top{position:absolute;top:46px;left:72px;right:72px;display:flex;justify-content:space-between;align-items:center;font-weight:600;font-size:21px;letter-spacing:.01em}
.foot{position:absolute;bottom:44px;left:72px;right:72px;display:flex;justify-content:space-between;align-items:center;font-family:'Geist Mono',monospace;font-size:17px;letter-spacing:.1em;text-transform:uppercase;opacity:.85}
.ser{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400}
.hand{font-family:Caveat,cursive;font-weight:600}
.mono{font-family:'Geist Mono',monospace}
.pill{display:inline-block;padding:10px 18px;border-radius:999px;border:2px solid currentColor;font-family:'Geist Mono',monospace;font-size:19px;letter-spacing:.06em;text-transform:uppercase;margin:0 12px 12px 0}
.body{font-size:40px;line-height:1.32;font-weight:500}
.num{font-size:170px;line-height:1}
'''
LIGHT_TEX = {'paper', 'paper-warm', 'kraft'}
DARK_ROT = ['ink', 'teal']
# Brand lock (Gavin, 2026-12-02): everything is cyan, white and black. Photos get a cyan duotone grade,
# accents are brand cyan, and off-brand textures are mapped to on-brand ones. Spec "brand_lock": false turns it off.
BRAND_ACC, BRAND_ACC_L = CY, '#0E6F7A'
BRAND_GRADE = {"dark": "#02141A", "mid": "#0E6F7A", "light": "#9FF4FB", "mix": 0.9}
TEX_MAP = {'paper-warm': 'paper', 'kraft': 'paper', 'plum': 'ink', 'olive': 'ink', 'rust': 'ink', 'navy': 'teal'}


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def contrast(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True)
    return (x + .05) / (y + .05)


def esc(t):
    return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Deck:
    def __init__(self, spec, out):
        self.s, self.out = spec, out
        self.lock = spec.get('brand_lock', True)
        self.acc = BRAND_ACC if self.lock else spec.get('accent', CY)
        self.acc_l = BRAND_ACC_L if self.lock else spec.get('accent_light', '#0E6F7A')
        self.gr = spec.get('grade', BRAND_GRADE if self.lock else None)
        self.photo = spec.get('photo')
        self.fonts = {'Inter', 'Geist Mono', 'Instrument Serif', 'Caveat'}
        os.makedirs(CACHE, exist_ok=True)

    # ---------- backgrounds ----------
    def tex(self, name, seed):
        p = f'{CACHE}/{name}-{seed}.jpg'
        if not os.path.exists(p):
            textures.make(name, p, seed)
        return p

    def crop(self, src, cx, cy, zoom, blur, i):
        from PIL import Image, ImageFilter, ImageOps
        key = hashlib.md5(f'{src}{cx}{cy}{zoom}{blur}'.encode()).hexdigest()[:10]
        p = f'{self.out}/_bg{i:02d}_{key}.jpg'
        im = Image.open(src).convert('RGB')
        w, h = im.size
        cw, ch = min(w, h * 0.8) / zoom, min(w, h * 0.8) / zoom / 0.8
        x0 = max(0, min(w - cw, cx * w - cw / 2)); y0 = max(0, min(h - ch, cy * h - ch / 2))
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((1080, 1350), Image.LANCZOS)
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        im.save(p, quality=90)
        return p

    def grade(self, src, g, i):
        """Brand colour grade: duotone the photo from a dark ink to a light cyan, mixed back over the original.
        spec "grade": {"dark": "#03161B", "light": "#8BF1F9", "mix": 0.8}"""
        from PIL import Image, ImageOps
        key = hashlib.md5(f'{src}{json.dumps(g, sort_keys=True)}'.encode()).hexdigest()[:10]
        p = f'{self.out}/_bg{i:02d}_g{key}.jpg'
        if os.path.exists(p):
            return p
        im = Image.open(src).convert('RGB')
        if max(im.size) > 2200:
            im.thumbnail((2200, 2200))
        gray = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
        duo = ImageOps.colorize(gray, black=g.get('dark', '#03161B'), white=g.get('light', '#8BF1F9'), mid=g.get('mid'))
        Image.blend(im, duo, g.get('mix', 0.8)).save(p, quality=92)
        return p

    def bg(self, sl, i, default):
        b = sl.get('bg') or default
        if 'tex' in b:
            if self.lock:
                b = dict(b, tex=TEX_MAP.get(b['tex'], b['tex']))
            dark = b['tex'] not in LIGHT_TEX
            return f'<img class="bg" src="file://{self.tex(b["tex"], b.get("seed", i))}">', dark
        src = b.get('photo') or self.photo
        if 'crop' in b:
            cx, cy, z = b['crop']
            src = self.crop(src, cx, cy, z, b.get('blur', 0), i)
        if self.gr:
            src = self.grade(src, self.gr, i)
        dim = b.get('dim', 0.5)
        return (f'<img class="bg" src="file://{src}" style="filter:brightness({1 - dim:.2f}) saturate(.92)">'
                f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 25%,rgba(0,0,0,.55) 90%)"></div>'), True

    def grain(self, dark):
        g = self.tex('ink', 99)  # reuse noise from a dark texture as a subtle overlay
        return f'<img class="bg" src="file://{g}" style="mix-blend-mode:overlay;opacity:{.30 if dark else .10}">'

    def frame(self, inner, sl, i, n, default):
        bgh, dark = self.bg(sl, i, default)
        fg = '#F2F0EA' if dark else '#15140F'
        acc = self.acc if dark else self.acc_l
        right = sl.get('foot_right') or ('Swipe →' if i == 0 else 'diamondprostudio.com' if i == n - 1 else 'Save for later')
        note = ''
        if sl.get('note'):
            pos = sl.get('note_pos') or ('left:90px;bottom:150px' if sl['type'] in ('color', 'gradient') else 'right:80px;top:250px')
            note = f'<div class="hand" style="position:absolute;{pos};font-size:68px;transform:rotate(-6deg);color:{acc}">{esc(sl["note"])}</div>'
        # top-right corner stays empty: Instagram's "1/10" counter covers it in the feed
        top = '' if sl.get('layout') == 'stack' else f'<div class="top" style="color:{fg}"><span>{esc(self.s.get("month", ""))} &nbsp;·&nbsp; {esc(self.s["topic"])}</span></div>'
        foot = (f'<div class="foot" style="color:{fg}"><span style="display:flex;gap:12px;align-items:center">{DIA}Diamond Pro Studio</span>'
                f'<span>{esc(right)}</span></div>')
        return f'<div class="s" style="color:{fg}">{bgh}{self.grain(dark)}{top}{inner(fg, acc, dark)}{note}{foot}</div>'

    # ---------- slide types ----------
    def cover(self, sl):
        if sl.get('layout') == 'stack':
            return self.cover_stack(sl)
        size = sl.get('big_size') or max(120, min(320, int(960 / (0.7 * max(3, len(sl['big']))))))
        def f(fg, acc, dark):
            return f'''<div style="position:absolute;top:{sl.get('top', 300)}px;left:40px;right:40px;text-align:center">
 <div class="ser"><span class="fit" data-max="860" style="display:inline-block;white-space:nowrap;font-size:{sl.get('script_size', 210)}px;line-height:.8;color:{acc};text-shadow:0 6px 40px rgba(0,0,0,.5)">{esc(sl['script'])}</span></div>
 <div><span class="fit" data-max="860" style="display:inline-block;white-space:nowrap;font-weight:900;font-size:{size}px;line-height:.84;letter-spacing:-.07em;padding-right:.07em;text-shadow:0 10px 60px rgba(0,0,0,.5)">{esc(sl['big'])}</span></div>
 <div style="margin-top:38px;font-size:38px;font-weight:500;opacity:.95">{esc(sl.get('sub', ''))}</div></div>'''
        return f

    def cover_stack(self, sl):
        """Editorial cover: small lines tucked around one huge word, at the top and again at the bottom.
        "blocks": [{"kicker": "8 free", "big": "icons", "tag": "I use on client sites"},
                   {"kicker": "the ones I use on", "big": "every site"}]   (1 or 2 blocks; tag/kicker optional)"""
        def blk(b, pos, kalign, talign, col):
            k = (f'<div style="font-size:{b.get("kicker_size", 60)}px;font-weight:500;letter-spacing:-.045em;line-height:1;'
                 f'text-align:{kalign};margin-bottom:-.02em">{esc(b["kicker"])}</div>') if b.get('kicker') else ''
            tg = (f'<div style="font-size:{b.get("tag_size", 60)}px;font-weight:500;letter-spacing:-.045em;line-height:1;'
                  f'text-align:{talign};margin-top:.32em">{esc(b["tag"])}</div>') if b.get('tag') else ''
            return (f'<div style="position:absolute;{pos};left:76px;right:76px;color:{col};text-shadow:0 4px 40px rgba(0,0,0,.35)">'
                    f'<div style="display:inline-block;max-width:928px">{k}'
                    f'<div><span class="fit" data-max="928" style="display:inline-block;white-space:nowrap;font-size:{b.get("big_size", 330)}px;'
                    f'font-weight:700;letter-spacing:-.085em;line-height:.78;padding:0 .06em .04em 0">{esc(b["big"])}</span></div>{tg}</div></div>')
        def f(fg, acc, dark):
            col = sl.get('color', acc)
            bl = sl['blocks']
            out = blk(bl[0], f'top:{sl.get("top", 130)}px', 'left', 'right', col)
            if len(bl) > 1:
                out += blk(bl[1], f'bottom:{sl.get("bottom", 150)}px', 'right', 'left', col)
            return out
        return f

    def head(self, sl, acc, name_size=150):
        n = f'<div class="ser num" style="color:{acc}">{esc(sl["n"])}</div>' if sl.get('n') else ''
        return n

    def item(self, sl):
        def f(fg, acc, dark):
            name = sl['name']
            ns = sl.get('name_size') or (150 if len(name) <= 9 else 120 if len(name) <= 12 else 96)
            pills = ''.join(f'<span class="pill">{esc(t)}</span>' for t in sl.get('tags', []))
            url = (f'<div class="mono" style="margin-top:44px;display:inline-flex;gap:14px;padding:16px 26px;border-radius:14px;'
                   f'background:{"rgba(255,255,255,.09)" if dark else "rgba(20,20,15,.9)"};color:#F2F0EA;font-size:26px">↗ {esc(sl["url"])}</div>') if sl.get('url') else ''
            pol = ''
            if sl.get('polaroid') and self.photo:
                src = sl.get('polaroid') if isinstance(sl.get('polaroid'), str) else self.photo
                if self.gr:
                    src = self.grade(src, self.gr, 90 + int(sl.get('n', 0) or 0))
                pol = (f'<div style="position:absolute;left:70px;bottom:135px;width:470px;height:296px;transform:rotate(-4deg);background:#fff;padding:14px 14px 0;box-shadow:0 20px 50px rgba(0,0,0,.35)">'
                       f'<img src="file://{src}" style="width:100%;height:238px;object-fit:cover;display:block">'
                       f'<div style="position:absolute;top:-18px;left:180px;width:120px;height:36px;background:rgba(240,230,200,.75);transform:rotate(3deg)"></div></div>')
            block = f'''<div style="font-weight:800;font-size:{ns}px;line-height:.92;letter-spacing:-.05em;margin-top:6px">{esc(name)}</div>
 <div style="margin-top:36px">{pills}</div>
 <div class="body" style="margin-top:34px;max-width:930px">{esc(sl['body'])}</div>{url}'''
            if pol:
                return f'<div style="position:absolute;top:150px;left:56px;right:56px">{self.head(sl, acc)}{block}</div>{pol}'
            return (f'<div style="position:absolute;top:150px;left:56px">{self.head(sl, acc)}</div>'
                    f'<div style="position:absolute;bottom:150px;left:56px;right:56px">{block}</div>')
        return f

    def tip(self, sl):
        def f(fg, acc, dark):
            t = sl['title']
            ts = sl.get('title_size') or (110 if len(t) <= 22 else 88 if len(t) <= 40 else 72)
            label = f'<div class="mono" style="font-size:22px;letter-spacing:.12em;text-transform:uppercase;margin-top:20px;opacity:.8">{esc(sl["label"])}</div>' if sl.get('label') else ''
            return (f'<div style="position:absolute;top:150px;left:56px">{self.head(sl, acc)}{label}</div>'
                    f'''<div style="position:absolute;bottom:150px;left:56px;right:56px"><div style="font-weight:800;font-size:{ts}px;line-height:.98;letter-spacing:-.045em">{esc(t)}</div>
 <div class="body" style="margin-top:44px;max-width:940px">{esc(sl['body'])}</div></div>''')
        return f

    def code(self, sl):
        def f(fg, acc, dark):
            t = sl['title']
            ts = 96 if len(t) <= 26 else 76
            return f'''<div style="position:absolute;top:150px;left:56px">{self.head(sl, acc)}</div><div style="position:absolute;bottom:140px;left:56px;right:56px">
 <div style="font-weight:800;font-size:{ts}px;line-height:.98;letter-spacing:-.045em">{esc(t)}</div>
 <div class="body" style="margin-top:30px;font-size:36px">{esc(sl['body'])}</div>
 <pre class="mono" style="margin-top:40px;padding:34px 38px;border-radius:20px;background:#0B0D0E;color:#E8F7F8;font-size:{sl.get('code_size', 30)}px;line-height:1.5;white-space:pre-wrap;border:1px solid rgba(255,255,255,.12);box-shadow:0 24px 60px rgba(0,0,0,.35)">{esc(sl['code'])}</pre></div>'''
        return f

    def color(self, sl):
        def f(fg, acc, dark):
            (n1, c1), (n2, c2) = sl['a'], sl['b']
            cr = contrast(c1, c2)
            grade = 'AAA' if cr >= 7 else 'AA' if cr >= 4.5 else 'AA large' if cr >= 3 else 'decorative'
            def chip(nm, c, other, rot):
                return f'''<div style="flex:1;transform:rotate({rot}deg);background:#fff;padding:16px 16px 26px;border-radius:6px;box-shadow:0 26px 60px rgba(0,0,0,.4)">
  <div style="height:560px;border-radius:2px;background:{c};display:flex;align-items:flex-end;padding:26px;color:{other};font-weight:800;font-size:46px;letter-spacing:-.03em">Aa</div>
  <div style="color:#15140F;font-weight:700;font-size:44px;letter-spacing:-.03em;margin-top:22px">{esc(nm)}</div>
  <div class="mono" style="color:#15140F;font-size:26px;margin-top:6px;opacity:.75">{c.upper()}</div></div>'''
            return f'''<div style="position:absolute;top:150px;left:56px;right:56px">{self.head(sl, acc)}</div>
<div style="position:absolute;top:350px;left:70px;right:70px;display:flex;gap:44px">{chip(n1, c1, c2, -2.5)}{chip(n2, c2, c1, 2)}</div>
<div class="mono" style="position:absolute;top:220px;right:60px;font-size:24px;letter-spacing:.08em;text-transform:uppercase;text-align:right;line-height:1.5">Contrast {cr:.1f}:1<br>{grade}</div>'''
        return f

    def gradient(self, sl):
        def f(fg, acc, dark):
            (n1, c1), (n2, c2) = sl['a'], sl['b']
            ang = sl.get('angle', 160)
            return f'''<div style="position:absolute;top:150px;left:56px;right:56px">{self.head(sl, acc)}</div>
<div style="position:absolute;top:330px;left:70px;right:70px;height:620px;border-radius:26px;background:linear-gradient({ang}deg,{c1},{c2});box-shadow:0 30px 70px rgba(0,0,0,.4);transform:rotate(-1.5deg)"></div>
<div style="position:absolute;top:990px;left:70px;right:70px;display:flex;justify-content:space-between;font-weight:700;font-size:44px;letter-spacing:-.03em">
 <span>{esc(n1)} <span class="mono" style="font-size:24px;font-weight:400;opacity:.75">{c1.upper()}</span></span>
 <span>{esc(n2)} <span class="mono" style="font-size:24px;font-weight:400;opacity:.75">{c2.upper()}</span></span></div>
<div class="mono" style="position:absolute;top:1080px;left:70px;right:70px;font-size:23px;color:{acc}">background: linear-gradient({ang}deg, {c1.upper()}, {c2.upper()});</div>'''
        return f

    def font(self, sl):
        hn, hw, it = sl['heading']
        bn = sl['body']
        self.fonts |= {hn, bn}
        def f(fg, acc, dark):
            hs = 'italic' if it else 'normal'
            ns = 120 if len(hn) <= 10 else 96 if len(hn) <= 15 else 80
            return f'''<div style="position:absolute;top:150px;left:56px">{self.head(sl, acc)}</div><div style="position:absolute;bottom:140px;left:56px;right:56px">
 <div class="mono" style="font-size:22px;letter-spacing:.12em;text-transform:uppercase;opacity:.75">Heading</div>
 <div style="font-family:{css_family(hn)};font-weight:{hw};font-style:{hs};font-size:{ns}px;line-height:1;margin-top:10px">{esc(hn)}</div>
 <div style="font-family:{css_family(hn)};font-weight:{hw};font-style:{hs};font-size:260px;line-height:1;margin-top:6px;color:{acc}">Aa Gg</div>
 <div class="mono" style="font-size:22px;letter-spacing:.12em;text-transform:uppercase;opacity:.75;margin-top:30px">Body · {esc(bn)}</div>
 <div style="font-family:{css_family(bn)};font-size:36px;line-height:1.45;margin-top:12px;max-width:920px">{esc(sl.get('sample', 'Clear, friendly body text that stays easy to read on any phone screen.'))}</div>
 <div class="mono" style="font-size:22px;letter-spacing:.06em;margin-top:30px;opacity:.8">Good for: {esc(sl.get('use', ''))}</div></div>'''
        return f

    def versus(self, sl):
        def f(fg, acc, dark):
            (a, at), (b, bt) = sl['a'], sl['b']
            return f'''<div style="position:absolute;top:150px;left:56px">{self.head(sl, acc)}</div><div style="position:absolute;bottom:140px;left:56px;right:56px">
 <div style="font-weight:800;font-size:96px;line-height:.95;letter-spacing:-.05em;text-decoration:line-through;text-decoration-thickness:6px;opacity:.55">{esc(a)}</div>
 <div class="mono" style="font-size:22px;letter-spacing:.1em;text-transform:uppercase;opacity:.7;margin-top:8px">{esc(at)}</div>
 <div class="ser" style="font-size:64px;color:{acc};margin-top:18px">swap it for</div>
 <div style="font-weight:800;font-size:140px;line-height:.92;letter-spacing:-.055em">{esc(b)}</div>
 <div class="mono" style="font-size:22px;letter-spacing:.1em;text-transform:uppercase;margin-top:14px">{esc(bt)}</div>
 <div class="body" style="margin-top:36px;max-width:930px">{esc(sl['body'])}</div></div>'''
        return f

    def cta(self, sl):
        def f(fg, acc, dark):
            return f'''<div style="position:absolute;top:{sl.get('top', 330)}px;left:40px;right:40px;text-align:center">
 <div style="font-weight:700;font-size:96px;letter-spacing:-.04em">{esc(sl.get('verb', 'comment'))}</div>
 <div class="ser" style="font-size:{sl.get('word_size', 300)}px;line-height:1;color:{acc};margin-top:6px">{esc(sl['word'])}</div>
 <div style="font-size:42px;font-weight:500;margin-top:46px">{esc(sl.get('sub', ''))}</div></div>
<div class="hand" style="position:absolute;left:90px;bottom:170px;font-size:72px;transform:rotate(-5deg)">{esc(sl.get('hand', 'save for later ↗'))}</div>'''
        return f

    def build(self):
        sls = self.s['slides']
        out = []
        dark_i = 0
        for i, sl in enumerate(sls):
            t = sl['type']
            if t in ('cover', 'cta'):
                default = {'photo': self.photo, 'dim': 0.4} if self.photo else {'tex': 'ink'}
            elif i % 2 == 1:
                default = {'tex': 'paper'}
            else:
                crops = [(.3, .35, 1.8), (.7, .6, 2.2), (.5, .8, 1.6), (.2, .7, 2.4), (.8, .3, 2.0)]
                if self.photo and self.s.get('photo_crops', True):
                    cx, cy, z = crops[dark_i % len(crops)]
                    default = {'crop': [cx, cy, z], 'dim': 0.5, 'blur': 2}
                else:
                    default = {'tex': DARK_ROT[dark_i % len(DARK_ROT)]}
                dark_i += 1
            out.append(self.frame(getattr(self, t)(sl), sl, i, len(sls), default))
        return out


async def render(slides, out):
    from playwright.async_api import async_playwright
    css = font_css()
    problems = []
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, body in enumerate(slides):
            hp = f'{out}/_{i + 1:02d}.html'
            open(hp, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css}{CSS}</style></head><body>{body}</body></html>')
            await pg.goto('file://' + hp)
            await pg.evaluate('document.fonts.ready')
            await pg.wait_for_timeout(250)
            await pg.evaluate('''() => document.querySelectorAll('.fit').forEach(e=>{const m=+e.dataset.max;let s=parseFloat(getComputedStyle(e).fontSize);while(e.getBoundingClientRect().width>m&&s>40){s-=4;e.style.fontSize=s+'px'}})''')
            # profile grid shows a centred 3:4 crop (x 34..1046); feed puts the "1/10" counter at top-right
            safe = await pg.evaluate('''() => {const o=[];const w=document.createTreeWalker(document.querySelector('.s'),NodeFilter.SHOW_TEXT);let n;
              while(n=w.nextNode()){const s=n.textContent.trim();if(!s)continue;const rg=document.createRange();rg.selectNodeContents(n);
                for(const r of rg.getClientRects()){if(!r.width)continue;
                  if(r.left<60||r.right>1020)o.push('grid crop: '+s.slice(0,20));
                  if(r.right>900&&r.top<110)o.push('under 1/10 badge: '+s.slice(0,20));}}
              return [...new Set(o)]}''')
            if i > 0:  # only the cover shows in the profile grid
                safe = [x for x in safe if not x.startswith('grid crop')]
            if safe: problems.append(f'slide {i + 1} unsafe: {safe[:3]}')
            over = await pg.evaluate('''() => {const o=[];document.querySelectorAll('.s div, .s span, .s pre').forEach(e=>{if(!e.textContent.trim()||e.children.length>3)return;const r=e.getBoundingClientRect();if(r.width&&(r.right>1062||r.left<18||r.bottom>1330))o.push(e.textContent.trim().slice(0,30))});return o}''')
            if over: problems.append(f'slide {i + 1} overflow: {over[:3]}')
            await pg.screenshot(path=f'{out}/_{i + 1:02d}.png')
            os.remove(hp)
        await b.close()
    from PIL import Image
    for i in range(len(slides)):
        Image.open(f'{out}/_{i + 1:02d}.png').convert('RGB').save(f'{out}/{i + 1:02d}.jpg', quality=90)
        os.remove(f'{out}/_{i + 1:02d}.png')
    for f in os.listdir(out):
        if f.startswith('_bg'):
            os.remove(os.path.join(out, f))
    return problems


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    out = os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if re.fullmatch(r'\d\d\.jpg', f): os.remove(os.path.join(out, f))
    d = Deck(spec, out)
    slides = d.build()
    ensure_fonts(sorted(d.fonts))
    probs = asyncio.run(render(slides, out))
    print('\n'.join(probs) if probs else f'OK: {len(slides)} slides, no overflow')
