"""Glowing Lilies — Interactive zero-dependency PyWall wallpaper.

Pure-Python port inspired by glowing_lilies.py (no numpy/pygame needed!):
- Exact pink/magenta lily palette, curved petals & sepals, midribs, rims,
  glowing stamens & anthers, lily bud, stems, leaves, luminous fiber threads,
  rose/copper smoke wisps, and twinkling sparkles.
- Move your cursor to sway the bouquet gently toward the light and attract
  glowing pollen sparkles.
- Click anywhere on the desktop for a luminous bloom pulse & sparkle burst!
"""

import math
import random

TAU = math.tau
BG_R, BG_G, BG_B = 4, 2, 3

# Exact color palette from glowing_lilies.py
PETAL_PINK = (242, 98, 162)
PETAL_DEEP = (208, 46, 124)
PETAL_RIM = (255, 228, 242)
PETAL_MIDRIB = (255, 196, 218)
PETAL_THROAT = (255, 232, 224)
BUD_PINK = (238, 120, 164)
BUD_DEEP = (214, 74, 136)
STEM_COLOR = (186, 228, 160)
LEAF_COLOR = (160, 214, 146)
LEAF_RIM = (236, 255, 224)
FILAMENT_COLOR = (255, 230, 222)
PISTIL_COLOR = (252, 238, 220)
ANTHER_BURGUNDY = (178, 52, 88)
ANTHER_GOLD = (232, 150, 72)
FIBER_COLORS = (
    (214, 240, 180),
    (255, 238, 204),
    (255, 214, 168),
    (255, 192, 212),
)
SMOKE_COPPER = (218, 110, 132)
SMOKE_ROSE = (240, 136, 182)
SPARK_COLOR = (255, 250, 255)


def _clamp(v):
    iv = int(v)
    return 0 if iv < 0 else (255 if iv > 255 else iv)


def _mix_rgb(c1, c2, t):
    if t <= 0.0:
        return c1
    if t >= 1.0:
        return c2
    return (
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t,
    )


def _smoothstep(lo, hi, x):
    t = max(0.0, min(1.0, (x - lo) / (hi - lo)))
    return t * t * (3.0 - 2.0 * t)


def _bezier(pts, t):
    u = 1.0 - t
    return (
        u * u * u * pts[0][0] + 3 * u * u * t * pts[1][0] + 3 * u * t * t * pts[2][0] + t * t * t * pts[3][0],
        u * u * u * pts[0][1] + 3 * u * u * t * pts[1][1] + 3 * u * t * t * pts[2][1] + t * t * t * pts[3][1],
    )


