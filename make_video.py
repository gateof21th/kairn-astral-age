#!/usr/bin/env python3
"""ASTRAL AGE - a 48 second vertical pilot for an 80s New Age space-magic
fantasy series, rendered end to end by this program.

Everything on screen and in the soundtrack is drawn / synthesised here:
nebula skies, a hooded traveller, a burning sigil, a chrome pyramid,
crystal fields, a bridge of light, a star portal - and a synth-pad score.
No borrowed footage, art or music.

Run:  python3 make_video.py            -> writes video.mp4 next to this file
      python3 make_video.py --preview  -> writes the 8 judge stills only
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 720, 1280
FPS = 24
SCENE_LEN = 6.0                      # seconds per scene
N_SCENES = 8
DURATION = SCENE_LEN * N_SCENES      # 48 s
HERE = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(1986)    # the year it all happened

# ---------------------------------------------------------------- palette
INDIGO   = (16, 10, 44)
VIOLET   = (58, 20, 96)
MAGENTA  = (214, 64, 168)
PINK     = (255, 158, 214)
CYAN     = (86, 232, 255)
TEAL     = (32, 178, 190)
GOLD     = (255, 205, 92)
CREAM    = (255, 240, 214)
CLOAK    = (24, 18, 58)
CLOAK_HI = (64, 48, 128)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def vgrad(w, h, top, bottom):
    t = np.linspace(0, 1, h)[:, None, None]
    top = np.array(top, float)[None, None, :]
    bottom = np.array(bottom, float)[None, None, :]
    arr = (top * (1 - t) + bottom * t).astype(np.uint8)
    return Image.fromarray(np.repeat(arr, w, axis=1), "RGB")

def add_glow(base, layer, blur=18, strength=1.0):
    """Screen-blend a blurred copy of `layer` (bright shapes on black)."""
    g = layer.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(base).astype(np.float32)
    b = np.asarray(g).astype(np.float32) * strength
    out = 255 - (255 - a) * (255 - b) / 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def glow_sprite(size, color, power=2.2):
    y, x = np.mgrid[0:size, 0:size]
    d = np.sqrt((x - size / 2) ** 2 + (y - size / 2) ** 2) / (size / 2)
    a = np.clip(1 - d, 0, 1) ** power
    arr = np.zeros((size, size, 4), np.uint8)
    for i in range(3):
        arr[..., i] = (a * color[i]).astype(np.uint8)
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")

def paste_glow(base, cx, cy, size, color, power=2.2):
    sp = glow_sprite(size, color, power)
    base.paste(sp, (int(cx - size / 2), int(cy - size / 2)), sp)

# ---------------------------------------------------------------- sky
def make_nebula(seed, hues):
    """Soft airbrushed nebula clouds on a transparent layer."""
    rng = np.random.default_rng(seed)
    layer = np.zeros((H, W, 4), np.float32)
    for _ in range(26):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H * 0.75)
        r = rng.uniform(90, 320)
        col = hues[rng.integers(0, len(hues))]
        y, x = np.mgrid[0:H, 0:W]
        d2 = ((x - cx) / r) ** 2 + ((y - cy) / (r * 0.62)) ** 2
        blob = np.exp(-d2 * 2.4) * rng.uniform(28, 74)
        for i in range(3):
            layer[..., i] += blob * col[i] / 255
        layer[..., 3] += blob
    img = Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA")
    return img.filter(ImageFilter.GaussianBlur(30))

STAR_SETS = []
for s in range(3):
    rng = np.random.default_rng(100 + s)
    STAR_SETS.append([(rng.uniform(0, W), rng.uniform(0, H * 0.9),
                       rng.uniform(0.6, 2.4), rng.uniform(0, 6.28))
                      for _ in range(150)])

def draw_stars(img, t, which=0, horizon=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r, ph in STAR_SETS[which]:
        if y > H * horizon:
            continue
        tw = 0.55 + 0.45 * math.sin(t * 1.7 + ph)
        c = (255, 250, 235, int(215 * tw))
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
        if r > 1.9:
            d.line([x - r * 3, y, x + r * 3, y], fill=(255, 250, 235, int(90 * tw)), width=1)
            d.line([x, y - r * 3, x, y + r * 3], fill=(255, 250, 235, int(90 * tw)), width=1)
    return img

def sky(seed, top, bottom, hues, t, stars=0):
    img = vgrad(W, H, top, bottom).convert("RGBA")
    img.alpha_composite(make_nebula(seed, hues))
    return draw_stars(img, t, stars)

# ---------------------------------------------------------------- characters
def traveller(h=430, staff=True, raise_arm=0.0):
    """The hooded traveller, drawn facing us: indigo cloak, gold trim,
    shadowed face with two ember eyes, crystal staff. Returns RGBA image."""
    w = int(h * 0.62)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = w // 2
    # cloak: flared silhouette
    cloak = [(cx, int(h * 0.16)), (cx + int(w * 0.16), int(h * 0.34)),
             (cx + int(w * 0.34), int(h * 0.97)), (cx - int(w * 0.34), int(h * 0.97)),
             (cx - int(w * 0.16), int(h * 0.34))]
    d.polygon([(x + 5, y) for x, y in cloak], fill=CYAN + (70,))     # cyan rim
    d.polygon([(x - 5, y) for x, y in cloak], fill=MAGENTA + (60,))  # magenta rim
    d.polygon(cloak, fill=CLOAK + (255,))
    # inner shading: lighter front panel
    panel = [(cx, int(h * 0.30)), (cx + int(w * 0.13), int(h * 0.97)),
             (cx - int(w * 0.13), int(h * 0.97))]
    d.polygon(panel, fill=CLOAK_HI + (120,))
    # gold trim down the front
    d.line([cx, int(h * 0.30), cx, int(h * 0.97)], fill=GOLD + (255,), width=max(2, h // 160))
    # hood
    hood_r = int(w * 0.21)
    hy = int(h * 0.17)
    d.ellipse([cx - hood_r, hy - hood_r, cx + hood_r, hy + hood_r], fill=CLOAK + (255,))
    d.ellipse([cx - hood_r, hy - hood_r, cx + hood_r, hy + hood_r], outline=GOLD + (200,), width=max(2, h // 200))
    face_r = int(hood_r * 0.62)
    d.ellipse([cx - face_r, hy - face_r + 4, cx + face_r, hy + face_r + 4], fill=(6, 4, 18, 255))
    eye_y = hy + 2
    for ex in (cx - face_r // 2, cx + face_r // 2):
        d.ellipse([ex - 3, eye_y - 3, ex + 3, eye_y + 3], fill=GOLD + (255,))
    # raised arm toward the staff
    if staff:
        sx = cx + int(w * 0.40)
        top_y = int(h * (0.06 - 0.10 * raise_arm))
        d.line([cx + int(w * 0.10), int(h * 0.40), sx, int(h * 0.30)], fill=CLOAK + (255,), width=max(4, h // 60))
        d.line([sx, h, sx, top_y], fill=(92, 64, 30, 255), width=max(3, h // 90))
        # crystal on top: a gold-set diamond
        cy = top_y - int(h * 0.045)
        r = int(h * 0.062)
        d.polygon([(sx, cy - r), (sx + r * 0.6, cy), (sx, cy + r), (sx - r * 0.6, cy)],
                  fill=CYAN + (255,), outline=CREAM + (255,))
    return img

def paste_traveller(img, cx, base_y, h=430, staff=True, raise_arm=0.0, glow=1.0):
    tr = traveller(h, staff, raise_arm)
    if glow:
        paste_glow(img, cx + int(h * 0.25), base_y - int(h * 0.97), int(h * 0.34), CYAN)
    img.alpha_composite(tr, (int(cx - tr.width / 2), int(base_y - h)))
    return img

# ---------------------------------------------------------------- set pieces
def ringed_planet(img, cx, cy, r, t):
    # soft halo behind everything
    paste_glow(img, cx, cy, r * 5, (150, 90, 210))
    d = ImageDraw.Draw(img, "RGBA")
    rw, rh = int(r * 1.9), int(r * 0.42)
    # back half of the ring (behind the planet)
    d.arc([cx - rw, cy - rh, cx + rw, cy + rh], 180, 360, fill=PINK + (200,), width=max(3, r // 12))
    d.arc([cx - rw * 0.8, cy - rh * 0.8, cx + rw * 0.8, cy + rh * 0.8], 180, 360,
          fill=CYAN + (150,), width=max(2, r // 20))
    # banded gas giant, bands clipped to the disc
    disc = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    dd = ImageDraw.Draw(disc)
    for i in range(28):
        y0 = (2 * r) * i / 28
        wave = math.sin(i * 1.3 + t * 0.4) * r * 0.02
        if i % 2:
            col = lerp((198, 122, 208), (96, 54, 152), i / 28)
        else:
            col = lerp((236, 172, 224), (124, 74, 174), i / 28)
        dd.rectangle([0, y0, 2 * r, y0 + (2 * r) / 28 + 1], fill=col + (255,))
        dd.line([0, y0 + wave, 2 * r, y0 - wave], fill=(255, 220, 240, 60), width=2)
    mask = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * r, 2 * r], fill=255)
    img.paste(disc, (cx - r, cy - r), Image.composite(disc, Image.new("RGBA", disc.size), mask))
    # terminator shading + rim
    shade = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([r * 0.7, -r * 0.4, 2 * r + r * 0.5, 2 * r], fill=(10, 4, 30, 110))
    img.paste(Image.composite(shade, Image.new("RGBA", shade.size), mask),
              (cx - r, cy - r), Image.composite(shade, Image.new("RGBA", shade.size), mask))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CREAM + (130,), width=2)
    # front half of the ring (crosses the planet's face)
    d.arc([cx - rw, cy - rh, cx + rw, cy + rh], 0, 180, fill=PINK + (220,), width=max(3, r // 12))
    d.arc([cx - rw * 0.8, cy - rh * 0.8, cx + rw * 0.8, cy + rh * 0.8], 0, 180,
          fill=CYAN + (170,), width=max(2, r // 20))
    return img

def sigil(img, cx, cy, r, t, color=GOLD, inner=CYAN):
    """A rotating ring of rune-marks around a triangle and circle."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rot = t * 12
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color + (255,), width=4)
    d.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82], outline=inner + (220,), width=2)
    for k in range(12):
        a = math.radians(rot + k * 30)
        x, y = cx + r * 0.91 * math.cos(a), cy + r * 0.91 * math.sin(a)
        d.line([x - 7 * math.cos(a), y - 7 * math.sin(a), x + 7 * math.cos(a), y + 7 * math.sin(a)],
               fill=color + (255,), width=4)
        if k % 3 == 0:
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=inner + (255,))
    tri = [(cx + r * 0.55 * math.cos(math.radians(rot * 0.6 + 90 + k * 120)),
            cy + r * 0.55 * math.sin(math.radians(rot * 0.6 + 90 + k * 120))) for k in range(3)]
    d.polygon(tri, outline=color + (255,), width=3)
    d.ellipse([cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16], fill=inner + (255,))
    img.alpha_composite(add_glow(img.convert("RGB"), layer.convert("RGB"), 10, 0.9).convert("RGBA"))
    img.alpha_composite(layer)
    return img

