import type { Character } from '@/types/content';

const character = {
  id: 'me',
  name: '我',
  portrait: '/media/zombie/portraits/me/main.png',
  role: '803 住户 · 主角',
  node: 'room-803',
  bio: '名字还没起。在这栋楼里住了两年，靠楼顶的雨水和楼下超市剩下的罐头活着。不太敢睡，一睡着就会听见有人在楼道里数门牌号。',
  tags: ['主角', '失眠', '手上有伤'],
  firstChapter: 1,
  status: 'alive',
  weight: 100,
  events: [
    { chapter: 1, title: '停水第七天', text: '楼顶水箱见底，第一次上到天台，看见对面楼里也有人在天台上。' },
    { chapter: 4, title: '数门牌号', text: '凌晨三点听见楼道里有脚步声，一层一层往上，数到 803 就停了。' },
    { chapter: 12, title: '十七道痕', text: '在门内侧划下第十七道，代表活过的第十七个月。' },
  ],
} satisfies Character;

export default character;
