import { useState } from 'react';
import type { MouseEvent } from 'react';
import type { Hotspot as HotspotType, NodeId, SceneNode } from '../types/content';
import { HotspotIcon, HotspotRegion } from './Hotspot';
import s from './MapStage.module.css';

/**
 * 坐标调试模式：地址里带 `debug=1` 时打开。
 *   http://localhost:5180/?debug=1#/qingjiazhai-region
 * 打开后：鼠标在图上移动实时显示百分比坐标；所有热点标签强制显示，并带上自己的坐标。
 * 平时不带参数，界面上看不到任何调试痕迹。
 */
const DEBUG = typeof window !== 'undefined' && window.location.href.includes('debug=1');

interface Props {
  node: SceneNode;
  onOpen?: (id: NodeId) => void;
  /** false = 只当背景板，不接受点击（弹层背后的那层） */
  interactive?: boolean;
}

export function MapStage({ node, onOpen, interactive = true }: Props) {
  const [coords, setCoords] = useState<string | null>(null);
  const open = (id: NodeId) => onOpen?.(id);

  const trackMouse = (e: MouseEvent<HTMLDivElement>) => {
    if (!DEBUG) return;
    const r = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - r.left) / r.width) * 100;
    const y = ((e.clientY - r.top) / r.height) * 100;
    setCoords(`${x.toFixed(1)}, ${y.toFixed(1)}`);
  };

  return (
    <div
      className={s.stage}
      data-inert={interactive ? undefined : 'true'}
      onMouseMove={trackMouse}
      onMouseLeave={() => setCoords(null)}
    >
      <img className={s.image} src={node.image} alt={node.info.name} draggable={false} />
      <div className={s.layer}>
        {node.hotspots.map((h) => (
          <HotspotSwitch
            key={`${h.kind}-${h.to}`}
            hotspot={h}
            onOpen={open}
            force={DEBUG}
          />
        ))}
      </div>
      <div className={s.vignette} aria-hidden="true" />

      {DEBUG && (
        <div className={s.debug}>
          <span className={s.debugTag}>debug</span>
          <code>{coords ?? '移动鼠标读坐标'}</code>
        </div>
      )}
    </div>
  );
}

function HotspotSwitch({
  hotspot,
  onOpen,
  force,
}: {
  hotspot: HotspotType;
  onOpen: (id: NodeId) => void;
  force: boolean;
}) {
  if (hotspot.kind === 'icon') return <HotspotIcon hotspot={hotspot} onOpen={onOpen} force={force} />;
  return <HotspotRegion hotspot={hotspot} onOpen={onOpen} force={force} />;
}