def crystal(img, cx, base_y, h, color, t, ph=0.0):
    wdt = h * 0.20
    sway = math.sin(t * 0.8 + ph) * 3
    pts = [(cx - wdt, base_y), (cx - wdt * 0.25, base_y - h * 0.72),
           (cx + sway, base_y - h), (cx + wdt * 0.35, base_y - h * 0.66),
           (cx + wdt, base_y)]
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon(pts, fill=color + (120,))
    d.polygon([(cx - wdt * 0.25, base_y), (cx + sway, base_y - h), (cx + wdt * 0.3, base_y)],
              fill=color + (190,))
    # cut-gem facets: bright spine, side facets and a white core
    d.line([cx + sway, base_y - h, cx, base_y], fill=CREAM + (230,), width=3)
    d.line([cx - wdt * 0.55, base_y - h * 0.06, cx + sway, base_y - h], fill=CREAM + (110,), width=2)
    d.line([cx + wdt * 0.6, base_y - h * 0.06, cx + sway, base_y - h], fill=CREAM + (110,), width=2)
    mid_y = base_y - h * 0.45
    d.line([cx - wdt * 0.62, mid_y, cx + wdt * 0.66, mid_y], fill=CREAM + (80,), width=2)
    d.polygon([(cx - wdt * 0.16, base_y), (cx + sway, base_y - h), (cx + wdt * 0.14, base_y)],
              fill=(255, 255, 255, 70))
    paste_glow(img, cx + sway, base_y - h, int(h * 0.5), color)
    return img

