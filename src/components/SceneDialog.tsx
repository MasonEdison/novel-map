import type { ReactNode } from 'react';
import type { CharacterId, NodeId, SceneNode } from '../types/content';
import { Breadcrumb } from './Breadcrumb';
import { InfoPanel } from './InfoPanel';
import { MapStage } from './MapStage';
import { PanelSlot } from './PanelSlot';
import s from './SceneDialog.module.css';

interface Props {
  node: SceneNode;
  chain: SceneNode[];
  /** 顶栏右侧（首页按钮 + 世界切换器），由 App 注入 */
  topRight?: ReactNode;
  onClose: () => void;
  onOpen: (id: NodeId) => void;
  onPick: (id: CharacterId) => void;
  onNavigate: (id: NodeId) => void;
}

export function SceneDialog({ node, chain, topRight, onClose, onOpen, onPick, onNavigate }: Props) {
  return (
    <div className={s.scrim} onMouseDown={onClose}>
      <div
        className={s.card}
        role="dialog"
        aria-modal="true"
        aria-label={node.info.name}
        onMouseDown={(e) => e.stopPropagation()}
      >
        <header className={s.header}>
          <Breadcrumb chain={chain} onNavigate={onNavigate} />
          <div className={s.headerRight}>
            {topRight}
            <button type="button" className={s.close} onClick={onClose} aria-label="关闭">
              ×
            </button>
          </div>
        </header>

        <div className={s.body}>
          <div className={s.stageCol}>
            <MapStage node={node} onOpen={onOpen} />
          </div>
          <InfoPanel node={node} />
          <PanelSlot node={node} onPick={onPick} />
        </div>
      </div>
    </div>
  );
}
