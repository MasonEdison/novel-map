import type { SceneNode } from '@/types/content';

const node = {
  id: 'lingquan',
  parent: 'qingjiazhai',
  type: 'location',
  image: '/media/gu/scenes/lingquan.jpg',
  hotspots: [],
  info: {
    name: '灵泉',
    subtitle: '泉区 · 全寨禁区',
    bio: '寨子最里侧的一处泉水湖，方圆不过数丈，水色青白透亮，泉眼处的水纹一圈一圈荡开。水面上浮着几块拳头大的元石，淡青半透明，石心里游着一缕缕淡蓝的纹路——那是泉水养的，也是全寨的根本。水皮上终年浮着一层极薄的白雾，贴着水面缓缓流动。岸边青石生苔，四周很暗，只有泉水自己在发光。',
    time: '夜',
    danger: 'high',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
