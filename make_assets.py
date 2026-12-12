"""Generates the three sky backgrounds. Replace the JPGs with your own photos if you like."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, K = 2560, 1600, 1.6
rng = np.random.default_rng(4)


def noise():
    total = np.zeros((H, W))
    for k, size in enumerate([4, 8, 16, 32, 64, 128, 256, 512]):
        small = Image.fromarray((rng.random((size * H // W + 2, size)) * 255).astype(np.uint8))
        total += np.asarray(small.resize((W, H), Image.BICUBIC), float) / 255 * .55 ** k
    return (total - total.min()) / np.ptp(total)


def sky(stops):
    y = np.linspace(0, 1, H)
    col = np.stack([np.interp(y, [0, .55, 1], [s[c] for s in stops]) for c in range(3)], 1)
    return np.repeat(col[:, None, :], W, 1)


def mix(a, color, m):
    return a * (1 - m[..., None]) + np.array(color, float) * m[..., None]


def land(a, far, near, horizon=1232):
    u = np.clip((yy - horizon - 14 * np.sin(xx / 240)) / (H - horizon), 0, 1)
    rows = np.sin((xx - W / 2) / (u * 830 + 42) * 9) * .5 + .5
    field = np.array(far, float) + (np.array(near, float) - far) * u[..., None]
    field = field * (.72 + .45 * rows * np.clip(u * 3, 0, 1) + .25 * (noise() - .5))[..., None]
    m = np.clip((yy - horizon - 14 * np.sin(xx / 240)) / 3, 0, 1)[..., None]
    return a * (1 - m) + field * m


def drops(img):
    layer = Image.new("RGBA", img.size)
    d = ImageDraw.Draw(layer)
    for _ in range(3200):
        x, y, r = rng.integers(0, W), rng.integers(0, H), int(rng.choice([2, 3, 4, 7], p=[.45, .3, .2, .05]))
        d.ellipse([x - r, y - r, x + r, y + r * 1.25], fill=(8, 14, 20, 60), outline=(200, 220, 235, 55))
        d.ellipse([x - r / 3, y + r / 3, x + r / 3, y + r], fill=(235, 245, 255, 120))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def save(a, name):
    if name == "sunny":
        a = land(a, (150, 140, 60), (42, 74, 22))
    else:
        a = land(a, (62, 92, 62) if name == "cloudy" else (40, 66, 48), (20, 42, 24))
    img = Image.fromarray(np.clip(a + rng.normal(0, 2, a.shape), 0, 255).astype(np.uint8))
    (drops(img) if name == "rainy" else img).save(f"assets/{name}.jpg", quality=92, subsampling=0, optimize=True, progressive=True)


yy, xx = np.mgrid[0:H, 0:W]
a = sky([(38, 92, 150), (150, 170, 185), (222, 140, 70)])
r = np.hypot(xx - 1180 * K, yy - 430 * K)
c = np.clip((noise() - .48) * 2.6, 0, 1)
a = mix(a, (255, 222, 180), c * .8)
a = mix(a, (255, 190, 90), np.exp(-r / (330 * K)) * .9)
save(mix(a, (255, 250, 225), np.clip(np.exp(-(r / (85 * K)) ** 2) * 1.3, 0, 1)), "sunny")

a = sky([(52, 66, 84), (110, 128, 146), (150, 164, 176)])
a = mix(a, (190, 202, 214), np.clip((noise() - .42) * 2.2, 0, 1) * .85)
save(mix(a, (30, 40, 56), np.clip((noise() - .45) * 2.4, 0, 1) * .8), "cloudy")

a = sky([(10, 14, 26), (34, 46, 68), (22, 30, 46)])
a = mix(a, (92, 108, 140), np.clip((noise() - .45) * 2.4, 0, 1) * .8)
a = mix(a, (5, 8, 16), np.clip((noise() - .5) * 2.5, 0, 1) * .75)
bolt = Image.new("L", (W, H))
d = ImageDraw.Draw(bolt)
x, y = int(1150 * K), 80
while y < 760 * K:
    nx, ny = x + rng.integers(-55, 45), y + rng.integers(30, 70)
    d.line([(x, y), (nx, ny)], fill=255, width=4)
    if rng.random() < .25:
        d.line([(nx, ny), (nx + 70, ny + 80)], fill=150, width=2)
    x, y = nx, ny
a = mix(a, (130, 150, 230), np.asarray(bolt.filter(ImageFilter.GaussianBlur(28)), float) / 255 * 2)
save(mix(a, (235, 240, 255), np.asarray(bolt.filter(ImageFilter.GaussianBlur(1)), float) / 255), "rainy")
