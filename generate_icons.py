#!/usr/bin/env python3
"""Generate PNG icons for the Snap Screenshot extension.

Design: rounded-square background with a blue→violet diagonal gradient,
overlaid with a clean white camera glyph. Rendered at 1024px and
downscaled for crisp anti-aliased edges at all required sizes.
"""

import os
from PIL import Image, ImageDraw, ImageFilter

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
os.makedirs(OUT_DIR, exist_ok=True)

MASTER = 1024
SIZES = [16, 32, 48, 128]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def render_master():
    size = MASTER
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Diagonal gradient (top-left → bottom-right)
    grad = Image.new("RGBA", (size, size))
    c1 = (90, 130, 255, 255)   # bright blue
    c2 = (155, 80, 230, 255)   # violet
    px = grad.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1))
            px[x, y] = lerp(c1, c2, t)

    # Rounded-square mask
    radius = int(size * 0.22)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=radius, fill=255
    )

    # Soft drop shadow under the rounded square
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle(
        (0, int(size * 0.02), size - 1, size - 1 + int(size * 0.02)),
        radius=radius,
        fill=(0, 0, 0, 70),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=size * 0.02))

    img = Image.alpha_composite(img, shadow)
    bg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg.paste(grad, (0, 0), mask)
    img = Image.alpha_composite(img, bg)

    # Camera glyph
    d = ImageDraw.Draw(img)
    cx, cy = size / 2, size / 2 + size * 0.02

    body_w = size * 0.66
    body_h = size * 0.44
    body_left = cx - body_w / 2
    body_top = cy - body_h / 2 + size * 0.04
    body_right = cx + body_w / 2
    body_bottom = cy + body_h / 2 + size * 0.04
    body_radius = int(size * 0.05)

    # Viewfinder hump on top
    hump_w = size * 0.22
    hump_h = size * 0.07
    hump_left = cx - hump_w / 2 - size * 0.06
    hump_right = cx - hump_w / 2 - size * 0.06 + hump_w
    hump_top = body_top - hump_h + 1
    hump_bottom = body_top + 2
    d.rounded_rectangle(
        (hump_left, hump_top, hump_right, hump_bottom),
        radius=int(size * 0.018),
        fill=(255, 255, 255, 255),
    )

    # Camera body
    d.rounded_rectangle(
        (body_left, body_top, body_right, body_bottom),
        radius=body_radius,
        fill=(255, 255, 255, 255),
    )

    # Lens — outer ring (cut from body) and inner aperture
    lens_r_outer = size * 0.16
    lens_r_inner = size * 0.115
    lcx, lcy = cx, cy + size * 0.05

    # Outer lens hole — colored ring drawn by punching with gradient sample
    # Punch a hole, then fill with gradient color sampled at center.
    grad_color = grad.getpixel((int(lcx), int(lcy)))
    d.ellipse(
        (lcx - lens_r_outer, lcy - lens_r_outer,
         lcx + lens_r_outer, lcy + lens_r_outer),
        fill=grad_color,
    )
    # Inner white ring boundary
    d.ellipse(
        (lcx - lens_r_inner, lcy - lens_r_inner,
         lcx + lens_r_inner, lcy + lens_r_inner),
        fill=(255, 255, 255, 255),
    )
    # Aperture (gradient color)
    ap_r = size * 0.085
    d.ellipse(
        (lcx - ap_r, lcy - ap_r, lcx + ap_r, lcy + ap_r),
        fill=grad_color,
    )
    # Highlight on aperture
    hl_r = size * 0.025
    hl_cx = lcx - size * 0.035
    hl_cy = lcy - size * 0.035
    d.ellipse(
        (hl_cx - hl_r, hl_cy - hl_r, hl_cx + hl_r, hl_cy + hl_r),
        fill=(255, 255, 255, 220),
    )

    # Shutter / flash dot (top right of body)
    flash_r = size * 0.022
    fcx = body_right - size * 0.06
    fcy = body_top + size * 0.06
    d.ellipse(
        (fcx - flash_r, fcy - flash_r, fcx + flash_r, fcy + flash_r),
        fill=grad_color,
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
