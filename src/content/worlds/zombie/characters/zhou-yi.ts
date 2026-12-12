import type { Character } from '@/types/content';

const character = {
  id: 'zhou-yi',
  name: '周姨',
  portrait: '/media/zombie/portraits/zhou-yi/main.png',
  role: '805 住户',
  node: 'room-805',
  bio: '敲门从来不敲三下，只敲两下。说自己在家等人回来，一天也没出过门。屋里那三把空椅子，她说"他们只是下楼了"。',
  tags: ['疑心重', '不出门', '说谎'],
  firstChapter: 5,
  relation: '未见其人',
  status: 'missing',
  weight: 60,
} satisfies Character;

export default character;
