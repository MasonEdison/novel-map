import type { NodeId, SceneNode } from '../types/content';
import s from './Breadcrumb.module.css';

interface Props {
  chain: SceneNode[];
  onNavigate: (id: NodeId) => void;
}

export function Breadcrumb({ chain, onNavigate }: Props) {
  return (
    <nav className={s.nav} aria-label="位置">
      {chain.map((node, i) => {
        const isLast = i === chain.length - 1;
        return (
          <span key={node.id} className={s.item}>
            {i > 0 && (
              <span className={s.sep} aria-hidden="true">
                ›
              </span>
            )}
            {isLast ? (
              <span className={s.current} aria-current="page">
                {node.info.name}
              </span>
            ) : (
              <button type="button" className={s.link} onClick={() => onNavigate(node.id)}>
                {node.info.name}
              </button>
            )}
          </span>
        );
      })}
    </nav>
  );
}
