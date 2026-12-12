import type { Character } from '@/types/content';

const character = {
  id: 'chen-mo',
  name: '陈默',
  portrait: '/media/zombie/portraits/chen-mo/main.png',
  role: '隔壁 804 住户',
  node: 'room-803',
  bio: '姓什么都问不出来，只说"叫我老陈就行"。左手少了两根手指，说是被门夹的，但门夹不出那种口子。现在靠给楼里的人换东西活着。',
  tags: ['话少', '有存货', '不可信'],
  firstChapter: 2,
  relation: '交换关系',
  status: 'alive',
  weight: 80,
} satisfies Character;

export default character;
