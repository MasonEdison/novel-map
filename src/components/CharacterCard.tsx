import { useEffect, useMemo, useState } from 'react';
import { useWorld } from '../lib/world-context';
import type { Character, CharacterEvent } from '../types/content';
import s from './CharacterCard.module.css';

const STATUS_LABEL = {
  alive: '存活',
  missing: '失踪',
  dead: '已亡',
} as const;

/** 章节显示：纯数字或 27-01 这种补成「第 X 章」，其余原样显示（番外、日期） */
function formatChapter(chapter: CharacterEvent['chapter']): string {
  if (typeof chapter === 'number') return `第 ${chapter} 章`;
  return /^\d+(-\d+)?$/.test(chapter) ? `第 ${chapter} 章` : chapter;
}

interface Props {
  character: Character;
  onClose: () => void;
}

export function CharacterCard({ character, onClose }: Props) {
  const [eventsOpen, setEventsOpen] = useState(false);
  const [shot, setShot] = useState(0);

  const images = useMemo(
    () => [character.portrait, ...(character.gallery ?? [])],
    [character.portrait, character.gallery],
  );

  // 换人时回到第一张
  useEffect(() => setShot(0), [character.id]);

  const pack = useWorld();
  const placeNode = character.node ? pack.nodeById.get(character.node) : undefined;
  const place = placeNode ? placeNode.info.name : '未知';

  // 顺序由数据文件决定（按故事内时间排好），渲染层不再重排
  const events = character.events ?? [];

  const move = (delta: number) => {
    setShot((i) => (i + delta + images.length) % images.length);
  };

  return (
    <div className={s.scrim} onMouseDown={onClose}>
      <article
        className={s.card}
        role="dialog"
        aria-modal="true"
        aria-label={character.name}
        onMouseDown={(e) => e.stopPropagation()}
        onKeyDown={(e) => {
          if (images.length < 2) return;
          if (e.key === 'ArrowLeft') {
            e.stopPropagation();
            move(-1);
          }
          if (e.key === 'ArrowRight') {
            e.stopPropagation();
            move(1);
          }
        }}
        tabIndex={-1}
      >
        <div className={s.portraitWrap}>
          <img
            className={s.portrait}
            src={images[shot]}
            alt={`${character.name} ${shot + 1}`}
            draggable={false}
          />

          {images.length > 1 && (
            <>
              <button
                type="button"
                className={`${s.nav} ${s.navPrev}`}
                onClick={() => move(-1)}
                aria-label="上一张"
              >
                ‹
              </button>
              <button
                type="button"
                className={`${s.nav} ${s.navNext}`}
                onClick={() => move(1)}
                aria-label="下一张"
              >
                ›
              </button>
              <div className={s.counter}>
                {shot + 1} / {images.length}
              </div>
              <div className={s.dots}>
                {images.map((src, i) => (
                  <button
                    key={src}
                    type="button"
                    className={s.dot}
                    data-active={i === shot}
                    onClick={() => setShot(i)}
                    aria-label={`第 ${i + 1} 张`}
                  />
                ))}
              </div>
            </>
          )}
        </div>

        <div className={s.info}>
          <header className={s.head}>
            <h2 className={s.name}>{character.name}</h2>
            {character.status && (
              <span className={s[`status_${character.status}`]}>
                {STATUS_LABEL[character.status]}
              </span>
            )}
            <button type="button" className={s.close} onClick={onClose} aria-label="关闭">
              ×
            </button>
          </header>

          <p className={s.bio}>{character.bio}</p>

          {character.tags && character.tags.length > 0 && (
            <ul className={s.tags}>
              {character.tags.map((t) => (
                <li key={t} className={s.tag}>
                  {t}
                </li>
              ))}
            </ul>
          )}

          <dl className={s.fields}>
            {character.role && (
              <>
                <dt>身份</dt>
                <dd>{character.role}</dd>
              </>
            )}
            <dt>所在地点</dt>
            <dd>{place}</dd>
            {character.relation && (
              <>
                <dt>与主角</dt>
                <dd>{character.relation}</dd>
              </>
            )}
            {character.firstChapter !== undefined && (
              <>
                <dt>首次出场</dt>
                <dd>第 {character.firstChapter} 章</dd>
              </>
            )}
          </dl>

          {/* 最下方：出场章节故事，折叠 */}
          <section className={s.events}>
            <button
              type="button"
              className={s.eventsToggle}
              onClick={() => setEventsOpen((v) => !v)}
              aria-expanded={eventsOpen}
            >
              <span>出场章节</span>
              <span className={s.eventsCount}>{events.length}</span>
              <span className={s.chevron} data-open={eventsOpen}>
                ⌄
              </span>
            </button>

            {eventsOpen &&
              (events.length === 0 ? (
                <p className={s.eventsEmpty}>还没有记录</p>
              ) : (
                <ol className={s.eventsList}>
                  {events.map((ev, i) => (
                    <li key={`${ev.chapter}-${i}`} className={s.event}>
                      <span className={s.eventTime}>{ev.time ?? ''}</span>
                      <span className={s.eventHead}>
                        <span className={s.eventChapter}>{formatChapter(ev.chapter)}</span>
                        {ev.title && <span className={s.eventTitle}>{ev.title}</span>}
                      </span>
                      <span className={s.eventText}>{ev.text}</span>
                    </li>
                  ))}
                </ol>
              ))}
          </section>
        </div>
      </article>
    </div>
  );
}
