import type { SceneNode } from '@/types/content';

const node = {
  id: 'qingjiazhai-region',
  parent: null,
  type: 'region',
  image: '/media/gu/scenes/region-qingjiazhai.jpg',
  hotspots: [
    { kind: 'icon', to: 'qingjiazhai', label: '青家寨', x: 51, y: 63 },
    { kind: 'icon', to: 'shijiazhai-ruins', label: '石家寨旧址', x: 35, y: 58 },
    { kind: 'icon', to: 'liujiazhai', label: '柳家寨', x: 65, y: 55 },
  ],
  info: {
    name: '青家寨附近地区',
    subtitle: '南疆西南山区 · 三寨之间',
    bio: '从青家寨向外，方圆百里内另有两座寨子：正北的石家寨、东北的柳家寨，各隔一两日脚程。一条月河的支流从山间穿过，三寨各占一条支流，守着各自的山界，平日互不越境。再往东北出山，才是白家城。',
    time: '黄昏',
    danger: 'mid',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
