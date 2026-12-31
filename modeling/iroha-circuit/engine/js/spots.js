// Viewpoints for the photo mode: s = metres along the course, d = metres to the left, z = height above the ground there (road: above the road), yaw = turn from the driving direction (left positive) or az = compass direction, pitch in degrees, f = focal length, sh = shift of the lens, c = where the car stands
export const SPOTS = [
  { n: 'スタートライン', s: 15800, d: 1.9, z: 1.1, yaw: 0, pitch: 2, f: 28, sh: .1, road: 1, c: [15807, -1.7] },
  { n: '川沿いの直線', s: 15560, d: -2.6, z: 1.3, yaw: 4, pitch: 1, f: 35, road: 1, c: [15574, .6] },
  { n: '橋を渡る', s: 15150, d: -2.4, z: 1.4, yaw: 2, pitch: 1, f: 32, road: 1, c: [15166, 0] },
  { n: '上りの登り口', s: 900, d: 2.2, z: 1.3, yaw: 0, pitch: 3, f: 35, road: 1, c: [914, -1] },
  { n: 'ヘアピンを見下ろす', s: 3000, d: 10, z: 26, yaw: 150, pitch: -24, f: 28, c: [2960, 0] },
  { n: '紅葉ごしの朝日', s: 3600, d: 1, z: 1.5, az: 112, pitch: 12, f: 28, road: 1, c: [3610, -1] },
  { n: '木もれ日の道', s: 4300, d: 1.4, z: 1.4, yaw: 0, pitch: 2, f: 40, road: 1, c: [4318, -.8] },
  { n: '谷をのぞむ', s: 5600, d: -9, z: 4, yaw: -90, pitch: -8, f: 24, c: [5610, 0] },
  { n: '明智平', s: 7290, d: 8, z: 2, yaw: 20, pitch: 0, f: 26, c: [7300, 0] },
  { n: 'トンネルの口', s: 7470, d: -1.8, z: 1.4, yaw: 2, pitch: 2, f: 32, road: 1, c: [7484, 0] },
  { n: 'トンネルの中', s: 7900, d: 1.8, z: 1.2, yaw: 0, pitch: 1, f: 28, road: 1, c: [7910, -.8] },
  { n: '湖の町の鳥居', s: 8900, d: 2, z: 1.6, yaw: 0, pitch: 4, f: 28, road: 1, c: [8916, 0] },
  { n: '下りの連続ヘアピン', s: 11500, d: 12, z: 30, yaw: 170, pitch: -22, f: 26, c: [11450, 0] },
  { n: '路面すれすれ', s: 12400, d: -1.6, z: .28, yaw: 6, pitch: 3, f: 28, road: 1, c: [12411, .3] },
  { n: '石垣とガードレール', s: 13300, d: 2.4, z: 1.3, yaw: -8, pitch: 1, f: 35, road: 1, c: [13316, 0] },
  { n: '山の全体', s: 9300, d: -400, z: 240, az: 250, pitch: -16, f: 24, c: [9300, 0] }
];
// names along the course; the lettered bends come from the course itself
const PLACES = [[0, '川沿いの直線', '第二いろは坂へ'], [700, '上り', '一方通行の山道'], [6700, '明智平の手前', '短いトンネル'], [7100, '明智平', '展望台とロープウェイ駅'], [7390, '明智平トンネル', '湖へ'], [8440, '湖の町', '大きな鳥居'], [9300, '下り', '湖から谷へ'], [14850, '谷の橋', '川を渡る'], [15300, '川沿いの直線', 'スタートラインへ']];
export function placeName(s, bends) { let p = PLACES[0]; for (const q of PLACES) if (s >= q[0]) p = q; if (bends) for (const b of bends) if (s >= b.a - 45 && s <= b.b + 15) return [s, `「${b.kana}」のカーブ`, `${b.no}番、${b.side === 'L' ? '左' : '右'}${Math.round(Math.abs(b.deg))}度、標高${Math.round(b.z)}m`]; return p; }
