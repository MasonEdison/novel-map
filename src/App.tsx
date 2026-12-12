import { useCallback, useEffect, useMemo, useState } from 'react';
import type { CSSProperties } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { CharacterCard } from './components/CharacterCard';
import { HomePage } from './components/HomePage';
import { MapStage } from './components/MapStage';
import { SceneDialog } from './components/SceneDialog';
import { WorldSwitch } from './components/WorldSwitch';
import { worldById } from './content/registry';
import { entryPathOf, pathFor, resolveRoute } from './lib/tree';
import { WorldProvider } from './lib/world-context';
import type { CharacterId, NodeId } from './types/content';
import s from './App.module.css';

const DANGER_LABEL = { low: '低', mid: '中', high: '高' } as const;

export default function App() {
  const location = useLocation();
  const navigate = useNavigate();
  const [pickedId, setPickedId] = useState<CharacterId | null>(null);

  const segments = useMemo(() => location.pathname.split('/').filter(Boolean), [location.pathname]);
  const route = useMemo(() => resolveRoute(segments), [segments]);

  // 地址自愈：只处理世界内的非法/旧路径；首页不纠正
  useEffect(() => {
    if (route.kind === 'world' && route.canonicalPath !== location.pathname) {
      navigate(route.canonicalPath, { replace: true });
    }
  }, [route, location.pathname, navigate]);

  const enterWorld = useCallback(
    (id: string) => {
      const next = worldById.get(id);
      if (!next) return;
      setPickedId(null);
      navigate(entryPathOf(next));
    },
    [navigate],
  );

  const goHome = useCallback(() => {
    setPickedId(null);
    navigate('/');
  }, [navigate]);

  const pack = route.kind === 'world' ? route.pack : undefined;
  const chain = route.kind === 'world' ? route.chain : [];
  const parent = chain.length > 1 ? chain[chain.length - 2] : undefined;

  const openNode = useCallback(
    (id: NodeId) => {
      if (!pack) return;
      setPickedId(null);
      navigate(pathFor(pack, id));
    },
    [navigate, pack],
  );

  const goUp = useCallback(() => {
    if (pickedId) {
      setPickedId(null);
      return;
    }
    if (pack && parent) navigate(pathFor(pack, parent.id));
  }, [pickedId, parent, navigate, pack]);

  useEffect(() => {
    if (route.kind !== 'world') return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') goUp();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [goUp, route.kind]);

  if (route.kind === 'home') {
    return <HomePage onEnter={enterWorld} />;
  }

  const { target } = route;
  const picked = pickedId ? pack?.charById.get(pickedId) : undefined;

  const themeVars: CSSProperties = {};
  const raw = themeVars as Record<string, string>;
  if (pack?.world.accent) raw['--accent'] = pack.world.accent;
  if (pack?.world.bg) raw['--bg'] = pack.world.bg;

  const topRight = (
    <div className={s.topRight}>
      <button type="button" className={s.homeBtn} onClick={goHome}>
        ⌂ 首页
      </button>
      <WorldSwitch currentId={pack!.id} onSwitch={enterWorld} />
    </div>
  );

  return (
    <WorldProvider value={pack!}>
      <div className={s.app} style={themeVars}>
        {parent ? (
          <>
            <div className={s.backdrop} aria-hidden="true">
              <MapStage node={parent} interactive={false} />
            </div>
            <SceneDialog
              node={target}
              chain={chain}
              topRight={topRight}
              onClose={goUp}
              onOpen={openNode}
              onPick={setPickedId}
              onNavigate={openNode}
            />
          </>
        ) : (
          <main className={s.root}>
            <header className={s.rootHead}>
              <h1 className={s.nodeName}>{target.info.name}</h1>
              {target.info.subtitle && <span className={s.nodeSub}>{target.info.subtitle}</span>}
              <span className={s.headRight}>{topRight}</span>
            </header>

            <div className={s.stageWrap}>
              <MapStage node={target} onOpen={openNode} />
            </div>

            <footer className={s.rootFoot}>
              <p className={s.bio}>{target.info.bio}</p>
              <div className={s.chips}>
                {target.info.time && <span className={s.chip}>{target.info.time}</span>}
                {target.info.danger && (
                  <span className={s.chip}>危险 {DANGER_LABEL[target.info.danger]}</span>
                )}
                <span className={s.chip}>点击高亮处进入</span>
              </div>
            </footer>
          </main>
        )}

        {picked && <CharacterCard character={picked} onClose={() => setPickedId(null)} />}
      </div>
    </WorldProvider>
  );
}
