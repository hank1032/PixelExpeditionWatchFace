#!/usr/bin/env python3
"""generate_assets.py - PixelExpedition WatchFace asset generator."""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE = Path(r"E:\VS Code app\PixelExpeditionWatchFace")
OUT_DIR = BASE / "app" / "src" / "main" / "res" / "drawable"
GEOJSON_PATH = BASE / "tools" / "ne_110m_land.geojson"

SS = 4


def ensure_output_dir():
    OUT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Font loader
# ---------------------------------------------------------------------------
_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\consolab.ttf",
]


def load_bold_font(size):
    for fp in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(fp, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def save_png(img, name):
    path = OUT_DIR / name
    img.save(str(path), "PNG")
    sz = path.stat().st_size
    print(f"{name}  {img.size[0]}x{img.size[1]}  {sz} bytes")


# ===================================================================
# 1. world_map.png  (244x82 RGBA)
# ===================================================================
def generate_world_map():
    W, H = 244, 82
    W_SS, H_SS = W * SS, H * SS  # 976, 328

    with open(str(GEOJSON_PATH), "r", encoding="utf-8") as f:
        geo = json.load(f)

    LON_MIN, LON_MAX = -175.0, 180.0
    LAT_TOP, LAT_BOT = 82.0, -56.0

    def lon_to_x(lon):
        return (lon - LON_MIN) / (LON_MAX - LON_MIN) * W_SS

    def lat_to_y(lat):
        return (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * H_SS

    mask = Image.new("L", (W_SS, H_SS), 0)
    md = ImageDraw.Draw(mask)

    for feature in geo.get("features", []):
        geom = feature.get("geometry", {})
        gtype = geom.get("type", "")
        coords = geom.get("coordinates", [])

        polygons = []
        if gtype == "Polygon":
            polygons.append(coords)
        elif gtype == "MultiPolygon":
            polygons.extend(coords)

        for poly in polygons:
            # Check if entire polygon is below lat -56 (Antarctica)
            all_below = True
            for ring in poly:
                for pt in ring:
                    if pt[1] >= LAT_BOT:
                        all_below = False
                        break
                if not all_below:
                    break
            if all_below:
                continue

            # Outer ring (index 0) - fill white
            outer = poly[0]
            pts_outer = [(lon_to_x(p[0]), lat_to_y(p[1])) for p in outer]
            md.polygon(pts_outer, fill=255)

            # Holes (index >= 1) - fill black
            for hole in poly[1:]:
                pts_hole = [(lon_to_x(p[0]), lat_to_y(p[1])) for p in hole]
                md.polygon(pts_hole, fill=0)

    canvas = Image.new("RGBA", (W_SS, H_SS), (0, 0, 0, 0))
    cd = ImageDraw.Draw(canvas)

    step = 8
    r_dot = 2.9
    c_top = hex_to_rgb("#F0B654")
    c_bot = hex_to_rgb("#C67B26")
    center_x = W_SS / 2.0
    bright_zone = W_SS * 0.18

    for y in range(2, H_SS - 2):
        t = y / float(H_SS)
        r_base = int(c_top[0] + (c_bot[0] - c_top[0]) * t)
        g_base = int(c_top[1] + (c_bot[1] - c_top[1]) * t)
        b_base = int(c_top[2] + (c_bot[2] - c_top[2]) * t)

        for x in range(0, W_SS, step):
            if mask.getpixel((x, y)) > 128:
                rr, gg, bb = r_base, g_base, b_base
                if abs(x - center_x) < bright_zone:
                    rr = min(255, rr + 12)
                    gg = min(255, gg + 12)
                    bb = min(255, bb + 12)
                cd.ellipse(
                    [x - r_dot, y - r_dot, x + r_dot, y + r_dot],
                    fill=(rr, gg, bb, 255),
                )

    final = canvas.resize((W, H), Image.Resampling.LANCZOS)
    save_png(final, "world_map.png")


# ===================================================================
# 2. dial_bezel.png  (450x450 RGBA)
# ===================================================================
def generate_dial_bezel():
    W, H = 450, 450
    WS, HS = W * SS, H * SS  # 1800, 1800

    img = Image.new("RGBA", (WS, HS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cx_s, cy_s = 225.0 * SS, 225.0 * SS

    def polar(r_px, deg):
        rad = math.radians(deg)
        x = cx_s + r_px * SS * math.sin(rad)
        y = cy_s - r_px * SS * math.cos(rad)
        return x, y

    # Outer ring: radius 220.5, linewidth 1.6, color #A38148
    r_out = 220.5 * SS
    lw_out = int(round(1.6 * SS))
    col_outer = hex_to_rgb("#A38148") + (255,)
    d.ellipse(
        [cx_s - r_out, cy_s - r_out, cx_s + r_out, cy_s + r_out],
        outline=col_outer, width=lw_out,
    )

    # Inner shadow ring: radius 218.0, linewidth 1.0, color #3D301B
    r_in = 218.0 * SS
    lw_in = int(round(1.0 * SS))
    col_inner = hex_to_rgb("#3D301B") + (255,)
    d.ellipse(
        [cx_s - r_in, cy_s - r_in, cx_s + r_in, cy_s + r_in],
        outline=col_inner, width=lw_in,
    )

    # 180 tactical tick marks (every 2 degrees)
    for deg_i in range(180):
        deg = float(deg_i * 2)
        if 156.0 <= deg <= 204.0:
            continue

        is_major = (int(round(deg)) % 30 == 0)
        is_mid = (not is_major) and (int(round(deg)) % 10 == 0)

        if is_major:
            length, lw, col = 10.5, 1.8, hex_to_rgb("#C49F5E") + (255,)
        elif is_mid:
            length, lw, col = 7.5, 1.2, hex_to_rgb("#9E7D48") + (255,)
        else:
            length, lw, col = 4.5, 0.8, hex_to_rgb("#6E5734") + (255,)

        r_start = 218.5 * SS
        r_end = (218.5 - length) * SS
        x1, y1 = polar(r_start / SS, deg)
        x2, y2 = polar(r_end / SS, deg)
        d.line([x1, y1, x2, y2], fill=col, width=int(round(lw * SS)))

    # Bottom ruler ticks (156.0 to 204.0 step 1.5)
    n_steps = int(round((204.0 - 156.0) / 1.5)) + 1
    for i in range(n_steps):
        deg = 156.0 + i * 1.5
        if 172.0 <= deg <= 188.0:
            continue

        length = 6.0
        # Longer ticks near specific angles
        for special in [160.0, 165.0, 170.0, 190.0, 195.0, 200.0]:
            if abs(deg - special) < 0.76:
                length = 8.0
                break

        r_start = 218.5 * SS
        r_end = (218.5 - length) * SS
        x1, y1 = polar(r_start / SS, deg)
        x2, y2 = polar(r_end / SS, deg)
        col = hex_to_rgb("#9E7D48") + (255,)
        d.line([x1, y1, x2, y2], fill=col, width=int(round(0.9 * SS)))

    # Arc-rotated tick numbers at radius 200px
    font_bezel = load_bold_font(11 * SS)
    col_num = hex_to_rgb("#A6906A") + (255,)

    labels = [
        ("60", 0.0, 0.0),
        ("50", 300.0, 60.0),
        ("40", 240.0, -60.0),
        ("20", 180.0, 60.0),
    ]

    for text, deg, rot_ccw in labels:
        bbox = font_bezel.getbbox(text)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pad = 4 * SS
        tc = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
        td = ImageDraw.Draw(tc)
        td.text((pad - bbox[0], pad - bbox[1]), text, font=font_bezel, fill=col_num)

        rotated = tc.rotate(rot_ccw, expand=True, resample=Image.Resampling.BICUBIC)

        px, py = polar(200.0, deg)
        ox = int(round(px - rotated.width / 2.0))
        oy = int(round(py - rotated.height / 2.0))
        img.alpha_composite(rotated, (ox, oy))

    # "PIXEL" text at bottom center (x=225, y=429)
    font_pix = load_bold_font(10 * SS)
    col_pix = hex_to_rgb("#B0A89F") + (255,)
    extra_gap = 2.5 * SS

    char_widths = []
    for ch in "PIXEL":
        bb = font_pix.getbbox(ch)
        char_widths.append(bb[2] - bb[0])

    total_w = sum(char_widths) + extra_gap * (len("PIXEL") - 1)
    start_x = 225.0 * SS - total_w / 2.0
    y_base = 429.0 * SS

    cur_x = start_x
    for idx, ch in enumerate("PIXEL"):
        bb = font_pix.getbbox(ch)
        d.text((cur_x - bb[0], y_base), ch, font=font_pix, fill=col_pix)
        cur_x += char_widths[idx] + extra_gap

    # Three-column separator lines
    col_sep = hex_to_rgb("#1B2028") + (255,)
    lw_sep = int(round(1.0 * SS))
    d.line([166.0 * SS, 312.0 * SS, 166.0 * SS, 364.0 * SS], fill=col_sep, width=lw_sep)
    d.line([284.0 * SS, 312.0 * SS, 284.0 * SS, 364.0 * SS], fill=col_sep, width=lw_sep)

    final = img.resize((W, H), Image.Resampling.LANCZOS)
    save_png(final, "dial_bezel.png")


# ===================================================================
# 3. Seven-segment digit display
# ===================================================================
def _skew_x(x_orig, y_orig, top_y, bot_y):
    """Apply right-skew: +3px at top, -3px at bottom (linear interpolation)."""
    t = (y_orig - top_y) / (bot_y - top_y)
    return x_orig + 3.0 * (1.0 - 2.0 * t)


def _hex_seg(cx, cy, hw, hh, ch):
    """Classic 45-degree chamfered hexagon for a seven-segment segment."""
    return [
        (cx - hw + ch, cy - hh),
        (cx + hw - ch, cy - hh),
        (cx + hw, cy - hh + ch),
        (cx + hw, cy + hh - ch),
        (cx + hw - ch, cy + hh),
        (cx - hw + ch, cy + hh),
        (cx - hw, cy + hh - ch),
        (cx - hw, cy - hh + ch),
    ]


def _draw_seg7(canvas, digit_x, digit, color):
    """Draw one seven-segment digit on a 4x supersampled canvas."""
    d = ImageDraw.Draw(canvas)

    # Target (1x) geometry
    L, R = 5.0, 59.0
    T, B = 4.0, 98.0
    W_D, H_D = R - L, B - T  # 54, 94

    thk = 12.5
    gap = 2.2
    chf = 3.0

    mid_x = (L + R) / 2.0
    mid_y = (T + B) / 2.0

    # Segment half-lengths and centers (in 1x coords)
    h_half = W_D / 2.0 - thk / 2.0 - gap
    v_half = H_D / 4.0 - thk / 2.0 - gap * 1.5

    seg_defs = {
        'a': (mid_x, T + thk / 2.0, h_half, thk / 2.0),
        'g': (mid_x, mid_y, h_half, thk / 2.0),
        'd': (mid_x, B - thk / 2.0, h_half, thk / 2.0),
        'f': (L + thk / 2.0, mid_y - v_half / 2.0 - gap * 0.5, thk / 2.0, v_half),
        'b': (R - thk / 2.0, mid_y - v_half / 2.0 - gap * 0.5, thk / 2.0, v_half),
        'e': (L + thk / 2.0, mid_y + v_half / 2.0 + gap * 0.5, thk / 2.0, v_half),
        'c': (R - thk / 2.0, mid_y + v_half / 2.0 + gap * 0.5, thk / 2.0, v_half),
    }

    digit_map = {
        0: "abcdef",
        1: "bc",
        2: "abdeg",
        3: "abcdg",
        4: "bcfg",
        5: "acdfg",
        6: "acdefg",
        7: "abc",
        8: "abcdefg",
        9: "abcdfg",
    }

    active = digit_map.get(digit, "")

    for seg_name in active:
        cx1, cy1, hw1, hh1 = seg_defs[seg_name]
        pts_1x = []
        for px, py in _hex_seg(cx1, cy1, hw1, hh1, chf):
            sx = _skew_x(px, py, T, B)
            pts_1x.append((sx * SS, py * SS))
        d.polygon(pts_1x, fill=color)


def generate_seg7_digits():
    col_on = hex_to_rgb("#F4F8FF") + (255,)

    for digit in range(10):
        W, H = 64, 102
        img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        _draw_seg7(img, 0, digit, col_on)
        final = img.resize((W, H), Image.Resampling.LANCZOS)
        save_png(final, f"seg7_{digit}.png")


def generate_seg7_colon():
    W, H = 26, 102
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    col = hex_to_rgb("#CCFBF1") + (255,)
    cx_s = 13.0 * SS
    dot_r = 5.5 * SS  # radius for 11x11 square -> half = 5.5
    corner_r = 2.2 * SS

    for cy_1x in [34.0, 68.0]:
        cy_s = cy_1x * SS
        x0 = cx_s - dot_r
        y0 = cy_s - dot_r
        x1 = cx_s + dot_r
        y1 = cy_s + dot_r
        d.rounded_rectangle([x0, y0, x1, y1], radius=corner_r, fill=col)

    final = img.resize((W, H), Image.Resampling.LANCZOS)
    save_png(final, "seg7_colon.png")


def generate_seg7_ghost():
    W, H = 282, 102
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))

    col_ghost = hex_to_rgb("#1E2733") + (255,)

    # Draw four "8" digits at x offsets 0, 64, 154, 218
    for x_off in [0, 64, 154, 218]:
        _draw_seg7(img, x_off, 8, col_ghost)

    # Draw colon at x offset 128
    d = ImageDraw.Draw(img)
    col_c = hex_to_rgb("#1E2733") + (255,)
    cx_s = (128.0 + 13.0) * SS
    dot_r = 5.5 * SS
    corner_r = 2.2 * SS

    for cy_1x in [34.0, 68.0]:
        cy_s = cy_1x * SS
        d.rounded_rectangle(
            [cx_s - dot_r, cy_s - dot_r, cx_s + dot_r, cy_s + dot_r],
            radius=corner_r, fill=col_c,
        )

    # Downscale to 1x first
    final = img.resize((W, H), Image.Resampling.LANCZOS)

    # Apply 2px dither grid mask: reduce alpha for pixels where (x%2==1 and y%2==1)
    pixels = final.load()
    for y in range(H):
        for x in range(W):
            if x % 2 == 1 and y % 2 == 1:
                r, g, b, a = pixels[x, y]
                pixels[x, y] = (r, g, b, int(a * 0.35))

    save_png(final, "seg7_ghost.png")


# ===================================================================
# 4. Dot-matrix orange icons (28x24 RGBA)
# ===================================================================
def _draw_dot_matrix(canvas_1x, pattern, color, dot_spacing=2.1, dot_radius=0.85):
    """Draw a dot-matrix icon on a 1x canvas."""
    d = ImageDraw.Draw(canvas_1x)
    rows = len(pattern)
    cols = max(len(row) for row in pattern) if pattern else 0

    total_w = (cols - 1) * dot_spacing + 2 * dot_radius
    total_h = (rows - 1) * dot_spacing + 2 * dot_radius

    ox = (28.0 - total_w) / 2.0 + dot_radius
    oy = (24.0 - total_h) / 2.0 + dot_radius

    for ry, row in enumerate(pattern):
        for rx, val in enumerate(row):
            if val:
                cx = ox + rx * dot_spacing
                cy = oy + ry * dot_spacing
                d.ellipse(
                    [cx - dot_radius, cy - dot_radius,
                     cx + dot_radius, cy + dot_radius],
                    fill=color,
                )


def generate_icons():
    col_orange = hex_to_rgb("#F08238") + (255,)

    # Heart icon (11x9)
    heart = [
        [0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0],
        [0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
        [0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0],
        [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
        [0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
    ]

    # Footsteps icon (11x9) - left foot higher, right foot lower
    steps = [
        [0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0],
        [0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0],
        [0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]

    # Flame icon (11x9) - pointed top, full bottom, dark holes inside
    flame = [
        [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0],
        [0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0],
        [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0],
        [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0],
        [1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0],
        [1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 0],
        [0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0],
        [0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0],
    ]

    for name, pattern in [("icon_hr.png", heart),
                          ("icon_steps.png", steps),
                          ("icon_kcal.png", flame)]:
        W, H = 28, 24
        img_1x = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _draw_dot_matrix(img_1x, pattern, col_orange)

        # Supersample: upscale, then downscale for smooth edges
        big = img_1x.resize((W * SS, H * SS), Image.Resampling.NEAREST)
        final = big.resize((W, H), Image.Resampling.LANCZOS)
        save_png(final, name)


# ===================================================================
# 5. sun_dot.png and icon_bell.png (18x18 RGBA)
# ===================================================================
def generate_sun_dot():
    W, H = 18, 18
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cx_s, cy_s = 9.0 * SS, 9.0 * SS

    # Outer glow: radius 8.2 to 4.0 px, color #F59E0B, alpha 15->165
    col_glow = hex_to_rgb("#F59E0B")
    steps = 60
    for i in range(steps):
        t = i / float(steps - 1)
        r_px = 8.2 - (8.2 - 4.0) * t
        alpha = int(15 + (165 - 15) * t)
        r_s = r_px * SS
        d.ellipse(
            [cx_s - r_s, cy_s - r_s, cx_s + r_s, cy_s + r_s],
            fill=col_glow + (alpha,),
        )

    # Center solid: radius 3.9px, color #FEF08A, alpha 255
    col_center = hex_to_rgb("#FEF08A")
    r_c = 3.9 * SS
    d.ellipse(
        [cx_s - r_c, cy_s - r_c, cx_s + r_c, cy_s + r_c],
        fill=col_center + (255,),
    )

    final = img.resize((W, H), Image.Resampling.LANCZOS)
    save_png(final, "sun_dot.png")


def generate_bell():
    W, H = 18, 18
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    col = hex_to_rgb("#38BDF8") + (255,)
    lw = int(round(1.2 * SS))

    # Top ring (small circle at top of bell)
    ring_cx, ring_cy = 9.0 * SS, 2.5 * SS
    ring_r = 1.2 * SS
    d.ellipse(
        [ring_cx - ring_r, ring_cy - ring_r, ring_cx + ring_r, ring_cy + ring_r],
        outline=col, width=lw,
    )

    # Bell body: trapezoid-ish shape using arc and lines
    # Top of bell body at y=4.5, bottom at y=13.5
    top_y = 4.5 * SS
    bot_y = 13.5 * SS
    top_hw = 2.0 * SS   # half-width at top
    bot_hw = 6.0 * SS   # half-width at bottom
    bell_cx = 9.0 * SS

    # Bell sides (lines from top to bottom, slightly curved outward)
    n_pts = 30
    for side in [-1, 1]:
        pts = []
        for i in range(n_pts + 1):
            t = i / float(n_pts)
            y = top_y + (bot_y - top_y) * t
            # Quadratic curve: narrow at top, wide at bottom
            hw = top_hw + (bot_hw - top_hw) * (t ** 0.7)
            x = bell_cx + side * hw
            pts.append((x, y))
        d.line(pts, fill=col, width=lw)

    # Bottom rim (horizontal line)
    d.line(
        [bell_cx - bot_hw, bot_y, bell_cx + bot_hw, bot_y],
        fill=col, width=lw,
    )

    # Clapper (small circle at bottom)
    clap_cx, clap_cy = 9.0 * SS, 15.5 * SS
    clap_r = 1.3 * SS
    d.ellipse(
        [clap_cx - clap_r, clap_cy - clap_r, clap_cx + clap_r, clap_cy + clap_r],
        fill=col,
    )

    final = img.resize((W, H), Image.Resampling.LANCZOS)
    save_png(final, "icon_bell.png")


# ===================================================================
# Main
# ===================================================================
def main():
    ensure_output_dir()

    print("Generating assets...")
    print("=" * 60)

    generate_world_map()
    generate_dial_bezel()
    generate_seg7_digits()
    generate_seg7_colon()
    generate_seg7_ghost()
    generate_icons()
    generate_sun_dot()
    generate_bell()

    print("=" * 60)
    print("All 19 assets generated successfully.")


if __name__ == "__main__":
    main()
