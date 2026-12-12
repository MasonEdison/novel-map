"""只读探查 ComfyUI 的 API：看上一次跑过的 workflow 长什么样。

用法：python tools/comfy_probe.py
不修改 ComfyUI 任何文件，只发 GET 请求。
"""

import json
import urllib.request

BASE = "http://127.0.0.1:8188"


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=15) as r:
        return json.loads(r.read())


def mask(v):
    if isinstance(v, list):
        return "[" + ", ".join(str(x) for x in v) + "]"
    if isinstance(v, str):
        return v if len(v) <= 48 else f"<{len(v)} chars>"
    return v


def main():
    hist = get("/history?max_items=1")
    if not hist:
        print("没有历史记录")
        return
    pid = list(hist)[0]
    entry = hist[pid]
    graph = entry["prompt"][2]
    print(f"prompt_id = {pid}")
    print(f"节点数 = {len(graph)}\n")

    def order(nid):
        tail = nid.split(":")[-1]
        return int(tail) if tail.isdigit() else 0

    for nid in sorted(graph, key=order):
        node = graph[nid]
        title = node.get("_meta", {}).get("title", "")
        print(f"[{nid}] {node['class_type']}   {title}")
        for k, v in node["inputs"].items():
            print(f"      {k} = {mask(v)}")
        print()

    # 输出文件名
    for nid, node in graph.items():
        if node["class_type"] == "SaveImage":
            print("SaveImage filename_prefix:", node["inputs"].get("filename_prefix"))
    outs = entry.get("outputs", {})
    print("outputs keys:", list(outs))


if __name__ == "__main__":
    main()
