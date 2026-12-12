import type { Character } from '@/types/content';

const character = {
  id: 'xiaolan',
  name: '小兰',
  portrait: '/media/gu/portraits/xiaolan/main.png',
  role: '大兰之女',
  node: 'qingmu-house',
  bio: '十五岁，凡人。大兰的女儿，随娘一起归了青木。瘦高白净，身量与娘差不多；说话细声细气，见人先低头。名字是娘叫惯的，院里也就跟着这么叫。',
  tags: ['凡人', '瘦高', '怯声', '母女同归'],
  relation: '大兰之女',
  firstChapter: '27-03',
  status: 'alive',
  weight: 40,
  // 取自 9小兰-2027.md，只有章号，文字是概述
} satisfies Character;

export default character;
