import type { Character } from '@/types/content';

const character = {
  id: 'suer',
  name: '素儿',
  portrait: '/media/gu/portraits/suer/main.png',
  role: '院中侍仆',
  node: 'qingmu-house',
  bio: '十一岁，凡人。从人牙子手里买回来的，养在院中做杂活。个子还没长开，说话时习惯先看别人的脸色。',
  tags: ['侍仆', '凡人', '院内'],
  relation: '院里养的侍仆',
  status: 'alive',
  weight: 30
} satisfies Character;

export default character;
