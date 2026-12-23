"""Matrix Rain — Lightweight interactive digital rain wallpaper.

Move your cursor over the desktop to illuminate and ripple nearby rain streams!
"""

import math
import random


def init(ctx):
    ctx._smooth_blit = False
    cell = max(8, ctx.width // 80)
    cols = max(1, ctx.width // cell)
    drops = []
    for i in range(cols):
        drops.append([
            random.uniform(-ctx.height, ctx.height),  # y head
            random.uniform(70.0, 210.0),              # speed px/s
            random.randint(6, 18),                    # trail length in cells
        ])
    ctx.state["cell"] = cell
    ctx.state["drops"] = drops
    ctx.clear(2, 6, 4)


def update(ctx):
    W, H = ctx.width, ctx.height
    cell = ctx.state["cell"]
    drops = ctx.state["drops"]
    ctx.fade(0.18)

    mx, my = ctx.mouse_x, ctx.mouse_y
    m_active = ctx.mouse_active
    rad = max(55.0, min(W, H) * 0.14)
    block = max(4, cell - 2)
    dt = ctx.dt

    for i, d in enumerate(drops):
        x = i * cell
        d[0] += d[1] * dt
        if d[0] - d[2] * cell > H:
            d[0] = random.uniform(-cell * 8, 0)
            d[1] = random.uniform(70.0, 210.0)

        head_y = int(d[0])
        near = False
        if m_active:
            dist = math.hypot(x - mx, head_y - my)
            if dist < rad:
                near = True
                # Gentle glow near cursor
                ctx.fill_rect(x, head_y, block, block, 220, 255, 240)
            else:
                ctx.fill_rect(x, head_y, block, block, 150, 255, 195)
        else:
            ctx.fill_rect(x, head_y, block, block, 150, 255, 195)

        tail_y = head_y - cell
        if near:
            ctx.fill_rect(x, tail_y, block, block, 40, 245, 210)
        else:
            ctx.fill_rect(x, tail_y, block, block, 25, 195, 105)
