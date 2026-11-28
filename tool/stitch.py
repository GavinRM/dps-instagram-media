"""Stitch browser screenshot tiles into one 1600x2000 image (then upscale to 1620x2025).
Usage: python3 tool/stitch.py out.jpg '[[x,y],...]' tile1.jpg tile2.jpg ...   (offsets in screenshot pixels, same order as tiles)"""
import sys, json
from PIL import Image
out, pos, *tiles = sys.argv[1:]
c = Image.new('RGB', (1600, 2000))
for t, (x, y) in zip(tiles, json.loads(pos)):
    c.paste(Image.open(t).convert('RGB'), (x, y))
c.resize((1620, 2025), Image.LANCZOS).save(out, quality=94)
print(out)
