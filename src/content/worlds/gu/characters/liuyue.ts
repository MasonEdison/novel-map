import type { Character } from '@/types/content';

const character = {
  id: 'liuyue',
  name: '柳月',
  portrait: '/media/gu/portraits/liuyue/main.jpg',
  gallery: [
    '/media/gu/portraits/liuyue/e2.jpg',
    '/media/gu/portraits/liuyue/e3.jpg',
    '/media/gu/portraits/liuyue/e4.jpg',
    '/media/gu/portraits/liuyue/e5.jpg',
    '/media/gu/portraits/liuyue/d1.jpg',
    '/media/gu/portraits/liuyue/d2.jpg',
    '/media/gu/portraits/liuyue/d3.jpg',
    '/media/gu/portraits/liuyue/d4.jpg',
    '/media/gu/portraits/liuyue/o1.jpg',
    '/media/gu/portraits/liuyue/o2.jpg',
  ],
  role: '旧仆 · 贴身侍女',
  node: 'qingmu-house',
  bio: `旧仆。十五岁起贴身侍奉，是随青木最久的一个。
对青木近乎本能的服从与关心，既是奴婢的守礼，又因多年贴身多了几分姐姐般的纵容。端水、叠被、记日子，一天里大半天都在动。`,
  tags: ['旧仆', '随他最久', '守礼'],
  firstChapter: 1,
  relation: '贴身侍女',
  status: 'alive',
  weight: 80,
} satisfies Character;

export default character;
