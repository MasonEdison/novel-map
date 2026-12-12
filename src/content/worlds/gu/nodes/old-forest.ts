import type { SceneNode } from '@/types/content';

const node = {
  id: 'old-forest',
  parent: 'qingjiazhai',
  type: 'location',
  image: '/media/gu/scenes/old-forest.jpg',
  hotspots: [],
  info: {
    name: '北面老林',
    subtitle: '外围 · 古林深处',
    bio: '寨子北面那片更深的林子。巨木参天，树干粗得数人合抱，树皮上覆满青苔与垂藤；地面铺着厚落叶，盘结的树根隆起成脊，几株倒下的朽木横卧其间，一条浅溪从石缝里穿过。林间常年浮着一层雾，光从树冠缝隙斜射下来。山里人说，兽潮多从这个方向来，每隔十几年也许有一次。',
    time: '夜',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
