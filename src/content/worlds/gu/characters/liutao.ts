import type { Character } from '@/types/content';

const character = {
  id: 'liutao',
  name: '刘桃',
  portrait: '/media/gu/portraits/liutao/main.jpg',
  gallery: [
    '/media/gu/portraits/liutao/j1.jpg',
    '/media/gu/portraits/liutao/j3.jpg',
    '/media/gu/portraits/liutao/j4.jpg',
    '/media/gu/portraits/liutao/k1.jpg',
    '/media/gu/portraits/liutao/k2.jpg',
    '/media/gu/portraits/liutao/5.jpg',
    '/media/gu/portraits/liutao/c1.jpg',
    '/media/gu/portraits/liutao/inp1.jpg',
  ],
  role: '陪嫁丫鬟',
  node: 'qingmu-house',
  bio: '二十岁，凡人，无资质。跟着青雪灵一起陪嫁过来的，姓刘不姓青，在寨里属凡人户籍。嘴上没把门，该闭嘴的时候反倒最安静。',
  tags: ['通房', '凡人', '陪嫁'],
  relation: '通房丫鬟',
  status: 'alive',
  weight: 70
} satisfies Character;

export default character;
