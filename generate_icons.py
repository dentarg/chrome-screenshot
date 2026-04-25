#!/usr/bin/env python3
"""Generate PNG icons for the Snap Screenshot extension.

Retro design: warm cream rounded-square background with a classic
black-leatherette + chrome rangefinder camera, a multi-ring lens, and
a small red shutter accent. Rendered at 1024px and downscaled.
"""

import os
from PIL import Image, ImageDraw, ImageFilter

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
os.makedirs(OUT_DIR, exist_ok=True)

MASTER = 1024
SIZES = [16, 32, 48, 128]

# Palette
CREAM       = (243, 226, 188, 255)   # background
CREAM_DARK  = (224, 200, 156, 255)   # subtle vignette edge
LEATHER     = (38, 34, 32, 255)      # camera body
LEATHER_HI  = (62, 56, 52, 255)      # leather highlight
CHROME      = (228, 228, 232, 255)   # top plate
CHROME_HI   = (252, 252, 254, 255)
CHROME_LO   = (170, 170, 178, 255)
LENS_OUT    = (28, 26, 26, 255)
LENS_RING   = (180, 180, 188, 255)
LENS_GLASS  = (40, 56, 70, 255)
LENS_SHEEN  = (200, 220, 235, 230)
RED         = (200, 50, 48, 255)
RED_HI      = (236, 96, 88, 255)
SHADOW      = (0, 0, 0, 90)


