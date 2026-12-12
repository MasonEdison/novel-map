import { defaultWorldId, worldById, type WorldPack } from '@/content/registry';
import type { NodeId, SceneNode } from '@/types/content';

/** 从最外层到目标节点的完整链 */
export function getChain(pack: WorldPack, id: NodeId): SceneNode[] {
  const chain: SceneNode[] = [];
  const guard = new Set<NodeId>();
  let cursor: SceneNode | undefined = pack.nodeById.get(id);

  while (cursor) {
    if (guard.has(cursor.id)) break; // 注册表自检已挡环，这里只防死循环
    guard.add(cursor.id);
    chain.unshift(cursor);
    cursor = cursor.parent ? pack.nodeById.get(cursor.parent) : undefined;
  }

  return chain;
}

/** 链 → hash 路径，形如 /gu/qingjiazhai-region/qingjiazhai */
export function chainToPath(pack: WorldPack, chain: SceneNode[]): string {
  return '/' + [pack.id, ...chain.map((n) => n.id)].join('/');
}

export function pathFor(pack: WorldPack, id: NodeId): string {
  return chainToPath(pack, getChain(pack, id));
}

export function entryNodeOf(pack: WorldPack): SceneNode {
  const node = pack.nodeById.get(pack.world.entry);
  if (!node) throw new Error(`[路由] 世界「${pack.id}」的 entry「${pack.world.entry}」不存在`);
  return node;
}

/** 切世界：落到那个世界的入口节点 */
export function entryPathOf(pack: WorldPack): string {
  return pathFor(pack, entryNodeOf(pack).id);
}

export type Route =
  /** 首页：选世界观 */
  | { kind: 'home' }
  /** 世界内 */
  | {
      kind: 'world';
      pack: WorldPack;
      target: SceneNode;
      chain: SceneNode[];
      /** 规范化路径：与地址栏不一致时用 replace 自愈 */
      canonicalPath: string;
      /** 旧地址（不带世界段）被识别到，需要跳一次 */
      legacy: boolean;
    };

/**
 * 路由解析规则
 *   `#/`                       → 首页
 *   `#/` + 已知世界 id + 节点…  → 世界内
 *   `#/` + 其它（旧地址）       → 归到默认世界，replace 到规范路径
 *   `#/` + 谁也不认识的段       → 回首页
 */
export function resolveRoute(segments: string[]): Route {
  const first = segments[0];
  if (!first) return { kind: 'home' };

  const named = worldById.get(first);
  if (named) {
    return worldRoute(named, segments.slice(1), false);
  }

  const fallback = worldById.get(defaultWorldId);
  if (fallback && fallback.nodeById.has(first)) {
    return worldRoute(fallback, segments, true);
  }

  return { kind: 'home' };
}

function worldRoute(pack: WorldPack, nodeSegments: string[], legacy: boolean): Route {
  const last = nodeSegments.at(-1);
  const target = (last ? pack.nodeById.get(last) : undefined) ?? entryNodeOf(pack);
  const chain = getChain(pack, target.id);

  return {
    kind: 'world',
    pack,
    target,
    chain,
    canonicalPath: chainToPath(pack, chain),
    legacy,
  };
}
