"""Cover v4 mockups: tilted / mixed-font typography (no photo layering)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from gen_v2 import doc, header, footer, photo, B, M, SH, CYAN

SERIF = "'Instrument Serif', serif"
FAM = 'Instrument+Serif:ital@0;1'

def handle():
    return f'      <span style="font-family: {B}; font-size: 22px; font-weight: 500; margin-top: 34px; {SH}">@_diamondprostudio</span>\n'

def sticker(text, rot, bg, fg, extra=''):
    return f'<span style="display: inline-block; transform: rotate({rot}deg); padding: 12px 20px 11px; border-radius: 999px; background: {bg}; color: {fg}; font-family: {M}; font-size: 22px; letter-spacing: .08em; text-transform: uppercase; box-shadow: 0 10px 30px rgba(0,0,0,.35); {extra}">{text}</span>'

# A: serif italic accent word, tilted, tucked into the big sans title
def styleA(series, img, accent, acol, top, bottom, swipe):
    inner = header(series) + f'''    <div style="margin-top: auto; display: flex; flex-direction: column">
      <span style="align-self: flex-start; font-family: {SERIF}; font-style: italic; font-size: 170px; line-height: .8; letter-spacing: -.02em; color: {acol}; transform: rotate(-7deg); transform-origin: left bottom; margin: 0 0 -18px 8px; position: relative; z-index: 1; text-shadow: 0 2px 6px rgba(0,0,0,.55), 0 6px 34px rgba(0,0,0,.65)">{accent}</span>
      <span style="font-family: {B}; font-weight: 600; font-size: 290px; line-height: .84; letter-spacing: -.065em; color: #F2F2F2; {SH}">{top}</span>
      <span style="font-family: {B}; font-weight: 600; font-size: 206px; line-height: .92; letter-spacing: -.06em; color: #DDDDDD; {SH}">{bottom}</span>
{handle()}    </div>
''' + footer(swipe)
    return photo(img, inner)

# B: sans + serif italic mix on the title, with a tilted sticker tag
def styleB(series, img, accent, acol, top, bottom, swipe, tag):
    inner = header(series) + f'''    <div style="margin-top: auto; display: flex; flex-direction: column; position: relative">
      <div style="position: absolute; right: 10px; top: -40px">{sticker(tag, 9, acol, '#111')}</div>
      <span style="font-family: {B}; font-weight: 600; font-size: 290px; line-height: .84; letter-spacing: -.065em; color: #F2F2F2; {SH}">{top}</span>
      <span style="font-family: {SERIF}; font-style: italic; font-size: 250px; line-height: .86; letter-spacing: -.03em; color: {acol}; margin-left: 70px; {SH}">{bottom}</span>
{handle()}    </div>
''' + footer(swipe)
    return photo(img, inner)

# C: staggered, tilted stack with two stickers
def styleC(series, img, accent, acol, top, bottom, swipe, tag):
    inner = header(series) + f'''    <div style="margin-top: auto; display: flex; flex-direction: column; position: relative">
      <div style="align-self: flex-start; margin: 0 0 18px 6px">{sticker(accent, -6, acol, '#111', 'font-size: 30px; padding: 14px 24px 13px')}</div>
      <span style="align-self: flex-start; font-family: {B}; font-weight: 600; font-size: 280px; line-height: .84; letter-spacing: -.065em; color: #F2F2F2; transform: rotate(-4deg); transform-origin: left center; {SH}">{top}</span>
      <span style="align-self: flex-end; font-family: {SERIF}; font-style: italic; font-size: 240px; line-height: .9; letter-spacing: -.03em; color: #F2F2F2; transform: rotate(3deg); transform-origin: right center; margin-right: 4px; {SH}">{bottom}</span>
      <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 30px">
        <span style="font-family: {B}; font-size: 22px; font-weight: 500; {SH}">@_diamondprostudio</span>
        {sticker(tag, 4, 'rgba(10,11,12,.75)', CYAN, 'border: 1.5px solid ' + CYAN + '; box-shadow: none; font-size: 18px')}
      </div>
    </div>
''' + footer(swipe)
    return photo(img, inner)

S = ('Color Combos — 08', 'pinkfacade', 'Soft', '#F2BCC6', 'Color', 'Combos', 'Swipe for the palette →', 'Part 08')
E = ('Font Pairings — 04', 'neon', 'Electric', '#6FE0D6', 'Font', 'Pairings', 'Swipe for the pairs →', 'Part 04')
COVERS = {}
for key, (series, img, acc, col, top, bot, swipe, tag) in [('Soft', S), ('Electric', E)]:
    COVERS[f'Tilt{key}A.dc.html'] = (f'{acc} · A tilted serif accent', styleA(series, img, acc, col, top, bot, swipe))
    COVERS[f'Tilt{key}B.dc.html'] = (f'{acc} · B serif mix + sticker', styleB(series, img, acc, col, top, bot, swipe, f'{tag} · {acc}'))
    COVERS[f'Tilt{key}C.dc.html'] = (f'{acc} · C tilted stack + stickers', styleC(series, img, acc, col, top, bot, swipe, tag))

if __name__ == '__main__':
    out = sys.argv[1]
    for fn, (t, body) in COVERS.items():
        open(os.path.join(out, fn), 'w').write(doc(t, body, FAM))
    json.dump({fn: t for fn, (t, _) in COVERS.items()}, open(os.path.join(out, '_tilt.json'), 'w'))
    print(len(COVERS))
