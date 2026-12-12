"""只生成「附近地区」这一层的 3 张占位图。

⚠️ 与 gen_placeholders.py 的区别：
   - 本脚本**只写尚不存在的文件**，已存在的一律跳过，绝不会覆盖作者出的真图。
   - 用法：python tools/gen_region_placeholders.py

产物：
   public/media/scenes/region-qingjiazhai.jpg   附近地区总图（根层）
   public/media/scenes/liujiazhai.jpg           柳家寨
   public/media/scenes/shijiazhai-ruins.jpg     石家寨旧址
"""

from __future__ import annotations

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENES = os.path.join(ROOT, "public", "media", "scenes")
W, H = 1600, 900

FOREST = (16, 26, 22)
STONE = (92, 110, 106)
LAMP = (242, 188, 108)
RIVER = (96, 140, 148)
MIST = (170, 196, 190)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(w, h, top, bottom):
    row = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    t = np.array(top, np.float32)
    b = np.array(bottom, np.float32)
    arr = t[None, None, :] + (b - t)[None, None, :] * row[:, :, None]
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def add_glow(img, pts, color, rx, ry, strength, blur):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x, y in pts:
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base = np.asarray(img, np.float32)
    g = np.asarray(layer, np.float32) * strength
    return Image.fromarray(np.clip(base + g, 0, 255).astype(np.uint8))


def add_fog(img, y0, y1, strength=0.10):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rectangle([0, y0, img.width, y1], fill=MIST)
    layer = layer.filter(ImageFilter.GaussianBlur(90))
    base = np.asarray(img, np.float32)
    f = np.asarray(layer, np.float32) * strength
    return Image.fromarray(np.clip(base + f, 0, 255).astype(np.uint8))


def finish(img, grain=6.0, vignette=0.62):
    rng = np.random.default_rng(11)
    arr = np.asarray(img, np.float32)
    noise = rng.normal(0.0, grain, arr.shape[:2])[:, :, None]
    arr = np.clip(arr + noise, 0, 255)

    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    dist = np.sqrt(((xx - cx) / cx) ** 2 * 0.85 + ((yy - cy) / cy) ** 2 * 0.95)
    v = np.clip(1.0 - (dist**1.9) * vignette, 0.0, 1.0)
    arr = arr * v[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def forest_texture(d, seed=3, count=2400):
    rng = random.Random(seed)
    for _ in range(count):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(8, 44)
        c = lerp(FOREST, (8, 14, 12), rng.random())
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=c)


def mountains(d):
    rng = random.Random(7)
    for layer, (base_y, tone) in enumerate([(0.30, 0.55), (0.22, 0.75), (0.14, 0.9)]):
        pts = [(0, H * base_y)]
        x = 0
        while x < W:
            x += rng.uniform(90, 220)
            pts.append((x, H * base_y - rng.uniform(30, 150) * (1 - layer * 0.15)))
        pts += [(W, H * base_y), (W, H), (0, H)]
        d.polygon(pts, fill=lerp((14, 22, 20), (40, 56, 52), tone))


def river(d):
    pts = [(W * -0.05, H * 0.02), (W * 0.18, H * 0.20), (W * 0.34, H * 0.44),
           (W * 0.52, H * 0.66), (W * 0.72, H * 0.86), (W * 0.95, H * 1.02)]
    d.line(pts, fill=lerp(RIVER, (0, 0, 0), 0.45), width=34, joint="curve")
    d.line(pts, fill=RIVER, width=16, joint="curve")


def settlement(d, cx, cy, count, wall=True, seed=1, roof=(74, 88, 84)):
    """一片聚落，返回有灯的窗口坐标"""
    rng = random.Random(seed)
    windows = []
    if wall:
        d.ellipse([cx - count * 5 - 60, cy - count * 4 - 46,
                   cx + count * 5 + 60, cy + count * 4 + 46],
                  outline=lerp(STONE, (0, 0, 0), 0.25), width=6)
    for _ in range(count):
        x = cx + rng.uniform(-count * 4.6, count * 4.6)
        y = cy + rng.uniform(-count * 3.4, count * 3.4)
        w = rng.uniform(14, 30)
        h = rng.uniform(10, 20)
        c = lerp(roof, (26, 34, 32), rng.random() * 0.6)
        d.rectangle([x - w, y - h, x + w, y + h], fill=c)
        d.line([x - w + 2, y - h + 2, x + w - 2, y - h + 2],
               fill=lerp(c, (190, 205, 198), 0.4), width=2)
        if rng.random() < 0.4:
            windows.append((x, y))
    return windows


