import type { Character } from '@/types/content';

const character = {
  id: 'qingmu',
  name: '青木',
  portrait: '/media/gu/portraits/qingmu/main.png',
  role: '青姓旁支 · 现任家老',
  node: 'qingmu-house',
  bio: '十八岁，三转乙等。原本是外姓旁支，入赘青家后才算在寨里站住脚，如今已列家老之位。做事沉，话不多，',
  tags: ['主角', '三转', '乙等', '家老'],
  firstChapter: 1,
  status: 'alive',
  weight: 100,
  // 示例数据，待作者校对 / 补写（章节标题取自 正文故事/章节/ 的文件名）
  events: [
    { chapter: 6, title: '入赘', text: '入赘青家，此后才正式算青姓一员。' },
    { chapter: 19, title: '三转', text: '修至三转，列家老之位。' },
    { chapter: 31, title: '功勋榜', text: '功勋榜上有名。' },
  ]
} satisfies Character;

export default character;
