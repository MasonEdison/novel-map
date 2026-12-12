"""生成「末日黑夜求生」世界观的占位图。

只写不存在的文件，绝不覆盖已有真图。
    python tools/gen_zombie_placeholders.py

产物：
    public/media/zombie/scenes/{city,apartment,floor8,room-803,room-805}.jpg  1600x900
    public/media/zombie/portraits/{me,chen-mo,zhou-yi}/main.png               600x800
"""

from __future__ import annotations

import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENES = os.path.join(ROOT, "public", "media", "zombie", "scenes")
PORTRAITS = os.path.join(ROOT, "public", "media", "zombie", "portraits")

W, H = 1600, 900
PW, PH = 600, 800

CONCRETE = (58, 62, 66)
AMBER = (226, 158, 84)
COLD = (128, 152, 168)
DEAD = (24, 26, 28)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(w, h, top, bottom):
    row = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    t = np.array(top, np.float32)
    b = np.array(bottom, np.float32)
    arr = t[None, None, :] + (b - t)[None, None, :] * row[:, :, None]
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8), "RGB")


def add_glow(img, pts, color, rx, ry, strength, blur):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x, y in pts:
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base = np.asarray(img, np.float32)
    g = np.asarray(layer, np.float32) * strength
    return Image.fromarray(np.clip(base + g, 0, 255).astype(np.uint8))


