# 小说地图 / novel-map

> **公开演示版**：人物档案里的逐章记录（含成人内容）已移除，人物立绘的外貌提示词也未包含。
> 私人素材库不在本仓库，因此「出场章节」只保留了少量中性示例。
把小说里的世界观做成一张可以点开的地图：点热点 → 场景图 + 介绍 + 在场人物；点人物 → 立绘 + 档案。

**一个仓库装多个世界观**，顶栏右侧切换。

## 现在能跑了

首页 `#/` 是世界观选择页，两张卡片进去各自的世界。

```bash
npm install
npm run dev        # http://localhost:5180
```

| 世界 | 入口 | 层级 |
|---|---|---|
| **首页** | `#/` | 选世界观 |
| 蛊真人 · 青木 | `#/gu` | 青家寨附近地区 → 青家寨 → 5 个地点（3 层） |
| 末日黑夜求生 | `#/zombie` | 北区街区 → 高层公寓 → 8 层走廊 → 803 房（4 层） |

## 技术栈

Vite 8 + React 19 + TypeScript · HashRouter · CSS Modules + CSS 变量 · 内容一实体一 `.ts`（`import.meta.glob` 自动发现）· ESLint + Prettier · 路径别名 `@` → `src`

## 加内容

| 想加什么 | 怎么做 |
|---|---|
| **一个世界观** | 建 `src/content/worlds/<id>/`（`world.ts` + `nodes/` + `characters/`）+ `public/media/<id>/` |
| **一个地点** | `worlds/<id>/nodes/` 丢一个 `.ts`，到父节点的 `hotspots` 加一行 |
| **一个人物** | `worlds/<id>/characters/` 丢一个 `.ts`，`node` 填所在节点 id |
| **换图** | 覆盖 `public/media/<id>/scenes/` 或 `portraits/<人物>/main.*`，不用改代码 |

都不用登记、不用改索引、不用 rebuild。

## 量坐标

```
http://localhost:5180/?debug=1#/gu/qingjiazhai-region
```

鼠标移动实时读 `x, y`，热点标签强制显示自身坐标。

## 目录

```
src/
├─ components/  lib/  styles/  types/    ← 引擎，所有世界共用
├─ content/
│  ├─ registry.ts                        世界注册表 + 分世界自检
│  └─ worlds/{gu,zombie}/                ← 内容，一个世界一个目录
├─ App.tsx  main.tsx
public/media/{gu,zombie}/                 ← 图片，与世界同名
tools/                                    ← 生图 / 迁移 / 同步脚本
docs/                                     ← 7 篇文档
```

## 文档

| 文档 | 作用 |
|---|---|
| [01-需求确认书](docs/01-需求确认书.md) | 是什么、三层结构、内容槽位、判断 D1–D23、字段表 |
| [02-版本路线图](docs/02-版本路线图.md) | P0.1 → P1.0 八步、节奏规则、待办池 |
| [03-技术路线](docs/03-技术路线.md) | 技术栈、TypeScript 内容契约、路由、样式、图片规范 |
| [04-v1落地记录](docs/04-v1落地记录.md) | 实际交付 vs 设计稿的差异、踩过的坑 |
| [05-待做清单](docs/05-待做清单.md) | v2 候选 7 项 + 更远 7 项 + 待校对内容 |
| [06-本地AI出图](docs/06-本地AI出图.md) | ComfyUI / 即梦出图、去水印、提示词经验 |
| [07-多世界观](docs/07-多世界观.md) | 世界注册表、目录约定、加一个世界的三步 |

每个世界自己的总览在 `src/content/worlds/<id>/_索引.md`。

## 工作产物

AI 原图、参考脸、废弃稿**不在仓库里**，在 `D:\Code\novel-map-assets\`（约 42 MB）。这样仓库只有 12 MB 左右。
