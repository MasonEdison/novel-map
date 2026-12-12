import type { SceneNode } from '@/types/content';

const node = {
  id: 'night-market',
  parent: 'qingjiazhai',
  type: 'location',
  image: '/media/gu/scenes/night-market.jpg',
  hotspots: [],
  info: {
    name: '凡人区夜集',
    subtitle: '凡人区 · 窄巷夜市',
    bio: '土墙木梁的矮房夹出一条窄巷，一户一门，水井边有石台。入夜挂起油纸灯，卖野茶、菌菇、自酿酒，来的人不少。穿粗布短褐，颜色素净——蛊师才许用的颜色与纹样，这里不能上身。',
    time: '夜',
    danger: 'low',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
