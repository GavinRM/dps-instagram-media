"""Procedural backgrounds for the v3 look (no stock photos needed, so no credit needed).

Usage: python3 tool/textures.py OUT_DIR      -> writes every texture as OUT_DIR/<name>.jpg (1080x1350)
In code: make(name, path, seed=0)

Names:
  paper, paper-warm, kraft            light, fibrous paper with soft folds
  ink, teal, plum, olive, rust, navy  dark gradient with film grain
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1350
LIGHT = {'paper': (236, 232, 222), 'paper-warm': (240, 228, 206), 'kraft': (205, 180, 140)}
DARK = {  # (glow colour, base colour)
    'ink': ((40, 44, 52), (8, 9, 11)), 'teal': ((27, 74, 82), (5, 10, 11)), 'plum': ((74, 30, 70), (10, 5, 10)),
    'olive': ((58, 66, 34), (9, 10, 6)), 'rust': ((96, 44, 22), (12, 7, 5)), 'navy': ((26, 38, 86), (5, 7, 14)),
}
NAMES = list(LIGHT) + list(DARK)


def _noise(rng, scale, blur):
    n = rng.normal(0, 1, (H // scale + 2, W // scale + 2)).astype('float32')
    im = Image.fromarray(((n - n.min()) / (np.ptp(n) + 1e-6) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im).astype('float32') / 255
    return a - a.mean()


def make(name, path, seed=0):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype('float32')
    if name in LIGHT:
        base = np.array(LIGHT[name], 'float32')
        lum = 0.06 * _noise(rng, 40, 20) + 0.035 * _noise(rng, 6, 1) + 0.025 * rng.normal(0, 1, (H, W))
        fib = np.clip(_noise(rng, 2, 0) * 3, -1, 1) * 0.02  # fibres
        folds = np.zeros((H, W), 'float32')
        for fy in rng.uniform(0.25, 0.75, 2):  # soft horizontal folds
            d = (y / H - fy) * H
            folds += -0.05 * np.exp(-(d / 3) ** 2) + 0.025 * np.exp(-((d - 6) / 10) ** 2)
        fx = rng.uniform(0.35, 0.65)
        d = (x / W - fx) * W
        folds += -0.03 * np.exp(-(d / 3) ** 2)
        vign = -0.10 * (((x / W - .5) ** 2 + (y / H - .5) ** 2) * 2)
        img = base[None, None, :] * (1 + lum + fib + folds + vign)[..., None]
    else:
        glow, dark = (np.array(c, 'float32') for c in DARK[name])
        gx, gy = rng.uniform(0.6, 0.9), rng.uniform(0.05, 0.3)
        r = np.sqrt((x / W - gx) ** 2 + (y / H - gy) ** 2 * 0.8)
        t = np.clip(1 - r / 0.95, 0, 1) ** 1.6
        img = dark + (glow - dark) * t[..., None]
        img *= (1 + 0.10 * _noise(rng, 60, 30))[..., None]
        img += rng.normal(0, 7, (H, W, 1))  # film grain
    Image.fromarray(np.clip(img, 0, 255).astype('uint8')).save(path, quality=92)
    return path


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for i, n in enumerate(NAMES):
        print(make(n, f'{out}/{n}.jpg', seed=i))
