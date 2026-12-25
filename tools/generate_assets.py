#!/usr/bin/env python3
"""generate_assets.py – PixelExpedition WatchFace asset generator."""

import os, math
from PIL import Image, ImageDraw, ImageFont

OUT = r"E:\VS Code app\PixelExpeditionWatchFace\app\src\main\res\drawable"
SS = 4


def _font(paths, sz):
    for p in paths:
        if os.path.isfile(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


EN_B = ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/consolab.ttf",
        "C:/Windows/Fonts/segoeuib.ttf"]
TC_B = ["C:/Windows/Fonts/msjhbd.ttc", "C:/Windows/Fonts/msjh.ttc"]


def _new(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def _down(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


def _pt_in_poly(px, py, poly):
    n = len(poly)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def _deg2xy(cx, cy, r, deg):
    a = math.radians(deg - 90)
    return cx + r * math.cos(a), cy + r * math.sin(a)


# ── dial_bezel ────────────────────────────────────────────────────────

def gen_dial():
    W, H = 450, 450
    img = _new(W, H)
    d = ImageDraw.Draw(img)
    cx, cy = 225.0, 225.0

    # outer ring
    r_out = (219 + 0.8) * SS
    r_in = (219 - 0.8) * SS
    d.ellipse([cx * SS - r_out, cy * SS - r_out, cx * SS + r_out, cy * SS + r_out],
              outline="#9E7B42", width=max(1, int(round(1.6 * SS))))

    # 60 tick marks
    for i in range(60):
        deg = i * 6.0
        if i % 5 == 0:
            length, lw, col = 9.0, 1.8, "#B38B4D"
        else:
            length, lw, col = 4.5, 1.0, "#6E5631"
        r1 = 219.0 - 1.0
        r2 = r1 - length
        x1, y1 = _deg2xy(cx, cy, r1, deg)
        x2, y2 = _deg2xy(cx, cy, r2, deg)
        d.line([x1 * SS, y1 * SS, x2 * SS, y2 * SS], fill=col,
               width=max(1, int(round(lw * SS))))

    # dense ticks 162°–198° every 2°
    deg = 162.0
    while deg <= 198.0:
        r1 = 219.0 - 1.0
        length = 7.0 if abs(deg - 180) < 3 else 5.0
        r2 = r1 - length
        x1, y1 = _deg2xy(cx, cy, r1, deg)
        x2, y2 = _deg2xy(cx, cy, r2, deg)
        d.line([x1 * SS, y1 * SS, x2 * SS, y2 * SS], fill="#9E7B42",
               width=max(1, int(round(0.8 * SS))))
        deg += 2.0

    # numbers at r ≈ 199
    f11 = _font(EN_B, 11 * SS)
    for txt, ang in [("60", 0), ("50", 300), ("40", 240), ("20", 120)]:
        nx, ny = _deg2xy(cx, cy, 199.0, ang)
        bb = d.textbbox((0, 0), txt, font=f11)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text((nx * SS - tw / 2 - bb[0], ny * SS - th / 2 - bb[1]),
               txt, fill="#9A8663", font=f11)

    # PIXEL text at bottom centre y ≈ 422
    f10 = _font(EN_B, 10 * SS)
    gap = int(2 * SS)
    chars = list("PIXEL")
    widths = []
    for c in chars:
        bb = d.textbbox((0, 0), c, font=f10)
        widths.append(bb[2] - bb[0])
    total_w = sum(widths) + gap * (len(chars) - 1)
    sx = cx * SS - total_w / 2
    ty = 422 * SS
    # black mask behind text
    d.rectangle([sx - 6 * SS, ty - 3 * SS, sx + total_w + 6 * SS, ty + 14 * SS],
                fill=(0, 0, 0, 255))
    px = sx
    for c, cw in zip(chars, widths):
        bb = d.textbbox((0, 0), c, font=f10)
        d.text((px - bb[0], ty - bb[1]), c, fill="#A8A29E", font=f10)
        px += cw + gap

    # two vertical separator lines y=316..364
    for sx in [166.0, 284.0]:
        d.line([sx * SS, 316 * SS, sx * SS, 364 * SS], fill="#1E242C",
               width=max(1, int(round(1 * SS))))

    return _down(img, W, H)


# ── world_map ─────────────────────────────────────────────────────────

def gen_world_map():
    W, H = 220, 74
    img = _new(W, H)
    d = ImageDraw.Draw(img)

    polys = [
        # Greenland
        [(-55,82),(-20,82),(-18,76),(-22,70),(-42,60),(-50,62),(-55,70),(-58,78)],
        # North America (mainland + Alaska)
        [(-168,72),(-140,72),(-120,73),(-95,74),(-80,72),(-62,62),(-52,48),
         (-68,44),(-80,30),(-82,25),(-98,18),(-105,22),(-118,34),(-125,50),
         (-148,62),(-165,62)],
        # South America
        [(-82,12),(-60,12),(-35,-2),(-35,-20),(-40,-30),(-52,-35),(-65,-55),
         (-75,-48),(-72,-18),(-78,0)],
        # Europe
        [(-10,72),(40,72),(45,62),(40,48),(30,38),(25,35),(5,36),(-10,42),
         (-10,55)],
        # Africa (incl. Arabian Peninsula)
        [(-18,37),(10,37),(32,32),(44,30),(52,25),(42,12),(30,-2),(35,-20),
         (28,-35),(18,-35),(12,-20),(8,0),(-18,15)],
        # Asia (Russia, India, SE Asia)
        [(40,72),(180,72),(170,62),(145,50),(142,35),(120,22),(105,15),
         (95,8),(80,8),(75,22),(68,28),(55,28),(45,40),(40,48),(45,62)],
        # Japan
        [(130,45),(145,45),(146,33),(140,30),(130,33)],
        # Australia
        [(114,-12),(153,-12),(154,-28),(148,-39),(138,-36),(128,-32),
         (115,-34),(114,-22)],
        # New Zealand
        [(166,-35),(178,-35),(178,-48),(168,-47)],
        # Madagascar
        [(44,-12),(50,-16),(50,-26),(44,-24)],
        # Indonesia (Sumatra / Java / Borneo simplified)
        [(95,7),(120,7),(130,0),(120,-8),(105,-6),(95,0)],
    ]

    for gx in range(4, 217, 3):
        for gy in range(4, 71, 3):
            lon = (gx - 110) / 220.0 * 360.0
            lat = 90.0 - (gy / 74.0) * 180.0
            hit = False
            for poly in polys:
                if _pt_in_poly(lon, lat, poly):
                    hit = True
                    break
            if hit:
                t = gy / 74.0
                r_c = int(0xD6 + (0xE8 - 0xD6) * (1 - t))
                g_c = int(0x94 + (0xAD - 0x94) * (1 - t))
                b_c = int(0x3A + (0x52 - 0x3A) * (1 - t))
                col = (r_c, g_c, b_c, 255)
                rr = 1.1 * SS
                d.ellipse([gx * SS - rr, gy * SS - rr, gx * SS + rr, gy * SS + rr],
                          fill=col)

    return _down(img, W, H)


# ── sun_dot ───────────────────────────────────────────────────────────

def gen_sun_dot():
    W, H = 18, 18
    img = _new(W, H)
    d = ImageDraw.Draw(img)
    cx, cy = 9.0, 9.0
    # glow rings from r=8 down to r=4
    for ri in range(80, 39, -1):
        r = ri / 10.0
        t = (r - 4.0) / 4.0          # 1 at outer, 0 at inner
        alpha = int(20 + (150 - 20) * (1 - t))
        d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
                  fill=(0xF5, 0x9E, 0x0B, alpha))
    # solid inner
    rr = 3.8 * SS
    d.ellipse([cx * SS - rr, cy * SS - rr, cx * SS + rr, cy * SS + rr],
              fill=(0xFE, 0xF0, 0x8A, 255))
    return _down(img, W, H)


# ── icon_bell ─────────────────────────────────────────────────────────

def gen_icon_bell():
    W, H = 18, 18
    img = _new(W, H)
    d = ImageDraw.Draw(img)
    col = "#38BDF8"
    cx = 9.0
    # top ring
    r = 1.5 * SS
    d.ellipse([cx * SS - r, 2 * SS - r, cx * SS + r, 2 * SS + r], outline=col,
              width=max(1, int(round(1.2 * SS))))
    # bell body (trapezoid-ish with rounded bottom)
    pts = [(cx - 4, 5), (cx + 4, 5), (cx + 6, 13), (cx - 6, 13)]
    d.polygon([(x * SS, y * SS) for x, y in pts], fill=col)
    # rounded bottom arc
    d.arc([(cx - 6) * SS, 9 * SS, (cx + 6) * SS, 17 * SS], 0, 180, fill=col,
          width=max(1, int(round(2.5 * SS))))
    # bottom rim line
    d.line([(cx - 7) * SS, 14 * SS, (cx + 7) * SS, 14 * SS], fill=col,
           width=max(1, int(round(1.5 * SS))))
    # clapper dot
    rr = 1.2 * SS
    d.ellipse([cx * SS - rr, 16 * SS - rr, cx * SS + rr, 16 * SS + rr], fill=col)
    return _down(img, W, H)


# ── dot-matrix helpers ────────────────────────────────────────────────

def _dot_matrix_icon(matrix, W, H, col="#E87A35", cell=1.8):
    rows = len(matrix)
    cols_l = max(len(r) for r in matrix)
    img = _new(W, H)
    d = ImageDraw.Draw(img)
    ox = (W - cols_l * cell) / 2.0
    oy = (H - rows * cell) / 2.0
    rr = (cell / 2.0) * SS
    for ri, row in enumerate(matrix):
        for ci, v in enumerate(row):
            if v:
                px = ox + ci * cell + cell / 2.0
                py = oy + ri * cell + cell / 2.0
                d.ellipse([px * SS - rr, py * SS - rr, px * SS + rr, py * SS + rr],
                          fill=col)
    return _down(img, W, H)


def gen_icon_hr():
    m = [
        [0,1,1,0,0,0,1,1,0],
        [1,1,1,1,0,1,1,1,1],
        [1,1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1],
        [0,1,1,1,1,1,1,1,0],
        [0,0,1,1,1,1,1,0,0],
        [0,0,0,1,1,1,0,0,0],
    ]
    return _dot_matrix_icon(m, 24, 20)


def gen_icon_steps():
    # left foot (higher), right foot (lower)
    m = [
        [0,1,1,0,0,0,1,1,0],
        [1,1,1,0,0,0,1,1,1],
        [1,1,1,0,0,0,1,1,1],
        [0,1,1,0,0,0,0,1,1],
        [0,0,0,0,0,0,1,1,1],
        [0,0,0,0,0,0,1,1,0],
        [0,0,0,0,0,0,0,1,0],
    ]
    return _dot_matrix_icon(m, 24, 20)


def gen_icon_kcal():
    m = [
        [0,0,0,1,0,0,0],
        [0,0,1,1,1,0,0],
        [0,1,1,0,1,1,0],
        [1,1,0,0,0,1,1],
        [1,1,0,0,0,1,1],
        [0,1,1,0,1,1,0],
        [0,0,1,1,1,0,0],
    ]
    return _dot_matrix_icon(m, 24, 20)


# ── 7-segment digit rendering ────────────────────────────────────────

def _seg_polys():
    """Return dict of segment name → polygon points in a 56×84 space."""
    # key coordinates (before italic skew)
    L, R = 6.0, 50.0
    T, M, B = 6.0, 42.0, 78.0
    TH = 9.0          # segment thickness
    GAP = 2.5         # gap between segments
    ht = TH / 2.0

    def h_seg(y):
        """Horizontal segment centred at y."""
        return [
            (L + ht, y - ht),
            (R - ht, y - ht),
            (R, y),
            (R - ht, y + ht),
            (L + ht, y + ht),
            (L, y),
        ]

    def v_seg(x, y1, y2):
        """Vertical segment from y1 to y2 at x."""
        return [
            (x - ht, y1 + ht),
            (x, y1),
            (x + ht, y1 + ht),
            (x + ht, y2 - ht),
            (x, y2),
            (x - ht, y2 - ht),
        ]

    return {
        'a': h_seg(T),
        'b': v_seg(R, T + GAP, M - GAP / 2),
        'c': v_seg(R, M + GAP / 2, B - GAP),
        'd': h_seg(B),
        'e': v_seg(L, M + GAP / 2, B - GAP),
        'f': v_seg(L, T + GAP, M - GAP / 2),
        'g': h_seg(M),
    }


_SEG_MAP = {
    '0': "abcdef",
    '1': "bc",
    '2': "abdeg",
    '3': "abcdg",
    '4': "bcfg",
    '5': "acdfg",
    '6': "acdefg",
    '7': "abc",
    '8': "abcdefg",
    '9': "abcdfg",
}

# Italic skew: shift x by factor proportional to (maxY - y)
_SKEW = 0.035   # ~2–3 px over 84 px height


def _skew_x(x, y):
    return x + (84.0 - y) * _SKEW


def _draw_seg7(d, segs_on, col, ox=0, oy=0):
    polys = _seg_polys()
    for name in "abcdefg":
        if name not in segs_on:
            continue
        pts = [(ox + _skew_x(px, py), oy + py) for px, py in polys[name]]
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=col)