def _build_lily(cx, cy, radius, tilt_x, tilt_y, spin_deg, anther_color, rng):
    """Precompute luminous petal, stamen, and anther particles for one lily."""
    pts = []  # (ox, oy, depth, r, g, b, sz, kind)
    spin = math.radians(spin_deg)

    for k in range(6):
        is_sepal = (k % 2) == 1
        angle = spin + TAU * k / 6.0 + rng.uniform(-0.07, 0.07)
        ca = math.cos(angle)
        sa = math.sin(angle)
        p_width = 0.25 if is_sepal else 0.34
        p_len = 0.96 if is_sepal else 1.04
        steps_s = 22
        steps_v = 11
        wave_off = rng.uniform(0, TAU)

        for i in range(steps_s):
            s = i / (steps_s - 1)
            shape = max(0.0, math.sin(math.pi * ((0.07 + 0.93 * s) ** 0.95))) ** 0.78
            # Graceful lily curl outward
            radial = s * p_len * radius
            cup_curl = -0.22 * (s ** 2.3) * radius
            for j in range(steps_v):
                v = -1.0 + 2.0 * (j / (steps_v - 1))
                a = abs(v)
                width = v * shape * p_width * radius
                ruffle = 0.03 * math.sin(14.0 * s + wave_off + (1.2 if v >= 0 else -1.2)) * (a ** 2.2) * shape * radius

                # Local petal coords -> tilted 2.5D flower coords
                lx = ca * radial - sa * width
                ly = sa * radial + ca * width
                ox = cx + lx * tilt_x + rng.uniform(-0.6, 0.6)
                oy = cy + ly * tilt_y + cup_curl + ruffle

                # Color shading matching original glowing_lilies.py
                deep = math.exp(-(((a - 0.45) / 0.27) ** 2)) * _smoothstep(0.12, 0.45, s) * _smoothstep(1.0, 0.62, s)
                col = _mix_rgb(PETAL_PINK, PETAL_DEEP, 0.72 * deep)
                midrib = math.exp(-((v / 0.11) ** 2)) * _smoothstep(0.95, 0.25, s)
                throat = _smoothstep(0.30, 0.04, s)
                rim = max(_smoothstep(0.84, 1.0, a), _smoothstep(0.90, 1.0, s))
                vein = (0.5 + 0.5 * math.cos(math.pi * 6.0 * v + 2.2 * s * (1 if v >= 0 else -1))) ** 8
                vein *= _smoothstep(0.08, 0.30, s) * _smoothstep(0.98, 0.70, s)

                col = _mix_rgb(col, PETAL_MIDRIB, max(0.55 * midrib, 0.55 * vein))
                col = _mix_rgb(col, PETAL_THROAT, throat * 0.9)
                col = _mix_rgb(col, PETAL_RIM, rim * 0.92)

                gain = 0.62 + 0.38 * rim + 0.26 * midrib + 0.25 * throat + 0.18 * vein
                if is_sepal:
                    gain *= 0.92
                r = _clamp(col[0] * gain)
                g = _clamp(col[1] * gain)
                b = _clamp(col[2] * gain)
                sz = 3 if (rim > 0.55 or throat > 0.55) else 2
                depth = 1.0 - s * 0.3
                pts.append((ox, oy, depth, r, g, b, sz, 0))

    # Stamens (6) + Pistil (1)
    for k in range(7):
        is_pistil = k == 6
        angle = spin + TAU * (k + 0.5) / 6.0 + rng.uniform(-0.18, 0.18)
        reach = radius * (0.72 if is_pistil else rng.uniform(0.56, 0.68))
        end_x = cx + math.cos(angle) * reach * tilt_x
        end_y = cy - reach * 0.32 + math.sin(angle) * reach * 0.42 * tilt_y
        ctrl = (
            (cx, cy),
            (cx + (end_x - cx) * 0.3, cy - reach * 0.18),
            (cx + (end_x - cx) * 0.75, end_y - reach * 0.08),
            (end_x, end_y),
        )
        col = PISTIL_COLOR if is_pistil else FILAMENT_COLOR
        for i in range(18):
            t = i / 17.0
            px, py = _bezier(ctrl, t)
            pts.append((px, py, 1.3, col[0], col[1], col[2], 2 if is_pistil else 1, 1))
        if is_pistil:
            pts.append((end_x, end_y, 1.4, 246, 214, 206, 4, 2))
        else:
            # Anther bar
            ta = angle + 0.7
            for u in (-1.0, -0.5, 0.0, 0.5, 1.0):
                ax = end_x + math.cos(ta) * u * radius * 0.065
                ay = end_y + math.sin(ta) * u * radius * 0.038
                pts.append((ax, ay, 1.45, anther_color[0], anther_color[1], anther_color[2], 3, 2))

    return pts


def _build_bud(bx, by, length, width, angle_deg):
    pts = []
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    for i in range(24):
        s = i / 23.0
        prof = math.sin(math.pi * (s ** 0.72))
        rad = prof * width
        for j in range(9):
            v = -1.0 + 2.0 * (j / 8.0)
            lx = s * length
            ly = v * rad
            px = bx + ca * lx - sa * ly
            py = by + sa * lx + ca * ly
            seam = math.exp(-((abs(v) - 0.35) / 0.12) ** 2) + math.exp(-((v) / 0.14) ** 2)
            col = _mix_rgb(BUD_PINK, BUD_DEEP, abs(v) * 0.7)
            col = _mix_rgb(col, PETAL_RIM, min(1.0, seam * 0.55 + (1.0 - s) * 0.2))
            gain = 0.65 + 0.45 * min(1.0, seam * 0.6)
            pts.append((px, py, 1.1, _clamp(col[0] * gain), _clamp(col[1] * gain), _clamp(col[2] * gain), 2, 0))
    return pts


