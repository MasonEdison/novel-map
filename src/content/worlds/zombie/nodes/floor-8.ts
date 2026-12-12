import type { SceneNode } from '@/types/content';

const node = {
  id: 'floor-8',
  parent: 'apartment',
  type: 'floor',
  image: '/media/zombie/scenes/floor8.jpg',
  hotspots: [
    { kind: 'region', to: 'room-803', label: '803 房', rect: [8, 38, 34, 88] },
    { kind: 'region', to: 'room-805', label: '805 房', rect: [62, 36, 88, 86] },
  ],
  info: {
    name: '8 层走廊',
    subtitle: '楼层 · 声控灯不亮',
    bio: '声控灯早就不亮了。走廊尽头那扇窗碎了一半，风灌进来，塑料袋在地上滚来滚去，一直响。803 的门被加固过，805 的门缝里塞着毛巾。',
    time: '夜',
    danger: 'high',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