def gen_seg7_digit(digit):
    W, H = 56, 84
    img = _new(W, H)
    d = ImageDraw.Draw(img)
    segs = _SEG_MAP[str(digit)]
    _draw_seg7(d, segs, "#F1F5F9")
    return _down(img, W, H)


def gen_seg7_colon():
    W, H = 24, 84
    img = _new(W, H)
    d = ImageDraw.Draw(img)
    col = "#BAE6FD"
    sz = 9.0
    for cy in [28.0, 56.0]:
        cx = 12.0
        r = sz / 2.0
        # rounded square via polygon approximation (octagon)
        pts = []
        for k in range(8):
            a = math.radians(k * 45 - 22.5)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=col)
    return _down(img, W, H)


def gen_seg7_ghost():
    W, H = 248, 84
    img = _new(W, H)
    d = ImageDraw.Draw(img)
    col = "#12171F"
    # layout: 56 + 56 + 24 + 56 + 56 = 248
    offsets = [0, 56, 112, 136, 192]
    for ox in offsets[:2]:
        _draw_seg7(d, "abcdefg", col, ox=ox)
    # colon dots at offset 112
    sz = 9.0
    r = sz / 2.0
    for cy in [28.0, 56.0]:
        cx = 112 + 12.0
        pts = []
        for k in range(8):
            a = math.radians(k * 45 - 22.5)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=col)
    for ox in offsets[3:]:
        _draw_seg7(d, "abcdefg", col, ox=ox)
    return _down(img, W, H)


