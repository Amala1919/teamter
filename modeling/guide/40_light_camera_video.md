# 40 光・空と大気・カメラ・画面効果・動画

確認日 2027-01-01。版は Blender 5.3.1(bpy 実機)、three.js r188、Unity 6 / HDRP 17.x、ffmpeg 6.1.1。
記号:【規】規格・法令/【実】資料で確かめた代表値/【測】この章のために実機で測った値(条件は末尾 M1〜M9)/【計】式から出した値/【経】経験則。番号は末尾の出典。「未確認」は原典を開けなかった値。

## 1. 先に決める順番と単位の換算
| 順 | 決めること | 基準 |
|---|---|---|
| 1 | 場面の明るさを lx で決める | §2、§3 の表から選ぶ。見た目で強さを合わせない |
| 2 | 露出(EV100)を1つ決めて固定 | EV100 = log2(lx ÷ 2.5)【実】[1] |
| 3 | 灰色18%の板と白90%・黒4%の板を置いて確認 | §8 の表示値と比べる |
| 4 | トーンマッピングを選んで固定 | §8。途中で変えると質感の調整が全部やり直しになる【経】 |
| 5 | 画面効果は最後に、1つずつ入/切を比べて足す | §10 の上限を超えない |

| 換算 | 式 | 区分 |
|---|---|---|
| 輝度 ↔ EV100 | L[cd/m²] = 2^(EV−3) = 0.125×2^EV(K=12.5) | 【実】[1] |
| 照度 ↔ EV100 | E[lx] = 2.5×2^EV(C=250) | 【実】[1] |
| 拡散面の輝度 | L = E × 反射率 ÷ π | 【計】 |
| カメラの設定 → EV100 | EV100 = log2(N²÷t × 100÷ISO)(N 絞り、t 秒) | 【実】[28] |
| Blender の放射量 → 測光量 | 1 W = 683 lm(同梱 glTF アドオンの定数) | 【実】[18] |
| Blender 点光源・スポットの強さ | W = cd × 4π ÷ 683。電球は W = lm ÷ 683(810 lm → 1.19 W)。スポットは円錐角を変えても光度は同じ | 【測】M2 |
| Blender 面光源の強さ | W = lm ÷ 683。正面の光度は W÷π [W/sr] | 【測】M2 |
| Blender サンの強さ | W/m² = lx ÷ 683(100,000 lx → 146) | 【測】M2 |
| Blender Emission の強さ | cd/m² ÷ 683(看板 1,000 cd/m² → 1.46) | 【計】 |
| Blender の露出(View の Exposure) | 9.9 − EV100(EV15 → −5.1、EV8 → +1.9、EV−3 → +12.9)。照らされた灰色18%が表示の中間に来る | 【計】 |
| three.js の単位 | Directional = lx、Point・Spot = cd、RectArea = cd/m²、環境マップ = cd/m²。lm = 4π×cd(Point)、π×cd(Spot) | 【実】[17] |
| three.js の露出 | toneMappingExposure = 1÷(1.2×2^EV)。灰色18%を中央に合わせるなら 1.44÷2^EV(約0.8段明るい) | 【計】 |
| Unity HDRP | Directional = lx、他は lm・cd・EV・nits。Exposure の Fixed に EV100 をそのまま入れる | 【実】[19][23] |
- よくある失敗:Blender 点光源 1000 W は 683,000 lm 相当。物理の空(約75 klx)と混ぜるなら電球は 1〜2 W、代わりに露出を部屋に合わせる【計】。

## 2. 屋外の明るさ
| 場面 | 照度 lx | EV100 | 色温度 K | 区分 |
|---|---|---|---|---|
| 真昼の直射+空(最大級) | 110,000〜120,000 | 15〜16 | 直射 5,000〜5,500 | 【実】[2][4][M1] |
| 晴れの標準(影がはっきり) | 約 80,000 | 15 | 5,500〜6,000 | 【実】[1][4] |
| 薄曇り(影がやわらかい) | 約 41,000 | 14 | 6,000〜6,500 | 【実】[1]、K は【経】 |
| 明るい曇り(影なし) | 約 20,000 | 13 | 6,500 | 【実】[1][4] |
| 本曇り/晴れた日の日陰 | 約 10,000(青空の日陰は最大 20,000) | 12 | 6,500/日陰 7,000〜12,000 | 【実】[1][2]、日陰 K は【経】 |
| 雨雲の厚い昼 | 1,000〜2,000 | 9〜10 | 6,500〜7,500 | 【実】[2]、K は【経】 |
| 日没直前/直後に空を写す | — | 12〜14 / 9〜11 | 直射 2,000〜3,500 | EV【実】[1] |
| 日の出・日没(晴れ) | 400 | 7 強。空を測ると 12 | 光源 1,850 / 空 9,700 | 【実】[1][2][4]、空 K は M1 |
| 市民薄明の終わり(太陽 −6°) | 3.4 | 0.4 | 10,000 以上 | 【実】[62] |
| 満月(晴れ) | 0.05〜0.3(代表 0.25) | −3〜−2 | 約 4,100〜4,150 | 【実】[1][2][7][63] |
| 半月(晴れ) | 0.01 | −6 | — | 【実】[1][2] |
| 月のない晴れた夜空 | 0.002 | −10 前後 | — | 【実】[2] |
- 曇り昼の照度は資料で割れる(1,000〜2,000 lx [2]、10,000〜25,000 lx [48])。写真の EV12〜13 は換算で 10,000〜20,000 lx なので、普通の曇りは 10,000 lx 以上、暗い雨の日だけ 1,000〜2,000 lx とする【計】。
- 夜は測光どおりに明るくせず、画面では −2〜−3 段暗く見せる。昼 0、曇り −0.3、夕方 −0.5〜−1、屋内夜 −0.5〜−1 を露出補正の出発点にする【経】。
- 月明かりの場面は 0.25 lx・EV −3 のままだと計算の粒が増える。光の比を保って全体を 10〜50 倍にし、露出を同じ段数下げる【経】。青く見せる補正は彩度 30〜50% 減と青への寄せを弱く(実物の月光は太陽よりわずかに赤い)[7]。

| 輝度 cd/m² | もの | 区分 |
|---|---|---|
| 約 1.6×10⁹ / 6×10⁵ | 正午の太陽 / 地平線の太陽 | 【実】[3] |
| 10,000 / 8,000 / 3,000〜5,000 | 正午の晴天空・日の当たる白い雲 / 晴天空の平均 / 晴天空の範囲 | 【実】[3] |
| 2,000 / 1,000 | 曇天空の平均 / 正午の曇り空 | 【実】[3] |
| 5,000 / 700 / 25 | 撮影する場面の平均:快晴 / 曇り / 日の出・日没 | 【実】[3] |
| 2 / 0.0014 | ライトアップされた建物 / 満月下の風景 | 【実】[3] |

## 3. 太陽の高さと、直射と空の比
Blender 5.3.1 の空(Multiple Scattering、標準値、標高100 m)を水平な白い面で測り ×683 で lx にした【測】M1。右は pvlib の晴天モデル(Linke 濁度3)【計】M3。

| 太陽高度 | 直射 klx(水平) | 空 klx(水平) | 比 | 直射 K | pvlib 直射/空 klx | 影の濃さ(日向÷日陰) |
|---|---|---|---|---|---|---|
| 0° | 0 | 0.9 | 0 | 1,630 | — | 影なし |
| 2° | 0.35 | 1.8 | 0.2 | 2,190 | — | 0.3 段 |
| 6° | 3.6 | 3.6 | 1.0 | 3,260 | — | 1.0 段 |
| 10° | 9.1 | 4.8 | 1.9 | 3,850 | 7.5 / 4.5 | 1.5 段 |
| 20° | 25.9 | 6.7 | 3.9 | 4,570 | 24.0 / 7.5 | 2.3 段 |
| 30° | 42.9 | 7.8 | 5.5 | 4,900 | 41.3 / 9.4 | 2.7 段 |
| 45° | 65.9 | 8.9 | 7.4 | 5,130 | 64.8 / 11.5 | 3.1 段 |
| 60° | 83.7 | 9.7 | 8.6 | 5,250 | 83.2 / 12.9 | 3.3 段 |
| 78°(東京の夏至の正午) | 96.3 | 10.3 | 9.4 | 5,310 | 96.2 / 13.8 | 3.4 段 |
- 建物に囲まれて空の半分しか見えない路地では、日陰がさらに1段暗くなる。日向と日陰の差は晴天の昼で 3〜4.5 段が自然、6 段を超えると間接光が足りない【計・経】。
- 空の光の色は、同じ測定で 15,000〜18,000 K(単散乱モデルなら 9,000〜11,000 K)。実測の北天は 15,000〜27,000 K[4]。日陰が青すぎると感じたら、白バランスを 5,500 → 6,500 K 側へ寄せる【経】。
- この空は太陽 −6° で約 21 lx になり、実際の 3.4 lx より約6倍明るい。薄明の場面は World の強さを 0.2〜0.5 に下げるか露出で合わせる【測】M1。
- もや(Aerosol Density)を上げたときの 45° の空/直射 klx:0 → 7.5/67、1 → 8.9/66、3 → 11.6/63、6 → 15.1/60、10 → 19.1/56【測】M1。夏の白っぽい空は 3〜6、秋冬の澄んだ空は 0.3〜1【経】。

| 時間帯 | 太陽高度 | 長さ(東京) | 区分 |
|---|---|---|---|
| ゴールデンアワー | +6° 〜 −4° | 49〜57 分 | 定義【実】[36]、長さ【計】M3 |
| ブルーアワー | −4° 〜 −6° | 10〜11.5 分 | 同上 |
| 市民薄明 | 0° 〜 −6° | 25〜30 分 | 【実】[6]、長さ【計】 |
- 「マジックアワー」は決まった定義がなく、この章ではゴールデンとブルーを合わせた時間として使う【経】。資料によりゴールデンは 0〜+6°、0〜+10°、−6〜+6° と幅があり、光の色は約 3,500 K(日の出・日没は約 2,000 K)[51]。
- 空に残った色と街の灯りの明るさが釣り合うのは太陽 −3〜−7° の 15〜20 分。看板と空を両方見せたい夜景はこの高度で作る【経】。

