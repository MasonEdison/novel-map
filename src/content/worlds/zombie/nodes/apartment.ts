import type { SceneNode } from '@/types/content';

const node = {
  id: 'apartment',
  parent: 'city',
  type: 'location',
  image: '/media/zombie/scenes/apartment.jpg',
  hotspots: [{ kind: 'icon', to: 'floor-8', label: '8 层', x: 46, y: 62 }],
  info: {
    name: '高层公寓',
    subtitle: '建筑 · 电梯停运',
    bio: '三十七层的老住宅楼。电梯三年前就停了，楼道里堆着没人要的家具。顶楼水箱还剩一点水，谁能上去谁就有水喝。',
    time: '夜',
    danger: 'mid',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
