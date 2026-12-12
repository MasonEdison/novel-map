/**
 * 内容契约（单一真相源）
 * 需求：[docs/01-需求确认书.md](../../docs/01-需求确认书.md)
 * 技术：[docs/03-技术路线.md](../../docs/03-技术路线.md)
 */

export type NodeId = string;
export type CharacterId = string;

/** 矩形区域，四个值均为 0–100 的百分比：x1, y1, x2, y2 */
export type Rect = [number, number, number, number];

/** 场景信息：弹层里中偏右那块（需求书 10.4，5 个字段） */
export interface SceneInfo {
  /** 必填 · 标题 */
  name: string;
  /** 副标 / 类型 */
  subtitle?: string;
  /** 必填 · 简介 */
  bio: string;
  /** 夜 / 昼 */
  time?: string;
  danger?: 'low' | 'mid' | 'high';
}

/** 热点：图上能点的东西（混合型，需求书 D12） */
export type Hotspot =
  /** 图标型：x/y 为百分比，热点中心点 */
  | { kind: 'icon'; to: NodeId; label: string; x: number; y: number }
  /** 区域型：rect 为百分比矩形 */
  | { kind: 'region'; to: NodeId; label: string; rect: Rect }
  /** 照片型：v2 才启用，结构先留好 */
  | { kind: 'photo'; to: NodeId; label: string; src: string; rect: Rect };

export type NodeType = 'region' | 'location' | 'floor' | 'room';

/**
 * 内容槽位。v1 只有 cast 一种。
 * 注意：cast 不携带成员名单 —— 在场人物由人物的 node 字段反查（单一数据源）。
 */
export type Panel = { kind: 'cast' };

export interface SceneNode {
  id: NodeId;
  /** null = 最外层 */
  parent: NodeId | null;
  type: NodeType;
  /** public 下的路径，如 /media/scenes/apartment.jpg */
  image: string;
  hotspots: Hotspot[];
  info: SceneInfo;
  panels: Panel[];
}

export type LifeStatus = 'alive' | 'missing' | 'dead';

/** 人物出场章节的一条记录（卡片最下方的折叠区） */
export interface CharacterEvent {
  /** 章节号，数字或「番外」「27-01」这类字符串 */
  chapter: number | string;
  /** 故事内时间，如 2017-01-15 早 */
  time?: string;
  /** 章节标题，可省略 */
  title?: string;
  /** 这一章里他发生了什么 */
  text: string;
}

/** 人物卡（需求书 10.5，8 个字段 + 出场章节折叠区） */
export interface Character {
  id: CharacterId;
  /** 必填 */
  name: string;
  /** 主立绘：列表缩略图 + 卡片第一张 */
  portrait: string;
  /** 额外立绘：卡片里用左右箭头翻看 */
  gallery?: string[];
  /** 身份 / 职务 */
  role?: string;
  /** 所在节点 —— 在场人物的唯一数据源 */
  node?: NodeId;
  /** 必填 · 简介 / 小传 */
  bio: string;
  tags?: string[];
  firstChapter?: string | number;
  relation?: string;
  status?: LifeStatus;
  /** 列表排序权重（越大越靠前），不展示在卡片上 */
  weight?: number;
  /** 出场章节故事，卡片最下方折叠区，自动按章节升序 */
  events?: CharacterEvent[];
}

export interface World {
  id: string;
  name: string;
  /** 简短副标，切换器里用 */
  tagline?: string;
  theme: 'dark-cinema';
  /** 强调色，覆盖 --accent。不填用主题默认 */
  accent?: string;
  /** 底色，覆盖 --bg */
  bg?: string;
  /** 首页封面。不填则用入口节点的图 */
  cover?: string;
  /** 起始节点 */
  entry: NodeId;
}