## 4. 太陽の位置
| 都市 | 春分 日出–日没/南中高度 | 夏至 | 秋分 | 冬至 |
|---|---|---|---|---|
| 札幌 43.06N 141.35E | 5:37–17:47 / 47° | 3:55–19:17 / 70° | 5:22–17:31 / 47° | 7:03–16:02 / 24° |
| 東京 35.69N 139.69E | 5:45–17:53 / 54° | 4:26–19:00 / 78° | 5:29–17:37 / 54° | 6:47–16:31 / 31° |
| 大阪 34.69N 135.50E | 6:01–18:09 / 55° | 4:45–19:14 / 79° | 5:46–17:54 / 55° | 7:01–16:51 / 32° |
| 福岡 33.59N 130.40E | 6:22–18:30 / 57° | 5:09–19:31 / 80° | 6:07–18:14 / 57° | 7:19–17:14 / 33° |
| 那覇 26.21N 127.68E | 6:33–18:40 / 64° | 5:37–19:24 / 87° | 6:18–18:25 / 64° | 7:13–17:42 / 40° |

2027年の 3/21、6/21、9/23、12/22 を pvlib で計算【計】M3。日出の方位は春秋分 89〜90°、夏至 56°(札幌)〜63°(那覇)、冬至 122°〜116°(北=0°、東=90°)。
- 東京の 9時/15時 の高度・方位:春分 37°・123°/33°・242°、夏至 53°・98°/46°・268°、冬至 20°・141°/14°・227°【計】M3。

```python
# pip install pvlib  (0.16.2 で確認。軽いものなら astral 3.2 の astral.sun.elevation / azimuth)
import pandas as pd, pvlib, math
t = pd.DatetimeIndex(["2027-11-20 15:30"], tz="Asia/Tokyo")
p = pvlib.solarposition.get_solarposition(t, 35.69, 139.69)
el, az = math.radians(p.apparent_elevation.iloc[0]), math.radians(p.azimuth.iloc[0])
# 太陽への向き(単位ベクトル)
blender = (math.sin(az)*math.cos(el), math.cos(az)*math.cos(el), math.sin(el))   # +X東 +Y北 +Z上
three   = (math.sin(az)*math.cos(el), math.sin(el), -math.cos(az)*math.cos(el))  # +X東 -Z北 +Y上
# Blender サン: obj.rotation_euler = Vector(blender).to_track_quat('Z','Y').to_euler()
# Blender Sky Texture: sun_elevation=el, sun_rotation=az(0で+Y、90度で+X。向きは M2 で確認)
# Unity(+Z北): Quaternion.Euler(el度, az度+180, 0)
```

- 依存なしの概算(誤差は数度以内のつもりで使う【経】):赤緯 δ=−23.44°×cos(360°/365×(通日+10))、時角 H=15°×(地方太陽時−12)、sin高度=sinφ sinδ+cosφ cosδ cosH。地方太陽時 ≒ 日本標準時 + (経度−135)×4分。

## 5. 空のモデルと HDRI
| モデル | 使う場所 | 得意 | 弱点 | 区分 |
|---|---|---|---|---|
| Multiple Scattering(Blender 5.0〜、既定) | 昼〜日没の写実 | 多重散乱まで計算し、直射と空の量が物理的にそろう | 雲がない。薄明が明るめ(§3) | 【実】[49]【測】 |
| Single Scattering(旧 Nishita) | 古いファイルの再現 | 太陽円盤と標高に対応 | 旧方式の扱い。日没後の空が暗い | 【実】[49] |
| Hosek–Wilkie | 空だけの軽い計算 | Preetham の日没と濁った空の欠点を改善 | 太陽が地平より下は扱えない【経】。濁度1未満は不可とされる | 【実】[47] |
| Preetham | 軽い Web 表示 | 式が短く速い | 日没と高い濁度が不正確 | 【実】[47] |
| Bruneton / Hillaire 型(事前計算 LUT) | ゲームの時間変化、上空からの視点 | 空気遠近も同じ計算で出る | 実装が重い | 【経】 |
| Unity HDRP Physically Based Sky | Unity の時間変化 | Unity 6 で事前計算を減らし実時間で更新可 | 太陽は 130,000 lx を入れる前提(大気で減る) | 【実】[20] |
| three.js Sky.js / SkyMesh.js(r188) | 軽い背景 | 雲つき。Preetham 系 | 値は物理量ではない。turbidity は r188 で廃止予定(mieCoefficient × turbidity÷2 で代用) | 【実】[17] |
| @takram/three-atmosphere 0.19.1 | three.js の写実 | 事前計算大気散乱 | 依存が増える | 【実】npm で版を確認 |

| HDRI の手順 | 値 |
|---|---|
| 1. 太陽が飛んでいないか見る | 最大値が平均の 1,000 倍以上あれば太陽入り。数十倍以下なら太陽は欠けている【経】 |
| 2. 上半球の水平照度を出す | E = Σ L·cosθ·dω。HDRP の HDRI Sky は Upper Hemisphere Lux と Desired Lux で同じ計算をする【実】[21] |
| 3. 目標の lx に合わせて倍率をかける | 倍率 = 目標 ÷ 手順2。§3 の表の「空」を目標にする |
| 4. 欠けた太陽を足す | 平行光を §3 の直射 lx で、HDRI の太陽の方位・高度に合わせて置く。HDRI 側の太陽は塗りつぶす |
| 5. 影の向きを確かめる | 棒を1本立て、影が太陽と反対へ、長さ = 高さ÷tan(高度) |
| 解像度の目安 | 照明だけ 1〜2K、映り込み 4K、背景に写す 8K 以上(50 mm で 8K の背景は約 900 px 分しかない)【計】 |
- three.js の scene.background に色を直接入れた空はトーンマッピングが効かず、物理量だと真っ白になる(r188)【測】M7。空はメッシュかテクスチャにする。

## 6. 大気遠近・霧・光の筋
消散係数 σ[1/m] = 3.912 ÷ 視程V[m](対比 2% の基準)【実】[5]。透過率 = e^(−σd)。

| 天気 | 視程 | σ 1/m | HDRP Fog Attenuation Distance(1/σ)[22] | three.js FogExp2 の density(1.978/V) | 100 m 先/1 km 先の透過率 |
|---|---|---|---|---|---|
| 濃霧(陸上の濃霧注意報の目安) | 100 m | 0.0391 | 26 m | 0.0198 | 2% / 0% |
| 霧 | 200 m | 0.0196 | 51 m | 0.0099 | 14% / 0% |
| 薄い霧 | 500 m | 0.0078 | 128 m | 0.0040 | 46% / 0% |
| 霧ともやの境 | 1 km | 0.0039 | 256 m | 0.0020 | 68% / 2% |
| もや(朝) | 2 km | 0.00196 | 511 m | 0.00099 | 82% / 14% |
| かすんだ夏の街 | 5〜10 km | 0.00078〜0.00039 | 1.3〜2.6 km | 0.0004〜0.0002 | 93〜96% / 46〜68% |
| 普通の晴れ | 20 km | 0.000196 | 5.1 km | 0.0001 | 98% / 82% |
| 雨上がり・冬晴れ | 50 km | 0.000078 | 12.8 km | 0.00004 | 99% / 93% |
| 空気だけ(理論上限) | 296 km | 0.0000132 | 75.7 km | — | 100% / 99% |
- 霧は視程1 km未満、もやは1〜10 km【実】[52]。濃霧注意報は陸上100 m以下が代表だが地域で違う【実】(検索抜粋)[52]。
- Blender の Volume Scatter は既定の Color が 0.8 のため、消散係数は Density×0.8 になる。Color を 1.0 にすると Density = σ でそのまま使える(100 m 先の透過率が式どおり 2.0% になることを確認)【測】M4。
- FogExp2 は e^(−(density·d)²) の形なので、近くが薄く遠くが急に濃い。物理に合わせるなら e^(−σd) を自作するか、上の換算で視程だけ合わせる【計】。
- 霧の色は空の地平線付近の色から取る。単色の灰色にしない。太陽側は明るく暖かく、反対側は青く暗く【経】。
- 光の筋:見える条件は「暗い背景」「遮る物のすき間」「σ 0.005〜0.03/m(室内)、0.002〜0.01/m(森・路地)」【経】。前方散乱 g は 0.6〜0.8(霧・もや)、0.3〜0.5(ほこり)【経】。
- 光の筋を強くしたいときは σ を上げず、背景を暗くするか光を絞る。奥の壁の明暗差が 20% 以上減ったら霧が濃すぎる【経】。

## 7. 影と間接光
| 項目 | 値 | 区分 |
|---|---|---|
| 太陽の見かけの大きさ | 約 0.53°(Blender のサン既定 0.526°、空の太陽 0.545°) | 【実】[18] |
| 半影の幅 | 影を落とす物までの距離 × 0.0093。1 m → 9 mm、3 m → 28 mm、10 m → 93 mm、30 m → 28 cm、100 m → 93 cm | 【計】 |
| 薄雲ごしの太陽 | 角度 2〜5°、直射を 30〜60% に下げ空を増やす | 【経】 |
| 曇り | 影は接触部だけ。軒下・車の下が暗くなることで重さが出る | 【経】 |
| 接触影(画面空間) | 長さ 0.05〜0.3 m。それ以上は影の地図に任せる | 【経】 |
| 地面の反射率 | 新雪 0.80、新しいコンクリート 0.55、砂 0.40、草 0.25、土 0.17、古いアスファルト 0.12、新しいアスファルト 0.04 | 【実】[8] |
| 影の中の最低の明るさ | 晴天の日陰で日向の 1/8〜1/20。真っ黒(表示値 10 未満)が面で続いたら間接光不足 | 【計・経】 |

