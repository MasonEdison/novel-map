import { castAt } from '../content/registry';
import { useWorld } from '../lib/world-context';
import type { CharacterId, NodeId } from '../types/content';
import s from './CastPanel.module.css';

const STATUS_LABEL = {
  alive: '存活',
  missing: '失踪',
  dead: '已亡',
} as const;

interface Props {
  nodeId: NodeId;
  onPick: (id: CharacterId) => void;
}

export function CastPanel({ nodeId, onPick }: Props) {
  const pack = useWorld();
  const list = castAt(pack, nodeId);

  return (
    <section className={s.panel}>
      <header className={s.head}>
        <span className={s.title}>在场人物</span>
        <span className={s.count}>{list.length}</span>
      </header>

      {list.length === 0 ? (
        <p className={s.empty}>此处无人</p>
      ) : (
        <ul className={s.list}>
          {list.map((c) => (
            <li key={c.id}>
              <button type="button" className={s.row} onClick={() => onPick(c.id)}>
                <span className={s.thumbWrap}>
                  <img className={s.thumb} src={c.portrait} alt="" draggable={false} />
                </span>
                <span className={s.text}>
                  <span className={s.name}>
                    {c.name}
                    {c.status && c.status !== 'alive' && (
                      <em className={s[`status_${c.status}`]}>{STATUS_LABEL[c.status]}</em>
                    )}
                  </span>
                  <span className={s.role}>{c.role ?? '——'}</span>
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
