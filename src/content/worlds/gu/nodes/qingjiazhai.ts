import type { SceneNode } from '@/types/content';

const node = {
  id: 'qingjiazhai',
  parent: 'qingjiazhai-region',
  type: 'region',
  image: '/media/gu/scenes/qingjiazhai-map.jpg',
  hotspots: [
    { kind: 'icon', to: 'lingquan', label: '灵泉', x: 30, y: 67 },
    { kind: 'icon', to: 'qingmu-house', label: '青木宅', x: 53, y: 70 },
    { kind: 'icon', to: 'qinghe-house', label: '青禾家', x: 45, y: 47 },
    { kind: 'icon', to: 'night-market', label: '凡人区夜集', x: 58, y: 56 },
    { kind: 'icon', to: 'old-forest', label: '北面老林', x: 60, y: 9 },
  ],
  info: {
    name: '青家寨',
    subtitle: '南疆主寨 · 青氏核心驻地',
    bio: '南疆西南山区的主寨，依山就势建在一条大山谷里：左右和北面都是陡峭青山，只在谷口一面筑起青岩城墙与寨门。寨中蛊师一律姓青，寨主青岩山四转，辖八位家老；全寨两万余口，采石、开地、做杂役。灵泉藏在寨子最里侧、贴着北山脚，被两重高墙围死，擅闯者格杀勿论。',
    time: '黄昏',
    danger: 'mid',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
