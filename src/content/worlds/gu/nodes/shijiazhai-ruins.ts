import type { SceneNode } from '@/types/content';

const node = {
  id: 'shijiazhai-ruins',
  parent: 'qingjiazhai-region',
  type: 'location',
  image: '/media/gu/scenes/shijiazhai-ruins.jpg',
  hotspots: [],
  info: {
    name: '石家寨旧址',
    subtitle: '正北 · 约一日脚程 · 已废',
    bio: '寨主死后再没立起来。头一年是逃户与并寨，第二年寨内两派争位、矿上没人守，到第三年寨墙破了、烧了半个寨。最后青家寨与柳家寨把它的地、矿、人、蛊分掉——动手之前，分法就谈定了。如今只剩断墙与采石场的空坑。',
    time: '夜',
    danger: 'high',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
