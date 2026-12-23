"""Particle Photo — Interactive pixelized particle photo wallpaper.

Faithful Python port of particle photo.html:
- Loads any photo you select in PyWall (PNG/JPG/BMP/GIF) via native Windows GDI+.
- If no photo is selected yet, renders a glowing neon procedural scene.
- Particles swirl into place from below with staggered row timing and sparkles.
- Move your cursor across the desktop to twirl particles in a smooth cyclone.
- Click on the desktop to replay the swirl-in animation!
"""

import math
import random

# Match the user's particle photo dark backdrop (#040203)
BG_R, BG_G, BG_B = 4, 2, 3
TAU = 6.283185307179586
PI = 3.141592653589793


def _generate_fallback_scene(cols, rows):
    """Create a glowing cosmic sunset-pink & cyan geometric wave image when no photo is set."""
    data = []
    cx = cols * 0.5
    cy = rows * 0.48
    scale = min(cols, rows) * 0.34
    for y in range(rows):
        ny = (y - cy) / max(1.0, scale)
        for x in range(cols):
            nx = (x - cx) / max(1.0, scale)
            dist = math.hypot(nx, ny)
            # Soft glowing neon ring + diagonal aurora gradient
            wave = math.sin(nx * 2.2 + ny * 1.4) * 0.5 + 0.5
            ring = math.exp(-((dist - 0.85) ** 2) * 14.0)
            core = math.exp(-(dist * dist) * 1.8)
            glow = max(ring, core * 0.72)
            if glow < 0.08:
                # Sparse ambient stars
                if random.random() < 0.018:
                    v = random.randint(150, 240)
                    data.append((x, y, v, int(v * 0.85), 255))
                continue
            r = int(min(255, 255 * (0.45 + 0.55 * wave) * glow + core * 90))
            g = int(min(255, 105 * (0.35 + 0.65 * (1.0 - wave)) * glow + ring * 130))
            b = int(min(255, 210 * glow + (1.0 - wave) * 95 * ring))
            data.append((x, y, r, g, b))
    return data


