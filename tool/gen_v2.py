"""Diamond Pro Studio carousel generator, v2 (own brand style)."""
import os, json, re, sys
P = '/mnt/user-data/outputs/artifacts/3002c678-3120-4036-83e0-c668bd357bf1/project'
B = "'Inter', sans-serif"
M = "'Geist Mono', ui-monospace, monospace"
CYAN = '#49E3F2'
SH = 'text-shadow: 0 4px 24px rgba(0,0,0,.45)'
IMG = {'village': 'ca721b95aaf93ebe7c9fcfdc204de86e', 'hillside': '9411099bd24a05ade158aa1a0ae6f032', 'glass': 'aba90670380f8dd5333b5dd1e7855d45',
       'flower': '1007693371914f2eb9f28ca0d2442dae', 'turquoise': 'dd2946a7cf1d07b1d2f10572d783e447', 'lakeMountain': 'b8d3ffae5f005381e93f125d87ffccd7',
       'reflection': '2fe0dfe5dfcedb81e613ea9b9c511879',
       'island': '0b513dfe68a89f04b1519715928a2c11', 'park': '45e73ea883551de75dec3f4e58c4ff25', 'hand': '12c9e79cef60a69d1a74304345570812',
       'pinkfacade': '72703f6f013359d17422c36c16ee8e93', 'desert': 'c1f12d667796d55149275784eb156c27', 'beach': '54a7a15784880dd277b6505fdf3fee51', 'neon': 'c45d03e98c1bd15e315997477e1ad092'}
BASE_FONTS = 'Inter:opsz,wght@14..32,400..700&family=Geist+Mono:wght@400;500'
DIAMOND = f'<svg width="18" height="26" viewBox="0 0 16 24" aria-hidden="true"><path d="M8 1 15 12 8 23 1 12Z" fill="{CYAN}"></path></svg>'

def doc(title, body, extra=None):
    fams = BASE_FONTS + ('&family=' + extra if extra else '')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={fams}&display=swap">