def _build_leaf(ctrl, max_w, rng):
    pts = []
    for i in range(30):
        t = i / 29.0
        x, y = _bezier(ctrl, t)
        t2 = min(1.0, t + 0.03)
        x2, y2 = _bezier(ctrl, t2)
        dx, dy = x2 - x, y2 - y
        ln = max(1e-5, math.hypot(dx, dy))
        nx, ny = -dy / ln, dx / ln
        prof = math.sin(math.pi * (t ** 0.78))
        hw = prof * max_w
        for j in range(7):
            v = -1.0 + 2.0 * (j / 6.0)
            px = x + nx * v * hw
            py = y + ny * v * hw
            rim = _smoothstep(0.68, 1.0, abs(v))
            col = _mix_rgb(LEAF_COLOR, LEAF_RIM, rim * 0.75)
            gain = 0.50 + 0.40 * rim + 0.15 * prof
            pts.append((px, py, 0.7, _clamp(col[0] * gain), _clamp(col[1] * gain), _clamp(col[2] * gain), 2, 0))
    return pts


def init(ctx):
    W, H = ctx.width, ctx.height
    rng = random.Random(11)
    scale = min(W, H)
    cx = W * 0.5

    # Pre-render soft glowing rose/copper smoke background buffer
    bg = bytearray(W * H * 4)
    # Fill base dark velvet color (#040203)
    bg[:] = bytes((BG_B, BG_G, BG_R, 255)) * (W * H)

    # Soft ambient radial glow behind the bouquet (rendered on a coarse grid for speed)
    step = 4
    g1x, g1y, g1r = cx - scale * 0.03, H * 0.34, scale * 0.42
    g2x, g2y, g2r = cx - scale * 0.14, H * 0.62, scale * 0.36
    g3x, g3y, g3r = cx + scale * 0.16, H * 0.52, scale * 0.34
    stride = W * 4
    for y in range(0, H, step):
        for x in range(0, W, step):
            d1 = math.hypot(x - g1x, y - g1y) / g1r
            d2 = math.hypot(x - g2x, y - g2y) / g2r
            d3 = math.hypot(x - g3x, y - g3y) / g3r
            w1 = max(0.0, 1.0 - d1) ** 2
            w2 = max(0.0, 1.0 - d2) ** 2
            w3 = max(0.0, 1.0 - d3) ** 2
            # Subtle flowing veil texture
            veil = 0.72 + 0.28 * math.sin(x * 0.011 + y * 0.007) * math.cos(y * 0.013 - x * 0.005)
            amt = min(1.0, (w1 * 0.38 + w2 * 0.28 + w3 * 0.24) * veil)
            if amt <= 0.015:
                continue
            r = _clamp(BG_R + SMOKE_ROSE[0] * amt * 0.42 + SMOKE_COPPER[0] * w2 * 0.18)
            g = _clamp(BG_G + SMOKE_ROSE[1] * amt * 0.26 + SMOKE_COPPER[1] * w2 * 0.14)
            b = _clamp(BG_B + SMOKE_ROSE[2] * amt * 0.34 + SMOKE_COPPER[2] * w2 * 0.14)
            x1 = min(W, x + step)
            span = bytes((b, g, r, 255)) * (x1 - x)
            for yy in range(y, min(H, y + step)):
                base = yy * stride
                bg[base + x * 4 : base + x1 * 4] = span

    ctx.state["bg"] = bytes(bg)
    ctx._smooth_blit = False

    pts = []

    # Base root coordinates
    root_x = cx + scale * 0.06
    root_y = H * 1.02

    # Stems
    stem_specs = (
        ((cx + scale * 0.00, H * 0.36), (cx + scale * 0.02, H * 0.56), (cx + scale * 0.05, H * 0.80), (root_x, root_y)),
        ((cx - scale * 0.14, H * 0.64), (cx - scale * 0.07, H * 0.76), (cx + scale * 0.01, H * 0.88), (root_x - scale * 0.01, root_y)),
        ((cx + scale * 0.16, H * 0.66), (cx + scale * 0.14, H * 0.78), (cx + scale * 0.10, H * 0.89), (root_x + scale * 0.01, root_y)),
    )
    for ctrl in stem_specs:
        for i in range(44):
            sx, sy = _bezier(ctrl, i / 43.0)
            pts.append((sx, sy, 0.4, STEM_COLOR[0], STEM_COLOR[1], STEM_COLOR[2], 3, 0))

    # Leaves
    leaf_specs = (
        (((cx + scale * 0.02, H * 0.48), (cx + scale * 0.16, H * 0.42), (cx + scale * 0.28, H * 0.40), (cx + scale * 0.42, H * 0.33)), scale * 0.048),
        (((cx + scale * 0.04, H * 0.74), (cx + scale * 0.18, H * 0.67), (cx + scale * 0.30, H * 0.64), (cx + scale * 0.43, H * 0.57)), scale * 0.044),
        (((cx + scale * 0.01, H * 0.82), (cx - scale * 0.13, H * 0.77), (cx - scale * 0.25, H * 0.74), (cx - scale * 0.38, H * 0.68)), scale * 0.044),
        (((cx + scale * 0.05, H * 0.90), (cx + scale * 0.15, H * 0.83), (cx + scale * 0.25, H * 0.78), (cx + scale * 0.35, H * 0.74)), scale * 0.036),
    )
    for ctrl, mw in leaf_specs:
        pts.extend(_build_leaf(ctrl, mw, rng))

    # Glowing pastel fibers rising from root toward bouquet
    fiber_targets = (
        (cx, H * 0.34),
        (cx - scale * 0.14, H * 0.62),
        (cx + scale * 0.16, H * 0.65),
        (cx + scale * 0.38, H * 0.34),
        (cx + scale * 0.40, H * 0.58),
        (cx - scale * 0.36, H * 0.68),
        (cx - scale * 0.32, H * 0.45),
        (cx + scale * 0.32, H * 0.49),
    )
    for _ in range(38):
        tx, ty = rng.choice(fiber_targets)
        tx += rng.uniform(-scale * 0.07, scale * 0.07)
        ty += rng.uniform(-scale * 0.07, scale * 0.07)
        col = rng.choice(FIBER_COLORS)
        ctrl = (
            (root_x + rng.uniform(-scale * 0.04, scale * 0.04), root_y),
            (root_x + rng.uniform(-scale * 0.18, scale * 0.18), H * rng.uniform(0.70, 0.88)),
            (tx + rng.uniform(-scale * 0.12, scale * 0.12), ty + scale * rng.uniform(0.05, 0.18)),
            (tx, ty),
        )
        for i in range(24):
            fx, fy = _bezier(ctrl, i / 23.0)
            pts.append((fx, fy, 0.25, int(col[0] * 0.72), int(col[1] * 0.72), int(col[2] * 0.72), 1, 3))

    # Main upper lily
    pts.extend(_build_lily(cx, H * 0.33, scale * 0.27, 1.0, 0.82, 8.0, ANTHER_BURGUNDY, rng))
    # Lower-left lily
    pts.extend(_build_lily(cx - scale * 0.145, H * 0.62, scale * 0.24, 0.96, 0.78, 22.0, ANTHER_GOLD, rng))
    # Unopened bud on the right
    pts.extend(_build_bud(cx + scale * 0.16, H * 0.66, scale * 0.21, scale * 0.048, -68.0))

    # Floating background sparkles & pollen
    sparkles = []
    for _ in range(130):
        sparkles.append([
            rng.uniform(0.0, W),
            rng.uniform(0.0, H),
            rng.uniform(-6.0, 6.0),
            rng.uniform(-14.0, -3.0),
            rng.uniform(0.0, TAU),
            rng.uniform(1.0, 2.8),
        ])

    ctx.state["pts"] = pts
    ctx.state["sparkles"] = sparkles
    ctx.state["bursts"] = []
    ctx.state["pulse"] = 0.0
    ctx.state["sway_x"] = 0.0
    ctx.state["sway_y"] = 0.0