| 焼き付け | 向く場面 | 目安 |
|---|---|---|
| 全部焼く | 時間が固定の室内・夜の街、携帯機・Web | ライトマップ 20〜40 texel/m(室内)、5〜10(屋外)【経】 |
| 間接光だけ焼く | 太陽が動かない屋外、動く人や車がいる | 直射と影は実時間 |
| 全部実時間 | 時間変化あり、壊れる物がある | 探査点の間隔 室内 1〜2 m、屋外 4〜10 m【経】 |
- 拡散反射の回数と室内の明るさは §14 の測定を参照。

## 8. 露出・トーンマッピング・色
| 自動露出 | 出発点 | 区分 |
|---|---|---|
| 明るくなる側/暗くなる側の速さ | 3 EV/秒 と 1 EV/秒(Unreal 5.0 の既定)。HDRP も「明→暗の順応は遅く」と案内 | 【実】[28][23] |
| ヒストグラムの使う範囲 | 下 10%・上 90%(Unreal 5.0 既定)。夜景は下 40〜70%・上 90〜95% に狭める | 【実】[28]、夜は【経】 |
| EV の範囲:屋内外を行き来 | 7〜14。室内から窓の外は 2〜3 段飛ばす | 【経】 |
| EV の範囲:夜の街 | 3〜8 | 【経】 |
| 人の目の順応 | 暗さに慣れる:錐体 9〜10 分、桿体 30〜45 分。明るさに慣れる:数秒〜5 分。ゲームでは 1〜3 秒に縮める | 【実】[64]、縮め方【経】 |
| 動画 | 自動露出は切る。カット内で変えるときはキーで 1〜2 秒かけて | 【経】 |

灰色18%を 2 のべき乗で変えたときの表示値(sRGB 8bit、Blender 5.3.1)【測】M5。

| 変換 | −4段 | −2段 | 0(18%灰) | +2段 | +3段 | +4段 | +6段 | 性格と使いどころ |
|---|---|---|---|---|---|---|---|---|
| Standard(変換なし) | 27 | 60 | 118 | 221 | 255 | 255 | 255 | +2.5 段で飛ぶ。UI、図、確かめ用だけ |
| Filmic | 28 | 66 | 128 | 193 | 218 | 236 | 253 | 暗部が持ち上がり眠い。古い資産の再現 |
| AgX | 21 | 54 | 118 | 185 | 208 | 226 | 251 | 強い色の光が白へ自然に抜ける。写実の既定 |
| AgX Medium High Contrast | 12 | 46 | 118 | 195 | 219 | 237 | 255 | 晴天の屋外はこれで十分に締まる |
| AgX Punchy | 3 | 31 | 88 | 162 | 191 | 214 | 244 | 全体が暗くなる。露出 +0.8 で灰色がそろう |
| ACES 1.3 | 4 | 29 | 91 | 190 | 221 | 238 | 253 | 対比が強く、青や赤が色ずれしやすい。露出 +0.5〜0.7 |
| ACES 2.0 | 3 | 31 | 89 | 164 | 197 | 221 | 246 | 明部がなだらか。露出 +0.8 で灰色がそろう。HDR 版あり |
| Khronos PBR Neutral | 3 | 30 | 105 | 215 | 247 | 252 | 254 | 色票どおりの色。+3 段で飛ぶ。商品紹介向き |
- 選び方:街・自然・夜景の写実は AgX(締めるなら Look の Medium High Contrast)。商品や車体色は Khronos PBR Neutral(明るさ 0.8 までは色をほぼ変えない)[17][56]。映画の工程に渡すなら ACES と作業空間 ACEScg[50]。Unity と three.js を並べるときは両方を同じ変換にし、灰色の階段画像で差 5/255 以内にそろえる【経】。
- three.js の ACESFilmic は内部で露出を 1/0.6 倍している。Blender の ACES とは明るさが合わない【実】[17]。

| 確かめ方 | 合格の目安 |
|---|---|
| 灰色18%の板(日向) | sRGB 8bit で 105〜130(AgX なら 118)【測】 |
| 白い壁 | 昼 190〜225。245 以上が面で続いたら飛び |
| 飛び(いずれかの色 ≥ 253) | 画面の 1% 未満。太陽・灯具・鏡面の点だけ【経】 |
| つぶれ(全色 ≤ 3) | 昼 1% 未満、夜 10% 未満【経】 |
| 画面の平均(8bit) | 昼 95〜135、曇り 90〜120、室内昼 80〜120、夜 30〜60【経】 |
| 一括の測定 | `ffmpeg -i a.mp4 -vf signalstats,metadata=print -f null -`(YAVG、YMIN、YMAX)。False Color 表示(Blender の View)も使う【測】 |

| 色空間 | 赤/緑/青の原色(xy) | 曲線 | 使い道 | 区分 |
|---|---|---|---|---|
| sRGB | .640,.330/.300,.600/.150,.060、D65 | 約 2.2 | Web、テクスチャ、静止画 | 【実】[10] |
| Rec.709 | 同じ原色、D65 | 撮影側の式。表示は BT.1886(2.4) | 動画の標準。信号は 16〜235 | 【実】[10] |
| Display P3 | .680,.320/.265,.690/.150,.060、D65 | sRGB の曲線 | iPhone・Mac 向け。面積で sRGB より約 25% 広い | 【実】[11] |
| Rec.2020 | より広い | HDR では PQ か HLG | HDR 配信 | 【実】[43] |
- HDR の基準:白 203 cd/m²(PQ 58%)、灰色18% 26 cd/m²(PQ 38%)【実】[45]。太陽や灯りだけを 1,000 cd/m² 側へ伸ばす。
- テクスチャ:基本色と発光だけ sRGB、法線・粗さ・金属・高さは Non-Color。間違えると粗さ 0.5 が 0.21 として計算される【計】。
- Blender の作業空間は既定で Linear Rec.709。Rec.2020 と ACEScg も選べる【実】[18][50]。途中で変えると手入力の色が全部変わる。

## 9. カメラ
画角の換算(36×24 mm。縦は 16:9 で切り出した値、9:16 縦動画では縦横が入れ替わる)【計】。

| mm | 横 | 縦(3:2) | 縦(16:9) | 四隅の減光(cos⁴則) | 7秒で1画面のパン | 使う場面【経】 |
|---|---|---|---|---|---|---|
| 14 | 104° | 81° | 72° | — | 14.9°/秒 | 狭い室内の説明だけ。人や柱が伸びる |
| 18 | 90° | 67° | 59° | −2.6 段 | 12.9 | 一人称(PC)、路地 |
| 24 | 74° | 53° | 46° | −1.7 | 10.5 | 街の全景、室内、ドローン |
| 28 | 66° | 46° | 40° | — | 9.4 | 街歩き、スマートフォンの標準 |
| 35 | 54° | 38° | 32° | −0.9 | 7.8 | 人の視線に近い記録 |
| 50 | 40° | 27° | 23° | −0.5 | 5.7 | 店先、半身、落ち着いた建物 |
| 85 | 24° | 16° | 14° | −0.2 | 3.4 | 看板・細部、圧縮した街並み |
| 200 | 10° | 7° | 6° | — | 1.5 | 遠くの塔、かげろう |

| 一人称の画角(16:9) | 横60°=縦36°=31 mm、70°=43°、80°=51°、90°=59°=18 mm、100°=68° | 【計】 |
|---|---|---|
| 家庭用機の代表/PC | 横 約60°/90〜100° まで選べる | 【実】[65] |
| 推奨 | 散策は横 75〜85°、狭い室内 80〜90°。選べるようにする。狭すぎる画角は酔いの原因 | 【経】[65] |
| Unity・three.js の fov は縦、Blender の既定は横 | 数値を移すとき必ず変換:縦 = 2·atan(tan(横/2)×9/16) | 【計】 |

| 目の高さ | 値 | 区分 |
|---|---|---|
| 立った大人 | 1.50〜1.60 m(身長 − 11〜12 cm) | 【経】(人体寸法の原典は未確認) |
| 子ども(小学校低学年) | 1.05〜1.15 m | 【経】未確認 |
| 椅子/床に座る | 1.10〜1.20 m / 0.75〜0.85 m | 【経】未確認 |
| 車の運転席 | 1.20 m(道路設計の視距の基準) | 【規】[53] |
| 建物の外観 | 1.5 m か、階の中ほど 3〜5 m。見上げる歪みは Shift で消す | 【経】 |
| 室内紹介 | 1.1〜1.3 m(天井と床を等しく見せる) | 【経】 |
| ドローン | 低 3〜8 m、中 15〜40 m、高 60〜120 m(日本で許可なしは 150 m 未満、未確認) | 【経】 |

| 歩行の揺れ | 値 | 区分 |
|---|---|---|
| 上下の周波数 | 2.0 Hz(0.8〜1.8 m/s)。0.6 m/s で 1.4 Hz、2.2 m/s で 2.5 Hz | 【実】[37] |
| 左右の周波数 | 上下の半分(1 Hz)。1歩ごとに左右が入れ替わる | 【計】 |
| 上下の振幅(体の重心、山から谷) | 0.7 m/s で 2.7 cm、1.6 m/s で 4.8 cm | 【実】(検索抜粋)[38] |
| 左右の振幅(山から谷) | 0.7 m/s で 7.0 cm、1.6 m/s で 3.9 cm | 【実】(検索抜粋)[38] |
| 頭の縦の首振り | 1.2 m/s を超えると上下動を打ち消す向きに動く(視線は安定する) | 【実】[37] |
| 画面に入れる量 | 実測の 20〜40%(上下 1〜1.5 cm、回転 0.1〜0.3°)。回転は位置より酔いやすい | 【経】 |
| 手持ちの揺れ(歩かない) | 0.1〜0.5 Hz を主に、0.8〜1.5 Hz と 3〜4 Hz を少し。位置より回転を主にする | 周波数帯【実】[26] |
| 手持ちの振幅 | 35 mm で回転 ±0.2〜0.5°、位置 ±5〜10 mm。望遠ほど小さく | 【経】 |

