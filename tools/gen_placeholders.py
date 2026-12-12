"""⚠ 遗留脚本（legacy）—— 默认拒绝运行，需显式加 --force。

输出的是**旧的扁平结构**（portraits/<id>.png），而当前项目已改成一人物一目录
（portraits/<id>/main.*）。所以这个脚本只在「重建 gu 的占位图并手动整理」时才用得上。

新世界请用：
    tools/gen_region_placeholders.py     蛊·附近地区那三张（只写不存在的）
    tools/gen_zombie_placeholders.py     丧尸世界那八张（只写不存在的）

原说明：
用法：
    python tools/gen_placeholders.py

输出：
    public/media/scenes/*.jpg      1600x900  16:9
    public/media/portraits/*.png    600x800   3:4
    public/media/portraits/thumbs/*.jpg  120x120

设计原则：只画「看得见的东西」，配色统一走青灰 + 暖灯，跟深色电影感主题一致。
"""

from __future__ import annotations

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENES = os.path.join(ROOT, "public", "media", "gu", "scenes")
PORTRAITS = os.path.join(ROOT, "public", "media", "gu", "portraits")
THUMBS = os.path.join(PORTRAITS, "thumbs")

W, H = 1600, 900
PW, PH = 600, 800

# 青家寨配色：青灰石、深林绿、灵泉青白、虫灯暖黄
STONE = (58, 72, 70)
STONE_LIT = (96, 116, 110)
FOREST = (18, 30, 26)
MIST = (168, 196, 190)
LAMP = (240, 186, 104)
SPIRIT = (176, 226, 220)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(w, h, top, bottom):
    row = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    top_arr = np.array(top, dtype=np.float32)
    bottom_arr = np.array(bottom, dtype=np.float32)
    arr = top_arr[None, None, :] + (bottom_arr - top_arr)[None, None, :] * row[:, :, None]
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def add_glow(img, cx, cy, rx, ry, color, strength=1.0, blur=60):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base = np.asarray(img, dtype=np.int16)
    glow = (np.asarray(layer, dtype=np.float32) * strength).astype(np.int16)
    return Image.fromarray(np.clip(base + glow, 0, 255).astype(np.uint8))


def add_fog(img, y0, y1, color=MIST, strength=0.10):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rectangle([0, y0, img.width, y1], fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(90))
    base = np.asarray(img, dtype=np.float32)
    fog = np.asarray(layer, dtype=np.float32) * strength
    return Image.fromarray(np.clip(base + fog, 0, 255).astype(np.uint8))


def add_grain(img, amount=7.0, seed=7):
    rng = np.random.default_rng(seed)
    arr = np.asarray(img, dtype=np.float32)
    noise = rng.normal(0.0, amount, arr.shape[:2])[:, :, None]
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8))


