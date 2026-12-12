import type { CharacterId, SceneNode } from '../types/content';
import { CastPanel } from './CastPanel';

interface Props {
  node: SceneNode;
  onPick: (id: CharacterId) => void;
}

/**
 * 内容槽位：v1 只注册了 cast 一种面板。
 * 以后加怪物 / 掉落 / 事件，就在这个 switch 里多一个分支，位置和交互不用改。
 */
export function PanelSlot({ node, onPick }: Props) {
  return (
    <>
      {node.panels.map((panel) => {
        switch (panel.kind) {
          case 'cast':
            return <CastPanel key="cast" nodeId={node.id} onPick={onPick} />;
          default:
            return null;
        }
      })}
    </>
  );
}
