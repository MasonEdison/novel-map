"""把 .gen/chars/ 里的图拼成对照表，方便一次看完。

输出：
    .shots/sheet-<人物>.jpg   每个人物一张横排表
    .shots/sheet-all.jpg      全员总览（每人取第一张）
"""

from __future__ import annotations

import os
import re
from collections import defaultdict

from PIL import Image, ImageDraw, ImageFont

SRC = ".gen/chars"
DST = ".shots"

BG = (10, 11, 13)
FG = (232, 230, 227)
ACCENT = (127, 212, 193)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def group_files() -> dict[str, list[tuple[int, str]]]:
    groups: dict[str, list[tuple[int, str]]] = defaultdict(list)
    if not os.path.isdir(SRC):
        return groups
    for f in sorted(os.listdir(SRC)):
        if not f.lower().endswith(".png"):
            continue
        m = re.match(r"(.+)-(\d+)\.png$", f)
        if not m:
            continue
        groups[m.group(1)].append((int(m.group(2)), os.path.join(SRC, f)))
    for k in groups:
        groups[k].sort()
    return groups


def make_sheet(files: list[tuple[int, str]], title: str, cell_w: int = 420) -> Image.Image:
    thumbs = []
    for _, path in files:
        im = Image.open(path).convert("RGB")
        ratio = cell_w / im.width
        thumbs.append(im.resize((cell_w, int(im.height * ratio)), Image.LANCZOS))

    cell_h = max(t.height for t in thumbs)
    pad, top = 14, 58
    width = pad + len(thumbs) * (cell_w + pad)
    height = top + cell_h + pad
    sheet = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad + 2, 16), title, fill=ACCENT, font=load_font(30))

    for i, t in enumerate(thumbs):
        x = pad + i * (cell_w + pad)
        sheet.paste(t, (x, top))
        d.rectangle([x, top, x + cell_w - 1, top + t.height - 1], outline=(46, 50, 56))
        d.text((x + 8, top + t.height - 30), f"{i + 1}", fill=FG, font=load_font(22))
    return sheet


def main():
    os.makedirs(DST, exist_ok=True)
    groups = group_files()
    if not groups:
        print("没有图")
        return

    for name, files in groups.items():
        sheet = make_sheet(files, name)
        path = os.path.join(DST, f"sheet-{name}.jpg")
        sheet.save(path, "JPEG", quality=88)
        print(f"  {path}  {sheet.size}  ({len(files)} 张)")

    # 全员总览：每人取第一张
    firsts = [(0, files[0][1]) for name, files in groups.items() if name != "yard"]
    if firsts:
        sheet = make_sheet(firsts, "全员总览", cell_w=300)
        path = os.path.join(DST, "sheet-all.jpg")
        sheet.save(path, "JPEG", quality=88)
        print(f"  {path}  {sheet.size}")


if __name__ == "__main__":
    main()
