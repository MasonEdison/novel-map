import type { SceneNode } from '@/types/content';

const node = {
  id: 'city',
  parent: null,
  type: 'region',
  image: '/media/zombie/scenes/city.jpg',
  hotspots: [{ kind: 'icon', to: 'apartment', label: '公寓', x: 52, y: 58 }],
  info: {
    name: '北区街区',
    subtitle: '城区 · 停电第三年',
    bio: '六个街区，两条主干道，一家倒闭的超市。夜里没有一盏路灯是亮的，只有零星几户还点着应急灯。白天看不见人，晚上听得见脚步。',
    time: '夜',
    danger: 'mid',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
