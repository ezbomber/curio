"""Grade the logo renders like the site's photos: black and white, contrast, a slight motion smear, grain, vignette.

    ~/night-shift/venv/bin/python brand/logo_grade.py brand/shot
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

d = Path(sys.argv[1])


def grade(src, dst, smear=.012, seed=7):
    im = Image.open(src).convert("L")
    a = np.asarray(im, np.float32) / 255
    h, w = a.shape
    # motion: copies dragged left, fading (what option 1 had), mixed under the sharp image
    n, reach = 64, int(w * smear * 5)
    acc = np.zeros_like(a)
    for k in range(1, n + 1):
        t = k / n
        sh = max(1, int(t ** 1.5 * reach))
        acc = np.maximum(acc, np.pad(a, ((0, 0), (0, sh)))[:, sh:] * (.26 * (1 - t) ** 1.3))
    acc = np.asarray(Image.fromarray((acc * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * .0025)), np.float32) / 255
    a = np.maximum(a, acc)
    # a touch of softness and bloom
    soft = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * .0004)), np.float32) / 255
    bloom = np.asarray(Image.fromarray((np.clip(a - .55, 0, 1) * 255 * 2).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * .012)), np.float32) / 255
    a = np.clip(soft + bloom * .35, 0, 1)
    # contrast curve, deep blacks
    a = np.clip((a - .03) / .9, 0, 1) ** 1.12
    # vignette
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    a *= np.clip(1.15 - .45 * r ** 1.6, 0, 1)
    # grain: fine, film-like, stronger in the mids
    g = np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6 * w / 1600)), np.float32) / 255 - .5
    a = np.clip(a + g * (.035 + .05 * (1 - abs(a - .5) * 2)), 0, 1)
    Image.fromarray((a * 255).astype(np.uint8)).save(dst)


grade(d / "logo_raw.png", d / "logo.png")
grade(d / "icon_raw.png", d / "icon.png", smear=.008)
print("graded", d)
