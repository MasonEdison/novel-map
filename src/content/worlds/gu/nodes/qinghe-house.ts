import type { SceneNode } from '@/types/content';

const node = {
  id: 'qinghe-house',
  parent: 'qingjiazhai',
  type: 'location',
  image: '/media/gu/scenes/qinghe-house.jpg',
  hotspots: [],
  info: {
    name: '青禾家',
    subtitle: '本寨区 · 青姓支脉宅',
    bio: '也在本寨区，是青姓支脉的院子，比二转蛊师的独门院小一圈。院里晒着药材，廊下挂着几串干菌。家里没有凡仆，杂事都得自己动手。',
    time: '黄昏',
    danger: 'low',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