def render_master():
    size = MASTER
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Rounded-square mask
    radius = int(size * 0.22)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=radius, fill=255
    )

    # Soft drop shadow
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (0, int(size * 0.025), size - 1, size - 1 + int(size * 0.025)),
        radius=radius,
        fill=SHADOW,
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=size * 0.022))
    img = Image.alpha_composite(img, shadow)

    # Cream background with subtle radial vignette
    bg = Image.new("RGBA", (size, size), CREAM)
    vignette = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    steps = 60
    for i in range(steps):
        t = i / steps
        r = int(size * (0.55 + 0.5 * t))
        a = int(50 * t)
        vd.ellipse(
            (size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r),
            outline=(CREAM_DARK[0], CREAM_DARK[1], CREAM_DARK[2], a),
            width=int(size * 0.012),
        )
    bg = Image.alpha_composite(bg, vignette)

    composed = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    composed.paste(bg, (0, 0), mask)
    img = Image.alpha_composite(img, composed)

    d = ImageDraw.Draw(img)
    cx, cy = size / 2, size / 2

    # ---- Camera body (leatherette) ----
    body_w = size * 0.74
    body_h = size * 0.50
    body_left = cx - body_w / 2
    body_top = cy - body_h / 2 + size * 0.05
    body_right = cx + body_w / 2
    body_bottom = cy + body_h / 2 + size * 0.05
    body_radius = int(size * 0.045)

    # Chrome top plate (extends slightly above leather body)
    top_h = size * 0.13
    top_left = body_left + size * 0.005
    top_right = body_right - size * 0.005
    top_top = body_top - size * 0.005
    top_bottom = top_top + top_h

    # Leather body
    d.rounded_rectangle(
        (body_left, body_top + top_h * 0.55, body_right, body_bottom),
        radius=body_radius,
        fill=LEATHER,
    )
    # Subtle leather highlight band (top edge of leather)
    d.rectangle(
        (body_left + size * 0.02,
         body_top + top_h * 0.55,
         body_right - size * 0.02,
         body_top + top_h * 0.55 + size * 0.012),
        fill=LEATHER_HI,
    )

    # Chrome top plate
    chrome_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cd = ImageDraw.Draw(chrome_layer)
    cd.rounded_rectangle(
        (top_left, top_top, top_right, top_bottom),
        radius=int(size * 0.025),
        fill=CHROME,
    )
    # Chrome gradient (top highlight, bottom shade)
    grad = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    band_top = int(top_top)
    band_bot = int(top_bottom)
    for y in range(band_top, band_bot):
        t = (y - band_top) / max(1, band_bot - band_top)
        if t < 0.5:
            tt = t / 0.5
            col = (
                int(CHROME_HI[0] * (1 - tt) + CHROME[0] * tt),
                int(CHROME_HI[1] * (1 - tt) + CHROME[1] * tt),
                int(CHROME_HI[2] * (1 - tt) + CHROME[2] * tt),
                90,
            )
        else:
            tt = (t - 0.5) / 0.5
            col = (
                int(CHROME[0] * (1 - tt) + CHROME_LO[0] * tt),
                int(CHROME[1] * (1 - tt) + CHROME_LO[1] * tt),
                int(CHROME[2] * (1 - tt) + CHROME_LO[2] * tt),
                90,
            )
        gd.line([(int(top_left), y), (int(top_right), y)], fill=col)
    chrome_layer = Image.alpha_composite(chrome_layer, grad)
    img = Image.alpha_composite(img, chrome_layer)
    d = ImageDraw.Draw(img)

    # Viewfinder window (rectangular, on chrome, left side)
    vf_w = size * 0.11
    vf_h = size * 0.055
    vf_left = top_left + size * 0.045
    vf_top = top_top + (top_h - vf_h) / 2
    d.rounded_rectangle(
        (vf_left, vf_top, vf_left + vf_w, vf_top + vf_h),
        radius=int(size * 0.012),
        fill=LENS_GLASS,
        outline=(20, 20, 22, 255),
        width=max(2, int(size * 0.004)),
    )
    # Tiny rangefinder window
    rf_w = size * 0.045
    rf_h = size * 0.045
    rf_left = vf_left + vf_w + size * 0.025
    rf_top = vf_top + (vf_h - rf_h) / 2
    d.ellipse(
        (rf_left, rf_top, rf_left + rf_w, rf_top + rf_h),
        fill=LENS_GLASS,
        outline=(20, 20, 22, 255),
        width=max(2, int(size * 0.004)),
    )

    # Shutter button (red, top right of chrome)
    sb_r = size * 0.034
    sb_cx = top_right - size * 0.06
    sb_cy = top_top + top_h / 2
    # Chrome collar
    collar_r = sb_r + size * 0.018
    d.ellipse(
        (sb_cx - collar_r, sb_cy - collar_r, sb_cx + collar_r, sb_cy + collar_r),
        fill=CHROME_LO,
    )
    # Red button
    d.ellipse(
        (sb_cx - sb_r, sb_cy - sb_r, sb_cx + sb_r, sb_cy + sb_r),
        fill=RED,
    )
    # Highlight on red
    d.ellipse(
        (sb_cx - sb_r * 0.55, sb_cy - sb_r * 0.7,
         sb_cx - sb_r * 0.05, sb_cy - sb_r * 0.2),
        fill=RED_HI,
    )

    # Film advance knob (small chrome cylinder, right of shutter)
    # (Skip — keeps icon legible at 16px.)

    # ---- Lens (centered, lower body) ----
    lcx = cx
    lcy = body_top + top_h * 0.55 + (body_bottom - (body_top + top_h * 0.55)) / 2 + size * 0.02

    # Outer lens barrel
    r1 = size * 0.20
    d.ellipse((lcx - r1, lcy - r1, lcx + r1, lcy + r1), fill=LENS_OUT)
    # Chrome ring
    r2 = size * 0.175
    d.ellipse(
        (lcx - r2, lcy - r2, lcx + r2, lcy + r2),
        fill=CHROME,
    )
    # Inner barrel
    r3 = size * 0.15
    d.ellipse((lcx - r3, lcy - r3, lcx + r3, lcy + r3), fill=LENS_OUT)
    # Aperture-ring detail (thin chrome)
    r4 = size * 0.128
    d.ellipse(
        (lcx - r4, lcy - r4, lcx + r4, lcy + r4),
        outline=LENS_RING,
        width=max(2, int(size * 0.008)),
    )
    # Glass element
    r5 = size * 0.105
    d.ellipse((lcx - r5, lcy - r5, lcx + r5, lcy + r5), fill=LENS_GLASS)
    # Glass sheen (curved highlight)
    sheen = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    sd.pieslice(
        (lcx - r5, lcy - r5, lcx + r5, lcy + r5),
        start=200, end=320, fill=LENS_SHEEN,
    )
    # Mask sheen to inner glass only
    glass_mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(glass_mask).ellipse(
        (lcx - r5 + size * 0.012, lcy - r5 + size * 0.012,
         lcx + r5 - size * 0.012, lcy + r5 - size * 0.012),
        fill=255,
    )
    img.paste(sheen, (0, 0), glass_mask)
    d = ImageDraw.Draw(img)
    # Bright catchlight
    cl_r = size * 0.022
    cl_cx = lcx - size * 0.045
    cl_cy = lcy - size * 0.045
    d.ellipse(
        (cl_cx - cl_r, cl_cy - cl_r, cl_cx + cl_r, cl_cy + cl_r),
        fill=(255, 255, 255, 235),
    )

    return img


def main():
    master = render_master()
    master.save(os.path.join(OUT_DIR, "icon.png"))
    for s in SIZES:
        resized = master.resize((s, s), Image.LANCZOS)
        resized.save(os.path.join(OUT_DIR, f"icon{s}.png"))
        print(f"wrote icons/icon{s}.png")


if __name__ == "__main__":
    main()