def ruins(d, cx, cy, seed=9):
    """断墙 + 焦黑 + 余烬"""
    rng = random.Random(seed)
    for _ in range(46):
        ang = rng.uniform(0, math.tau)
        rr = rng.uniform(20, 130)
        x = cx + math.cos(ang) * rr
        y = cy + math.sin(ang) * rr * 0.6
        w = rng.uniform(10, 34)
        h = rng.uniform(8, 16)
        d.rectangle([x - w, y - h, x + w, y + h], fill=lerp((34, 30, 27), (62, 52, 44), rng.random()))
    # 断掉的寨墙：画成断续弧
    for a0 in range(0, 360, 18):
        if rng.random() < 0.45:
            a1 = a0 + rng.uniform(6, 14)
            d.arc([cx - 132, cy - 84, cx + 132, cy + 84],
                  start=a0, end=a1, fill=lerp(STONE, (0, 0, 0), 0.35), width=7)
    embers = [(cx + rng.uniform(-110, 110), cy + rng.uniform(-62, 62)) for _ in range(7)]
    return embers


# ---------------------------------------------------------------- 附近地区总图
def draw_region():
    img = vgrad(W, H, (30, 44, 40), (10, 16, 15))
    d = ImageDraw.Draw(img)
    forest_texture(d, seed=5, count=2600)
    mountains(d)
    river(d)

    qing = settlement(d, W * 0.50, H * 0.60, 46, wall=True, seed=21, roof=(78, 92, 88))
    liu = settlement(d, W * 0.78, H * 0.30, 34, wall=True, seed=33, roof=(86, 96, 92))
    embers = ruins(d, W * 0.48, H * 0.22)

    # 灯火
    img = add_glow(img, qing, LAMP, 9, 7, 0.9, 20)
    img = add_glow(img, liu, LAMP, 8, 6, 0.75, 18)
    img = add_glow(img, embers, (150, 74, 44), 20, 14, 0.55, 40)

    # 月河微光
    img = add_fog(img, int(H * 0.30), int(H * 0.72), 0.06)
    return finish(img, grain=6, vignette=0.66)


# ---------------------------------------------------------------- 柳家寨
def draw_liujiazhai():
    img = vgrad(W, H, (26, 40, 38), (10, 15, 14))
    d = ImageDraw.Draw(img)
    forest_texture(d, seed=13, count=2000)
    mountains(d)
    river(d)
    liu = settlement(d, W * 0.52, H * 0.60, 40, wall=True, seed=41, roof=(88, 100, 96))
    img = add_glow(img, liu, LAMP, 9, 7, 0.85, 22)
    return finish(img, grain=6, vignette=0.68)


# ---------------------------------------------------------------- 石家寨旧址
def draw_ruins():
    img = vgrad(W, H, (24, 26, 26), (12, 12, 12))
    d = ImageDraw.Draw(img)
    forest_texture(d, seed=17, count=2200)
    mountains(d)
    embers = ruins(d, W * 0.52, H * 0.56)
    img = add_glow(img, embers, (160, 82, 48), 22, 15, 0.7, 44)
    return finish(img, grain=8, vignette=0.74)


def save(img, name):
    path = os.path.join(SCENES, name)
    if os.path.exists(path):
        print(f"  跳过（已存在，不覆盖）：{name}")
        return
    img.convert("RGB").save(path, "JPEG", quality=84, optimize=True)
    print(f"  生成 scenes/{name}  {os.path.getsize(path) // 1024} KB")


def main():
    os.makedirs(SCENES, exist_ok=True)
    save(draw_region(), "region-qingjiazhai.jpg")
    save(draw_liujiazhai(), "liujiazhai.jpg")
    save(draw_ruins(), "shijiazhai-ruins.jpg")
    print("done")


if __name__ == "__main__":
    main()