| 被写界深度 | 式・値 | 区分 |
|---|---|---|
| 深度の近似 | 2·N·c·u² ÷ f²(N 絞り、c 許容ぼけ、u 距離) | 【実】[9] |
| 許容ぼけ c | 写真 0.03 mm、35 mm 映画 0.025 mm | 映画【実】[9]、写真【経】 |
| 過焦点距離 H = f²/(N·c)+f | 24 mm F8 2.4 m、35 mm F8 5.1 m、50 mm F8 10.5 m、35 mm F2.8 14.6 m | 【計】 |
| 縮めて見えない限度 | 街の全景で 5 m より奥がぼけたら模型に見える | 【経】 |

| レンズの癖 | 気付く境 | 使う値 | 区分 |
|---|---|---|---|
| 歪み | 0.2% で気付き始め、1% は大きい | 広角 −0.5〜−1.5%、標準 0〜−0.3% | 境【実】[41]、値【経】 |
| 倍率の色収差 | 約 1 画素で見え始める(5 µm) | 四隅で 0.3〜0.8 画素(1080p) | 境【実】[41]、値【経】 |
| 周辺減光 | 1/3 段未満は気付かない | 四隅で −0.3〜−0.7 段 | 境【実】[41]、値【経】 |

## 10. 画面効果の「やりすぎに見え始める値」
すべて【経】。1080p、60 cm の距離で見た目安。入れる前後を 1 秒ごとに切り替えて、効果の名前を言い当てられたら強すぎる。

| 効果 | 出発点 | やりすぎ | 直し方 |
|---|---|---|---|
| ブルーム | 強さ 0.02〜0.06(HDRP の散乱型、足す型は 0.1〜0.3)、しきい値は「白い紙」より 2 段上 | 日中の白壁や空がにじむ。灯具の形が消える | しきい値を上げ、半径は画面高の 2〜5% |
| グレア(星形) | 夜だけ、灯りの実寸の 2〜4 倍 | 昼にも出る、全灯が同じ形 | F8 以上の絞りの夜だけ |
| レンズフレア | 太陽が画角に入るときだけ、不透明度 5〜15% | 太陽が見えないのに出る | 遮蔽で 0.2 秒以内に消す |
| 周辺減光 | −0.3〜−0.7 段 | −1 段超。四隅が黒い | 晴天は弱く |
| 色収差 | 0.3〜0.8 画素 | 1.5 画素超。中央にもにじむ | 中央 50% は 0 |
| 粒子 | 輝度の揺れ 1〜2%(8bit で ±2〜4) | 4% 超。圧縮で崩れる | 暗部を多め、明部を少なめ |
| 鮮鋭化 | 0.1〜0.3 | 輪郭に白い縁 | 解像度を上げる方が先 |
| AO | 0.3〜0.6、半径 0.1〜0.5 m | 壁の隅に黒い帯 | 間接光だけに掛ける |
| 動きのぼけ | 180°(0.5 フレーム) | 270° 超。一人称で 180° | ゲームは 90〜120° 相当か切る |
| 被写界深度 | §9 | 全カットでぼける | 1本の動画で 2〜3 割のカットまで |
| 画面空間反射 | 粗さ 0.5 まで | 画面の端で消えて点滅 | 探査点と平面反射で補う |
| 色の味付け(青緑と橙) | 影と明部の色差 ΔE 5 以内 | 灰色の道路に色が付く | 灰色18%の RGB 差 4 以内 |
| 対比・彩度 | 対比 +5〜10%、彩度 ±5% | 草が蛍光色(HSV 彩度 0.7 超) | 質感側の色を直す |
| 霧 | §6 | 100 m 先が白い晴天 | 視程から計算し直す |
| 濡れ | 粗さ 0.05〜0.15、水たまりは面積の 5〜15% | 道路全部が鏡 | 低い所・わだちだけ |

## 11. 室内と人工の光
| 場所 | 照度 lx | 区分 |
|---|---|---|
| 事務所(机上) | 750 を推奨値とする。最低 300(一般)、150(付随作業) | 750【実】[30]、最低【規】事務所則[29] |
| コンビニの床面 | 設計の目安 800〜1,000、棚の商品の面 500〜1,000 | 【実】[31] |
| 生鮮・食料品店/日用品・書店/婦人服 | 1,000 / 700 / 500 | 【実】[30] |
| 工場:精密な組立・検査/普通の組立 | 1,500 / 500〜750 | 【規】(検索抜粋、対応は要確認)[30] |
| 倉庫の床 | 100 | 【実】[30] |
| 居間の実測例(豪 1998)/事務所の廊下・トイレ/駅のホーム/事務所 | 50 / 80 / 150 / 320〜500 | 【実】[62] |
| 住宅(JIS):玄関 100、居間の全般 50、食堂の全般 50、寝室 20、トイレ 75、浴室・洗面 100 | 左のとおり | 【規】(検索抜粋)[60] |
| 住宅(JIS):団らん 200、読書 500、食卓・調理台 300、廊下・階段 50 | 左のとおり | 未確認(広く引用される 2010 年版の値) |
- 屋内の推奨照度は 2023 年の JIS Z 9125 に移り、JIS Z 9110:2024 からは外れた【規】[59]。原典の表は開けず未確認。
- 住宅の夜を写実にするなら、部屋全体を均一に 300 lx にせず、卓上 200〜400 lx・壁 30〜80 lx・隅 10〜30 lx の差を付ける【経】。

| 道路・街 | 値 | 区分 |
|---|---|---|
| 高速道路の路面輝度 | 1.0 cd/m²(周囲が暗い所 0.7) | 【規】[14] |
| 主要幹線/補助幹線 | 1.0・0.7・0.5 / 0.7・0.5・0.5 cd/m²(周囲の明るさ A・B・C) | 【規】[14] |
| 均斉度(最小÷平均) | 0.4 以上 | 【規】[14] |
| トンネル基本照明 | 100 km/h 9.0、80 km/h 4.5、60 km/h 2.3、50 km/h 1.9、40 km/h 1.5 cd/m² | 【規】[14] |
| トンネル入口(外 3,300 cd/m²、60 km/h) | 58 → 35 → 2.3 cd/m² と 220 m かけて下げる | 【規】[14] |
| 歩道(交通量 多/少) | 住宅地 5 / 3 lx、商業地 20 / 10 lx | 【規】旧 JIS Z 9111(1988)[33] |
| 防犯灯 クラスA/B | 路面平均 5 / 3 lx、顔の高さの鉛直面 1 / 0.5 lx(最小) | 【規】SES E1901[32] |
| 街灯の光束 | 1,000〜40,000 lm | 【実】[19] |
| 夜の明るい通り/普通の夜の通りとショーウィンドー | EV100 8 / 7〜8 | 【実】[1] |
| ネオン・明るい看板 | EV100 9〜10(64〜128 cd/m² を中間に写す露出) | 【実】[1] |
| ライトアップした建物/車の流れ | EV100 3〜5 / 5 | 【実】[1] |

| 光るもの | 値 | 区分 |
|---|---|---|
| 内照看板(実験例) | 900〜2,700 cd/m² | 【実】[66] |
| 屋外の LED ビジョン(渋谷・銀座・新宿の夜) | 1,000 cd/m² を超えるものが多い。国際指針 CIE 150 の上限は 1,000 | 【実】[34] |
| 看板を作るときの出発点 | 住宅地 100〜300、商店街 300〜800、繁華街 800〜1,500 cd/m² | 【経】 |
| 自動販売機の照らす面 | 300〜800 cd/m² | 【経】未確認 |
| 夜の窓(室内の白い壁) | 10〜50 cd/m²。全部同じ明るさにせず、点灯率 30〜60%、色 2,700〜5,000 K を混ぜる | 【経】 |
| 液晶モニター/テレビ/スマートフォン | 250〜500 / 200〜600 / 300〜1,000 cd/m² | 【実】[67] |
| 電球 40/60/100 形相当 | 485 / 810 / 1,520 lm | 【実】[55] |
| ろうそく | 光度 約 1 cd(約 12 lm)、1,850 K、炎の輝度 約 1 万 cd/m² | 光度【実】[19]、K[4]、輝度【計】 |
| すれ違い用前照灯(片側) | 路面 50〜75 m 付近の点で 10,100 cd 以上、対向車の目の位置は 350 cd 以下 | 【規】UN R112[16] |
| 走行用前照灯 | 片側の最大 40,500〜215,000 cd、全部で 430,000 cd まで | 【規】[16][15] |
| 尾灯/制動灯/前の方向指示/昼間走行灯 | 4〜12(17)/ 60〜185(260)/ 175〜700(980)/ 400〜800 cd | 【実】旧各規則のまとめ[35] |

| 光源の色温度 | K | 区分 |
|---|---|---|
| ろうそく 1,850、白熱 2,400〜2,700、電球色 LED 2,700〜3,000 | 左のとおり | 【実】[4] |
| 白色 4,000、昼白色 5,000、昼光色 6,500 | 左のとおり | 【経】(JIS Z 9112 の範囲は未確認) |
| 高圧ナトリウム灯 2,000〜2,300、低圧ナトリウム 1,700 | 左のとおり | 【実】[4][68] |
| コンビニ・事務所 | 5,000〜6,500 | 【経】 |
| 液晶画面 | 6,500〜9,500 | 【実】[4] |
- 夜景で全部の灯りを同じ色にしない。1 画面に 2,700 K・4,000 K・5,000 K 以上の3群と、看板の色を入れる【経】。緑がかった古い蛍光灯は Duv を少し(+0.005 前後)足す【経】。