# ── preview ───────────────────────────────────────────────────────────

def gen_preview(assets):
    W, H = 450, 450
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 255))

    def paste(name, x, y):
        a = assets[name]
        img.paste(a, (int(x * SS), int(y * SS)), a)

    # layer images
    paste("dial_bezel", 0, 0)
    paste("world_map", 115, 38)
    paste("sun_dot", 216, 72)
    paste("icon_bell", 312, 104)

    d = ImageDraw.Draw(img)

    # ── top-left weather ──
    f21 = _font(EN_B, 21 * SS)
    txt = "19°"
    bb = d.textbbox((0, 0), txt, font=f21)
    tw = (bb[2] - bb[0]) / SS
    d.text(((80 - tw) * SS, 56 * SS), txt, fill="#FFFFFF", font=f21)

    f13 = _font(EN_B, 13 * SS)
    txt2 = "19°/29°"
    bb2 = d.textbbox((0, 0), txt2, font=f13)
    tw2 = (bb2[2] - bb2[0]) / SS
    d.text(((80 - tw2) * SS, 78 * SS), txt2, fill="#CBD5E1", font=f13)

    # ── centre-top date ──
    f15 = _font(EN_B, 15 * SS)
    for txt, y in [("2026-09-07", 114), ("週一 33", 135)]:
        bb = d.textbbox((0, 0), txt, font=f15)
        tw = (bb[2] - bb[0]) / SS
        th = (bb[3] - bb[1]) / SS
        d.text(((225 - tw / 2) * SS, (y - th / 2) * SS), txt, fill="#FFFFFF", font=f15)

    f12 = _font(EN_B, 12 * SS)
    txt = "MON"
    bb = d.textbbox((0, 0), txt, font=f12)
    tw = (bb[2] - bb[0]) / SS
    th = (bb[3] - bb[1]) / SS
    d.text(((225 - tw / 2) * SS, (156 - th / 2) * SS), txt, fill="#4ADE80", font=f12)

    # ── top-right sunrise/sunset ──
    for txt, y, col in [("05:39", 126, "#FFFFFF"), ("18:16", 150, "#CBD5E1")]:
        bb = d.textbbox((0, 0), txt, font=f15)
        tw = (bb[2] - bb[0]) / SS
        th = (bb[3] - bb[1]) / SS
        d.text(((400 - tw) * SS, (y - th / 2) * SS), txt, fill=col, font=f15)

    # ── left steps bar ──
    bx, by, bw, bh = 56, 190, 8, 94
    d.rectangle([bx * SS, by * SS, (bx + bw) * SS, (by + bh) * SS], fill="#262C36")
    fill_h = int(bh * 0.70)
    d.rectangle([bx * SS, (by + bh - fill_h) * SS,
                 (bx + bw) * SS, (by + bh) * SS], fill="#E2F1FF")

    # ── centre time ──
    paste("seg7_ghost", 101, 195)
    digit_seq = ['2', '0', ':', '1', '5']
    tx = 101
    for ch in digit_seq:
        if ch == ':':
            paste("seg7_colon", tx, 195)
            tx += 24
        else:
            paste(f"seg7_{ch}", tx, 195)
            tx += 56

    # ── right readiness bar ──
    bx2, by2, bw2, bh2 = 386, 188, 8, 94
    d.rectangle([bx2 * SS, by2 * SS, (bx2 + bw2) * SS, (by2 + bh2) * SS], fill="#262C36")
    fill_h2 = int(bh2 * 0.78)
    d.rectangle([bx2 * SS, (by2 + bh2 - fill_h2) * SS,
                 (bx2 + bw2) * SS, (by2 + bh2) * SS], fill="#34D399")

    # ── bottom three columns ──
    f16 = _font(EN_B, 16 * SS)
    f10b = _font(EN_B, 10 * SS)
    cols = [
        (120, "icon_hr", "83", "HR"),
        (225, "icon_steps", "3604", "STEPS"),
        (330, "icon_kcal", "1909", "KCAL"),
    ]
    for cx_c, icon_name, val, label in cols:
        paste(icon_name, cx_c - 12, 306)
        # value
        bb = d.textbbox((0, 0), val, font=f16)
        tw = (bb[2] - bb[0]) / SS
        th = (bb[3] - bb[1]) / SS
        d.text(((cx_c - tw / 2) * SS, (330 - th / 2) * SS), val, fill="#FFFFFF", font=f16)
        # label
        bb = d.textbbox((0, 0), label, font=f10b)
        tw = (bb[2] - bb[0]) / SS
        th = (bb[3] - bb[1]) / SS
        d.text(((cx_c - tw / 2) * SS, (354 - th / 2) * SS), label, fill="#9CA3AF", font=f10b)

    # ── bottom battery bar ──
    bx3, by3, bw3, bh3 = 145, 378, 160, 5
    d.rectangle([bx3 * SS, by3 * SS, (bx3 + bw3) * SS, (by3 + bh3) * SS], fill="#262C36")
    fill_w = int(bw3 * 0.64)
    d.rectangle([bx3 * SS, by3 * SS, (bx3 + fill_w) * SS, (by3 + bh3) * SS], fill="#CBD5E1")

    f14 = _font(EN_B, 14 * SS)
    txt = "64%"
    bb = d.textbbox((0, 0), txt, font=f14)
    tw = (bb[2] - bb[0]) / SS
    th = (bb[3] - bb[1]) / SS
    d.text(((225 - tw / 2) * SS, (386 - th / 2) * SS), txt, fill="#FFFFFF", font=f14)

    return _down(img, W, H)


