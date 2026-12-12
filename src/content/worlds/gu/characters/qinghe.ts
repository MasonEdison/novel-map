import type { Character } from '@/types/content';

const character = {
  id: 'qinghe',
  name: '青禾',
  portrait: '/media/gu/portraits/qinghe/main.png',
  role: '同族女蛊师',
  node: 'qinghe-house',
  bio: '十六岁，一转丁等。青姓本族的支脉女儿，资质在甲、乙、丙、丁里排最末。想往二转上走，缺的是功勋和资源，所以总往有热闹的地方凑。',
  tags: ['同族', '一转', '丁等', '支脉'],
  relation: '族人',
  status: 'alive',
  weight: 60
} satisfies Character;

export default character;
