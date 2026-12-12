import type { SceneNode } from '../types/content';
import s from './InfoPanel.module.css';

const DANGER_LABEL = {
  low: '低',
  mid: '中',
  high: '高',
} as const;

export function InfoPanel({ node }: { node: SceneNode }) {
  const { name, subtitle, bio, time, danger } = node.info;

  return (
    <aside className={s.panel}>
      <header className={s.head}>
        <h2 className={s.name}>{name}</h2>
        {subtitle && <span className={s.subtitle}>{subtitle}</span>}
      </header>

      <p className={s.bio}>{bio}</p>

      {(time || danger) && (
        <dl className={s.meta}>
          {time && (
            <>
              <dt>时辰</dt>
              <dd>{time}</dd>
            </>
          )}
          {danger && (
            <>
              <dt>危险</dt>
              <dd>
                <span className={s[danger]}>{DANGER_LABEL[danger]}</span>
              </dd>
            </>
          )}
        </dl>
      )}
    </aside>
  );
}