# ── main ──────────────────────────────────────────────────────────────

def main():
    os.makedirs(OUT, exist_ok=True)

    assets = {}

    # 1. dial_bezel
    img = gen_dial()
    assets["dial_bezel"] = img
    img.save(os.path.join(OUT, "dial_bezel.png"))

    # 2. world_map
    img = gen_world_map()
    assets["world_map"] = img
    img.save(os.path.join(OUT, "world_map.png"))

    # 3. sun_dot
    img = gen_sun_dot()
    assets["sun_dot"] = img
    img.save(os.path.join(OUT, "sun_dot.png"))

    # 4. icon_bell
    img = gen_icon_bell()
    assets["icon_bell"] = img
    img.save(os.path.join(OUT, "icon_bell.png"))

    # 5–7. dot-matrix icons
    for name, fn in [("icon_hr", gen_icon_hr), ("icon_steps", gen_icon_steps),
                      ("icon_kcal", gen_icon_kcal)]:
        img = fn()
        assets[name] = img
        img.save(os.path.join(OUT, f"{name}.png"))

    # 8. seg7 digits 0–9
    for d in range(10):
        key = f"seg7_{d}"
        img = gen_seg7_digit(d)
        assets[key] = img
        img.save(os.path.join(OUT, f"{key}.png"))

    # colon
    img = gen_seg7_colon()
    assets["seg7_colon"] = img
    img.save(os.path.join(OUT, "seg7_colon.png"))

    # ghost
    img = gen_seg7_ghost()
    assets["seg7_ghost"] = img
    img.save(os.path.join(OUT, "seg7_ghost.png"))

    # 9. preview
    img = gen_preview(assets)
    img.save(os.path.join(OUT, "preview.png"))

    # ── report ──
    all_files = sorted(os.listdir(OUT))
    for fn in all_files:
        fp = os.path.join(OUT, fn)
        if not fn.endswith(".png"):
            continue
        im = Image.open(fp)
        sz = os.path.getsize(fp)
        print(f"{fn}  {im.size[0]}x{im.size[1]}  {sz} bytes")


if __name__ == "__main__":
    main()
