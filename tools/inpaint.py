r"""局部重绘（inpaint）：保住脸，只重画指定区域。

原理：
  1. 用 PIL 生成一张白=重画 / 黑=保留 的蒙版（带羽化）
  2. 把源图和蒙版都上传到 ComfyUI 的 input 目录
  3. LoadImage + LoadImageMask → VAEEncodeForInpaint → KSampler → VAEDecode
  4. 下载结果后，在 Python 里用同一张羽化蒙版把**蒙版外的像素逐字节还原成原图**
     —— 这一步是关键，保证脸/头发/背景完全不动，不是"差不多"。

用法：
    python tools/inpaint.py 源图 提示词文件 输出名 --box x0,y0,x1,y1 [--grow 10] [--feather 24]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import uuid

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comfy_gen import get_json, post_json  # noqa: E402

BASE = "http://127.0.0.1:8188"
WORK = ".gen/inpaint"


def upload(path: str) -> str:
    boundary = "----dsh" + uuid.uuid4().hex
    with open(path, "rb") as f:
        blob = f.read()
    name = os.path.basename(path)
    body = b""
    body += f"--{boundary}\r\n".encode()
    body += f'Content-Disposition: form-data; name="image"; filename="{name}"\r\n'.encode()
    body += b"Content-Type: image/png\r\n\r\n" + blob + b"\r\n"
    body += f"--{boundary}\r\n".encode()
    body += b'Content-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n'
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        BASE + "/upload/image",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.loads(r.read())
    sub = res.get("subfolder", "")
    return f"{sub}/{res['name']}" if sub else res["name"]


def make_mask(size: tuple[int, int], box: tuple[int, int, int, int], feather: int) -> Image.Image:
    """白=重画 黑=保留，边缘羽化。"""
    w, h = size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))


def build_graph(src_name: str, mask_name: str, prompt: str, steps: int, seed: int,
                grow: int, prefix: str) -> dict:
    return {
        "10": {"class_type": "LoadImage", "inputs": {"image": src_name}},
        "20": {"class_type": "LoadImageMask", "inputs": {"image": mask_name, "channel": "red"}},
        "28": {
            "class_type": "UNETLoader",
            "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"},
        },
        "30": {
            "class_type": "CLIPLoader",
            "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "lumina2", "device": "default"},
        },
        "29": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
        "11": {"class_type": "ModelSamplingAuraFlow", "inputs": {"shift": 3.0, "model": ["28", 0]}},
        "27": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["30", 0]}},
        "33": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["27", 0]}},
        "12": {
            "class_type": "VAEEncodeForInpaint",
            "inputs": {
                "pixels": ["10", 0],
                "vae": ["29", 0],
                "mask": ["20", 0],
                "grow_mask_by": grow,
            },
        },
        "3": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": steps,
                "cfg": 1.0,
                "sampler_name": "res_multistep",
                "scheduler": "simple",
                "denoise": 1.0,
                "model": ["11", 0],
                "positive": ["27", 0],
                "negative": ["33", 0],
                "latent_image": ["12", 0],
            },
        },
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["29", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": prefix, "images": ["8", 0]}},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("prompt_file")
    ap.add_argument("name")
    ap.add_argument("--box", required=True, help="x0,y0,x1,y1 像素坐标")
    ap.add_argument("--feather", type=int, default=24)
    ap.add_argument("--grow", type=int, default=10)
    ap.add_argument("--steps", type=int, default=14)
    ap.add_argument("--seed", type=int, default=8801)
    args = ap.parse_args()

    os.makedirs(WORK, exist_ok=True)
    box = tuple(int(v) for v in args.box.split(","))
    orig = Image.open(args.source).convert("RGB")

    mask = make_mask(orig.size, box, args.feather)
    src_path = os.path.join(WORK, f"{args.name}_src.png")
    mask_path = os.path.join(WORK, f"{args.name}_mask.png")
    orig.save(src_path)
    mask.convert("RGB").save(mask_path)

    with open(args.prompt_file, encoding="utf-8") as f:
        prompt = f.read().strip()

    src_name = upload(src_path)
    mask_name = upload(mask_path)
    print(f"源图 {orig.size} · 蒙版 {box} · feather {args.feather}", flush=True)

    graph = build_graph(src_name, mask_name, prompt, args.steps, args.seed, args.grow, args.name)
    res = post_json("/prompt", {"prompt": graph, "client_id": str(uuid.uuid4())})
    if res.get("node_errors"):
        print("节点报错:", json.dumps(res["node_errors"], ensure_ascii=False))
        return
    pid = res["prompt_id"]

    t0 = time.time()
    while time.time() - t0 < 300:
        time.sleep(1.5)
        hist = get_json(f"/history/{pid}")
        if not hist:
            continue
        images = []
        for out in hist[pid].get("outputs", {}).values():
            images.extend(out.get("images", []))
        if not images:
            continue
        img = images[0]
        qs = urllib.parse.urlencode(
            {"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": "output"}
        )
        with urllib.request.urlopen(f"{BASE}/view?{qs}", timeout=60) as r:
            blob = r.read()
        raw_path = os.path.join(WORK, f"{args.name}_raw.png")
        with open(raw_path, "wb") as f:
            f.write(blob)

        # —— 关键一步：蒙版外逐像素还原原图 ——
        gen = Image.open(raw_path).convert("RGB")
        if gen.size != orig.size:
            gen = gen.resize(orig.size, Image.LANCZOS)
        a = np.asarray(orig, dtype=np.float32)
        b = np.asarray(gen, dtype=np.float32)
        m = np.asarray(mask, dtype=np.float32)[:, :, None] / 255.0

        # 接缝色彩对齐：取羽化过渡带（0.05<m<0.95），算两图在这条带上的色差，
        # 把重画区域的整体色偏拉回原图，接缝就看不出来了
        ring = (m[:, :, 0] > 0.05) & (m[:, :, 0] < 0.95)
        if ring.sum() > 200:
            delta = a[ring].mean(axis=0) - b[ring].mean(axis=0)
            b = b + delta[None, None, :]

        out = a * (1.0 - m) + b * m
        final = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
        dst = os.path.join(WORK, f"{args.name}.png")
        final.save(dst)
        print(f"✓ {dst}  ({os.path.getsize(dst)//1024} KB)  用时 {time.time()-t0:.0f}s", flush=True)
        return
    print("超时", flush=True)


if __name__ == "__main__":
    main()