## 12. 動画の設計
| fps | 使う場面 | 180°の秒数 | 1080p で7秒パンの1コマ移動量 |
|---|---|---|---|
| 24(23.976) | 映画調、物語 | 1/48 | 11.4 px |
| 30(29.97) | 日本の放送、SNS、説明 | 1/60 | 9.1 px |
| 60(59.94) | ゲーム画面、車載、速い動き | 1/120 | 4.6 px |
- 180°シャッター:露光 = 1コマの半分【実】[13]。Blender は Motion Blur の Shutter 0.5(既定、中央)【実】[18]。90°は動きがきびきび、45°はコマ落ち感【実】[13]。
- 24p の横パンは「画面1枚分を7秒以上」【実】[39]。超えるなら、追う被写体を置く、60p にする、一気に振る(0.3 秒以内)のどれか【経】。
- 素材が 24 と 60 の混在なら、編集を 60 にそろえず、主役の素材に合わせる【経】。

| 動き | 速さの出発点 | 注意 |
|---|---|---|
| 固定(ロック) | 0。1 カット 3〜6 秒。風、人、光のどれか1つを必ず動かす | 何も動かないと静止画に見える |
| ゆっくり寄る(ドリー) | 0.05〜0.3 m/秒。1 カットで距離の 10〜20% 進む | 極端に遅い例は約 2.5 cm/秒【実】[69] |
| 横移動 | 0.2〜0.6 m/秒。手前 1〜3 m に柱や草を入れる | 手前の物が 1 コマ 20 px を超えたら遅く |
| 歩き(ジンバル) | 0.8〜1.2 m/秒、揺れは §9 の 20% | |
| クレーン | 上下 0.2〜0.5 m/秒。1 カット 2〜4 m | 上がりきる前に切る |
| ドローン前進 | 近景の中を抜ける 2〜4.5 m/秒、外から近づく 3.5〜6.5 m/秒【実】[40] | 速さを途中で変えない |
| ドローン旋回 | 1 周 20〜30 秒(12〜18°/秒)【実】[40]。使うのは 45〜90° 分 | |
| 首振り | 横 5〜10°/秒、縦 3〜6°/秒 | 2 軸同時は避ける |
- 動きの始めと終わりに 0.5〜1 秒の加減速。CG 特有の「無限に滑らかな動き」は、位置 ±3 mm・回転 ±0.05° の低周波の揺れを足す【経】。
- 壁や物を突き抜けない、高さ 0.3 m 未満を通らない、加速度 1 m/秒² 以内なら、実際の機材で撮ったように見える【経】。

| ロケーション紹介 | 15 秒 | 30 秒 | 60 秒 | 90 秒 |
|---|---|---|---|---|
| カット数/平均 | 5〜6 / 2.5〜3 秒 | 8〜10 / 3〜3.5 秒 | 14〜18 / 3.5〜4 秒 | 18〜24 / 4〜5 秒 |
| 1. つかみ | 1 秒 最も強い1枚 | 2 秒 | 3〜4 秒 | 5 秒 |
| 2. 全景(場所が分かる) | 3 秒 | 5 秒 | 8 秒 1〜2 カット | 12 秒 |
| 3. 近づく・入る | 4 秒 | 8 秒 | 15 秒 | 20 秒 |
| 4. 細部(質感、看板、手元) | 4 秒 3 カット | 8 秒 3〜4 カット | 18 秒 6〜7 カット | 25 秒 |
| 5. 時間や天気の違い | — | 3 秒 | 8 秒 | 15 秒 |
| 6. 締めの全景 | 3 秒 | 4 秒 | 7 秒 | 12 秒 |

すべて【経】。映画の平均カット長は 1930 年の約 12 秒から近年の約 2.5 秒、アクションの標本では約 4 秒【実】[54]。

- 構図【経】:地平線は上か下の 1/3、手前・中・奥の3層(手前は画面の 10〜25% で暗め)、大きさの手がかり(人・自転車・扉)を全景に1つ、最も明るい所か対比の強い所は1つだけ。
- つなぎ【経】:9 割は切り替え。画の大きさを 1.5 倍以上か角度を 30° 以上変える。溶け込みは時間経過のときだけ 0.5〜1 秒、黒は章の変わり目に 0.3〜0.5 秒、次の場面の音を 0.5〜1 秒早く入れる。

| ちらつき | 原因 | 対策 |
|---|---|---|
| ざらつきが揺れる | 計算の粒が残る、コマごとの粒取り | 粒取り前の粒を減らす(§14)。10〜20 コマだけ先に作り等速で見る【実】[70] |
| 細い線・瓦・網が光る | 画素より細い形 | 2 倍の大きさで作って縮小。遠景は形を質感に置き換える。線幅は 1.5 画素以上 |
| 細かい凹凸がきらつく | 法線が遠くで平均化されない | 遠くで粗さを上げる。異方性フィルタ 8〜16 |
| 葉や草 | 透過のふち | 切り抜きを alpha-to-coverage か hashed に |
| 影の縁が動く | 影の地図の移動 | 影の地図を画素単位で固定、太陽を動かさない |
| 面が重なって点滅 | 同じ位置の面 | 2 mm 以上離す。near 0.1 m、far を必要分だけ |
| 実写合成の照明の明滅 | 電源の周波数 | 東日本 50 Hz は 1/50・1/100、西日本 60 Hz は 1/60・1/120 秒【計】 |
| 仕上げの救済 | 明るさだけの揺れ | ffmpeg の `deflicker=size=5:mode=pm`。形の揺れには効かない【測】M6 |

## 13. 書き出し
| 出し先 | 大きさ | fps | 映像 | ビットレート | 音 | 区分 |
|---|---|---|---|---|---|---|
| YouTube SDR 4K | 3840×2160 | 元のまま | H.264 High、8bit、BT.709 | 24〜30:35〜45、48〜60:53〜68 Mbps | AAC 384 kbps 48 kHz | 【実】(検索抜粋)[42] |
| YouTube SDR 1440p/1080p | | | 同上 | 16・24 / 8・12 Mbps | 同上 | 未確認(広く引用) |
| YouTube HDR | 2160p/1440p/1080p | | HEVC・VP9・AV1 10bit、Rec.2020、PQ か HLG | 44〜56・66〜85 / 20・30 / 10・15 Mbps | 同上 | 【実】(検索抜粋)[42][43] |
| YouTube Shorts | 1080×1920 | 30 か 60 | H.264 | 15〜20 Mbps | 同上 | 3 分まで、上限 1080p【実】[44]、値【経】 |
| Instagram リール | 1080×1920 | 30 以上 | H.264、最低 720 px | 10〜15 Mbps | AAC | 【実】[57]、値【経】 |
| TikTok | 1080×1920 | 23〜60 | H.264 | 10〜15 Mbps | AAC | 第三者の資料[57] |
| 編集素材(標準) | 元のまま | 元のまま | ProRes 422 HQ 10bit 4:2:2 | 1080/29.97:220、4K/25:737 Mbps | PCM 24bit | 【実】[12][71] |
| 透過つき | | | ProRes 4444 | 1080/25:275 Mbps | | 【実】[12] |
| 色を後で直す原版 | | | OpenEXR 16bit float 連番(DWAA か ZIP) | | | 【経】 |
- SNS の縦動画は上 15%・下 20%・右 12% に文字と主役を置かない(各社の第三者資料で上 108〜288 px、下 310〜672 px、右 84〜192 px と幅がある)【実】[58]。
- 投稿サイトは必ず再圧縮する。YouTube は 1080p の動画でも 1440p 以上に拡大して上げると細部が残りやすい【経】。
- 音の大きさ:配信は −14 LUFS 前後・最大 −1 dBTP(YouTube は公表していないが広く測られている)【実】[61]。

下のコマンドは ffmpeg 6.1.1 で全部実行し、色の札(bt709、tv)と形式を ffprobe で確認した【測】M6。

```bash
# 共通:PNG(0〜255)を動画の信号(16〜235、BT.709)へ正しく変換
V="scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int"
T="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
IN="-framerate 24 -start_number 1 -i f_%04d.png"

# H.264(配布用、音声付き)
ffmpeg $IN -i a.wav -vf "$V,format=yuv420p" -c:v libx264 -preset slow -crf 16 -profile:v high -bf 2 -g 12 $T \
  -c:a aac -b:a 384k -ar 48000 -shortest -movflags +faststart out.mp4
# H.265 10bit(空の階調の縞を減らす。hvc1 は Apple 製品での再生に必要)
ffmpeg $IN -vf "$V,format=yuv420p10le" -c:v libx265 -preset medium -crf 18 -tag:v hvc1 -x265-params aq-mode=3 $T -movflags +faststart out_hevc.mp4
# ProRes 422 HQ(編集用)/ 4444(透過つき)
ffmpeg $IN -vf "$V,format=yuv422p10le" -c:v prores_ks -profile:v 3 -vendor apl0 $T -c:a pcm_s24le master.mov
ffmpeg $IN -vf "$V,format=yuva444p10le" -c:v prores_ks -profile:v 4 -vendor apl0 $T alpha.mov
# DNxHR HQX 10bit(Windows の編集)/ AV1 10bit(小さい容量)
ffmpeg $IN -vf "$V,format=yuv422p10le" -c:v dnxhd -profile:v dnxhr_hqx $T dnx.mov
ffmpeg $IN -vf "$V,format=yuv420p10le" -c:v libsvtav1 -preset 6 -crf 28 $T out_av1.mp4
# 横の原版から縦動画(中央切り出し、30fps、上限 15 Mbps)
ffmpeg -i master.mov -vf "crop=ih*9/16:ih,scale=1080:1920:flags=lanczos,fps=30,format=yuv420p" -c:v libx264 -preset slow -crf 18 -maxrate 15M -bufsize 30M $T -movflags +faststart v.mp4
# 音を −14 LUFS へ / 出来上がりの札を確認
ffmpeg -i in.wav -af loudnorm=I=-14:TP=-1:LRA=11 -ar 48000 out.wav
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,color_range,color_space,color_transfer,color_primaries,r_frame_rate -of default=nw=1 out.mp4
```

