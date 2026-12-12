import type { Character } from '@/types/content';

const character = {
  id: 'qingxueling',
  name: '青雪灵',
  portrait: '/media/gu/portraits/qingxueling/main.jpg',
  gallery: [
    '/media/gu/portraits/qingxueling/2.jpg',
    '/media/gu/portraits/qingxueling/3.jpg',
    '/media/gu/portraits/qingxueling/4.jpg',
  ],
  role: '正妻 · 战斗蛊师',
  node: 'qingmu-house',
  bio: '二十岁，二转丙等。名字里的「雪」不是名，是支脉标记——出自雪家，那一房的家老是她祖父辈。寨里少见的女蛊师，动手比说话快。',
  tags: ['正妻', '二转', '战斗型', '雪家'],
  relation: '正妻',
  status: 'alive',
  weight: 90
} satisfies Character;

export default character;
