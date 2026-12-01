"""Builds the app icon from the simulator itself: a radial droplet between crossed polarizers."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from lcoptics import droplet as D            # noqa: E402
from lcoptics.materials import PRESETS       # noqa: E402

S = 512
# rounded square with a violet gradient
y = np.linspace(0, 1, S)[:, None]
x = np.linspace(0, 1, S)[None, :]
t = np.clip(0.55 * y + 0.45 * x, 0, 1)[..., None]
top, bottom = np.array([88, 38, 160]), np.array([20, 10, 52])
bg = (top * (1 - t) + bottom * t).astype(np.uint8)
base = Image.fromarray(np.dstack([bg, np.full((S, S), 255, np.uint8)]), "RGBA")
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle((8, 8, S - 8, S - 8), radius=110, fill=255)
base.putalpha(mask)

# soft glow behind the droplet
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((70, 70, S - 70, S - 70), fill=(190, 140, 255, 150))
base = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(28)))

# the droplet, computed by the simulator
n = 400
img = D.render(D.Droplet("Radial", diameter_um=7.0), PRESETS["E7"], 25, pixels=n, layers=60, margin=1.0)
drop = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
circle = Image.new("L", (n, n), 0)
ImageDraw.Draw(circle).ellipse((2, 2, n - 3, n - 3), fill=255)
drop.putalpha(circle)
ring = Image.new("RGBA", (n + 24, n + 24), (0, 0, 0, 0))
ImageDraw.Draw(ring).ellipse((0, 0, n + 23, n + 23), fill=(10, 4, 30, 255))
off = (S - n) // 2
base.alpha_composite(ring, (off - 12, off - 12))
base.alpha_composite(drop, (off, off))

out = os.path.join(ROOT, "lcoptics", "icon.png")
base.save(out)
base.save(os.path.join(ROOT, "lcoptics", "icon.ico"),
          sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("ok", out)
