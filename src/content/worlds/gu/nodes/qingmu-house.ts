import type { SceneNode } from '@/types/content';

const node = {
  id: 'qingmu-house',
  parent: 'qingjiazhai',
  type: 'location',
  image: '/media/gu/scenes/qingmu-house.jpg',
  hotspots: [],
  info: {
    name: '青木宅',
    subtitle: '本寨区 · 家老府邸（前后三进）',
    bio: '补席成为家老后，族里新拨的大院：前后三进，带一口井，比原先那处支脉旧府更进一层。青石院墙高过七米，门上挂匾，进门一道影壁；二进正堂待客吃饭，三进主屋是他自己住的地方；西跨院辟作养蛊房与静室，东边是灶房与仆役住的耳房。院里两株虫灯木，天黑之后枝间有发光的蛊虫游动，把廊下照得半明半暗。夜里各房都点灯。',
    time: '夜',
    danger: 'low',
  },
  panels: [{ kind: 'cast' }],
} satisfies SceneNode;

export default node;
