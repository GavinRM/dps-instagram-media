"""Crop a photo to 4:5 (1620x2025), give it a light grade and bake in the dark top/bottom scrims the covers need.
Usage: python3 tool/prep_photo.py raw.jpg out.jpg [--strong]   (--strong = darker bottom, for light/busy photos)"""
import sys
import numpy as np
from PIL import Image, ImageEnhance, ImageOps
src, dst = sys.argv[1], sys.argv[2]
strong = '--strong' in sys.argv
im = ImageOps.fit(Image.open(src).convert('RGB'), (1620, 2025), Image.LANCZOS)
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.05)).enhance(1.07)
a = np.asarray(im).astype(float) / 255
y = np.linspace(0, 1, a.shape[0])[:, None, None]
top = np.clip(1 - y / 0.16, 0, 1) ** 1.6 * 0.45
bot = (np.clip((y - 0.30) / 0.45, 0, 1) ** 1.3 * 0.86) if strong else (np.clip((y - 0.42) / 0.58, 0, 1) ** 1.5 * 0.78)
Image.fromarray((a * (1 - np.maximum(top, bot)) * 255).astype('uint8')).save(dst, quality=92)
print(dst)
