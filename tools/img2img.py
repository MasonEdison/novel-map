"""图生图（img2img）：保脸改身材 / 换衣服。

用法：
    python tools/img2img.py <源图> <提示词文件> <输出名> [--denoise 0.6] [--seed 123]

原理：把源图 POST 到 ComfyUI 的 /upload/image（它自己的 input 目录，正常用法，不改配置），
      LoadImage → VAEEncode → KSampler(denoise<1) → VAEDecode → SaveImage。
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comfy_gen import get_json, post_json  # noqa: E402

BASE = "http://127.0.0.1:8188"
OUT = ".gen/img2img"


def upload_image(path: str) -> str:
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


def build_graph(image_name: str, prompt: str, w: int, h: int, denoise: float, seed: int,
                steps: int, prefix: str) -> dict:
    return {
        "10": {"class_type": "LoadImage", "inputs": {"image": image_name}},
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
        "12": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["29", 0]}},
        "3": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": steps,
                "cfg": 1.0,
                "sampler_name": "res_multistep",
                "scheduler": "simple",
                "denoise": denoise,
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
    ap.add_argument("--denoise", type=float, default=0.6)
    ap.add_argument("--seed", type=int, default=4242)
    ap.add_argument("--steps", type=int, default=14)
    ap.add_argument("--width", type=int, default=768)
    ap.add_argument("--height", type=int, default=1024)
    args = ap.parse_args()

    with open(args.prompt_file, encoding="utf-8") as f:
        prompt = f.read().strip()

    img_name = upload_image(args.source)
    print("已上传:", img_name, flush=True)

    graph = build_graph(
        img_name, prompt, args.width, args.height, args.denoise, args.seed, args.steps, args.name
    )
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
        os.makedirs(OUT, exist_ok=True)
        img = images[0]
        qs = urllib.parse.urlencode(
            {"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": "output"}
        )
        with urllib.request.urlopen(f"{BASE}/view?{qs}", timeout=60) as r:
            blob = r.read()
        path = os.path.join(OUT, f"{args.name}.png")
        with open(path, "wb") as f:
            f.write(blob)
        print(f"✓ {path}  {len(blob)//1024} KB  {time.time()-t0:.0f}s", flush=True)
        return
    print("超时", flush=True)


if __name__ == "__main__":
    main()
