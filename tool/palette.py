"""Print the dominant colors of a photo (k-means) plus WCAG contrast of the best light/dark pairs.
Usage: python3 tool/palette.py photo.jpg"""
import sys, itertools
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
a = np.asarray(Image.open(sys.argv[1]).convert('RGB').resize((200, 250))).reshape(-1, 3).astype(float)
km = KMeans(12, n_init=4, random_state=0).fit(a)
cnt = np.bincount(km.labels_); order = np.argsort(-cnt)
cols = [tuple(int(v) for v in km.cluster_centers_[i]) for i in order]
def lum(c):
    c = [v / 255 for v in c]; c = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def cr(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True); return (la + .05) / (lb + .05)
hx = lambda c: '#%02X%02X%02X' % c
print('dominant:', ' '.join(f'{hx(c)}({cnt[order[i]] * 100 // len(a)}%)' for i, c in enumerate(cols)))
pairs = sorted(((cr(x, y), hx(x), hx(y)) for x, y in itertools.combinations(cols, 2)), reverse=True)
print('pairs >= 3:1 :', ', '.join(f'{a}/{b} {r:.1f}' for r, a, b in pairs if r >= 3)[:600])
