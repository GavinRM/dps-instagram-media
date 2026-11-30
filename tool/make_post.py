"""Build one 10-slide Diamond Pro Studio carousel from a JSON spec and render it to JPGs.

Usage:  python3 tool/make_post.py spec.json OUT_DIR

spec.json (color combos):
{
  "kind": "color", "series_num": "11", "accent": "Citrus", "accent_color": "#F7C548",
  "cover_style": "A" | "B", "photo": "/abs/path/photo_prepped.jpg",
  "pairs": [[["Name", "#HEX"], ["Name", "#HEX"]], ... 8 pairs]
}
spec.json (font pairings):
{
  "kind": "font", "series_num": "05", "accent": "Retro", "accent_color": "#E8A0BF",
  "cover_style": "A" | "B", "photo": "...", "light": "#F1E6F0", "dark": "#1A0622",
  "pairs": [["Heading Font", 700, false, "Body Font"], ... 8 pairs]   # weight, italic
}
spec.json (gradients):
{
  "kind": "gradient", "series_num": "01", "accent": "Aurora", "accent_color": "#8FF0C8",
  "cover_style": "A" | "B", "photo": "...", "angle": 160,            # angle optional, default 160
  "pairs": [[["From name", "#HEX"], ["To name", "#HEX"]], ... 8 gradients]
}
Fonts are rendered from local @fontsource packages; missing ones are npm-installed automatically.
"""
import json, os, re, sys, glob, subprocess, asyncio
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_v2 as G
from covers_v4 import styleA, styleB, FAM

NODE = os.path.join(HERE, 'node')  # fontsource packages live here


def slug(f):
    return re.sub(r'[^a-z0-9]+', '-', f.lower()).strip('-')


def ensure_fonts(fams):
    os.makedirs(NODE, exist_ok=True)
    need = [f for f in fams if not os.path.isdir(f'{NODE}/node_modules/@fontsource/{slug(f)}')]
    if need:
        subprocess.run(['npm', 'i', '--silent', '--prefix', NODE] + [f'@fontsource/{slug(f)}' for f in need], check=True)


def font_css():
    css = []
    for pkg in sorted(glob.glob(f'{NODE}/node_modules/@fontsource/*')):
        for f in sorted(glob.glob(pkg + '/*.css')):
            if re.fullmatch(r'\d{3}(-italic)?\.css', os.path.basename(f)):
                css.append(open(f).read().replace('url(./files/', f'url(file://{pkg}/files/'))
    return '\n'.join(css)


def css_family(name):
    serif = any(k in name for k in ('Serif', 'Garamond', 'Baskerville', 'Lora', 'Playfair', 'Fraunces', 'Newsreader', 'Cormorant', 'Bodoni', 'Libre Caslon', 'Merriweather', 'Crimson'))
    mono = 'Mono' in name
    return f"'{name}', {'monospace' if mono else 'serif' if serif else 'sans-serif'}"


def build(spec):
    PH = 'PHOTO'
    G.IMG[PH] = PH
    acc, col, num = spec['accent'], spec['accent_color'], spec['series_num']
    kind = spec['kind']
    color = kind == 'color'
    series, top, bot, swipe, outro_line = {
        'color': ('Color Combos', 'Color', 'Combos', 'Swipe for the palette →', 'Follow for the next set of color combos.'),
        'font': ('Font Pairings', 'Font', 'Pairings', 'Swipe for the pairs →', 'Follow for more free font pairings.'),
        'gradient': ('Gradients', 'Color', 'Gradients', 'Swipe for the gradients →', 'Follow for more gradients and palettes.'),
    }[kind]
    ser = f'{series} — {num}'
    cover = styleA(ser, PH, acc, col, top, bot, swipe) if spec.get('cover_style', 'A') == 'A' else \
        styleB(ser, PH, acc, col, top, bot, swipe, f'Part {num} · {acc}')
    slides = [cover]
    fams = {'Inter', 'Geist Mono', 'Instrument Serif'}
    for i, p in enumerate(spec['pairs'][:8]):
        cnt = f'{series} {num} · {i + 2:02d}/10'
        if kind == 'gradient':
            slides.append(G.gradient_slide(cnt, p[0], p[1], spec.get('angle', 160)))
        elif color:
            (n1, c1), (n2, c2) = p
            slides.append(G.color_slide(cnt, (n1, c1), (n2, c2)))
        else:
            hn, hw, it, bn = p
            fams |= {hn, bn}
            slides.append(G.font_slide(cnt, hn, css_family(hn), hw, it, bn, css_family(bn), spec['light'], spec['dark']))
    slides.append(G.outro(ser, PH, outro_line))
    return slides, fams


async def render(slides, photo, out):
    from playwright.async_api import async_playwright
    style = re.findall(r'<style>(.*?)</style>', G.doc('x', ''), re.S)[0]
    fonts = font_css()
    os.makedirs(out, exist_ok=True)
    problems = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, body in enumerate(slides):
            body = body.replace('/_blob/PHOTO', 'file://' + photo)
            html = f'<!doctype html><html><head><meta charset="utf-8"><style>{fonts}\n{style}\nhtml,body{{margin:0;background:#000}}</style></head><body>{body}</body></html>'
            hp = f'{out}/_{i + 1:02d}.html'
            open(hp, 'w').write(html)
            await pg.goto('file://' + hp)
            await pg.evaluate('document.fonts.ready')
            await pg.wait_for_timeout(200)
            over = await pg.evaluate('''() => {const o=[];document.querySelectorAll('span').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>1081||r.bottom>1351||r.left<-1))o.push(e.textContent.trim().slice(0,30))});return o}''')
            missing = await pg.evaluate('''() => [...new Set([...document.querySelectorAll('span')].map(e=>{const c=getComputedStyle(e);const f=c.fontFamily.split(',')[0].replace(/["']/g,'');return c.fontStyle+' '+c.fontWeight+' 40px "'+f+'"'}))].filter(q=>!document.fonts.check(q)||![...document.fonts].some(ff=>q.includes('"'+ff.family.replace(/["']/g,'')+'"')&&ff.status==='loaded'))''')
            if over: problems.append(f'slide {i + 1} overflow: {over[:3]}')
            if missing: problems.append(f'slide {i + 1} font not loaded: {missing}')
            png = f'{out}/_{i + 1:02d}.png'
            await pg.screenshot(path=png, clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1350})
            os.remove(hp)
        await b.close()
    from PIL import Image
    for i in range(len(slides)):
        Image.open(f'{out}/_{i + 1:02d}.png').convert('RGB').save(f'{out}/{i + 1:02d}.jpg', quality=92)
        os.remove(f'{out}/_{i + 1:02d}.png')
    return problems


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    out = os.path.abspath(sys.argv[2])
    slides, fams = build(spec)
    ensure_fonts(sorted(fams))
    probs = asyncio.run(render(slides, os.path.abspath(spec['photo']), out))
    print('\n'.join(probs) if probs else 'OK: 10 slides, no overflow, all fonts loaded')
