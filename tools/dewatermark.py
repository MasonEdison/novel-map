r"""把即梦生成图右下角的 AI 水印补掉，并转成项目规格 1600x900。

算法：从框外向内做「扩散填充」（blur + 还原已知区域，反复迭代），
      水印像素本身完全被排除在计算之外，所以不会像模糊回填那样留下淡影。
      最后补颗粒、羽化边界。

用法：
    python tools/dewatermark.py "E:\Download\xxx.png" public/media/scenes/qingjiazhai-map.jpg
    python tools/dewatermark.py in.png out.jpg --box 1990,1235,2560,1415
"""

from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# 即梦水印在这张 2560x1440 图上的位置（已人工核对）
DEFAULT_BOX = (1990, 1235, 2560, 1415)


def parse_box(raw: str | None) -> tuple[int, int, int, int]:
    if not raw:
        return DEFAULT_BOX
    parts = [int(p) for p in raw.split(",")]
    if len(parts) != 4:
        raise SystemExit("--box 需要 4 个数字：x0,y0,x1,y1")
    return (parts[0], parts[1], parts[2], parts[3])


def inpaint(im: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    x0, y0, x1, y1 = box
    pad = 12  # 把水印的抗锯齿边缘也吃掉
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(im.width, x1 + pad), min(im.height, y1 + pad)

    full_mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(full_mask).rectangle([x0, y0, x1, y1], fill=255)
    # 羽化后的蒙版：既用于扩散时的"已知区"边界，也用于最后的合成
    soft_mask = full_mask.filter(ImageFilter.GaussianBlur(18))

    # —— 在 1/4 分辨率上做扩散，快且足够平滑 ——
    scale = 4
    small = im.resize((im.width // scale, im.height // scale), Image.LANCZOS)
    small_mask = soft_mask.resize(small.size, Image.LANCZOS)
    known = small.copy()
    fill = small.copy()

    for _ in range(180):
        fill = fill.filter(ImageFilter.GaussianBlur(4))
        fill = Image.composite(fill, known, small_mask)

    # 放大回原尺寸，只取蒙版内部
    fill_full = fill.resize(im.size, Image.LANCZOS)
    out = Image.composite(fill_full, im, soft_mask)

    # 补颗粒，避免这块比周围干净
    arr = np.asarray(out).astype(np.float32)
    rng = np.random.default_rng(7)
    noise = rng.normal(0.0, 5.0, (y1 - y0, x1 - x0))[:, :, None]
    arr[y0:y1, x0:x1] = np.clip(arr[y0:y1, x0:x1] + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def main():
    if len(sys.argv) < 3:
        raise SystemExit("用法: python tools/dewatermark.py <源图> <输出jpg> [--box x0,y0,x1,y1]")
    src, dst = sys.argv[1], sys.argv[2]
    box = parse_box(sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == "--box" else None)

    im = Image.open(src).convert("RGB")
    print("原始尺寸:", im.size, "补图区域:", box)

    fixed = inpaint(im, box)
    os.makedirs(".gen", exist_ok=True)
    fixed.save(".gen/_patched_full.png")
    fixed.crop(
        (
            max(0, box[0] - 280),
            max(0, box[1] - 180),
            min(im.width, box[2] + 6),
            min(im.height, box[3] + 26),
        )
    ).save(".gen/_patched_corner.png")

    out = fixed.resize((1600, 900), Image.LANCZOS)
    out.save(dst, "JPEG", quality=88, optimize=True)
    print("写出:", dst, os.path.getsize(dst) // 1024, "KB", out.size)


if __name__ == "__main__":
    main()