def ground_grid(img, horizon, color=CYAN, t=0.0, rows=11):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, horizon, W, H], fill=(10, 6, 30, 255))
    for i in range(rows):
        p = (i / rows) ** 1.7
        y = horizon + (H - horizon) * ((p + (t * 0.06) % (1 / rows)) % 1.0)
        a = int(40 + 160 * p)
        d.line([0, y, W, y], fill=color + (a,), width=2)
    for k in range(-8, 9):
        x0 = W / 2 + k * (W / 14)
        d.line([W / 2 + k * 18, horizon, x0 * 1.6 - W * 0.3, H], fill=color + (110,), width=2)
    return img

# ---------------------------------------------------------------- scenes
def scene1(t):   # the traveller under the ringed planet
    img = sky(11, INDIGO, VIOLET, [MAGENTA, VIOLET, (90, 60, 200)], t)
    ringed_planet(img, W // 2, 330, 120, t)
    img = ground_grid(img, 900, TEAL, t)
    paste_glow(img, W // 2, 1130, 700, MAGENTA)
    paste_traveller(img, W // 2, 1150, 470, raise_arm=0.15)
    return img

def scene2(t):   # the sigil ignites
    img = sky(22, (10, 6, 36), (44, 14, 84), [MAGENTA, (255, 120, 190), VIOLET], t, stars=1)
    pulse = 0.75 + 0.25 * math.sin(t * 2.2)
    sigil(img, W // 2, 360, int(215 * pulse), t)
    paste_glow(img, W // 2, 360, 620, GOLD)
    img = ground_grid(img, 940, MAGENTA, t)
    paste_traveller(img, W // 2, 1180, 560, raise_arm=0.4 + 0.6 * min(1, t / 2))
    return img

def scene3(t):   # the chrome pyramid rises
    img = sky(33, (24, 8, 52), (96, 24, 92), [MAGENTA, (255, 140, 90), VIOLET], t, stars=2)
    paste_glow(img, W // 2, 470, 760, (255, 150, 90))
    d = ImageDraw.Draw(img, "RGBA")
    rise = min(1.0, t / 3.5)
    apex = (W // 2, 880 - int(430 * rise))
    bl, br = (W // 2 - 265, 905), (W // 2 + 265, 905)
    d.polygon([apex, bl, (W // 2, 940)], fill=(168, 178, 205, 255))       # left chrome face
    d.polygon([apex, (W // 2, 940), br], fill=(96, 104, 148, 255))        # right chrome face
    for i in range(7):  # chrome bands, alternating mirror and shadow
        p = i / 7
        y = apex[1] + (905 - apex[1]) * p
        band_col = CREAM if i % 2 == 0 else (70, 78, 116)
        d.line([apex[0] - 265 * p, y, apex[0] + 265 * p, y], fill=band_col + (190,), width=3)
    d.line([apex, bl], fill=CYAN + (255,), width=3)
    d.line([apex, br], fill=MAGENTA + (255,), width=3)
    d.ellipse([apex[0] - 10, apex[1] - 26, apex[0] + 10, apex[1] - 6], fill=GOLD + (255,))
    img = ground_grid(img, 905, CYAN, t)
    paste_traveller(img, 120, 1210, 300)
    return img

def scene4(t):   # crystal fields
    img = sky(44, (8, 14, 40), (20, 60, 84), [TEAL, CYAN, (70, 120, 220)], t, stars=1)
    img = ground_grid(img, 930, TEAL, t)
    for cx, hh, col, ph in [(90, 380, CYAN, 0), (190, 260, TEAL, 2), (560, 430, (150, 120, 255), 1),
                            (650, 300, CYAN, 3), (350, 210, TEAL, 4)]:
        crystal(img, cx, 1010, hh, col, t, ph)
    paste_glow(img, W // 2, 1150, 560, TEAL)
    paste_traveller(img, W // 2, 1170, 380)
    return img

def scene5(t):   # the bridge of light
    img = sky(55, INDIGO, (70, 20, 110), [MAGENTA, VIOLET, (255, 120, 200)], t)
    d = ImageDraw.Draw(img, "RGBA")
    # floating temple island, high in the sky with clear air beneath it
    ix, iy = W // 2, 356
    d.polygon([(ix - 185, iy), (ix + 185, iy), (ix + 54, iy + 116), (ix - 54, iy + 116)],
              fill=(38, 28, 80, 255), outline=CYAN + (140,))
    d.polygon([(ix - 92, iy), (ix, iy - 168), (ix + 92, iy)], fill=(56, 42, 116, 255),
              outline=GOLD + (160,))
    d.rectangle([ix - 50, iy - 86, ix + 50, iy], fill=(70, 54, 138, 255))
    for gx in (-32, 0, 32):  # temple columns
        d.line([ix + gx, iy - 80, ix + gx, iy - 4], fill=GOLD + (200,), width=4)
    d.ellipse([ix - 16, iy - 132, ix + 16, iy - 100], fill=GOLD + (255,))
    paste_glow(img, ix, iy - 116, 250, GOLD)
    paste_glow(img, ix, iy + 70, 380, VIOLET)
    # bridge: a stair of glowing light-discs rising from the plain to the isle
    steps = 7
    top_y = iy + 128
    for k in range(steps):
        p = k / (steps - 1)
        y = 1120 - (1120 - top_y) * (p ** 1.35)
        wdt = 320 * (1 - p) + 104
        bob = math.sin(t * 1.4 + k * 0.9) * 4
        col = lerp(CYAN, GOLD, p)
        d.ellipse([W / 2 - wdt / 2, y + bob - 12, W / 2 + wdt / 2, y + bob + 12],
                  fill=col + (70,), outline=col + (235,), width=3)
        paste_glow(img, W // 2, int(y + bob), int(wdt * 0.8), col)
    # light rails tracing the stair's path up to the island
    d.line([W / 2 - 196, 1120, ix - 120, top_y + 6], fill=CYAN + (120,), width=2)
    d.line([W / 2 + 196, 1120, ix + 120, top_y + 6], fill=CYAN + (120,), width=2)
    img = ground_grid(img, 1090, VIOLET, t)
    paste_traveller(img, W // 2, 1215, 360)
    return img

def scene6(t):   # the star portal
    img = sky(66, (6, 4, 26), (30, 10, 66), [VIOLET, MAGENTA, (80, 60, 220)], t, stars=2)
    cx, cy, r = W // 2, 470, 235
    for rr, col, wd in [(r, GOLD, 6), (int(r * 0.8), CYAN, 4), (int(r * 0.58), MAGENTA, 4)]:
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col + (255,), width=wd)
    paste_glow(img, cx, cy, 560, VIOLET)
    paste_glow(img, cx, cy, 300, CYAN)
    sigil(img, cx, cy, int(r * 0.8), t, color=CYAN, inner=GOLD)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=CREAM + (255,))
    img = ground_grid(img, 950, VIOLET, t)
    paste_traveller(img, W // 2, 1170, 430, raise_arm=0.8)
    return img

def scene7(t):   # through the portal: tunnel of light
    img = vgrad(W, H, (8, 4, 30), (40, 12, 80)).convert("RGBA")
    cx, cy = W // 2, H // 2
    for k in range(14):
        p = ((k / 14) + t * 0.14) % 1.0
        r = int(30 + p * 620)
        col = [CYAN, MAGENTA, GOLD, VIOLET][k % 4]
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([cx - r, cy - r * 1.35, cx + r, cy + r * 1.35], outline=col + (int(60 + 190 * p),), width=3)
    for k in range(10):  # orbiting chrome spheres
        a = t * 0.9 + k * 0.63
        rr = 190 + 60 * math.sin(t + k)
        x, y = cx + rr * math.cos(a), cy + rr * 0.7 * math.sin(a)
        r = 16 + 8 * math.sin(a)
        if r > 4:
            d = ImageDraw.Draw(img, "RGBA")
            d.ellipse([x - r, y - r, x + r, y + r], fill=(170, 182, 210, 255))
            d.ellipse([x - r * 0.6, y - r * 0.7, x, y - r * 0.1], fill=CREAM + (200,))
    draw_stars(img, t, 0)
    paste_traveller(img, W // 2, 1090, 400, raise_arm=0.5)
    return img

def scene8(t):   # bookend: twin suns rise, the sigil completes
    img = sky(11, (26, 12, 54), (150, 52, 110), [MAGENTA, (255, 140, 120), GOLD], t)
    d = ImageDraw.Draw(img, "RGBA")
    rise = min(1.0, t / 4)
    for cx, r, col in [(215, 62, (255, 170, 92)), (505, 46, (255, 205, 120))]:
        cy = 960 - int(190 * rise)
        paste_glow(img, cx, cy, r * 6, col)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    sigil(img, W // 2, 330, 150, t)
    img = ground_grid(img, 900, GOLD, t)
    paste_traveller(img, W // 2, 1150, 470, raise_arm=0.3 + 0.7 * min(1, t / 3))
    return img

SCENES = [scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8]

def frame_at(time_s):
    idx = min(N_SCENES - 1, int(time_s // SCENE_LEN))
    local = time_s - idx * SCENE_LEN
    img = SCENES[idx](local)
    # 0.8 s crossfade into the next scene
    if local > SCENE_LEN - 0.8 and idx < N_SCENES - 1:
        p = (local - (SCENE_LEN - 0.8)) / 0.8
        nxt = SCENES[idx + 1](local - SCENE_LEN).convert("RGB")
        img = Image.blend(img.convert("RGB"), nxt, p).convert("RGBA")
    # gentle vignette
    return img.convert("RGB")

# ---------------------------------------------------------------- audio
def synth_audio(path, seconds=DURATION, sr=22050):
    """New Age synth pads + a slow crystal arpeggio, all synthesised."""
    n = int(seconds * sr)
    tt = np.arange(n) / sr
    out = np.zeros(n)
    # chord loop: Cmaj9 - G/B - Am9 - Fmaj9 (dreamy, unhurried)
    chords = [[130.81, 196.00, 246.94, 293.66, 329.63],
              [123.47, 185.00, 246.94, 293.66, 392.00],
              [110.00, 164.81, 261.63, 329.63, 493.88],
              [87.31, 174.61, 261.63, 349.23, 440.00]]
    chord_len = seconds / len(chords)
    for ci, chord in enumerate(chords):
        start = int(ci * chord_len * sr)
        end = int((ci + 1) * chord_len * sr + sr * 1.5)
        end = min(end, n)
        seg = np.zeros(end - start)
        lt = np.arange(end - start) / sr
        for f in chord:
            env = np.minimum(1, lt / 2.5) * np.exp(-np.maximum(0, lt - chord_len) / 2.0)
            seg += 0.16 * env * (np.sin(2 * np.pi * f * lt) + 0.4 * np.sin(2 * np.pi * f * 2 * lt)
                                 + 0.15 * np.sin(2 * np.pi * f * 3.01 * lt))
        out[start:end] += seg
    # crystal arpeggio: pentatonic sparkle, one note every 0.75 s
    scale = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 783.99, 659.25]
    for i in range(int(seconds / 0.75)):
        f = scale[i % len(scale)] * (2 if i % 16 >= 12 else 1)
        s = int(i * 0.75 * sr)
        ln = int(sr * 1.1)
        if s + ln > n:
            ln = n - s
        lt = np.arange(ln) / sr
        out[s:s + ln] += 0.10 * np.exp(-lt * 3.2) * np.sin(2 * np.pi * f * lt)
    # sub root swell
    out += 0.10 * np.sin(2 * np.pi * 65.41 * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 24))
    out *= np.minimum(1, tt / 1.5) * np.minimum(1, (seconds - tt) / 2.5)
    out = np.clip(out / (np.max(np.abs(out)) + 1e-9) * 0.85, -1, 1)
    stereo = np.stack([out, out * 0.96], axis=1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

# ---------------------------------------------------------------- main
def main():
    if "--preview" in sys.argv:
        for i in range(8):
            t = (i + 0.5) * DURATION / 8
            frame_at(t).save(os.path.join(HERE, f"preview-{i}.png"))
        print("previews written")
        return
    frames_dir = os.path.join(HERE, "_frames")
    os.makedirs(frames_dir, exist_ok=True)
    total = int(DURATION * FPS)
    for f in range(total):
        frame_at(f / FPS).save(os.path.join(frames_dir, f"f{f:04d}.png"))
        if f % 200 == 0:
            print(f"frame {f}/{total}", flush=True)
    wav = os.path.join(HERE, "_score.wav")
    synth_audio(wav)
    out = os.path.join(HERE, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y",
                    "-framerate", str(FPS), "-i", os.path.join(frames_dir, "f%04d.png"),
                    "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    "-c:a", "aac", "-shortest", out], check=True)
    print(out)

if __name__ == "__main__":
    main()
