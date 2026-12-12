import type { SceneNode } from '@/types/content';

const node = {
  id: 'room-803',
  parent: 'floor-8',
  type: 'room',
  image: '/media/zombie/scenes/room-803.jpg',
  hotspots: [],
  info: {
    name: '803 房',
    subtitle: '房间 · 主角住处',
    bio: '十二平米，铁门被加固过，窗朝北，看不见太阳。水桶接的是楼顶化开的雪水，床边码着七箱泡面。门上有一道从里面划的痕，一共十七道。',
    time: '夜',
    danger: 'low',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