def finish(img, grain=7.0, vignette=0.7, seed=5):
    rng = np.random.default_rng(seed)
    arr = np.asarray(img, np.float32)
    arr = arr + rng.normal(0.0, grain, arr.shape[:2])[:, :, None]
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    dist = np.sqrt(((xx - cx) / cx) ** 2 * 0.85 + ((yy - cy) / cy) ** 2 * 0.95)
    v = np.clip(1.0 - (dist**1.8) * vignette, 0.0, 1.0)
    return Image.fromarray(np.clip(arr * v[:, :, None], 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ 街区
def draw_city():
    img = vgrad(W, H, (14, 18, 24), (6, 7, 9))
    d = ImageDraw.Draw(img)
    rng = random.Random(3)
    lit = []
    # 远景楼群
    for layer, (base, top, tone) in enumerate([(0.72, 0.34, 0.35), (0.80, 0.46, 0.6)]):
        x = -60
        while x < W + 60:
            bw = rng.uniform(90, 190)
            bh = rng.uniform(140, 340) * (0.7 + layer * 0.4)
            y0 = H * base - bh
            d.rectangle([x, y0, x + bw, H * base], fill=lerp((10, 12, 15), (34, 40, 46), tone))
            # 窗
            for wy in range(int(y0 + 18), int(H * base - 10), 26):
                for wx in range(int(x + 10), int(x + bw - 10), 22):
                    if rng.random() < 0.10:
                        lit.append((wx, wy))
            x += bw + rng.uniform(14, 40)
    # 前景大黑楼
    d.rectangle([0, H * 0.80, W, H], fill=(8, 9, 11))
    d.rectangle([W * 0.0, H * 0.62, W * 0.22, H], fill=(11, 12, 14))
    d.rectangle([W * 0.78, H * 0.58, W, H], fill=(10, 11, 13))
    img = add_glow(img, lit, AMBER, 4, 4, 0.7, 7)
    return finish(img, grain=8, vignette=0.78)


# ------------------------------------------------------------------ 公寓
def draw_apartment():
    img = vgrad(W, H, (12, 16, 20), (5, 6, 8))
    d = ImageDraw.Draw(img)
    rng = random.Random(11)
    lit = []
    bx0, bx1 = W * 0.30, W * 0.70
    d.rectangle([bx0, H * 0.06, bx1, H], fill=(26, 30, 34))
    d.rectangle([bx0, H * 0.06, bx0 + 14, H], fill=(38, 42, 47))
    d.rectangle([bx1 - 14, H * 0.06, bx1, H], fill=(18, 20, 23))
    for row in range(14):
        for col in range(6):
            x = bx0 + 24 + col * ((bx1 - bx0 - 48) / 6)
            y = H * 0.10 + row * (H * 0.062)
            w, h = (bx1 - bx0 - 48) / 6 - 12, H * 0.038
            if rng.random() < 0.16:
                d.rectangle([x, y, x + w, y + h], fill=lerp(AMBER, (30, 30, 28), 0.45))
                lit.append((x + w / 2, y + h / 2))
            else:
                d.rectangle([x, y, x + w, y + h], fill=(15, 17, 20))
    # 楼下的路
    d.rectangle([0, H * 0.86, W, H], fill=(14, 15, 17))
    d.line([0, H * 0.86, W, H * 0.86], fill=(40, 44, 48), width=3)
    img = add_glow(img, lit, AMBER, 9, 6, 0.85, 18)
    return finish(img, grain=8, vignette=0.72)


# ------------------------------------------------------------------ 走廊
def draw_floor():
    img = vgrad(W, H, (16, 18, 21), (8, 9, 11))
    d = ImageDraw.Draw(img)
    # 透视：墙往中间收
    d.polygon([(0, 0), (W * 0.30, H * 0.26), (W * 0.30, H * 0.70), (0, H)], fill=(24, 27, 31))
    d.polygon([(W, 0), (W * 0.70, H * 0.26), (W * 0.70, H * 0.70), (W, H)], fill=(20, 23, 27))
    d.polygon([(0, 0), (W, 0), (W * 0.70, H * 0.26), (W * 0.30, H * 0.26)], fill=(13, 15, 18))
    d.polygon([(0, H), (W, H), (W * 0.70, H * 0.70), (W * 0.30, H * 0.70)], fill=(15, 16, 19))
    # 尽头的窗（碎一半）
    d.rectangle([W * 0.36, H * 0.30, W * 0.64, H * 0.56], fill=(30, 38, 44))
    d.polygon([(W * 0.36, H * 0.30), (W * 0.50, H * 0.30), (W * 0.36, H * 0.50)], fill=(9, 11, 13))
    # 两扇门
    for x0, x1 in [(W * 0.08, W * 0.34), (W * 0.62, W * 0.88)]:
        d.rectangle([x0, H * 0.38, x1, H * 0.88], fill=(30, 32, 36))
        d.rectangle([x0, H * 0.38, x1, H * 0.88], outline=(48, 52, 57), width=3)
        d.ellipse([x1 - 34, H * 0.62, x1 - 22, H * 0.63], fill=(72, 78, 84))
    # 顶上那盏坏了的灯
    img = add_glow(img, [(W * 0.50, H * 0.16)], AMBER, 130, 40, 0.55, 70)
    img = add_glow(img, [(W * 0.50, H * 0.42)], (110, 132, 146), 200, 150, 0.35, 90)
    return finish(img, grain=9, vignette=0.8)


# ------------------------------------------------------------------ 房内
def draw_room(kind: str):
    if kind == "803":
        img = vgrad(W, H, (20, 22, 26), (9, 10, 12))
        d = ImageDraw.Draw(img)
        # 加固过的铁门
        d.rectangle([W * 0.04, H * 0.20, W * 0.30, H * 0.92], fill=(34, 36, 40))
        for i in range(6):
            d.line([W * 0.05, H * (0.28 + i * 0.10), W * 0.29, H * (0.28 + i * 0.10)],
                   fill=(26, 28, 31), width=5)
        # 门上的划痕
        for i in range(17):
            x = W * 0.245
            y = H * (0.34 + i * 0.028)
            d.line([x, y, x + 14, y + 4], fill=(150, 156, 160), width=2)
        # 窗（朝北，只有灰光）
        d.rectangle([W * 0.58, H * 0.16, W * 0.92, H * 0.50], fill=(46, 56, 64))
        d.line([W * 0.75, H * 0.16, W * 0.75, H * 0.50], fill=(20, 22, 25), width=9)
        d.line([W * 0.58, H * 0.33, W * 0.92, H * 0.33], fill=(20, 22, 25), width=9)
        # 床 + 泡面箱
        d.rectangle([W * 0.40, H * 0.66, W * 0.78, H * 0.94], fill=(28, 30, 33))
        d.rectangle([W * 0.40, H * 0.66, W * 0.78, H * 0.72], fill=(44, 48, 52))
        for i in range(4):
            d.rectangle([W * 0.80, H * (0.62 + i * 0.09), W * 0.94, H * (0.70 + i * 0.09)],
                        fill=(52, 44, 34), outline=(70, 60, 46))
        glow = [(W * 0.75, H * 0.33)]
        img = add_glow(img, glow, (120, 146, 162), 260, 200, 0.4, 120)
    else:
        img = vgrad(W, H, (18, 20, 24), (8, 9, 11))
        d = ImageDraw.Draw(img)
        # 结霜的窗
        d.rectangle([W * 0.56, H * 0.14, W * 0.94, H * 0.52], fill=(58, 66, 72))
        for i in range(60):
            x = W * (0.58 + (i % 10) * 0.036)
            y = H * (0.18 + (i // 10) * 0.075)
            d.line([x, y, x + 22, y + 9], fill=(96, 108, 116), width=2)
        d.line([W * 0.75, H * 0.14, W * 0.75, H * 0.52], fill=(22, 24, 27), width=9)
        # 牌桌 + 四把椅子（三把空）
        d.ellipse([W * 0.26, H * 0.62, W * 0.68, H * 0.84], fill=(38, 34, 30))
        d.ellipse([W * 0.26, H * 0.62, W * 0.68, H * 0.84], outline=(56, 50, 44), width=3)
        for cx, cy in [(0.20, 0.66), (0.74, 0.66), (0.28, 0.90), (0.66, 0.90)]:
            d.rectangle([W * cx, H * cy, W * (cx + 0.09), H * (cy + 0.08)], fill=(30, 30, 32))
        # 地上散着几张牌
        for _ in range(9):
            x, y = W * random.uniform(0.30, 0.62), H * random.uniform(0.64, 0.80)
            d.rectangle([x, y, x + 16, y + 22], fill=(190, 188, 180), outline=(120, 118, 112))
        img = add_glow(img, [(W * 0.75, H * 0.33)], (110, 132, 148), 240, 190, 0.35, 120)
        img = add_glow(img, [(W * 0.47, H * 0.72)], AMBER, 150, 90, 0.3, 90)
    return finish(img, grain=9, vignette=0.8)


# ------------------------------------------------------------------ 立绘
PALETTE = {
    "me": ((40, 48, 56), (150, 186, 200)),
    "chen-mo": ((44, 40, 36), (206, 168, 126)),
    "zhou-yi": ((40, 36, 44), (176, 150, 186)),
}


def draw_portrait(key):
    bg, rim = PALETTE[key]
    img = vgrad(PW, PH, lerp(bg, (10, 12, 14), 0.2), (7, 8, 10))
    img = add_glow(img, [(int(PW * 0.5), int(PH * 0.30))], bg, 260, 300, 1.0, 130)
    d = ImageDraw.Draw(img)
    cx = PW * 0.5
    hr = PH * 0.092
    hy = PH * 0.30
    d.polygon(
        [
            (cx - PW * 0.40, PH * 1.02),
            (cx - PW * 0.31, PH * 0.60),
            (cx - PW * 0.13, PH * 0.47),
            (cx + PW * 0.13, PH * 0.47),
            (cx + PW * 0.31, PH * 0.60),
            (cx + PW * 0.40, PH * 1.02),
        ],
        fill=lerp(bg, (0, 0, 0), 0.6),
    )
    d.ellipse([cx - hr, hy - hr * 1.14, cx + hr, hy + hr * 1.14], fill=lerp(bg, (0, 0, 0), 0.45))
    d.ellipse(
        [cx - hr * 1.14, hy - hr * 1.30, cx + hr * 1.14, hy + hr * 0.42],
        fill=lerp(bg, (0, 0, 0), 0.78),
    )
    rim_layer = Image.new("RGB", img.size, (0, 0, 0))
    rd = ImageDraw.Draw(rim_layer)
    rd.arc(
        [cx - hr * 1.12, hy - hr * 1.26, cx + hr * 1.12, hy + hr * 1.34],
        start=118,
        end=228,
        fill=rim,
        width=7,
    )
    rd.line(
        [(cx - PW * 0.16, PH * 0.50), (cx - PW * 0.31, PH * 0.66), (cx - PW * 0.37, PH * 1.02)],
        fill=rim,
        width=6,
    )
    rim_layer = rim_layer.filter(ImageFilter.GaussianBlur(9))
    base = np.asarray(img, np.float32)
    img = Image.fromarray(
        np.clip(base + np.asarray(rim_layer, np.float32) * 0.85, 0, 255).astype(np.uint8)
    )
    # 底部压暗
    end = Image.new("RGB", img.size, (0, 0, 0))
    ed = ImageDraw.Draw(end)
    ed.rectangle([0, PH * 0.82, PW, PH], fill=(6, 7, 8))
    end = end.filter(ImageFilter.GaussianBlur(70))
    base = np.asarray(img, np.float32)
    img = Image.fromarray(
        np.clip(base + np.asarray(end, np.float32) * 0.9, 0, 255).astype(np.uint8)
    )
    return finish(img, grain=6, vignette=0.55)


def save(img, path):
    if os.path.exists(path):
        print(f"  跳过（已存在）：{path}")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.endswith(".png"):
        img.save(path, "PNG", optimize=True)
    else:
        img.convert("RGB").save(path, "JPEG", quality=84, optimize=True)
    print(f"  {os.path.relpath(path, ROOT)}  {os.path.getsize(path) // 1024} KB")


def main():
    save(draw_city(), os.path.join(SCENES, "city.jpg"))
    save(draw_apartment(), os.path.join(SCENES, "apartment.jpg"))
    save(draw_floor(), os.path.join(SCENES, "floor8.jpg"))
    save(draw_room("803"), os.path.join(SCENES, "room-803.jpg"))
    save(draw_room("805"), os.path.join(SCENES, "room-805.jpg"))
    for key in PALETTE:
        save(draw_portrait(key), os.path.join(PORTRAITS, key, "main.png"))
    print("done")


if __name__ == "__main__":
    main()
