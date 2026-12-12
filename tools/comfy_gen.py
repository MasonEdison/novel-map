"""调用本地 ComfyUI 出图（只发 HTTP 请求，不修改 ComfyUI 的任何配置文件）。

用法：
    python tools/comfy_gen.py --prompt-file tools/prompts/qingjiazhai-map.txt --name qingjiazhai-map
    python tools/comfy_gen.py --prompt "a dark misty mountain village" --name test

可选参数：
    --width / --height   默认 1536x864（16:9）
    --steps              默认 10（z_image_turbo 是蒸馏模型，10 步足够）
    --seed               默认随机
    --out-dir            默认 .gen
"""

from __future__ import annotations

import argparse
import json
import os
import random
import time
import urllib.parse
import urllib.request
import uuid

BASE = os.environ.get("COMFY_URL", "http://127.0.0.1:8188")


def post_json(path: str, payload: dict) -> dict:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        BASE + path, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def get_json(path: str) -> dict:
    with urllib.request.urlopen(BASE + path, timeout=30) as r:
        return json.loads(r.read())


def build_graph(prompt: str, width: int, height: int, steps: int, seed: int, prefix: str) -> dict:
    """照抄本机已验证的 z_image_turbo 图（UNETLoader + CLIPLoader(lumina2) + ae VAE）。"""
    return {
        "28": {
            "class_type": "UNETLoader",
            "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"},
        },
        "30": {
            "class_type": "CLIPLoader",
            "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "lumina2", "device": "default"},
        },
        "29": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
        "11": {
            "class_type": "ModelSamplingAuraFlow",
            "inputs": {"shift": 3.0, "model": ["28", 0]},
        },
        "27": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["30", 0]}},
        "33": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["27", 0]}},
        "13": {
            "class_type": "EmptySD3LatentImage",
            "inputs": {"width": width, "height": height, "batch_size": 1},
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
                "latent_image": ["13", 0],
            },
        },
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["29", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": prefix, "images": ["8", 0]}},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--name", default="comfy-out")
    ap.add_argument("--width", type=int, default=1536)
    ap.add_argument("--height", type=int, default=864)
    ap.add_argument("--steps", type=int, default=10)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--out-dir", default=".gen")
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    if args.prompt_file:
        with open(args.prompt_file, encoding="utf-8") as f:
            prompt = f.read().strip()
    elif args.prompt:
        prompt = args.prompt.strip()
    else:
        ap.error("要么给 --prompt，要么给 --prompt-file")
        return

    seed = args.seed if args.seed is not None else random.randint(1, 2**31 - 1)
    graph = build_graph(prompt, args.width, args.height, args.steps, seed, args.name)

    print(f"提交：{args.width}x{args.height} · {args.steps} steps · seed {seed}")
    res = post_json("/prompt", {"prompt": graph, "client_id": str(uuid.uuid4())})

    if res.get("node_errors"):
        print("节点报错：", json.dumps(res["node_errors"], ensure_ascii=False, indent=2))
        return
    pid = res.get("prompt_id")
    print("prompt_id:", pid)

    # 轮询
    t0 = time.time()
    while True:
        time.sleep(2)
        hist = get_json(f"/history/{pid}")
        if hist:
            entry = hist[pid]
            outs = entry.get("outputs", {})
            images = []
            for node_out in outs.values():
                images.extend(node_out.get("images", []))
            if images:
                os.makedirs(args.out_dir, exist_ok=True)
                for i, img in enumerate(images):
                    qs = urllib.parse.urlencode(
                        {
                            "filename": img["filename"],
                            "subfolder": img.get("subfolder", ""),
                            "type": img.get("type", "output"),
                        }
                    )
                    with urllib.request.urlopen(f"{BASE}/view?{qs}", timeout=60) as r:
                        blob = r.read()
                    ext = os.path.splitext(img["filename"])[1] or ".png"
                    suffix = "" if i == 0 else f"-{i}"
                    path = os.path.join(args.out_dir, f"{args.name}{suffix}{ext}")
                    with open(path, "wb") as f:
                        f.write(blob)
                    print(f"✅ {path}  ({len(blob) // 1024} KB)  用时 {time.time() - t0:.1f}s")
                print("原始文件名:", ", ".join(i["filename"] for i in images))
                return
        if time.time() - t0 > args.timeout:
            print("超时，没等到结果")
            return


if __name__ == "__main__":
    main()
