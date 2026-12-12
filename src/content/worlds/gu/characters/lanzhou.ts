import type { Character } from '@/types/content';

const character = {
  id: 'lanzhou',
  name: '兰舟',
  portrait: '/media/gu/portraits/lanzhou/main.jpg',
  gallery: [
    '/media/gu/portraits/lanzhou/2.jpg',
    '/media/gu/portraits/lanzhou/3.jpg',
    '/media/gu/portraits/lanzhou/4.jpg',
    '/media/gu/portraits/lanzhou/5.jpg',
    '/media/gu/portraits/lanzhou/6.jpg',
    '/media/gu/portraits/lanzhou/7.jpg',
    '/media/gu/portraits/lanzhou/8.jpg',
  ],
  role: '商队买回的侍女',
  node: 'qingmu-house',
  bio: '二十一岁，凡人。商队从山外带进来的侍女，青木用三十块元石买进大院。行大礼时额头贴地、跪姿极正，站得笔直，说话清而稳——规矩是刻进骨子里的。不懂蛊界的事，也从不多嘴，只把眼前这份伺候做好。',
  tags: ['美姬', '凡人', '丹凤眼', '规矩', '新入'],
  relation: '买回来的',
  status: 'alive',
  weight: 60
} satisfies Character;

export default character;