def update(ctx):
    st = ctx.state
    if "pts" not in st:
        init(ctx)
        st = ctx.state

    W, H = ctx.width, ctx.height
    t = ctx.t
    dt = ctx.dt
    px = ctx.pixels
    px[:] = st["bg"]

    # Gentle breeze + smooth cursor-following parallax sway
    target_sx = 0.0
    target_sy = 0.0
    if ctx.mouse_active:
        target_sx = (ctx.mouse_x - W * 0.5) / max(1.0, W) * 28.0
        target_sy = (ctx.mouse_y - H * 0.5) / max(1.0, H) * 14.0
    st["sway_x"] += (target_sx - st["sway_x"]) * 0.08
    st["sway_y"] += (target_sy - st["sway_y"]) * 0.08

    breeze = math.sin(t * 0.9) * 5.0
    sway_x = st["sway_x"] + breeze
    sway_y = st["sway_y"] + math.cos(t * 0.65) * 3.0

    # Click triggers a luminous bloom pulse + sparkle burst
    if ctx.clicked:
        st["pulse"] = 1.0
        for _ in range(28):
            a = random.random() * TAU
            spd = random.uniform(35.0, 145.0)
            st["bursts"].append([
                ctx.mouse_x,
                ctx.mouse_y,
                math.cos(a) * spd,
                math.sin(a) * spd,
                1.0,
            ])

    pulse = st["pulse"]
    st["pulse"] *= 0.93
    if st["pulse"] < 0.01:
        st["pulse"] = 0.0

    mx = ctx.mouse_x
    my = ctx.mouse_y
    m_active = ctx.mouse_active
    m_rad = min(W, H) * 0.16
    stride = W * 4
    w_lim = W
    h_lim = H
    sin = math.sin

    # Draw bouquet particles with subtle depth parallax + cursor glow
    for ox, oy, depth, r, g, b, sz, kind in st["pts"]:
        # Anchor near bottom of screen so stems stay rooted while blooms sway
        y_fac = max(0.0, (H - oy) / H)
        x = ox + sway_x * y_fac * depth
        y = oy + sway_y * y_fac * depth * 0.5

        boost = pulse * 48.0 * depth
        if kind == 3:
            # Subtle shimmer traveling along glowing fibers
            if sin(t * 2.5 + oy * 0.04 + ox * 0.03) > 0.72:
                boost += 55.0
        elif m_active:
            dx = x - mx
            dy = y - my
            if -m_rad < dx < m_rad and -m_rad < dy < m_rad:
                dist = math.hypot(dx, dy)
                if dist < m_rad:
                    f = 1.0 - dist / m_rad
                    boost += f * f * 85.0

        ix = int(x)
        iy = int(y)
        if ix + sz <= 0 or ix >= w_lim or iy + sz <= 0 or iy >= h_lim:
            continue

        rr = int(r + boost)
        gg = int(g + boost * 0.85)
        bb = int(b + boost * 0.95)
        if rr > 255:
            rr = 255
        if gg > 255:
            gg = 255
        if bb > 255:
            bb = 255

        x0 = 0 if ix < 0 else ix
        x1 = w_lim if ix + sz > w_lim else ix + sz
        y0 = 0 if iy < 0 else iy
        y1 = h_lim if iy + sz > h_lim else iy + sz
        span = bytes((bb, gg, rr, 255)) * (x1 - x0)
        x0_b = x0 * 4
        x1_b = x1 * 4
        for yy in range(y0, y1):
            base = yy * stride
            px[base + x0_b : base + x1_b] = span

    # Floating drifting sparkles
    for sp in st["sparkles"]:
        sp[0] += sp[2] * dt
        sp[1] += sp[3] * dt
        if m_active:
            dx = mx - sp[0]
            dy = my - sp[1]
            dist = math.hypot(dx, dy)
            if 10.0 < dist < m_rad * 1.3:
                sp[0] += (dx / dist) * 28.0 * dt
                sp[1] += (dy / dist) * 28.0 * dt
        if sp[1] < -8:
            sp[1] = H + 6
            sp[0] = random.uniform(0.0, W)
        if sp[0] < -8:
            sp[0] = W + 6
        elif sp[0] > W + 8:
            sp[0] = -6

        tw = 0.45 + 0.55 * sin(t * 2.6 + sp[4])
        if tw < 0.25:
            continue
        sx = int(sp[0])
        sy = int(sp[1])
        r = int(SPARK_COLOR[0] * tw)
        g = int(SPARK_COLOR[1] * tw)
        b = int(SPARK_COLOR[2] * tw)
        ctx.add_pixel(sx, sy, r, g, b)
        if tw > 0.72:
            d = int(tw * 0.55 * 220)
            ctx.add_pixel(sx - 1, sy, d, int(d * 0.7), d)
            ctx.add_pixel(sx + 1, sy, d, int(d * 0.7), d)
            ctx.add_pixel(sx, sy - 1, d, int(d * 0.7), d)
            ctx.add_pixel(sx, sy + 1, d, int(d * 0.7), d)

    # Click burst sparkles
    bursts = st["bursts"]
    alive = []
    for bx, by, vx, vy, life in bursts:
        life -= dt * 1.4
        if life <= 0.0:
            continue
        bx += vx * dt
        by += vy * dt
        vx *= 0.94
        vy *= 0.94
        alive.append([bx, by, vx, vy, life])
        rr = int(255 * life)
        gg = int(175 * life)
        bb = int(225 * life)
        ctx.draw_circle(bx, by, 1.5 + life * 1.5, rr, gg, bb, additive=True)
    st["bursts"] = alive

    # Soft cursor light aura
    if m_active:
        ctx.draw_circle(mx, my, 4.0, 255, 165, 215, additive=True)
        ctx.draw_circle(mx, my, 1.5, 255, 245, 252, additive=False)