def add_vignette(img, strength=0.62, power=1.9):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2.0, h / 2.0
    d = np.sqrt(((xx - cx) / cx) ** 2 * 0.85 + ((yy - cy) / cy) ** 2 * 0.95)
    v = np.clip(1.0 - (d ** power) * strength, 0.0, 1.0)
    arr = np.asarray(img, dtype=np.float32) * v[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def finish(img, grain=7.0, vignette=0.6, fog=None):
    if fog:
        img = add_fog(img, *fog)
    img = add_grain(img, grain)
    img = add_vignette(img, vignette)
    return img


# --------------------------------------------------------------------------- #
# 青家寨总图（俯视）
# --------------------------------------------------------------------------- #
def draw_map():
    rng = random.Random(11)
    img = vgrad(W, H, (26, 40, 36), (10, 16, 15))
    d = ImageDraw.Draw(img)

    # 山林：一圈深浅不一的斑块
    for _ in range(2200):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(8, 46)
        c = lerp(FOREST, (6, 12, 10), rng.random())
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=c)

    # 寨子空地（压暗，好让房舍跳出来）
    clear = [W * 0.5 - W * 0.36, H * 0.54 - H * 0.34, W * 0.5 + W * 0.36, H * 0.54 + H * 0.34]
    d.ellipse(clear, fill=(22, 30, 28))

    # 寨墙（青岩）
    wall = [W * 0.5 - W * 0.30, H * 0.54 - H * 0.27, W * 0.5 + W * 0.30, H * 0.54 + H * 0.27]
    d.ellipse(wall, outline=STONE_LIT, width=7)
    d.ellipse(
        [wall[0] + 9, wall[1] + 9, wall[2] - 9, wall[3] - 9],
        outline=lerp(STONE, (0, 0, 0), 0.5),
        width=5,
    )

    # 石道：环形主道 + 四条支路通向泉眼
    cx, cy = W * 0.5, H * 0.54
    ring = [cx - W * 0.19, cy - H * 0.155, cx + W * 0.19, cy + H * 0.155]
    d.ellipse(ring, outline=lerp(STONE_LIT, (0, 0, 0), 0.30), width=13)
    for ang in (34, 146, 214, 326):
        rad = math.radians(ang)
        ex, ey = cx + math.cos(rad) * W * 0.31, cy + math.sin(rad) * H * 0.28
        d.line([cx, cy, ex, ey], fill=lerp(STONE_LIT, (0, 0, 0), 0.30), width=12)
        d.line([cx, cy, ex, ey], fill=lerp(STONE_LIT, (0, 0, 0), 0.10), width=5)

    # 房舍：几处聚落。先全部画完再加窗光 —— add_glow 会换掉图对象，old draw 对象会失效
    clusters = [(0.69, 0.36, 34), (0.30, 0.40, 26), (0.38, 0.72, 40), (0.62, 0.68, 22)]
    windows = []
    for bx, by, count in clusters:
        for _ in range(count):
            x = W * bx + rng.uniform(-W * 0.085, W * 0.085)
            y = H * by + rng.uniform(-H * 0.095, H * 0.095)
            w = rng.uniform(18, 36)
            h = rng.uniform(12, 22)
            roof = lerp((92, 106, 102), (38, 48, 46), rng.random())
            d.rectangle([x - w, y - h, x + w, y + h], fill=roof)
            # 屋脊高光
            d.line(
                [x - w + 3, y - h + 2, x + w - 3, y - h + 2],
                fill=lerp(roof, (200, 214, 206), 0.5),
                width=2,
            )
            d.rectangle([x - w, y - h, x + w, y + h], outline=lerp(roof, (0, 0, 0), 0.55))
            if rng.random() < 0.42:
                windows.append((x, y, rng.uniform(0.6, 1.1)))

    for x, y, strength in windows:
        img = add_glow(
            img,
            int(x),
            int(y),
            int(rng.uniform(9, 16)),
            int(rng.uniform(7, 12)),
            lerp(LAMP, (0, 0, 0), 0.10),
            strength=strength,
            blur=20,
        )
    d = ImageDraw.Draw(img)

    # 灵泉：正中一点青白
    img = add_glow(img, int(cx), int(cy), 58, 46, SPIRIT, strength=0.95, blur=52)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 26, cy - 20, cx + 26, cy + 20], fill=(206, 240, 236), outline=SPIRIT, width=3)

    # 虫灯木：路边的蓝绿点
    for _ in range(140):
        ang = rng.uniform(0, math.tau)
        rr = rng.uniform(0.10, 0.29)
        x = cx + math.cos(ang) * W * rr
        y = cy + math.sin(ang) * H * rr * 0.92
        img = add_glow(img, int(x), int(y), 5, 5, (120, 220, 200), strength=0.55, blur=9)

    # 北面老林压暗
    top = Image.new("RGB", img.size, (0, 0, 0))
    td = ImageDraw.Draw(top)
    td.rectangle([0, 0, W, H * 0.20], fill=(4, 8, 7))
    top = top.filter(ImageFilter.GaussianBlur(120))
    img = Image.fromarray(
        np.clip(
            np.asarray(img, np.float32) + np.asarray(top, np.float32) * 0.85, 0, 255
        ).astype(np.uint8)
    )

    return finish(img, grain=6, vignette=0.66, fog=(int(H * 0.30), int(H * 0.62)))


