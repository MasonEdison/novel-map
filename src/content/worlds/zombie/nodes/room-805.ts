import type { SceneNode } from '@/types/content';

const node = {
  id: 'room-805',
  parent: 'floor-8',
  type: 'room',
  image: '/media/zombie/scenes/room-805.jpg',
  hotspots: [],
  info: {
    name: '805 房',
    subtitle: '房间 · 邻居住处',
    bio: '门缝里塞着毛巾挡味。屋里比走廊还冷，桌上摆着一副没打完的牌，四把椅子，三把是空的。窗台上结了霜，霜上有人用手指写过字，又被抹掉了。',
    time: '夜',
    danger: 'high',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
