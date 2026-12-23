# PyWall — Lightweight Interactive Python Desktop Wallpapers

PyWall is a tiny, zero-dependency Windows background app written in pure Python 3.11 + native Win32 API (`ctypes`).
It runs behind your desktop icons, lives in the system tray, and lets you upload your own **interactive `.py` animation scripts** as your live wallpaper.

## Features
- **Zero external packages** — uses only Python stdlib + Windows Win32 & GDI+ APIs.
- **Lightweight** — adjustable FPS (`15–60`) and render scale (`Ultra Light 35%` to `Native 100%`), plus automatic pause when a fullscreen app/game is active.
- **Interactive** — move your mouse and click on the desktop without blocking desktop icons.
- **Windows 10 & Windows 11 24H2+ support** — handles both classic sibling `WorkerW` and raised-desktop `Progman` child embedding.
- **System Tray** — closing the window hides it to the tray; right-click the tray icon to Replay, Pause/Resume, Choose Photo, Open, or Quit.
- **Built-in Wallpapers**:
  - `particle_photo.py` — faithful Python port of your `particle photo.html`! Pick any photo in PyWall and watch glowing particles swirl together into your photo, twirl around your cursor in a cyclone, and replay when you click.
  - `starfield_warp.py` — interactive 3D parallax starfield (steer with cursor, hold click to boost warp).
  - `matrix_rain.py` — digital rain that illuminates near your cursor.
  - `ripple_wave.py` — neon wave grid reacting to cursor motion & click ripples.

## How to Run
Double-click `run_pywall.bat` (runs silently in the background with no console window), or run from PowerShell:
```powershell
& "C:\Users\LOQ\AppData\Local\Python\pythoncore-3.11-64\python.exe" main.py
```

## Writing Your Own Wallpaper Script
Click **+ Upload .py** in PyWall and select any Python file that defines `update(ctx)` (and optionally `init(ctx)`):

```python
def init(ctx):
    ctx.state["x"] = ctx.width / 2
    ctx.state["y"] = ctx.height / 2

def update(ctx):
    ctx.fade(0.15)  # soft motion trail (or ctx.clear(r, g, b))
    if ctx.mouse_active:
        ctx.draw_circle(ctx.mouse_x, ctx.mouse_y, 12, 255, 105, 170, additive=True)
```

### `ctx` Reference
- **Canvas**: `ctx.width`, `ctx.height`, `ctx.pixels` (32-bit BGRA `bytearray`)
- **Timing**: `ctx.t` (elapsed seconds), `ctx.dt` (delta seconds), `ctx.frame`
- **Mouse / Interaction**: `ctx.mouse_x`, `ctx.mouse_y`, `ctx.mouse_dx`, `ctx.mouse_dy`, `ctx.mouse_active`, `ctx.mouse_down`, `ctx.clicked`, `ctx.right_down`, `ctx.right_clicked`
- **Drawing helpers**: `ctx.clear(r, g, b)`, `ctx.fade(alpha)`, `ctx.set_pixel(x, y, r, g, b)`, `ctx.add_pixel(x, y, r, g, b)`, `ctx.fill_rect(x, y, w, h, r, g, b)`, `ctx.draw_circle(cx, cy, radius, r, g, b, additive=False)`, `ctx.draw_line(x0, y0, x1, y1, r, g, b, additive=False)`
- **Images**: `ctx.photo_path`, `ctx.load_image(path=None, max_w=None, max_h=None, cover=False)` → `(w, h, rgba_bytes)`
- **State**: `ctx.state` (dict kept across frames)
