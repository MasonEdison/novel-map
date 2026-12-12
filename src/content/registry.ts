/**
 * 世界注册表
 *
 * 目录约定：
 *   src/content/worlds/<worldId>/world.ts
 *   src/content/worlds/<worldId>/nodes/*.ts
 *   src/content/worlds/<worldId>/characters/*.ts
 *
 * 加一个世界 = 建一个目录，不需要在别处登记。
 * 每个世界的 id 唯一性、引用闭合、父链无环，**都在自己世界内**校验；
 * 跨世界引用一律报错（热点指不到别的世界去）。
 */

import type { Character, NodeId, SceneNode, World } from '../types/content';

export interface WorldPack {
  id: string;
  world: World;
  nodes: SceneNode[];
  characters: Character[];
  nodeById: Map<NodeId, SceneNode>;
  charById: Map<string, Character>;
}

const worldModules = import.meta.glob<{ default: World }>('./worlds/*/world.ts', { eager: true });
const nodeModules = import.meta.glob<{ default: SceneNode }>('./worlds/*/nodes/*.ts', {
  eager: true,
});
const charModules = import.meta.glob<{ default: Character }>('./worlds/*/characters/*.ts', {
  eager: true,
});

function worldIdOf(path: string): string {
  const m = /^\.\/worlds\/([^/]+)\//.exec(path);
  if (!m || !m[1]) throw new Error(`[内容] 无法从路径解析世界 id：${path}`);
  return m[1];
}

interface Bucket {
  world?: World;
  nodes: SceneNode[];
  characters: Character[];
}

const buckets = new Map<string, Bucket>();

function bucketOf(id: string): Bucket {
  let b = buckets.get(id);
  if (!b) {
    b = { nodes: [], characters: [] };
    buckets.set(id, b);
  }
  return b;
}

for (const [path, mod] of Object.entries(worldModules)) bucketOf(worldIdOf(path)).world = mod.default;
for (const [path, mod] of Object.entries(nodeModules)) bucketOf(worldIdOf(path)).nodes.push(mod.default);
for (const [path, mod] of Object.entries(charModules)) {
  bucketOf(worldIdOf(path)).characters.push(mod.default);
}

/* ------------------------------------------------------------------ *
 * 分世界自检：失败直接抛错，Vite 红屏
 * ------------------------------------------------------------------ */
function fail(where: string, message: string): never {
  throw new Error(`[内容自检失败 · ${where}] ${message}`);
}

function assertUnique(where: string, ids: string[], label: string): void {
  const seen = new Set<string>();
  for (const id of ids) {
    if (seen.has(id)) fail(where, `${label} id 重复：「${id}」`);
    seen.add(id);
  }
}

const packs: WorldPack[] = [];

for (const [worldId, b] of [...buckets.entries()].sort(([a], [c]) => a.localeCompare(c))) {
  if (!b.world) fail(worldId, '缺少 world.ts');

  const nodes = [...b.nodes].sort((x, y) => x.id.localeCompare(y.id));
  const characters = [...b.characters].sort((x, y) => x.id.localeCompare(y.id));
  const nodeById = new Map<NodeId, SceneNode>(nodes.map((n) => [n.id, n]));
  const charById = new Map<string, Character>(characters.map((c) => [c.id, c]));

  assertUnique(worldId, nodes.map((n) => n.id), '节点');
  assertUnique(worldId, characters.map((c) => c.id), '人物');

  for (const n of nodes) {
    if (n.parent === n.id) fail(worldId, `节点「${n.id}」的 parent 指向自己`);
    if (n.parent !== null && !nodeById.has(n.parent)) {
      fail(worldId, `节点「${n.id}」的 parent「${n.parent}」不存在（不许跨世界）`);
    }
    for (const h of n.hotspots) {
      if (!nodeById.has(h.to)) {
        fail(worldId, `节点「${n.id}」的热点「${h.label}」指向不存在的节点「${h.to}」`);
      }
    }
    if (!n.image) fail(worldId, `节点「${n.id}」没有配图`);
    if (!n.info.bio) fail(worldId, `节点「${n.id}」的简介为空（必填）`);
  }

  for (const n of nodes) {
    const seen = new Set<string>();
    let cursor: SceneNode | undefined = n;
    while (cursor) {
      if (seen.has(cursor.id)) fail(worldId, `父链成环：从「${n.id}」回到「${cursor.id}」`);
      seen.add(cursor.id);
      cursor = cursor.parent ? nodeById.get(cursor.parent) : undefined;
    }
  }

  if (!nodeById.has(b.world.entry)) fail(worldId, `world.entry「${b.world.entry}」不存在`);

  for (const c of characters) {
    if (c.node !== undefined && !nodeById.has(c.node)) {
      fail(worldId, `人物「${c.name}」的 node「${c.node}」不存在`);
    }
    if (!c.bio) fail(worldId, `人物「${c.name}」的简介为空（必填）`);
  }

  packs.push({ id: worldId, world: b.world, nodes, characters, nodeById, charById });
}

if (packs.length === 0) throw new Error('[内容] 一个世界都没有，检查 src/content/worlds/');

export const worlds: WorldPack[] = packs;
export const worldById = new Map<string, WorldPack>(packs.map((p) => [p.id, p]));

/** 没有指定世界时用哪个：取 id 排序第一个 */
export const defaultWorldId: string = packs[0]?.id ?? 'gu';

/** 某节点此刻在场的人物 —— 唯一反查入口（单一数据源） */
export function castAt(pack: WorldPack, nodeId: NodeId): Character[] {
  return pack.characters
    .filter((c) => c.node === nodeId)
    .sort((a, b) => (b.weight ?? 0) - (a.weight ?? 0) || a.id.localeCompare(b.id));
}
