import type { Character } from '@/types/content';

const character = {
  id: 'sumei',
  name: '苏媚',
  portrait: '/media/gu/portraits/sumei/main.jpg',
  gallery: [
    '/media/gu/portraits/sumei/1.jpg',
    '/media/gu/portraits/sumei/2.jpg',
    '/media/gu/portraits/sumei/3.jpg',
    '/media/gu/portraits/sumei/4.jpg',
    '/media/gu/portraits/sumei/5.jpg',
    '/media/gu/portraits/sumei/6.jpg',
  ],
  role: '酒楼掌事 · 青木名下的人',
  node: 'night-market',
  bio: '二十四岁，凡人，无资质。在凡人区管着一间酒楼，明面上做野茶与自酿酒的生意，暗地里是青木在凡人区的耳目。个子高，笑起来比谁都近，算账的时候比谁都远。',
  tags: ['掌事', '凡人', '明艳', '暗线'],
  relation: '名下的人',
  status: 'alive',
  weight: 95
} satisfies Character;

export default character;
