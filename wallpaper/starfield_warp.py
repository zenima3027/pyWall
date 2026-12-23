"""Starfield Warp — Interactive 3D parallax starfield wallpaper.

Move your cursor to steer the warp tunnel. Hold left mouse button on the desktop to boost speed!
"""

import random

STAR_COUNT = 320


def init(ctx):
    ctx._smooth_blit = False
    stars = []
    for _ in range(STAR_COUNT):
        stars.append([
            random.uniform(-1.2, 1.2),  # x
            random.uniform(-1.0, 1.0),  # y
            random.uniform(0.08, 1.5),  # z
            random.uniform(0.0, 1.0),   # tint
        ])
    ctx.state["stars"] = stars
    ctx.clear(3, 5, 12)


def update(ctx):
    W, H = ctx.width, ctx.height
    cx, cy = W * 0.5, H * 0.5
    if ctx.mouse_active:
        cx += (ctx.mouse_x - W * 0.5) * 0.45
        cy += (ctx.mouse_y - H * 0.5) * 0.45

    ctx.fade(0.24)

    speed = (1.65 if ctx.mouse_down else 0.42) * ctx.dt
    scale = min(W, H) * 0.55

    for s in ctx.state["stars"]:
        ox = s[0] / s[2] * scale + cx
        oy = s[1] / s[2] * scale + cy
        s[2] -= speed
        if s[2] <= 0.04:
            s[0] = random.uniform(-1.2, 1.2)
            s[1] = random.uniform(-1.0, 1.0)
            s[2] = random.uniform(1.1, 1.6)
            continue

        nx = s[0] / s[2] * scale + cx
        ny = s[1] / s[2] * scale + cy

        if nx < -10 or nx >= W + 10 or ny < -10 or ny >= H + 10:
            s[0] = random.uniform(-1.2, 1.2)
            s[1] = random.uniform(-1.0, 1.0)
            s[2] = random.uniform(1.1, 1.6)
            continue

        bright = min(1.0, (1.6 - s[2]) * 0.85)
        tint = s[3]
        r = int((170 + 85 * tint) * bright)
        g = int((205 + 45 * (1.0 - tint)) * bright)
        b = int(255 * bright)

        if ctx.mouse_down:
            ctx.draw_line(ox, oy, nx, ny, r, g, b, additive=True)
        else:
            sz = 2 if s[2] < 0.55 else 1
            ctx.fill_rect(nx, ny, sz, sz, r, g, b)