# --------------------------------------------------------------------------- #
# 灵泉（禁区）
# --------------------------------------------------------------------------- #
def draw_spring():
    rng = random.Random(23)
    img = vgrad(W, H, (30, 44, 44), (14, 20, 21))
    d = ImageDraw.Draw(img)

    # 青石铺地
    for gy in range(0, H, 54):
        d.line([0, gy, W, gy], fill=(40, 54, 53), width=2)
    for gx in range(0, W, 76):
        d.line([gx, 0, gx, H], fill=(40, 54, 53), width=2)

    # 三面高墙
    d.rectangle([W * 0.10, H * 0.06, W * 0.90, H * 0.20], fill=(44, 58, 56))
    d.rectangle([W * 0.04, H * 0.06, W * 0.14, H * 0.92], fill=(40, 54, 52))
    d.rectangle([W * 0.86, H * 0.06, W * 0.96, H * 0.92], fill=(40, 54, 52))

    # 墙上的低阶蛊纹（细密刻线）
    for wx in range(int(W * 0.12), int(W * 0.88), 26):
        d.line([wx, H * 0.09, wx, H * 0.19], fill=(70, 92, 88), width=2)
    for wy in range(int(H * 0.10), int(H * 0.90), 30):
        d.line([W * 0.05, wy, W * 0.13, wy], fill=(66, 88, 84), width=2)
        d.line([W * 0.87, wy, W * 0.95, wy], fill=(66, 88, 84), width=2)

    # 泉眼
    cx, cy = W * 0.5, H * 0.60
    img = add_glow(img, int(cx), int(cy), 190, 130, SPIRIT, strength=1.0, blur=90)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 120, cy - 62, cx + 120, cy + 62], fill=(196, 234, 230))
    d.ellipse([cx - 120, cy - 62, cx + 120, cy + 62], outline=(238, 250, 248), width=4)
    d.ellipse([cx - 74, cy - 36, cx + 74, cy + 36], fill=(222, 244, 242))

    # 水汽
    for i in range(26):
        y = cy - 150 + rng.uniform(-40, 40) + i * 3
        img = add_fog(img, int(y), int(y + 26), (210, 236, 232), strength=0.035)

    return finish(img, grain=6, vignette=0.70, fog=(int(H * 0.42), int(H * 0.78)))


