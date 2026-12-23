"""Ripple Wave — Interactive neon mesh & cursor ripples wallpaper.

Move your cursor to bend the luminous grid. Click anywhere on the desktop for a ripple burst!
"""

import math


def init(ctx):
    ctx._smooth_blit = False
    ctx.state["ripples"] = []
    ctx.clear(6, 5, 14)


def update(ctx):
    W, H = ctx.width, ctx.height
    t = ctx.t
    ripples = ctx.state["ripples"]

    if ctx.clicked:
        ripples.append([ctx.mouse_x, ctx.mouse_y, t])
        if len(ripples) > 6:
            ripples.pop(0)

    # Prune old ripples
    ripples[:] = [rp for rp in ripples if t - rp[2] < 3.0]

    ctx.clear(6, 5, 14)

    spacing = max(24, int(round(min(W, H) / 20)))
    cols = W // spacing + 1
    rows = H // spacing + 1
    mx, my = ctx.mouse_x, ctx.mouse_y
    m_active = ctx.mouse_active
    m_rad = min(W, H) * 0.24
    sin = math.sin
    hypot = math.hypot

    for r in range(rows):
        by = r * spacing
        for c in range(cols):
            bx = c * spacing
            wave = sin(bx * 0.015 + t * 1.4) * 5.0 + sin(by * 0.018 - t * 1.1) * 5.0
            dx = 0.0
            dy = wave
            boost = 0.0

            if m_active:
                ddx = bx - mx
                ddy = by - my
                dist = hypot(ddx, ddy)
                if 1.0 < dist < m_rad:
                    f = (1.0 - dist / m_rad)
                    push = f * f * 22.0
                    dx += (ddx / dist) * push
                    dy += (ddy / dist) * push
                    boost += f

            for rx, ry, rt in ripples:
                age = t - rt
                dist = hypot(bx - rx, by - ry)
                ring_r = age * min(W, H) * 0.42
                diff = abs(dist - ring_r)
                if diff < 45.0:
                    amp = (1.0 - diff / 45.0) * (1.0 - age / 3.0)
                    dy -= amp * 18.0
                    boost += amp * 1.3

            px = int(bx + dx)
            py = int(by + dy)
            energy = min(1.0, boost + (wave + 10.0) * 0.025)
            red = int(45 + 205 * energy)
            grn = int(85 + 145 * energy)
            blu = int(175 + 80 * energy)
            sz = 4 if boost > 0.25 else 3
            ctx.fill_rect(px, py, sz, sz, red, grn, blu)