def init(ctx):
    W, H = ctx.width, ctx.height
    big = max(W, H)
    # Particle cell size S scaled nicely for lightweight smooth animation (~3000-6000 particles)
    S = max(4, int(round(big / 130.0)))
    cols = max(1, W // S)
    rows = max(1, H // S)

    raw_pixels = []
    if ctx.photo_path:
        img = ctx.load_image(ctx.photo_path, max_w=cols, max_h=rows, cover=False)
        if img is not None:
            iw, ih, rgba = img
            ox = (cols - iw) // 2
            oy = (rows - ih) // 2
            idx = 0
            for y in range(ih):
                for x in range(iw):
                    r = rgba[idx]
                    g = rgba[idx + 1]
                    b = rgba[idx + 2]
                    a = rgba[idx + 3]
                    idx += 4
                    if a < 40:
                        continue
                    # Skip near-pure-black background pixels so particles stay crisp & fast
                    if r + g + b < 18:
                        continue
                    raw_pixels.append((ox + x, oy + y, r, g, b))

    if not raw_pixels:
        raw_pixels = _generate_fallback_scene(cols, rows)

    # Cap particle count gently for guaranteed lightweight CPU usage
    if len(raw_pixels) > 6500:
        step = len(raw_pixels) / 6500.0
        raw_pixels = [raw_pixels[int(i * step)] for i in range(6500)]

    # Store particles as parallel flat lists for maximum pure-Python speed
    tx = []
    ty = []
    fx = []
    fy = []
    pr = []
    pg = []
    pb = []
    delay = []
    phase = []
    ang = []
    acx = []
    acy = []

    inv_rows = 1.0 / max(1, rows)
    for x, y, r, g, b in raw_pixels:
        a = random.random() * TAU
        rad = big * (0.2 + random.random() * 0.45)
        tx.append(x * S)
        ty.append(y * S)
        fx.append(W * 0.5 + math.cos(a) * rad * 0.6)
        fy.append(H * 0.9 + math.sin(a) * rad)
        pr.append(r)
        pg.append(g)
        pb.append(b)
        delay.append((1.0 - y * inv_rows) * 1.8 + random.random() * 0.65)
        phase.append(random.random() * TAU)
        ang.append(0.0)
        acx.append(0.0)
        acy.append(0.0)

    # Precompute dark background buffer bytes for instant frame clear
    ctx._smooth_blit = False
    ctx.state["bg"] = bytes((BG_B, BG_G, BG_R, 255)) * (W * H)
    ctx.state["S"] = S
    ctx.state["R"] = big * 0.055
    ctx.state["t0"] = 0.0
    ctx.state["soft_x"] = W * 0.5
    ctx.state["soft_y"] = H * 0.5
    ctx.state["has_soft"] = False
    ctx.state["P"] = (tx, ty, fx, fy, pr, pg, pb, delay, phase, ang, acx, acy)


def update(ctx):
    st = ctx.state
    if "P" not in st:
        init(ctx)
        st = ctx.state

    # Click on desktop replays the swirl-in formation!
    if ctx.clicked:
        st["t0"] = ctx.t

    time_s = ctx.t - st["t0"]
    W = ctx.width
    H = ctx.height
    big = max(W, H)
    S = st["S"]
    draw_s = max(1, S - 1) if S > 3 else S
    R = st["R"]
    px = ctx.pixels

    # Instant background reset
    px[:] = st["bg"]

    # Smooth gliding cyclone pointer (exact feel of particle photo.html)
    hand_active = ctx.mouse_active
    if hand_active:
        if st["has_soft"]:
            sx = st["soft_x"] + (ctx.mouse_x - st["soft_x"]) * 0.24
            sy = st["soft_y"] + (ctx.mouse_y - st["soft_y"]) * 0.24
        else:
            sx, sy = ctx.mouse_x, ctx.mouse_y
            st["has_soft"] = True
        st["soft_x"] = sx
        st["soft_y"] = sy
    else:
        st["has_soft"] = False
        sx = -9999.0
        sy = -9999.0

    tx, ty, fx, fy, pr, pg, pb, delay, phase, ang, acx, acy = st["P"]
    n_particles = len(tx)
    sin = math.sin
    cos = math.cos
    hypot = math.hypot
    swirl_amp = big * 0.09
    inv_dur = 1.0 / 2.2
    stride = W * 4
    w_lim = W
    h_lim = H

    for i in range(n_particles):
        u = (time_s - delay[i]) * inv_dur
        if u <= 0.0:
            continue
        if u >= 1.0:
            x = tx[i]
            y = ty[i]
            e = 1.0
        else:
            inv_u = 1.0 - u
            e = 1.0 - inv_u * inv_u * inv_u
            sw = (1.0 - e) * swirl_amp
            ph = phase[i] + u * 7.0
            x = fx[i] + (tx[i] - fx[i]) * e + cos(ph) * sw
            y = fy[i] + (ty[i] - fy[i]) * e + sin(ph) * sw

        # Cursor cyclone twirl (keeps particles around cursor without opening a hole)
        ai = ang[i]
        if hand_active:
            dx = x - sx
            dy = y - sy
            if -R < dx < R and -R < dy < R:
                h = hypot(dx, dy)
                if h < R:
                    f = 1.0 - h / R
                    ai = (ai + f * f * (3.0 - 2.0 * f) * 0.19) % TAU
                    acx[i] = sx
                    acy[i] = sy
                elif ai:
                    if ai > PI:
                        ai -= TAU
                    ai *= 0.92
                    if -0.015 < ai < 0.015:
                        ai = 0.0
            elif ai:
                if ai > PI:
                    ai -= TAU
                ai *= 0.92
                if -0.015 < ai < 0.015:
                    ai = 0.0
        elif ai:
            if ai > PI:
                ai -= TAU
            ai *= 0.92
            if -0.015 < ai < 0.015:
                ai = 0.0

        ang[i] = ai
        if ai:
            ca = cos(ai)
            sa = sin(ai)
            ax = x - acx[i]
            ay = y - acy[i]
            x = acx[i] + ax * ca - ay * sa
            y = acy[i] + ax * sa + ay * ca

        ix = int(x)
        iy = int(y)
        sz = S if ai else draw_s
        if ix + sz <= 0 or ix >= w_lim or iy + sz <= 0 or iy >= h_lim:
            continue

        # Subtle sparkle shimmer matching particle photo.html
        spark = 0
        if sin(time_s * 2.0 + phase[i] * 9.0) > 0.994:
            spark = 115
        if ai:
            boost = int(min(55.0, abs(ai) * 22.0))
            if boost > spark:
                spark = boost

        r = pr[i] + spark
        g = pg[i] + spark
        b = pb[i] + spark
        if r > 255:
            r = 255
        if g > 255:
            g = 255
        if b > 255:
            b = 255

        x0 = 0 if ix < 0 else ix
        x1 = w_lim if ix + sz > w_lim else ix + sz
        y0 = 0 if iy < 0 else iy
        y1 = h_lim if iy + sz > h_lim else iy + sz
        span = bytes((b, g, r, 255)) * (x1 - x0)
        x0_b = x0 * 4
        x1_b = x1 * 4
        for yy in range(y0, y1):
            base = yy * stride
            px[base + x0_b : base + x1_b] = span

    # Small glowing centre dot at the cursor
    if hand_active:
        ctx.draw_circle(sx, sy, max(2.0, big * 0.004), 255, 190, 225, additive=True)
        ctx.draw_circle(sx, sy, max(1.0, big * 0.002), 255, 255, 255, additive=False)