# --------------------------------------------------------------------------- #
# 石木旧屋（青木宅 / 青禾家）
# --------------------------------------------------------------------------- #
def draw_interior(tint=(52, 44, 34), lamp_side="right", seed=31):
    rng = random.Random(seed)
    img = vgrad(W, H, lerp(tint, (26, 24, 20), 0.35), (18, 16, 14))
    d = ImageDraw.Draw(img)

    # 木梁
    for i in range(4):
        y = H * (0.10 + i * 0.055)
        d.rectangle([0, y, W, y + 12], fill=lerp(tint, (10, 8, 6), 0.55))

    # 墙（青石 + 夯土）
    d.rectangle([0, H * 0.34, W, H * 0.80], fill=lerp(tint, (20, 18, 15), 0.35))
    for gx in range(0, W, 110):
        d.line([gx, H * 0.34, gx, H * 0.80], fill=lerp(tint, (10, 9, 7), 0.5), width=2)

    # 木棂窗 + 外侧冷光
    wx0 = W * (0.62 if lamp_side == "left" else 0.08)
    wx1 = W * (0.88 if lamp_side == "left" else 0.34)
    wy0, wy1 = H * 0.14, H * 0.47
    d.rectangle([wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], fill=(28, 24, 20))
    d.rectangle([wx0, wy0, wx1, wy1], fill=(104, 132, 138))
    for gx in np.linspace(wx0, wx1, 4)[1:-1]:
        d.line([gx, wy0, gx, wy1], fill=(32, 28, 24), width=11)
    for gy in np.linspace(wy0, wy1, 3)[1:-1]:
        d.line([wx0, gy, wx1, gy], fill=(32, 28, 24), width=11)
    # 斜落到地面的光斑
    d.polygon(
        [
            (wx0, wy1),
            (wx1, wy1),
            (wx1 + W * 0.09, H * 0.99),
            (wx0 - W * 0.01, H * 0.99),
        ],
        fill=(44, 54, 56),
    )
    img = add_glow(
        img, int((wx0 + wx1) / 2), int((wy0 + wy1) / 2), 240, 210, (170, 205, 212), 0.5, 120
    )
    d = ImageDraw.Draw(img)

    # 床：原木 + 粗布褥子 + 深色棉被
    bx0, bx1 = W * 0.52, W * 0.96
    by0, by1 = H * 0.62, H * 0.94
    d.rectangle([bx0, by0, bx1, by1], fill=(46, 38, 30))
    d.rectangle([bx0 + 16, by0 + 14, bx1 - 16, by1 - 20], fill=(74, 66, 56))
    d.rectangle([bx0 + 16, by0 + 74, bx1 - 16, by1 - 20], fill=(40, 44, 42))
    d.line([bx0 + 16, by0 + 74, bx1 - 16, by0 + 74], fill=(88, 82, 70), width=3)

    # 陶灯
    lx = W * (0.20 if lamp_side == "left" else 0.80)
    img = add_glow(img, int(lx), int(H * 0.72), 190, 170, LAMP, 1.0, 120)
    d = ImageDraw.Draw(img)
    d.ellipse([lx - 22, H * 0.72 - 22, lx + 22, H * 0.72 + 22], fill=(255, 214, 150))

    # 木箱 / 矮案 / 铜盆
    d.rectangle([W * 0.40, H * 0.70, W * 0.50, H * 0.86], fill=(52, 42, 32))
    d.rectangle([W * 0.40, H * 0.70, W * 0.50, H * 0.86], outline=(84, 70, 54), width=3)
    d.rectangle([W * 0.16, H * 0.80, W * 0.30, H * 0.86], fill=(44, 36, 28))
    d.ellipse([W * 0.72, H * 0.34, W * 0.76, H * 0.38], fill=(120, 104, 84))

    return finish(img, grain=8, vignette=0.72, fog=(int(H * 0.50), int(H * 0.90)))


# --------------------------------------------------------------------------- #
# 凡人区夜市
# --------------------------------------------------------------------------- #
def draw_market():
    rng = random.Random(41)
    img = vgrad(W, H, (26, 30, 30), (12, 14, 14))
    d = ImageDraw.Draw(img)

    # 透视小巷：两侧矮房向中点收
    vx, vy = W * 0.5, H * 0.60
    for side in (-1, 1):
        for i in range(7):
            t0 = i / 7
            t1 = (i + 1) / 7
            x0 = W * 0.5 + side * (W * 0.52 - t0 * W * 0.42)
            x1 = W * 0.5 + side * (W * 0.52 - t1 * W * 0.42)
            y0 = H * (0.02 + t0 * 0.30)
            h = H * (0.86 - t0 * 0.40)
            d.polygon(
                [(x0, y0), (x1, y0), (x1, y0 + h), (x0, y0 + h)],
                fill=lerp((40, 34, 28), (14, 12, 10), t0),
            )
            # 瓦檐
            d.polygon(
                [(x0, y0), (x1, y0 + 6), (x1, y0 + 22), (x0, y0 + 16)],
                fill=lerp((20, 22, 22), (10, 10, 10), t0),
            )

    # 地面
    d.polygon([(0, H), (W, H), (W * 0.66, vy), (W * 0.34, vy)], fill=(24, 22, 20))

    # 油纸灯
    for side in (-1, 1):
        for i in range(5):
            t = 0.06 + i * 0.16
            x = W * 0.5 + side * (W * 0.46 - t * W * 0.40)
            y = H * (0.20 + t * 0.52)
            img = add_glow(img, int(x), int(y), 46, 46, LAMP, 0.95, 34)
            d = ImageDraw.Draw(img)
            d.ellipse([x - 11, y - 15, x + 11, y + 15], fill=(255, 208, 140))

    # 摊位布棚 + 水井
    d.polygon([(W * 0.06, H * 0.74), (W * 0.30, H * 0.70), (W * 0.30, H * 0.80), (W * 0.06, H * 0.84)],
              fill=(52, 44, 34))
    d.ellipse([W * 0.70, H * 0.78, W * 0.82, H * 0.92], fill=(44, 46, 44), outline=(78, 82, 78), width=4)

    return finish(img, grain=8, vignette=0.74, fog=(int(H * 0.54), int(H * 0.86)))