- `-vf` の変換を省くと行列が BT.601 になり赤と緑がずれることがある。必ず `out_color_matrix=bt709` と札の両方を付ける【経】。
- Mac の QuickTime だけ明るく見えるのは札 bt709(1-1-1)の解釈の差。Web の確認用は `-color_trc iec61966-2-1` が最も安定するという案内がある【実】[46]。
- HDR10 は入力を Rec.2020・PQ で作り、`-color_primaries bt2020 -color_trc smpte2084 -colorspace bt2020nc` と x265 の `hdr10=1:master-display=…:max-cll=1000,400` を足す。2カットの溶け込みは `xfade=transition=fade:duration=0.5:offset=1本目の長さ−0.5`。両方とも実行を確認【測】M6。
- x264 の CRF は 16〜18 が見分けの付かない範囲、6 下げると容量が約2倍【実】(二次資料)[72]。CG のなだらかな空は 8bit で縞が出るので、粒子 1% か 10bit にする【経】。

## 14. レンダリング
### Blender 5.3.1
| 版 | 光と画に関わる変更 | 区分 |
|---|---|---|
| 5.0(2025-11) | 空の多重散乱、ACES 2.0、HDR 表示(PQ・HLG)、体積の計算が偏りのない方式に | 【実】[50] |
| 5.1(2026-03) | EEVEE の質感準備が 25〜50% 短縮、Cycles GPU 5〜10% 短縮、Raycast ノード | 【実】[50] |
| 5.2 LTS(2026-07、2028-07 まで) | Cycles のテクスチャキャッシュ、EEVEE の画面空間追跡を整理(**古いファイルは見た目が変わる**)、影の記憶域 1.5/2 GB | 【実】[50] |
| 5.3(2026-11)/5.3.1(2026-12-08) | Vulkan が既定(Windows・Linux)、DLSS の粒取り(表示用だけ)、分散する屈折、3D Gaussian Splat、EEVEE のパノラマカメラ | 【実】[50] |

| Cycles | 既定値【実】[18] | 静止画 | 動画 |
|---|---|---|---|
| samples(上限) | 4096 | 屋外 256〜512、室内 1024〜4096 | 屋外 128〜256、室内 512〜1024【経】 |
| adaptive_threshold | 0.01 | 0.01 | 0.02〜0.03(屋外)、0.01〜0.015(室内)【経】 |
| use_denoising / denoiser | 入 / OpenImageDenoise | 入、HIGH、ACCURATE、Albedo+Normal | 同じ。合わせて粒を減らす |
| max / diffuse / glossy / transmission | 12 / 4 / 4 / 12 | 室内は diffuse 8 | 屋外は diffuse 3〜4 |
| transparent_max_bounces | 8 | 葉が多いなら 16〜32(足りないと黒い斑点) | 同じ |
| volume_bounces | 0 | 霧・雲 1〜4 | 0〜1 |
| sample_clamp_indirect | 10 | 10 | 3〜10(白い点が出るときだけ下げる) |
| caustics_reflective / refractive | 入 / 入 | 水・ガラスが主役のときだけ入 | 切 |
| use_light_tree / 光のしきい値 | 入 / 0.01 | 入 | 夜景は必ず入 |
| use_persistent_data | 切 | 切 | 入(形が変わらない動画) |
| motion blur | 切、Shutter 0.5 | 切 | 入、0.5 |

4 コア CPU・15 GB・GPU なしの実測(1920×1080、屋外の箱 60 個+ガラスと金属の球 40 個、空の光、粒取り入り)【測】M8。

| 設定 | 秒/枚 | 512 サンプルとの差(8bit、二乗平均) |
|---|---|---|
| 64 サンプル、粒取りなし | 85 | 3.19 |
| 64 サンプル、粒取り HIGH | 92 | 0.76 |
| 64 サンプル、粒取り FAST | 86 | 0.92 |
| 128、しきい値 0.05 | 110 | 0.72 |
| 256、しきい値 0.03 | 220 | 0.61 |
| 256、しきい値 0.03、反射回数を半分(6/2/3/6) | 212 | 2.09(わずかに暗い) |
| 512、しきい値 0.01 | 621 | 基準 |

乱数だけを変えた2枚の差(960×540、粒取り入り)= 動画のちらつきの目安【測】M8:32 → 1.09、64 → 0.96、128 → 0.83、256 → 0.71(8bit 二乗平均)。最も差の大きい 0.1% の画素は 12 → 8。

室内(4×5×2.4 m、反射率 0.75 の壁、窓1つ、昼の空、960×540、粒取り入り)【測】M8。

| 拡散反射の回数(256 サンプル) | 画面の平均の明るさ(AgX の表示値を2.2乗で線形に戻した値、16回=100%) | 秒/枚 |
|---|---|---|
| 1 | 61% | 84 |
| 2 | 77% | 104 |
| 4(既定) | 92% | 122 |
| 8 | 99% | 138 |
| 16 | 100% | 125 |
- 室内は diffuse 8 で足りる。回数を減らすと角と天井から暗くなるので、足りない分を環境光の底上げで隠さない。
- 乱数違いの2枚の差(ちらつきの目安):64 サンプル 1.19(34 秒)、256 で 0.79(128 秒)、512 で 0.68(238 秒)。窓に Portal を置くと 256 のまま 0.73 で、時間はほぼ同じ。

| CPU だけのときの現実的な選び方 | 目安 |
|---|---|
| 静止画 1920×1080 屋外 | 64〜128 サンプル+粒取り HIGH。1 枚 1.5〜2 分 |
| 動画 1 秒(24 コマ、1280×720、64 サンプル) | 約 16 分(上の測定の画素比から)【計】 |
| 30 秒の動画を一晩(10 時間)で | 1 コマ 50 秒以内。1280×720・64 サンプル級が上限。それ以上は静止画に緩い動きを付けるか three.js / Unity で作る【計】 |
| 反射回数を減らす | 屋外は 4% しか縮まず画が暗くなる。室内は 4→2 回で 14% 縮むが 16% 暗い。先に画素数とサンプルを減らす【測】 |
| 効く順 | 画素数 > サンプル > 体積と透過 > 反射回数 > 粒取りの質 |
| EEVEE | libEGL も Vulkan もない環境では起動しなかった。GPU のない箱では Cycles だけと考える【測】M9 |

| EEVEE | 既定値【実】[18] | 写実の出発点【経】 |
|---|---|---|
| taa_render_samples | 64 | 128〜256 |
| use_raytracing / resolution_scale | 切 / 1:2 | 入 / 1:1(静止画)、1:2(動画) |
| trace_max_roughness | 0.5 | 0.5〜0.7 |
| fast_gi(ray 2、step 8、resolution 1:2) | 入 | 室内 ray 4〜8、step 16 |
| shadow_ray_count / step_count | 1 / 6 | 2〜4 / 12〜16 |
| shadow_pool_size | 512 MB | 1024 MB 以上(足りないと影が欠ける) |
| volumetric_tile_size / samples / end | 8 / 64 / 100 m | 2〜4 / 128 / 霧の届く距離 |
| use_overscan | 切 | 入、5%(画面の端の反射の欠けを減らす) |
| motion_blur_steps | 1 | 4〜8 |
| 室内の間接光 | — | Light Probe Volume を必ず焼く。間隔 0.5〜1 m |
- 動画は必ず連番画像(PNG 16bit か EXR)で出す。途中で止まっても続きから作れる。use_overwrite 切、use_placeholder 入【経】。
- Blender の動画出力は 5.x で `image_settings.media_type='VIDEO'` にしてから `file_format='FFMPEG'` を選ぶ【測】M9。

### Unity(6 / HDRP 17.x)
| 項目 | 内容 | 区分 |
|---|---|---|
| 方針 | HDRP は新機能の予定なし(安定と不具合対応)。廃止ではない。新しい作品は URP が本流、Built-in は 6.5 から廃止予定 | 【実】[27] |
| Recorder 5.1 Movie | H.264 MP4、VP8 WebM、ProRes、GIF。**Linux では H.264 と ProRes を書き出せない** → 画像連番にして ffmpeg へ | 【実】[25] |
| Frame Rate | Constant、Target FPS を固定、Cap FPS は入のまま | 【実】[25] |
| Accumulation | Samples = 1 コマ間の小コマ数。動きのぼけ用は 16〜64【経】。Shutter Interval は 1 コマに占める割合で、0.5 が 180° に当たる | 【実】[25] |
| 二重がけに注意 | 積算を使うときは HDRP の Motion Blur と AA を切り、Recorder 側の AA を入 | 【実】[25] |
| Path Tracing | Maximum Samples = 積算コマ数。静止 256〜1024、動画 128〜512【経】。Maximum Depth の上限は版で違う(12 は 10、15 以降は 32)、室内 6〜8【経】 | 【実】[24] |
| 粒取り | Unity Denoising Package を入れると OIDN と OptiX が出る。動画は Temporal と AOV を入 | 【実】[24] |
| Timeline | Recorder Clip で範囲を指定。見える物の動きは全部 Timeline かスクリプトの固定時間で動かす | 【実】[25] |
| Cinemachine 3.1 | 切り替えは既定 2 秒の Ease In Out。Timeline で重ねた分はその長さが優先 | 【実】[26] |
| 手持ち | Basic Multi Channel Perlin。Amplitude Gain 0.3〜0.5、Frequency Gain 0.7〜1.0 | 【経】[26] |

### three.js を1コマずつ撮る
時刻を外から渡し、`requestAnimationFrame` と実時間を使わない。Chrome(SwiftShader、GPU なし)で 1280×720 の簡単な場面が約 0.12 秒/コマ、16 分割の動きのぼけが 1.8 秒/コマ【測】M7。

