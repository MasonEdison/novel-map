import type { Character } from '@/types/content';

const character = {
  id: 'dalan',
  name: '大兰',
  portrait: '/media/gu/portraits/dalan/main.png',
  role: '石家寨分来的妇人 · 大兰屋',
  node: 'qingmu-house',
  bio: '约三十上下，凡人。石家寨破寨后分到青家寨的妇人，如今住青木家大院的「大兰屋」，小兰是她女儿。见青木不发话她不催，场面自己往下带；提起女儿、提起往后的日子，都说得极干脆。',
  tags: ['熟妇', '凡人', '会看眼色', '小兰的娘'],
  relation: '分来的妇人',
  firstChapter: '27-01',
  status: 'alive',
  weight: 50,
  // 取自 8大兰-2027.md「故事进展」，只有章号，文字是概述
} satisfies Character;

export default character;