# --------------------------------------------------------------------------- #
# 北面老林
# --------------------------------------------------------------------------- #
def draw_forest():
    rng = random.Random(53)
    img = vgrad(W, H, (20, 30, 26), (8, 12, 10))
    d = ImageDraw.Draw(img)

    # 远景雾
    img = add_fog(img, int(H * 0.30), int(H * 0.55), MIST, 0.16)
    d = ImageDraw.Draw(img)

    # 树干：由远及近
    trunks = []
    for _ in range(90):
        depth = rng.random()
        x = rng.uniform(-40, W + 40)
        w = 6 + depth * 46
        trunks.append((depth, x, w))
    for depth, x, w in sorted(trunks):
        shade = lerp((40, 52, 46), (10, 14, 12), depth)
        d.rectangle([x, H * (0.02 + depth * 0.05), x + w, H], fill=shade)
        d.rectangle([x, H * 0.02, x + w * 0.32, H], fill=lerp(shade, (0, 0, 0), 0.35))

    # 倒木与藤
    d.line([0, H * 0.78, W * 0.55, H * 0.72], fill=(26, 32, 26), width=22)
    for _ in range(26):
        x = rng.uniform(0, W)
        d.line([x, 0, x + rng.uniform(-90, 90), H * rng.uniform(0.3, 1.0)],
               fill=(14, 20, 16), width=rng.randint(2, 5))

    # 顶部漏下的光
    img = add_glow(img, int(W * 0.34), int(H * 0.06), 320, 180, (150, 180, 150), 0.32, 150)

    return finish(img, grain=9, vignette=0.80, fog=(int(H * 0.34), int(H * 0.60)))


# --------------------------------------------------------------------------- #
# 人物立绘（剪影 + 轮廓光）
# --------------------------------------------------------------------------- #
PALETTES = {
    "qingmu": ((38, 52, 58), (150, 200, 210)),
    "qingxueling": ((34, 46, 62), (140, 190, 230)),
    "liutao": ((58, 40, 40), (230, 170, 150)),
    "liuyue": ((50, 44, 56), (210, 190, 220)),
    "suer": ((44, 46, 40), (200, 210, 180)),
    "sumei": ((62, 42, 46), (240, 165, 150)),
    "qinghe": ((38, 50, 44), (170, 220, 190)),
    "lanzhou": ((48, 44, 62), (228, 206, 192)),
    "dalan": ((60, 44, 40), (236, 178, 158)),
    "xiaolan": ((46, 50, 58), (208, 222, 232)),
}