```js
// ページ側:すべての動きを t だけで決める(Math.random は種つき乱数に、Clock・慣性・物理は固定刻みに)
window.renderAt = t => { update(t); renderer.render(scene, camera); };   // WebGLRenderer({preserveDrawingBuffer:true})
await renderer.compileAsync(scene, camera); await document.fonts.ready; window.ready = true;

// 撮る側(Node + puppeteer-core)。V と T は §13 と同じ中身(T は配列)、once は 'events' から
const b = await puppeteer.launch({executablePath, args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']}); // GPU があれば外す
await page.setViewport({width:1920, height:1080, deviceScaleFactor:1}); await page.waitForFunction('window.ready===true');
const ff = spawn('ffmpeg', ['-y','-f','image2pipe','-framerate','24','-c:v','png','-i','-', '-vf',V+',format=yuv420p', '-c:v','libx264','-crf','16', ...T,'out.mp4']);
for (let i = 0; i < N; i++) {
  await page.evaluate(t => renderAt(t), i / 24);
  const u = await page.evaluate(() => document.querySelector('canvas').toDataURL('image/png'));
  if (!ff.stdin.write(Buffer.from(u.split(',')[1], 'base64'))) await once(ff.stdin, 'drain');  // 詰まったら待つ
}
ff.stdin.end();
```

- 動きのぼけ:1 コマを 8〜16 分割し、時刻 `(i + ((k+0.5)/S − 0.5)×0.5)/fps` で描いて、線形(2.2乗)に戻して平均する【測】M7。同時に画素内で位置をずらすと AA も兼ねる。
- 時間で積み上がる効果(TAA、水たまり、粒子)は、0 コマ目の前に 30〜60 コマ空回しする【経】。
- r188 の注意:PCFSoftShadowMap は廃止され PCFShadowMap に置き換わる【測】M7。

## 15. 写実に見える照明の型(出発点)
Blender の列は Sky Texture(Multiple Scattering)+ AgX。露出は 9.9−EV100 に、雰囲気の補正を足した値【計・経】。

| 型 | 直射 lx / K / 高度 | 空・周囲 lx / K | 視程 | EV100 | Blender の設定 | 見どころと落とし穴 |
|---|---|---|---|---|---|---|
| 晴れ(昼) | 65,000 / 5,100 / 40〜50° | 9,000〜12,000 / 空の青 | 20〜50 km | 15 | 露出 −5.1、Aerosol 1、Look Medium High Contrast | 日陰は3段暗い青。真上の光より 30〜45° が立体に見える |
| 曇り | 0〜5,000(角度 5° 以上) | 10,000〜20,000 / 6,500〜7,000 | 10〜20 km | 12〜13 | 空は単色の半球(天頂を地平の3倍、CIE 曇天。式は未確認)、露出 −2.5〜−3.3 | 接触影と質感の粗さの差で見せる。空は写しても白飛びさせない |
| 雨上がり | 20,000〜40,000 / 4,800 / 15〜25°、雲間 | 6,000 / 7,500 | 30〜50 km | 13〜14 | 露出 −3.7、Aerosol 0.3、地面の粗さ 0.05〜0.4 を混ぜる | 濡れた所の基本色を 0.5〜0.7 倍。水たまりは低い所だけ。影側に空の反射 |
| 夕方 | 3,500〜9,000 / 3,000〜3,800 / 5〜10° | 3,500〜5,000 / 12,000 以上 | 10〜20 km | 11.5〜12.5 | 露出 −2.5〜−3、Aerosol 2〜3、白バランス 5,500 K で固定 | 影は高さの 6〜11 倍。暖色と青い影を両方残す。自動の白バランスは色を消す |
| 夜の街 | 月 0.25 / 4,100(ほぼ効かない) | 路面 5〜20 lx、看板 300〜1,500 cd/m²、空 0.01〜0.05 cd/m² | 10 km | 4〜7 | 露出 +2〜+4(暗く見せる補正込み)、灯りは W=lm/683、Emission=(cd/m²)/683 | 灯りの間に暗い所を残す(最暗/最明 1:20 以上)。灯具そのものは飛んでよい。色を3群に |
| ブルーアワー | なし(太陽 −4〜−6°) | 5〜60 / 10,000 以上 | 10〜20 km | 3〜6 | sun_elevation −5°、World の強さ 0.2〜0.5、露出 +3〜+6 | 窓の灯りと空の明るさが同じになる時刻。全点灯にしない |
| 朝霧 | 2,000〜8,000 / 3,300〜4,000 / 5〜12° | 3,000〜5,000 / 7,000 | 200 m〜1 km | 11〜12 | Volume Scatter Color 1、Density 0.004〜0.02、g 0.7、露出 −1.5〜−2 | 逆光で奥ほど明るく。高さ方向に薄くする(20〜50 m で 1/e)。手前の物だけ色を残す |
| 雪(晴れ) | 40,000〜60,000 / 5,000 / 25〜35° | 15,000(雪の反射込み)/ 青 | 30 km 以上 | 15.5〜16 | 露出 −5.5〜−6、雪の基本色 0.80、表面下散乱 弱 | 雪の日向は表示 210〜235。255 にしない。影は青。曇りの雪は影がなく凹凸を粗さで出す |
| 室内(昼) | 窓からの帯 20,000〜50,000 | 窓ぎわ 1,000〜3,000、奥 100〜300 | — | 8〜10 | 露出 0〜+1.9、diffuse 8、窓に Portal | 窓の外は 2〜3 段明るくてよい。全部適正にすると合成に見える。室内灯は切るか弱く |
| 室内(夜) | なし | 卓上 200〜400、壁 30〜80 / 2,700〜3,000 | — | 5〜7 | 露出 +2.5〜+4.5、60 形=1.19 W、灯具に実寸の大きさ | 灯りを天井1つにせず 3 か所以上。窓ガラスに室内が映る。白バランスは 3,500〜4,000 K(暖色を少し残す) |
| コンビニ・事務所(夜) | なし | 800〜1,000 / 5,000〜6,500 | — | 8.3〜8.6 | 露出 +1.3〜+1.6、管状の面光源を実寸で並べる | 影は弱く多重。店外 2〜5 m までこぼれる光 50〜200 lx を入れる |

## 16. 出す前の確認
- [ ] 灰色18%の板が 105〜130、飛び 1% 未満、つぶれは §8 の範囲
- [ ] 影の向きと長さが太陽の高度と合う(長さ = 高さ÷tan 高度)。影が2方向に出ていない
- [ ] 日向と日陰の差が 3〜4.5 段。日陰に色(青)がある
- [ ] 影の縁が、遠い物ほどぼける(10 m で約 9 cm)
- [ ] 遠景の対比が視程どおりに落ちる。霧の色が地平線の空と同じ
- [ ] カメラの高さが 1.5 m 前後で、人・扉(2.0 m)の大きさが合う
- [ ] 画面効果を全部切っても成立する。入れた効果の名前が見て分からない
- [ ] 動画を等速で見て、ざらつき・線の点滅・面の点滅がない(特に 10〜20 コマの試し)
- [ ] ffprobe で bt709 と tv、fps、画素形式を確認。スマートフォンの画面でも見る

