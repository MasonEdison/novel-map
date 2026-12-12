import type { CSSProperties } from 'react';
import { worlds } from '@/content/registry';
import { entryNodeOf } from '@/lib/tree';
import s from './HomePage.module.css';

interface Props {
  onEnter: (worldId: string) => void;
}

export function HomePage({ onEnter }: Props) {
  return (
    <main className={s.home}>
      <header className={s.head}>
        <h1 className={s.title}>小说地图</h1>
        <p className={s.sub}>选择一个世界观</p>
      </header>

      <ul className={s.grid}>
        {worlds.map((pack) => {
          const cover = pack.world.cover ?? entryNodeOf(pack).image;
          const style = { '--card-accent': pack.world.accent ?? 'var(--accent)' } as CSSProperties;

          return (
            <li key={pack.id} className={s.item}>
              <button type="button" className={s.card} style={style} onClick={() => onEnter(pack.id)}>
                <img className={s.cover} src={cover} alt="" draggable={false} />
                <span className={s.shade} aria-hidden="true" />

                <span className={s.body}>
                  <span className={s.name}>{pack.world.name}</span>
                  {pack.world.tagline && <span className={s.tagline}>{pack.world.tagline}</span>}
                  <span className={s.stats}>
                    {pack.nodes.length} 个地点 · {pack.characters.length} 个人物 ·{' '}
                    {depthOf(pack)} 层
                  </span>
                </span>

                <span className={s.enter} aria-hidden="true">
                  进入 ›
                </span>
              </button>
            </li>
          );
        })}
      </ul>

      <footer className={s.foot}>
        <span>旧链接仍然可用：地址栏里没有世界名的地址会自动落到对应世界</span>
      </footer>
    </main>
  );
}

/** 这个世界的最大层级深度 */
function depthOf(pack: (typeof worlds)[number]): number {
  let max = 1;
  for (const node of pack.nodes) {
    let depth = 1;
    let cursor = node.parent ? pack.nodeById.get(node.parent) : undefined;
    const guard = new Set<string>();
    while (cursor && !guard.has(cursor.id)) {
      guard.add(cursor.id);
      depth += 1;
      cursor = cursor.parent ? pack.nodeById.get(cursor.parent) : undefined;
    }
    if (depth > max) max = depth;
  }
  return max;
}
