// Viewpoints for the photo mode: s = metres along the course, d = metres to the left, z = height above the ground there (road: above the road), yaw = turn from the driving direction (left positive) or az = compass direction, pitch in degrees, f = focal length, sh = shift of the lens, c = where the car stands
export const SPOTS = [
  { n: 'スタートライン', s: 15786, d: 2.2, z: 1.2, yaw: -3, pitch: 2, f: 30, road: 1, c: [15803, -1.7] },
  { n: '川沿いの直線', s: 15425, d: -2.6, z: 1.2, yaw: 3, pitch: 2, f: 35, road: 1, c: [15438, .4] },
  { n: '登り口の「い」', s: 700, d: 2, z: 1.4, yaw: -14, pitch: 3, f: 28, road: 1, c: [716, -1] },
  { n: '朝日のあたる森', s: 3330, d: -1.8, z: 1.3, yaw: 3, pitch: 5, f: 32, road: 1, c: [3344, .6] },
  { n: 'もみじごしの朝日', s: 3930, d: 1.4, z: 1.5, az: 112, pitch: 9, f: 24, road: 1, c: [3940, -1] },
  { n: 'ヘアピンを見下ろす', s: 4513, d: -26, z: 40, yaw: 90, pitch: -48, f: 24, c: [4513, 0] },
  { n: '谷をのぞむ', s: 6250, d: -8, z: 26, az: 100, pitch: -9, f: 24, c: [6250, 0] },
  { n: '明智平', s: 7120, d: 1.2, z: 2, yaw: 8, pitch: 2, f: 24, road: 1, c: [7136, -1] },
  { n: 'トンネルの口', s: 7470, d: -1.8, z: 1.3, yaw: 2, pitch: 4, f: 30, road: 1, c: [7483, .4] },
  { n: 'トンネルの中', s: 7900, d: 1.8, z: 1.1, yaw: -2, pitch: 2, f: 28, road: 1, c: [7909, -.8] },
  { n: '大鳥居と山', s: 9176, d: 1.6, z: 1.4, yaw: 0, pitch: 7, f: 24, road: 1, c: [9192, -1] },
  { n: '湖の町', s: 9290, d: 1.4, z: 1.6, yaw: 2, pitch: 3, f: 28, road: 1, c: [9306, -1] },
  { n: '朝の桟橋', s: 9190.8, d: 174.4, z: 1276 - 1278.33, road: 1, az: 270, pitch: -4, f: 26, c: [9306, -1] },
  { n: '湖と大きな山', s: 9180, d: 0, z: 34, az: 300, pitch: -7, f: 24, c: [9200, 0] },
  { n: '下りの連続ヘアピン', s: 13280, d: 0, z: 95, az: 65, pitch: -52, f: 24, c: [13290, 0] },
  { n: '石垣の「あ」', s: 13418, d: 1.6, z: 1.3, yaw: 6, pitch: 3, f: 26, road: 1, c: [13430, -.8] },
  { n: '橋から見る滝', s: 15030, d: 4, z: 1.7, yaw: 85, pitch: 17, f: 24, road: 1, c: [15016, -1] },
  { n: '路面すれすれ', s: 13905, d: -1.4, z: .28, yaw: 4, pitch: 4, f: 28, road: 1, c: [13916, .6] },
  { n: '山の全体', s: 13900, d: 0, z: 330, az: 285, pitch: -25, f: 20, c: [13000, 0] }
];
// names along the course; the lettered bends come from the course itself
const PLACES = [[0, '川沿いの直線', '第二いろは坂へ'], [700, '上り', '一方通行の山道'], [6700, '明智平の手前', '短いトンネル'], [7100, '明智平', '展望台とロープウェイ駅'], [7390, '明智平トンネル', '湖へ'], [8440, '湖のほとり', '大きな鳥居'], [9295, '湖の町', '店と宿の通り'], [9755, '下り', '湖から谷へ'], [14850, '谷の橋', '川を渡る'], [15300, '川沿いの直線', 'スタートラインへ']];
export function placeName(s, bends) { let p = PLACES[0]; for (const q of PLACES) if (s >= q[0]) p = q; if (bends) for (const b of bends) if (s >= b.a - 45 && s <= b.b + 15) return [s, `「${b.kana}」のカーブ`, `${b.no}番、${b.side === 'L' ? '左' : '右'}${Math.round(Math.abs(b.deg))}度、標高${Math.round(b.z)}m`]; return p; }
