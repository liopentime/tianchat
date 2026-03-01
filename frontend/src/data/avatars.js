// 头像选项列表（30个精选卡通头像）
export const AVATAR_LIST = [
  { id: 'avatar_01', name: '机器人', emoji: '🤖' },
  { id: 'avatar_02', name: '赛博格', emoji: '🦾' },
  { id: 'avatar_03', name: '宇航员', emoji: '👨‍🚀' },
  { id: 'avatar_04', name: '黑客', emoji: '🕵️' },
  { id: 'avatar_05', name: '游戏玩家', emoji: '🎮' },
  { id: 'avatar_06', name: '开发者', emoji: '💻' },
  { id: 'avatar_07', name: '科学家', emoji: '🔬' },
  { id: 'avatar_08', name: '探险家', emoji: '🧭' },
  { id: 'avatar_09', name: '艺术家', emoji: '🎨' },
  { id: 'avatar_10', name: '音乐家', emoji: '🎵' },
  { id: 'avatar_11', name: '运动员', emoji: '🏃' },
  { id: 'avatar_12', name: '魔法师', emoji: '🧙' },
  { id: 'avatar_13', name: '忍者', emoji: '🥷' },
  { id: 'avatar_14', name: '海盗', emoji: '🏴‍☠️' },
  { id: 'avatar_15', name: '外星人', emoji: '👽' },
  { id: 'avatar_16', name: '机器人宠物', emoji: '🐕‍🦺' },
  { id: 'avatar_17', name: '宇航猫', emoji: '🐱' },
  { id: 'avatar_18', name: '赛博狗', emoji: '🐶' },
  { id: 'avatar_19', name: '像素勇者', emoji: '⚔️' },
  { id: 'avatar_20', name: '法师', emoji: '🪄' },
  { id: 'avatar_21', name: '骑士', emoji: '🛡️' },
  { id: 'avatar_22', name: '龙战士', emoji: '🐉' },
  { id: 'avatar_23', name: '特工', emoji: '🤐' },
  { id: 'avatar_24', name: 'AI助手', emoji: '🧠' },
  { id: 'avatar_25', name: '虚拟偶像', emoji: '🎤' },
  { id: 'avatar_26', name: '机甲战士', emoji: '🤖' },
  { id: 'avatar_27', name: '时间旅行者', emoji: '⏰' },
  { id: 'avatar_28', name: '超级英雄', emoji: '🦸' },
  { id: 'avatar_29', name: '赛博朋克', emoji: '🌆' },
  { id: 'avatar_30', name: '未来战士', emoji: '⚡' }
]

// 获取头像信息
export function getAvatarInfo(avatarId) {
  return AVATAR_LIST.find(a => a.id === avatarId)
}

// 获取头像emoji
export function getAvatarEmoji(avatarId) {
  const avatar = AVATAR_LIST.find(a => a.id === avatarId)
  return avatar ? avatar.emoji : null
}

// 获取头像名称
export function getAvatarName(avatarId) {
  const avatar = AVATAR_LIST.find(a => a.id === avatarId)
  return avatar ? avatar.name : ''
}
