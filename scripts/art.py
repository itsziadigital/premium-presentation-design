"""Procedural background: soft paper waves and a corner aurora ribbon."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PX = (1920, 1080)

def rgb(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def _bezier(p, n=260):
    t = np.linspace(0, 1, n)[:, None]
    p = np.array(p, float)
    return ((1-t)**3*p[0] + 3*(1-t)**2*t*p[1] + 3*(1-t)*t**2*p[2] + t**3*p[3])

def _layer(mask, color, opacity):
    lay = Image.new("RGBA", PX, color + (0,))
    lay.putalpha(mask.point(lambda v: int(v * opacity)))
    return lay

def background(path, accent, tint, mode_bg, dark=False, cover=False):
    img = Image.new("RGBA", PX, rgb(mode_bg) + (255,))
    # 1. paper waves along the bottom
    x = np.arange(0, PX[0] + 8, 8)
    for base, amp, phase, op in ((760, 70, 0.6, .30), (900, 55, 2.4, .42), (990, 40, 4.1, .55)):
        y = base + amp*np.sin(x/1920*5.2 + phase) + amp*.4*np.sin(x/1920*11 + phase*2)
        m = Image.new("L", PX, 0)
        ImageDraw.Draw(m).polygon(list(zip(x, y)) + [(PX[0], PX[1]), (0, PX[1])], fill=255)
        fade = np.clip(1 - (np.arange(PX[1])[:, None] - (base - amp)) / 330, .12, 1)
        m = Image.fromarray((np.array(m) * fade).astype("uint8")).filter(ImageFilter.GaussianBlur(5))
        img.alpha_composite(_layer(m, rgb(accent if dark else tint), op * (.22 if dark else 1)))
    # 2. aurora ribbon in the top-right corner
    pts = _bezier([(1500, -90), (1400, 190), (2010, 120), (1900, 560)])
    k = 1.15 if cover else 1.0
    for width, blur, color, op in ((330, 95, accent, .42), (170, 55, accent, .48), (60, 34, tint, .9)):
        m = Image.new("L", PX, 0)
        d = ImageDraw.Draw(m)
        for i, (px, py) in enumerate(pts):
            r = width*k/2 * (0.35 + 0.65*np.sin(np.pi*(i/len(pts))*0.85 + 0.15))
            d.ellipse([px-r, py-r, px+r, py+r], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(blur))
        img.alpha_composite(_layer(m, rgb(color), op * (.55 if dark else 1)))
    img.convert("RGB").save(path, quality=94)
    return path