## 出典
○=本文を開いて確認、△=検索結果の抜粋で確認(本文は通信制限で開けず)。
- **明るさ・大気・色(Wikipedia)** [1] ○ Exposure value https://en.wikipedia.org/wiki/Exposure_value ‖ [2] ○ Daylight https://en.wikipedia.org/wiki/Daylight ‖ [3] ○ Orders of magnitude (luminance) https://en.wikipedia.org/wiki/Orders_of_magnitude_(luminance)
- [4] ○ Color temperature https://en.wikipedia.org/wiki/Color_temperature ‖ [5] ○ Visibility https://en.wikipedia.org/wiki/Visibility ‖ [6] ○ Twilight https://en.wikipedia.org/wiki/Twilight
- [7] ○ Moonlight https://en.wikipedia.org/wiki/Moonlight ‖ [8] ○ Albedo https://en.wikipedia.org/wiki/Albedo ‖ [9] ○ Depth of field https://en.wikipedia.org/wiki/Depth_of_field
- [10] ○ Rec. 709 https://en.wikipedia.org/wiki/Rec._709 ‖ [11] ○ DCI-P3 https://en.wikipedia.org/wiki/DCI-P3 ‖ [12] ○ Apple ProRes https://en.wikipedia.org/wiki/Apple_ProRes
- [13] ○ Rotary disc shutter https://en.wikipedia.org/wiki/Rotary_disc_shutter ‖ [48] ○ Orders of magnitude (illuminance) https://en.wikipedia.org/wiki/Orders_of_magnitude_(illuminance) ‖ [51] ○ Golden hour (photography) https://en.wikipedia.org/wiki/Golden_hour_(photography)
- [62] ○ Lux https://en.wikipedia.org/wiki/Lux ‖ [64] ○ Adaptation (eye) https://en.wikipedia.org/wiki/Adaptation_(eye)
- **官公庁・規格・業界団体** [14] ○ 国土交通省 道路照明施設設置基準(改正案) https://www.mlit.go.jp/policy/shingikai/content/001906796.pdf ‖ [15] ○ 国土交通省 保安基準の細目を定める告示 第198条(前照灯等) https://www.mlit.go.jp/jidosha/content/S198.pdf ‖ [16] ○ UN Regulation No. 112(国土交通省の対訳) https://www.mlit.go.jp/jidosha/un/UN_R112.pdf
- [29] △ 厚生労働省 事務所衛生基準規則の改正(照度、2022-12-01 施行) https://www.mhlw.go.jp/content/11300000/000905329.pdf ‖ [32] △ 日本防犯設備協会 SES E1901-4 https://ssaj.or.jp/pubdoc/pdf/sese/E1901-4.pdf ‖ [33] △ 下関市 資料(JIS Z 9111-1988 の歩行者照度) https://www.city.shimonoseki.lg.jp/uploaded/attachment/6063.pdf
- [45] △ ITU-R BT.2408-9(2026-03) https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BT.2408-9-2026-PDF-E.pdf ‖ [52] △ 気象庁(成田)霧の定義 https://www.data.jma.go.jp/narita-airport/kansoku/data/kiri.htm /注意報の例 https://www.city.kobe.lg.jp/z/kikikanrishitsu/topikkusu23.html ‖ [53] △ 道路構造令 第2条(視距) https://www.mlit.go.jp/road/sign/kouzourei/0.pdf
- [59] △ パナソニック JIS Z 9110:2024 の改正点 https://www2.panasonic.biz/jp/lighting/plam/jis-z9110/
- **実物のソースと既定値** [17] ○ three.js r188 のソース(npm three@0.188.0。tonemapping_pars_fragment、Sky.js、lights) https://www.npmjs.com/package/three ‖ [18] ○ Blender 5.3.1 の Python モジュール(既定値と選択肢、同梱 glTF アドオン) https://pypi.org/project/bpy/
- **Unity・Unreal** [19] △ Unity HDRP Physical Light Units https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@10.2/manual/Physical-Light-Units.html ‖ [20] △ Unity HDRP 17.3 Create a physically based sky https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.3/manual/create-a-physically-based-sky.html /Unity 6 HDRP e-book https://unity.com/blog/lighting-and-environments-hdrp-updates-unity-6 ‖ [21] △ Unity HDRP 17.0 HDRI Sky https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.0/manual/hdri-sky-volume-override-reference.html
- [22] △ Unity HDRP Fog(Attenuation Distance で背景光の63%を失う) https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.0/manual/create-a-global-fog-effect.html ‖ [23] △ Unity HDRP 17.1 Exposure https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.1/manual/reference-override-exposure.html ‖ [24] △ Unity HDRP 17.0 Path tracing https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.0/manual/reference-path-tracing.html
- [25] △ Unity Recorder 5.1 Movie https://docs.unity3d.com/Packages/com.unity.recorder@5.1/manual/RecorderMovie.html /Accumulation https://docs.unity3d.com/Packages/com.unity.recorder@5.1/manual/RecordingAccumulationPathTracing.html ‖ [26] △ Cinemachine 3.1 Noise https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachineNoiseProfiles.html /Brain https://learn.unity.com/tutorial/the-cinemachine-brain ‖ [27] △ Unity Render Pipelines strategy for 2026 https://unity.com/topics/render-pipelines-strategy-for-2026
- [28] △ Unreal Engine Auto Exposure https://dev.epicgames.com/documentation/unreal-engine/auto-exposure-in-unreal-engine /既定値 https://docs.unrealengine.com/5.0/en-US/PythonAPI/class/CameraExposureSettings.html
- **Blender・描画・色の変換** [46] △ Academy Software Foundation Encoding Guidelines https://academysoftwarefoundation.github.io/EncodingGuidelines/WebColorPreservation.html ‖ [47] △ Hosek & Wilkie 2012 https://cgg.mff.cuni.cz/projects/SkylightModelling/ /8モデルの比較 https://arxiv.org/pdf/1612.04336 ‖ [49] △ Blender 5.0 Manual Sky Texture https://docs.blender.org/manual/en/5.0/render/shader_nodes/textures/sky.html
- [50] △ Blender リリースノート https://developer.blender.org/docs/release_notes/5.0/cycles/ 、 https://www.cgchannel.com/2026/03/discover-5-key-features-in-blender-5-1 、 https://developer.blender.org/docs/release_notes/5.2/eevee/ 、 https://phoronix.com/news/Blender-5.3-Released 、色 https://docs.blender.org/manual/en/dev/render/color_management/opencolorio.html ‖ [56] △ model-viewer Tone Mapping https://modelviewer.dev/examples/tone-mapping ‖ [70] △ 粒取りのちらつき https://irendering.net/octane-ai-denoiser-animation-cinema-4d/ /Blender Reducing Noise https://docs.blender.org/manual/sl/4.5/render/cycles/optimizations/reducing_noise.html
- [72] △ CRF の解説 https://slhck.info/video/2017/02/24/vbr-settings.html
- **照明・光源の資料** [30] △ パナソニック 現場調査ガイド(照度) https://www2.panasonic.biz/jp/lighting/led/sim/lux.html /岩崎電気 屋内照明 https://www.iwasaki.co.jp/documents/jp/lighting/support/tech-data/plan/indoor.pdf ‖ [31] △ パナソニック コンビニエンスストアの設計例 https://www2.panasonic.biz/jp/lighting/plam/knowledge/feu/store-2-3-2.html ‖ [34] △ 屋外デジタルサイネージの夜間輝度の調査(照明学会誌 106-1, 2022) https://www.jstage.jst.go.jp/article/jieij/106/1/106_21000614/_article/-char/ja
- [35] △ KIT Vehicle lighting(灯火の光度の範囲) https://www.lti.kit.edu/english/499.php ‖ [55] △ パナソニック ルーメンとワット https://panasonic.jp/life/housework/100088.html ‖ [60] △ 住宅の JIS 照度を引く記事 https://www.irisohyama.co.jp/b2b/itrends/articles/1659/
- [63] △ 月光の色温度(一般の参照表) https://www.engineeringtoolbox.com/color-temperature-d_1776.html ‖ [66] △ 日本大学 電飾看板の輝度分布 https://www.cit.nihon-u.ac.jp/kouendata/No.43/2_denki/2-025.pdf ‖ [67] △ 画面の明るさ https://www.trustedreviews.com/explainer/what-is-a-nit-4168293 /BT.1886 100 nits https://developer.apple.com/documentation/avfoundation/evaluating-an-app-s-video-color-using-light-measurement-instruments
- [68] △ 高圧ナトリウム灯の色温度 https://www.accessfixtures.com/2200k-led-vs-turtle-friendly/
- **カメラ・人・撮影** [36] △ PhotoPills Golden hour, blue hour and twilights https://www.photopills.com/articles/understanding-golden-hour-blue-hour-and-twilights ‖ [37] △ Hirasaki et al. 1999(歩行速度と頭の上下動) https://link.springer.com/doi/10.1007/s002210050781 ‖ [38] △ Orendurff et al. 2004(歩行速度と重心の移動)。要旨の引用を https://pmc.ncbi.nlm.nih.gov/articles/PMC5406455 などの検索結果で確認。原論文は未確認
- [39] △ RED Panning Speed Best Practices https://support.red.com/hc/en-us/articles/360019775433-Panning-Speed-Best-Practices ‖ [40] △ ドローン撮影の速さ https://dronexl.co/2022/12/02/how-to-aerial-real-estate-videos-guide/ /旋回 https://drone-courses.pages.dev/courses/real-estate/getting-the-shot/ ‖ [41] △ DXOMARK レンズ試験の尺度 https://www.dxomark.com/dxomark-lens-camera-sensor-testing-protocol
- [54] △ カット長の推移 https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 / https://stephenfollows.com/many-shots-average-movie/ ‖ [65] △ 画角と酔い https://www.pcgamer.com/why-low-fov-in-first-person-games-can-make-you-feel-nauseous / https://www.techradar.com/news/why-we-need-slower-smoother-games ‖ [69] △ 遅いドリーの例(掲示板) https://creativecow.net/forums/thread/slow-slow-dolly/
- **書き出し先** [42] △ YouTube 推奨アップロード設定 https://support.google.com/youtube/answer/1722171 ‖ [43] △ YouTube HDR 動画 https://support.google.com/youtube/answer/7126552 ‖ [44] △ YouTube 3分のショート https://support.google.com/youtube/answer/15424877
- [57] △ Instagram リールの解像度とサイズ https://help.instagram.com/1038071743007909 /TikTok の値は第三者 https://sproutsocial.com/insights/social-media-video-specs-guide/ ‖ [58] △ 縦動画の安全範囲(第三者) https://reap.video/blog/short-form-video-safe-zones ‖ [61] △ YouTube の音量 https://productionadvice.co.uk/youtube-loudness/
- [71] △ Apple ProRes White Paper https://www.apple.com/final-cut-pro/docs/Apple_ProRes.pdf

### 実機で測った条件(2027-01-01、4 コア CPU、15 GB、GPU なし)
- M1 Blender 5.3.1 Cycles。水平な白い拡散面(反射率1、反射1回まで)の放射輝度×π で太陽と空を別々に測定。標高 100 m、Air・Aerosol・Ozone 各 1。色温度は線形 RGB から McCamy の式で換算。
- M2 同上。1 W の点・スポット・面光源とサンを 1 m / 10 m から当てて換算式を確かめた。空の太陽の向きは全方位の描画で最も明るい画素から読んだ。
- M3 pvlib 0.16.2。位置は既定の方法。照度は Ineichen の晴天モデル(Linke 3、標高 0)に、直射 105・散乱 125 lm/W を掛けた(この係数は仮定)。
- M4 世界全体の Volume Scatter ごしに 100 m 先の発光面(1 m 角)を見た値。Density 0.0196 と 0.0391。
- M5 線形の値の帯を各 View Transform で PNG 16bit に保存し、8bit に換算。
- M6 ffmpeg 6.1.1(Ubuntu 24.04)。1920×1080 の試験画像 2 秒。本文のコマンドをそれぞれ 1 回実行。
- M7 three.js r188、Chrome headless + SwiftShader、1280×720。
- M8 本文の表のとおり。簡単な場面なので、実際の街ではこれより数倍かかると見る。
- M9 bpy 5.3.1 を GPU と libEGL のない Linux で実行。

### 確かめられなかったこと
- JIS Z 9110・9125・9112 の原典の数値の表、JIS Z 9111:2022 の歩行者照度(看板輝度の上限の指針は 30章の7に、検索の抜粋で確かめた値がある)。
- 自動販売機の輝度、日本の住宅の夜の実測照度、日本人の目の高さの平均。
- CIE 曇天空の式の原典、濃霧注意報の全国共通の数値、ドローンの高度の規制。
- YouTube の SDR 1080p・1440p の現在の推奨値(本文を開けず)、TikTok の公式の推奨値。
- HDRP Path Tracing の既定値、Unity 各パッケージの 2027-01 時点の最新の版。
- §10 と §12 の多くの値は経験則で、資料の裏付けはない。
