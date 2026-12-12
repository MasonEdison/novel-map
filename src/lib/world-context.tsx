import { createContext, useContext } from 'react';
import type { WorldPack } from '../content/registry';

const WorldContext = createContext<WorldPack | null>(null);

export const WorldProvider = WorldContext.Provider;

/** 取当前世界包（节点、人物、映射表都在里面） */
export function useWorld(): WorldPack {
  const pack = useContext(WorldContext);
  if (!pack) throw new Error('useWorld() 必须在 WorldProvider 内使用');
  return pack;
}