def draw_portrait(key, seed=61):
    bg, rim = PALETTES[key]
    rng = random.Random(seed)
    img = vgrad(PW, PH, lerp(bg, (10, 12, 14), 0.15), (8, 9, 11))
    img = add_glow(img, int(PW * 0.5), int(PH * 0.30), 260, 300, bg, 1.0, 130)
    d = ImageDraw.Draw(img)

    cx = PW * 0.5
    head_r = PH * rng.uniform(0.085, 0.10)
    head_y = PH * 0.30

    # 肩
    d.polygon(
        [
            (cx - PW * 0.40, PH * 1.02),
            (cx - PW * 0.30, PH * 0.60),
            (cx - PW * 0.13, PH * 0.47),
            (cx + PW * 0.13, PH * 0.47),
            (cx + PW * 0.30, PH * 0.60),
            (cx + PW * 0.40, PH * 1.02),
        ],
        fill=lerp(bg, (0, 0, 0), 0.55),
    )
    # 头
    d.ellipse(
        [cx - head_r, head_y - head_r * 1.12, cx + head_r, head_y + head_r * 1.12],
        fill=lerp(bg, (0, 0, 0), 0.42),
    )
    # 发
    d.ellipse(
        [cx - head_r * 1.16, head_y - head_r * 1.34, cx + head_r * 1.16, head_y + head_r * 0.50],
        fill=lerp(bg, (0, 0, 0), 0.72),
    )

    # 轮廓光（左侧一道）
    rim_layer = Image.new("RGB", img.size, (0, 0, 0))
    rd = ImageDraw.Draw(rim_layer)
    rd.arc(
        [cx - head_r * 1.1, head_y - head_r * 1.25, cx + head_r * 1.1, head_y + head_r * 1.35],
        start=120,
        end=225,
        fill=rim,
        width=7,
    )
    rd.line(
        [(cx - PW * 0.155, PH * 0.50), (cx - PW * 0.30, PH * 0.66), (cx - PW * 0.36, PH * 1.02)],
        fill=rim,
        width=6,
    )
    rim_layer = rim_layer.filter(ImageFilter.GaussianBlur(9))
    img = Image.fromarray(
        np.clip(
            np.asarray(img, np.float32) + np.asarray(rim_layer, np.float32) * 0.85, 0, 255
        ).astype(np.uint8)
    )

    # 底部压暗
    img = add_vignette(img, 0.55)
    end = Image.new("RGB", img.size, (0, 0, 0))
    ed = ImageDraw.Draw(end)
    ed.rectangle([0, PH * 0.82, PW, PH], fill=(6, 7, 8))
    end = end.filter(ImageFilter.GaussianBlur(70))
    img = Image.fromarray(
        np.clip(np.asarray(img, np.float32) + np.asarray(end, np.float32) * 0.9, 0, 255).astype(np.uint8)
    )

    return add_grain(img, 6)


def main():
    if "--force" not in sys.argv:
        existing = []
        for d in (SCENES, PORTRAITS):
            if os.path.isdir(d):
                existing += [f for f in os.listdir(d) if f.lower().endswith((".jpg", ".png"))]
        if existing:
            raise SystemExit(
                f"拒绝运行：{SCENES} / {PORTRAITS} 下已有 {len(existing)} 张图。\n"
                "本脚本会覆盖它们（含作者的真图）。确认要覆盖请加 --force。"
            )
    os.makedirs(SCENES, exist_ok=True)
    os.makedirs(THUMBS, exist_ok=True)

    # 只生成立绘时：python tools/gen_placeholders.py lanzhou dalan
    # 绝不碰已有文件之外的东西，方便在别人改图的同时补新角色
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    if only:
        for key in only:
            if key not in PALETTES:
                print(f"  ! 未知人物：{key}（可用：{', '.join(PALETTES)}）")
                continue
            p = draw_portrait(key)
            path = os.path.join(PORTRAITS, f"{key}.png")
            if os.path.exists(path):
                print(f"  - 已存在，跳过：portraits/{key}.png")
                continue
            p.save(path, "PNG")
            p.resize((120, 120), Image.LANCZOS).convert("RGB").save(
                os.path.join(THUMBS, f"{key}.jpg"), "JPEG", quality=85
            )
            print(f"  + portraits/{key}.png  {os.path.getsize(path) // 1024} KB")
        print("done (只生成立绘)")
        return

    scenes = {
        "qingjiazhai-map": draw_map(),
        "lingquan": draw_spring(),
        "qingmu-house": draw_interior((54, 44, 34), "right", 31),
        "qinghe-house": draw_interior((40, 46, 38), "left", 37),
        "night-market": draw_market(),
        "old-forest": draw_forest(),
    }
    for name, im in scenes.items():
        path = os.path.join(SCENES, f"{name}.jpg")
        im.convert("RGB").save(path, "JPEG", quality=82, optimize=True)
        print(f"  scenes/{name}.jpg  {os.path.getsize(path) // 1024} KB")

    for key in PALETTES:
        p = draw_portrait(key)
        path = os.path.join(PORTRAITS, f"{key}.png")
        p.save(path, "PNG")
        t = p.resize((120, 120), Image.LANCZOS).convert("RGB")
        t.save(os.path.join(THUMBS, f"{key}.jpg"), "JPEG", quality=85)
        print(f"  portraits/{key}.png  {os.path.getsize(path) // 1024} KB")

    print("done")


if __name__ == "__main__":
    main()
