import type { SceneNode } from '@/types/content';

const node = {
  id: 'liujiazhai',
  parent: 'qingjiazhai-region',
  type: 'location',
  image: '/media/gu/scenes/liujiazhai.jpg',
  hotspots: [],
  info: {
    name: '柳家寨',
    subtitle: '东北 · 约二日脚程',
    bio: '与青家寨隔着两道山梁。两寨从不亲近，也从不翻脸——各守各的山界，商队进山时两家的货在同一个地方碰头。寨墙也是青石垒的，规整程度不输青家寨。到石家寨被分掉那年，两寨才第一次坐下来谈分法。',
    time: '黄昏',
    danger: 'mid',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