<style>
body{{margin:0}}
.panel{{background:#0a0b0c;isolation:isolate}}
.panel:before{{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;background-image:radial-gradient(rgba(255,255,255,.09) 2px,transparent 2px);background-size:44px 44px;-webkit-mask-image:linear-gradient(#000,transparent 60%);mask-image:linear-gradient(#000,transparent 60%)}}
.panel:after{{content:"";position:absolute;top:0;bottom:0;left:0;width:3px;z-index:-1;background:linear-gradient(180deg,transparent,#49e3f2,transparent);opacity:.6}}
</style>
</helmet>
{body}</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1080,"height":1350}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
'''

def header(right, shadow=True):
    sh = SH if shadow else ''
    return f'''    <div style="display: flex; justify-content: space-between; align-items: center; {sh}">
      <span style="display: flex; align-items: center; gap: 12px; font-family: {M}; font-size: 21px; font-weight: 400; letter-spacing: .02em">{DIAMOND}Diamond Pro Studio</span>
      <span style="font-family: {M}; font-size: 18px; letter-spacing: .08em; text-transform: uppercase; opacity: .9">{right}</span>
    </div>
'''

def footer(right):
    return f'''    <div style="margin-top: 48px; display: flex; justify-content: space-between; font-family: {M}; font-size: 17px; letter-spacing: .06em; text-transform: uppercase; opacity: .9; {SH}">
      <span>Save this for your next build</span><span>{right}</span>
    </div>
'''

def photo(img, inner):
    return f'''<div style="width: 1080px; height: 1350px; overflow: hidden; display: grid; color: #DDDDDD; background: #050505">
  <img src="/_blob/{IMG[img]}" alt="" style="grid-area: 1 / 1; width: 1080px; height: 1350px; object-fit: cover; display: block">
  <div style="grid-area: 1 / 1; box-sizing: border-box; padding: 52px 56px 44px; display: flex; flex-direction: column">
{inner}  </div>
</div>
'''

def cover(series, img, top, bottom, color, tag, swipe):
    accent = tag.split('·')[-1].strip()
    inner = header(series) + f'''    <div style="margin-top: auto; display: flex; flex-direction: column">
      <span style="font-family: {B}; font-weight: 500; font-size: 120px; line-height: .9; letter-spacing: -.045em; color: {color}; margin-bottom: 8px; {SH}">{accent}</span>
      <span style="font-family: {B}; font-weight: 600; font-size: 290px; line-height: .84; letter-spacing: -.065em; color: #F2F2F2; {SH}">{top}</span>
      <span style="font-family: {B}; font-weight: 600; font-size: 206px; line-height: .92; letter-spacing: -.06em; color: #DDDDDD; {SH}">{bottom}</span>
      <div style="margin-top: 34px; display: flex; align-items: center; gap: 22px">
        <span style="font-family: 'Inter', sans-serif; font-size: 22px; font-weight: 500; {SH}">@_diamondprostudio</span>
      </div>
    </div>
''' + footer(swipe)
    return photo(img, inner)

def outro(series, img, line):
    inner = header(series) + f'''    <div style="margin-top: auto; display: flex; flex-direction: column; gap: 26px">
      <span style="font-family: {B}; font-weight: 600; font-size: 176px; line-height: .88; letter-spacing: -.06em; color: #DDDDDD; {SH}">That’s<br>the set.</span>
      <span style="font-family: 'Inter', sans-serif; font-size: 30px; font-weight: 500; {SH}">{line}</span>
      <span style="align-self: flex-start; padding: 10px 16px; border-radius: 8px; border: 2px solid {CYAN}; color: {CYAN}; font-family: {M}; font-size: 20px; letter-spacing: .08em; background: rgba(0,0,0,.35)">@_DIAMONDPROSTUDIO</span>
    </div>
''' + footer('diamondprostudio.com')
    return photo(img, inner)

def dark(series_count, content):
    return f'''<div class="panel" style="width: 1080px; height: 1350px; box-sizing: border-box; overflow: hidden; position: relative; display: flex; flex-direction: column; gap: 14px; padding: 22px 22px 22px 25px; color: #DDDDDD">
  <div style="border-radius: 16px; border: 1px solid rgba(255,255,255,.1); background: rgba(10,11,12,.6); padding: 26px 32px; display: flex; flex-direction: column">
{header(series_count, False)}  </div>
{content}</div>
'''

def color_slide(count, a, b):
    def panel(role, name, bg, fg):
        return f'''    <div style="flex: 1 1 0; min-width: 0; border-radius: 18px; background: {bg}; color: {fg}; padding: 34px 32px; display: flex; flex-direction: column; justify-content: space-between">
      <span style="font-family: {M}; font-size: 18px; letter-spacing: .1em; text-transform: uppercase">{role}</span>
      <div style="display: flex; flex-direction: column; gap: 18px">
        <span style="font-family: {B}; font-weight: 600; font-size: 64px; line-height: .98; letter-spacing: -.045em">{name}</span>
        <span style="align-self: flex-start; padding: 8px 14px; border-radius: 8px; border: 2px solid {fg}; font-family: {M}; font-size: 20px; letter-spacing: .04em">{bg}</span>
      </div>
    </div>
'''
    (n1, c1), (n2, c2) = a, b
    return dark(count, '  <div style="flex: 1 1 0; display: flex; gap: 14px">\n' + panel('Primary', n1, c1, c2) + panel('Accent', n2, c2, c1) + '  </div>\n')

def font_slide(count, hname, hcss, hw, italic, bname, bcss, light, dark_c):
    st = 'italic' if italic else 'normal'
    hsize = 54 if len(hname) > 12 and hname in ('Unbounded',) else 76
    if hname == 'Unbounded':
        hsize = 54
    return dark(count, f'''  <div style="flex: 1 1 0; border-radius: 18px; background: {light}; color: {dark_c}; padding: 34px 40px; display: flex; flex-direction: column; justify-content: space-between">
    <div style="display: flex; justify-content: space-between; font-family: {M}; font-size: 18px; letter-spacing: .1em; text-transform: uppercase"><span>Heading</span><span>Aa Bb Cc 0123</span></div>
    <div style="display: flex; justify-content: space-between; align-items: flex-end; gap: 24px">
      <span style="flex: 1 1 0; min-width: 0; font-family: {hcss}; font-weight: {hw}; font-style: {st}; font-size: {hsize}px; line-height: 1; letter-spacing: -.02em">{hname}</span>
      <span style="flex: none; font-family: {hcss}; font-weight: {hw}; font-style: {st}; font-size: {190 if hname == 'Unbounded' else 230}px; line-height: .8">Aa</span>
    </div>
  </div>
  <div style="flex: 1 1 0; border-radius: 18px; background: {dark_c}; color: {light}; padding: 34px 40px; display: flex; flex-direction: column; justify-content: space-between">
    <div style="display: flex; justify-content: space-between; font-family: {M}; font-size: 18px; letter-spacing: .1em; text-transform: uppercase"><span>Body</span><span style="font-family: {bcss}; letter-spacing: 0; text-transform: none">Aa Bb Cc 0123</span></div>
    <div style="display: flex; flex-direction: column; gap: 22px">
      <span style="font-family: {bcss}; font-weight: 600; font-size: 64px; line-height: 1; letter-spacing: -.02em">{bname}</span>
      <span style="font-family: {bcss}; font-size: 28px; line-height: 1.5; opacity: .85">Clear, friendly body text that stays easy to read on any phone screen.</span>
    </div>
  </div>
''')

COLOR_SETS = [
    ('Combo', 'Color Combos', '01', 'village', 'Color', 'Combos', '#F4DA97', 'Part 1 · Vivid', [
        (('Marigold', '#E7AE2B'), ('Deep Navy', '#063A7D')), (('Rose Pink', '#E682A1'), ('Pine Shadow', '#0D2520')), (('Sky Blue', '#97C2F0'), ('Espresso', '#3A2917')),
        (('Neon Magenta', '#F800C2'), ('Electric Lime', '#C2E935')), (('Sunflower', '#FCBF10'), ('Plum', '#8B1961')), (('Pebble', '#DEDBDA'), ('Deep Teal', '#164547')),
        (('Burnt Orange', '#C84418'), ('Mist', '#EFF7F1')), (('Terracotta', '#D27612'), ('Soft White', '#E3DCE3'))]),
    ('ComboB', 'Color Combos', '02', 'hillside', 'Color', 'Combos', '#F5C872', 'Part 2 · Warm', [
        (('Plaster', '#ECE4E1'), ('Night Umber', '#20150A')), (('Butter', '#F5C872'), ('Bark', '#4A3119')), (('Sky Mist', '#B8C8DE'), ('Olive Brown', '#665434')),
        (('Sand', '#C4BBAA'), ('Rust', '#9A480E')), (('Tangerine', '#E87A03'), ('Night Umber', '#20150A')), (('Harbor Blue', '#6AA3BC'), ('Bark', '#4A3119')),
        (('Sea Teal', '#277D89'), ('Butter', '#F5C872')), (('Sage', '#9FAA94'), ('Olive Brown', '#665434'))]),
    ('ComboC', 'Color Combos', '03', 'glass', 'Color', 'Combos', '#F46DA5', 'Part 3 · Neon', [
        (('Neon Magenta', '#F10ABF'), ('Charcoal', '#3C3533')), (('Electric Blue', '#03B7E8'), ('Deep Ocean', '#1B5471')), (('Neon Green', '#05C957'), ('Charcoal', '#3C3533')),
        (('Bubblegum', '#F46DA5'), ('Deep Ocean', '#1B5471')), (('Lemon', '#E7E743'), ('Cobalt', '#077AB2')), (('Aqua', '#50BCDD'), ('Mulberry', '#7F4655')),
        (('Chartreuse', '#C9D015'), ('Mulberry', '#7F4655')), (('Raspberry', '#BE4D6E'), ('Lemon', '#E7E743'))]),
    ('ComboD', 'Color Combos', '04', 'flower', 'Color', 'Combos', '#F9BF09', 'Part 4 · Bloom', [
        (('Marigold', '#F9BF09'), ('Plum Wine', '#7B0953')), (('Peach', '#F5A899'), ('Olive Earth', '#403813')), (('Orchid', '#E76DBB'), ('Olive Earth', '#403813')),
        (('Apricot', '#F79F4D'), ('Plum Wine', '#7B0953')), (('Dusty Rose', '#C87390'), ('Plum Wine', '#7B0953')), (('Magenta', '#B2108D'), ('Peach', '#F5A899')),
        (('Fuchsia', '#D238AB'), ('Olive Earth', '#403813')), (('Flame', '#ED7026'), ('Plum Wine', '#7B0953'))]),
    ('ComboE', 'Color Combos', '05', 'lakeMountain', 'Color', 'Combos', '#9FC3DA', 'Part 5 · Earthy', [
        (('Birch', '#C6BCAF'), ('Forest Night', '#121510')), (('Fog Gray', '#9AA5AC'), ('Peat', '#4A350D')), (('Lake Blue', '#6091AD'), ('Forest Night', '#121510')),
        (('Amber', '#AF7104'), ('Forest Night', '#121510')), (('Birch', '#C6BCAF'), ('Slate', '#4B5357')), (('Fog Gray', '#9AA5AC'), ('Slate', '#4B5357')),
        (('Lake Blue', '#6091AD'), ('Peat', '#4A350D')), (('Birch', '#C6BCAF'), ('Bronze', '#784D08'))]),
    ('ComboF', 'Color Combos', '06', 'island', 'Color', 'Combos', '#8FD8DA', 'Part 6 · Calm', [
        (('Sky Teal', '#5FC3C7'), ('Palm Shadow', '#2D5707')), (('Mist', '#C2C5C4'), ('Palm Shadow', '#2D5707')), (('Lagoon', '#9DC2C4'), ('Fern', '#325B11')),
        (('Leaf', '#9BB359'), ('Palm Shadow', '#2D5707')), (('Mist', '#C2C5C4'), ('Moss', '#4E7631')), (('Sky Teal', '#5FC3C7'), ('Fern', '#325B11')),
        (('Lagoon', '#9DC2C4'), ('Palm Shadow', '#2D5707')), (('Leaf', '#9BB359'), ('Fern', '#325B11'))]),
    ('ComboG', 'Color Combos', '07', 'park', 'Color', 'Combos', '#D2BC97', 'Part 7 · Natural', [
        (('Limestone', '#D0CAC0'), ('Night Forest', '#090C06')), (('Sandstone', '#D2BC97'), ('Deep Moss', '#212715')), (('Pebble', '#9EA09E'), ('Night Forest', '#090C06')),
        (('Dry Grass', '#AF9F72'), ('Deep Moss', '#212715')), (('Limestone', '#D0CAC0'), ('Slate Blue', '#4D5764')), (('Sandstone', '#D2BC97'), ('Olive Shade', '#454635')),
        (('Granite', '#7E868A'), ('Night Forest', '#090C06')), (('Lichen', '#959143'), ('Deep Moss', '#212715'))]),
    ('ComboH', 'Color Combos', '08', 'pinkfacade', 'Color', 'Combos', '#F2BCC6', 'Part 8 · Soft', [
        (('Blush', '#E9B7C0'), ('Ivy Night', '#12200F')), (('Plaster', '#EFEAE6'), ('Window Green', '#1F3B2C')), (('Geranium', '#D9472F'), ('Plaster', '#EFEAE6')),
        (('Dusty Rose', '#C9939C'), ('Iron', '#24282B')), (('Leaf', '#5E8A3A'), ('Plaster', '#EFEAE6')), (('Terracotta', '#B8602F'), ('Ivy Night', '#12200F')),
        (('Blush', '#E9B7C0'), ('Window Green', '#1F3B2C')), (('Shadow Rose', '#A87580'), ('Iron', '#24282B'))]),
    ('ComboI', 'Color Combos', '09', 'desert', 'Color', 'Combos', '#F4C174', 'Part 9 · Dusk', [
        (('Dune Glow', '#F4C174'), ('Dune Shadow', '#42281D')), (('Dusk Blue', '#8FB0C3'), ('Dune Shadow', '#42281D')), (('Haze', '#CFE0DD'), ('Sienna', '#75533D')),
        (('Sunlight', '#FDF6DC'), ('Dusk Blue', '#5C7B90')), (('Dune Glow', '#F4C174'), ('Deep Clay', '#301A0D')), (('Haze', '#CFE0DD'), ('Deep Clay', '#301A0D')),
        (('Sandstone', '#A87A55'), ('Deep Clay', '#301A0D')), (('Sky Teal', '#9ABBC6'), ('Sienna', '#75533D'))]),
    ('ComboJ', 'Color Combos', '10', 'beach', 'Color', 'Combos', '#9ED6CB', 'Part 10 · Coastal', [
        (('Dry Sand', '#EED3B9'), ('Deep Sea', '#1F4E4B')), (('Sea Glass', '#6FB7A8'), ('Deep Sea', '#1F4E4B')), (('Foam', '#F2F1EC'), ('Lagoon', '#2E6B64')),
        (('Wet Sand', '#C9A27E'), ('Deep Sea', '#1F4E4B')), (('Driftwood', '#C09872'), ('Abyss', '#163B39')), (('Shell', '#EBDCCB'), ('Kelp', '#3E6B52')),
        (('Sea Glass', '#6FB7A8'), ('Abyss', '#163B39')), (('Dry Sand', '#EED3B9'), ('Lagoon', '#2E6B64'))]),
]
FONT_SETS = [
    ('FontA', 'Font Pairings', '01', 'turquoise', 'Font', 'Pairings', '#A9DCD9', 'Part 1 · Classic', '#EFEAE2', '#16302F', [
        ('Playfair Display', "'Playfair Display', serif", 700, False, 'Inter', "'Inter', sans-serif", 'Playfair+Display:wght@700'),
        ('Fraunces', "'Fraunces', serif", 700, False, 'Work Sans', "'Work Sans', sans-serif", 'Fraunces:opsz,wght@9..144,700&family=Work+Sans:wght@400;600'),
        ('DM Serif Display', "'DM Serif Display', serif", 400, False, 'DM Sans', "'DM Sans', sans-serif", 'DM+Serif+Display&family=DM+Sans:wght@400;600'),
        ('Cormorant', "'Cormorant Garamond', serif", 600, True, 'Montserrat', "'Montserrat', sans-serif", 'Cormorant+Garamond:ital,wght@1,600&family=Montserrat:wght@400;600'),
        ('Instrument Serif', "'Instrument Serif', serif", 400, True, 'Manrope', "'Manrope', sans-serif", 'Instrument+Serif:ital@1&family=Manrope:wght@400;600'),
        ('Libre Baskerville', "'Libre Baskerville', serif", 700, False, 'Source Sans 3', "'Source Sans 3', sans-serif", 'Libre+Baskerville:wght@700&family=Source+Sans+3:wght@400;600'),
        ('Lora', "'Lora', serif", 700, False, 'Nunito Sans', "'Nunito Sans', sans-serif", 'Lora:wght@700&family=Nunito+Sans:wght@400;600'),
        ('EB Garamond', "'EB Garamond', serif", 600, False, 'Lato', "'Lato', sans-serif", 'EB+Garamond:wght@600&family=Lato:wght@400;700')]),
    ('FontB', 'Font Pairings', '02', 'reflection', 'Font', 'Pairings', '#9DD0E5', 'Part 2 · Bold', '#F3E9DC', '#2A1408', [
        ('Anton', "'Anton', sans-serif", 400, False, 'Roboto', "'Roboto', sans-serif", 'Anton&family=Roboto:wght@400;600'),
        ('Bebas Neue', "'Bebas Neue', sans-serif", 400, False, 'Montserrat', "'Montserrat', sans-serif", 'Bebas+Neue&family=Montserrat:wght@400;600'),
        ('Space Grotesk', "'Space Grotesk', sans-serif", 700, False, 'Space Mono', "'Space Mono', monospace", 'Space+Grotesk:wght@700&family=Space+Mono'),
        ('Syne', "'Syne', sans-serif", 800, False, 'Manrope', "'Manrope', sans-serif", 'Syne:wght@800&family=Manrope:wght@400;600'),
        ('Archivo Black', "'Archivo Black', sans-serif", 400, False, 'Archivo', "'Archivo', sans-serif", 'Archivo+Black&family=Archivo:wght@400;600'),
        ('Oswald', "'Oswald', sans-serif", 700, False, 'Open Sans', "'Open Sans', sans-serif", 'Oswald:wght@700&family=Open+Sans:wght@400;600'),
        ('Unbounded', "'Unbounded', sans-serif", 700, False, 'DM Mono', "'DM Mono', monospace", 'Unbounded:wght@700&family=DM+Mono:wght@400;500'),
        ('Sora', "'Sora', sans-serif", 700, False, 'Inter', "'Inter', sans-serif", 'Sora:wght@700')]),
    ('FontC', 'Font Pairings', '03', 'hand', 'Font', 'Pairings', '#C9D3DB', 'Part 3 · Sharp', '#E9ECEF', '#111315', [
        ('Familjen Grotesk', "'Familjen Grotesk', sans-serif", 700, False, 'Source Serif 4', "'Source Serif 4', serif", 'Familjen+Grotesk:wght@700&family=Source+Serif+4:wght@400;600'),
        ('Bricolage', "'Bricolage Grotesque', sans-serif", 800, False, 'Inter', "'Inter', sans-serif", 'Bricolage+Grotesque:opsz,wght@12..96,800'),
        ('Plus Jakarta Sans', "'Plus Jakarta Sans', sans-serif", 800, False, 'Lora', "'Lora', serif", 'Plus+Jakarta+Sans:wght@800&family=Lora:wght@400;600'),
        ('Big Shoulders', "'Big Shoulders Display', sans-serif", 800, False, 'IBM Plex Sans', "'IBM Plex Sans', sans-serif", 'Big+Shoulders+Display:wght@800&family=IBM+Plex+Sans:wght@400;600'),
        ('Young Serif', "'Young Serif', serif", 400, False, 'Instrument Sans', "'Instrument Sans', sans-serif", 'Young+Serif&family=Instrument+Sans:wght@400;600'),
        ('Darker Grotesque', "'Darker Grotesque', sans-serif", 800, False, 'Karla', "'Karla', sans-serif", 'Darker+Grotesque:wght@800&family=Karla:wght@400;600'),
        ('Red Hat Display', "'Red Hat Display', sans-serif", 800, False, 'Red Hat Text', "'Red Hat Text', sans-serif", 'Red+Hat+Display:wght@800&family=Red+Hat+Text:wght@400;600'),
        ('Schibsted Grotesk', "'Schibsted Grotesk', sans-serif", 800, False, 'Newsreader', "'Newsreader', serif", 'Schibsted+Grotesk:wght@800&family=Newsreader:opsz,wght@6..72,400;6..72,600')]),
    ('FontD', 'Font Pairings', '04', 'neon', 'Font', 'Pairings', '#6FE0D6', 'Part 4 · Electric', '#F1E6F0', '#1A0622', [
        ('Chakra Petch', "'Chakra Petch', sans-serif", 700, False, 'Inter Tight', "'Inter Tight', sans-serif", 'Chakra+Petch:wght@700&family=Inter+Tight:wght@400;600'),
        ('Rajdhani', "'Rajdhani', sans-serif", 700, False, 'Mulish', "'Mulish', sans-serif", 'Rajdhani:wght@700&family=Mulish:wght@400;600'),
        ('Tomorrow', "'Tomorrow', sans-serif", 700, False, 'IBM Plex Mono', "'IBM Plex Mono', monospace", 'Tomorrow:wght@700&family=IBM+Plex+Mono:wght@400;600'),
        ('Saira', "'Saira', sans-serif", 800, False, 'Figtree', "'Figtree', sans-serif", 'Saira:wght@800&family=Figtree:wght@400;600'),
        ('Outfit', "'Outfit', sans-serif", 800, False, 'JetBrains Mono', "'JetBrains Mono', monospace", 'Outfit:wght@800&family=JetBrains+Mono:wght@400;600'),
        ('Lexend', "'Lexend', sans-serif", 800, False, 'Public Sans', "'Public Sans', sans-serif", 'Lexend:wght@800&family=Public+Sans:wght@400;600'),
        ('Teko', "'Teko', sans-serif", 600, False, 'Poppins', "'Poppins', sans-serif", 'Teko:wght@600&family=Poppins:wght@400;600'),
        ('Russo One', "'Russo One', sans-serif", 400, False, 'Hanken Grotesk', "'Hanken Grotesk', sans-serif", 'Russo+One&family=Hanken+Grotesk:wght@400;600')]),
]

def build(only=None):
    files = {}
    for pre, series, num, img, top, bot, col, tag, pairs in COLOR_SETS:
        if only and pre not in only: continue
        s = f'{series} — {num}'
        files[f'{pre}01.dc.html'] = ('01 Cover', doc(f'{series} {num} cover', cover(s, img, top, bot, col, tag, 'Swipe for the palette →')))
        for i, (a, b) in enumerate(pairs):
            files[f'{pre}{i+2:02d}.dc.html'] = (f'{i+2:02d} {a[0]} + {b[0]}', doc(f'Color pair: {a[0]} and {b[0]}', color_slide(f'{series} {num} · {i+2:02d}/10', a, b)))
        files[f'{pre}10.dc.html'] = ('10 Outro', doc(f'{series} {num} outro', outro(s, img, 'Follow for the next set of color combos.')))
    for pre, series, num, img, top, bot, col, tag, light, dk, pairs in FONT_SETS:
        if only and pre not in only: continue
        s = f'{series} — {num}'
        files[f'{pre}01.dc.html'] = ('01 Cover', doc(f'{series} {num} cover', cover(s, img, top, bot, col, tag, 'Swipe for the pairs →')))
        for i, (hn, hc, hw, it, bn, bc, fam) in enumerate(pairs):
            files[f'{pre}{i+2:02d}.dc.html'] = (f'{i+2:02d} {hn} + {bn}', doc(f'Font pair: {hn} and {bn}', font_slide(f'{series} {num} · {i+2:02d}/10', hn, hc, hw, it, bn, bc, light, dk), fam))
        files[f'{pre}10.dc.html'] = ('10 Outro', doc(f'{series} {num} outro', outro(s, img, 'Follow for more free font pairings.')))
    return files

if __name__ == '__main__':
    files = build(sys.argv[2].split(',') if len(sys.argv) > 2 else None)
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for fn, (_, html) in files.items():
        open(os.path.join(out, fn), 'w').write(html)
    json.dump({fn: t for fn, (t, _) in files.items()}, open(os.path.join(out, '_titles.json'), 'w'))
    print(len(files))

def gradient_slide(count, a, b, angle=160):
    """One gradient: a big swatch from stop A to stop B, then both stops and the CSS line."""
    (n1, c1), (n2, c2) = a, b
    def stop(role, name, col):
        return f'''      <div style="flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 16px">
        <span style="font-family: {M}; font-size: 18px; letter-spacing: .1em; text-transform: uppercase; opacity: .7">{role}</span>
        <div style="display: flex; align-items: center; gap: 18px">
          <span style="flex: none; font-family: {B}; width: 58px; height: 58px; border-radius: 50%; background: {col}; border: 2px solid rgba(255,255,255,.18)"></span>
          <span style="font-family: {B}; font-weight: 600; font-size: 52px; line-height: 1; letter-spacing: -.04em; white-space: nowrap">{name}</span>
        </div>
        <span style="align-self: flex-start; padding: 8px 14px; border-radius: 8px; border: 2px solid rgba(255,255,255,.55); font-family: {M}; font-size: 20px; letter-spacing: .04em">{col}</span>
      </div>
'''
    pill = 'padding: 9px 14px; border-radius: 8px; background: rgba(10,11,12,.55); color: #EDEDED; font-family: ' + M + '; font-size: 18px; letter-spacing: .1em; text-transform: uppercase'
    return dark(count, f'''  <div style="flex: 1 1 0; border-radius: 18px; background: linear-gradient({angle}deg, {c1}, {c2}); padding: 28px; display: flex; justify-content: space-between; align-items: flex-start">
    <span style="{pill}">Gradient</span><span style="{pill}">{angle}°</span>
  </div>
  <div style="border-radius: 18px; border: 1px solid rgba(255,255,255,.1); background: #121314; padding: 34px 36px 30px; display: flex; flex-direction: column; gap: 30px">
    <div style="display: flex; gap: 28px">
{stop('From', n1, c1)}{stop('To', n2, c2)}    </div>
    <span style="font-family: {M}; font-size: 21px; color: {CYAN}; letter-spacing: .01em">background: linear-gradient({angle}deg, {c1}, {c2});</span>
  </div>
''')
