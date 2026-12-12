import type { Hotspot, NodeId } from '../types/content';
import s from './Hotspot.module.css';

type IconHotspot = Extract<Hotspot, { kind: 'icon' }>;
type AreaHotspot = Extract<Hotspot, { kind: 'region' | 'photo' }>;

interface Props<T> {
  hotspot: T;
  onOpen: (id: NodeId) => void;
  /** 调试模式：标签常驻，并在标签后附上自己的坐标 */
  force?: boolean;
}

export function HotspotIcon({ hotspot, onOpen, force }: Props<IconHotspot>) {
  return (
    <button
      type="button"
      className={s.icon}
      style={{ left: `${hotspot.x}%`, top: `${hotspot.y}%` }}
      onClick={() => onOpen(hotspot.to)}
      aria-label={hotspot.label}
      data-force={force || undefined}
    >
      <span className={s.ring} aria-hidden="true" />
      <span className={s.dot} aria-hidden="true" />
      <span className={s.label}>
        {hotspot.label}
        {force && <em className={s.coord}> {hotspot.x}, {hotspot.y}</em>}
      </span>
    </button>
  );
}

export function HotspotRegion({ hotspot, onOpen, force }: Props<AreaHotspot>) {
  const [x1, y1, x2, y2] = hotspot.rect;
  return (
    <button
      type="button"
      className={s.region}
      style={{
        left: `${x1}%`,
        top: `${y1}%`,
        width: `${x2 - x1}%`,
        height: `${y2 - y1}%`,
      }}
      onClick={() => onOpen(hotspot.to)}
      aria-label={hotspot.label}
      data-force={force || undefined}
    >
      <span className={s.regionLabel}>
        {hotspot.label}
        {force && <em className={s.coord}> {x1},{y1},{x2},{y2}</em>}
      </span>
    </button>
  );
}
