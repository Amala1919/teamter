# 50 エンジンへの受け渡しと性能(Unity 6 / three.js / 参考 Unreal Engine 5)

版と確認日:2027-01-01。Unity 6.7 LTS(6000.7、URP と HDRP は 17.7)、three.js r188、glTFast 6.20、Unreal は 5.7〜5.8 の文書。
記号:【規】規格 /【実】資料で確かめた値 /【経】経験則 /【算】この章で計算した値。番号は章末の出典。出典の ◎ は本文かソースを直接読んだもの、△ は検索結果の抜粋だけで確かめたもの(Unity と Meta の説明ページは、この環境から開けない)。
## 0. 先に決めること(迷ったらこれ)
| 項目 | 既定の選択 |
|---|---|
| 単位と軸 | 1単位=1m。Y上、正面 +Z(Unity、glTF 共通)。Unity は左手系、glTF と three.js は右手系【規】[1] |
| Unity の版 | 新規は 6.7 LTS。6.3 LTS は 2027年12月まで【実】[2][3] |
| 描画方式 | URP + Forward+(または Deferred+)+ GPU Resident Drawer。HDRP は「今ある機能で足りる高性能機専用」だけ |
| 光 | 太陽は Mixed、間接光は APV、静止画的な室内だけライトマップ。時刻が動くなら空の遮蔽つき APV か Surface Cache GI |
| 納品の形 | FBX(Unity)、GLB + KTX2 + meshopt(ブラウザ)。同じ元データから両方を書き出す |
| 1つの網 | 64,000 頂点以下を目安に区画(50〜120m)で切る【経】。UV と位置は区画ごとの局所座標 |
## 1. URP と HDRP の選び方(2027-01-01)
| 観点 | URP | HDRP |
|---|---|---|
| Unity の方針 | 長期の中心。新機能はここに入る【実】[4] | 新機能の予定なし。安定と重大な不具合の修正が中心。廃止ではない【実】[4] |
| 動く先 | PC、家庭用機、スマートフォン、VR、Web | DirectX 11/12、Vulkan、Metal、PS4/PS5、Xbox One/Series。計算シェーダー必須、OpenGL 系は不可【実】[5]。Switch 2 対応は 6.5 向けに作業中と発表【実】[4] |
| 画面内の反射(SSR) | 6.7 で公開【実】[6] | あり |
| 実行時の間接光 | Surface Cache GI(6.7 で公開)【実】[6] | SSGI、DXR の光線追跡 |
| 遮蔽(AO) | 6.7 から GTAO 型の SSAO を Volume で調整【実】[6] | GTAO、光線追跡 AO |
| トーンマップ | 6.7 で AgX を追加(Neutral、ACES のほか)【実】[7] | Neutral、ACES、Custom、External【実】[5] |
| 体積の霧 | 6000.7 のソースにあるが、コンパイルの印で閉じてある(標準では使えない)【実】[6] | 体積光、局所の霧、体積雲あり【実】[5] |
| 光線追跡 | なし | DX12 の反射、GI、影、AO【実】[8] |
| 大きな座標 | カメラ基準の描画の説明は見つからず(未確認) | カメラ基準の描画が標準で有効【実】[5] |
| DLSS | 公式表では HDRP だけ。URP は STP と FSR3/FSR4(AMD の追加パッケージ)、DLSS は第三者製【実】[9] | DLSS、FSR2、STP【実】[5] |

- 乗り換え:URP と HDRP は材質も光の単位も互換がない。着手前に決める【実】[5]。Built-in は 6.5 から廃止手順に入り、6.7 LTS の期間は使える【実】[4]。
### 1.1 URP の初期値と、写実的な屋外での出発点
| 設定 | 初期値(17.7 のソース)【実】[6] | PC 中〜高【経】 | 家庭用機【経】 | スマートフォン / VR【経】 |
|---|---|---|---|---|
| 描画経路 | Forward | Forward+ か Deferred+ | Deferred+ か Forward+ | Forward+(灯りが少なければ Forward) |
| HDR / 精度 | 入 / 32bit | 入 / 64bit(空の帯が出るとき) | 入 / 32bit | 上位機だけ入 / 32bit。Quest は切【実】[10] |
| MSAA | 切 | 切(TAA か STP を使う) | 切 | 2〜4倍。Quest は 4倍が Meta の推奨【実】[10] |
| 描画倍率 | 1.0(0.1〜3.0) | 0.67〜1.0 + STP か DLSS/FSR | 0.6〜0.75 + STP か FSR | 0.7〜0.9 |
| 主光の影の解像度 | 2048 | 4096 | 4096 | 1024〜2048 |
| 影の距離 | 50m | 100〜200m | 100〜150m | 20〜50m |
| カスケード | 1(4段の区切り 6.7 / 20 / 46.7%) | 4 | 3〜4 | 1〜2 |
| やわらかい影 | 切(品質 中) | 入・高 | 入・中 | 切か低 |
| 追加灯の影 | 切(段 256 / 512 / 1024) | 入、地図 4096 | 入、地図 2048〜4096 | 切 |
| 反射プローブ混合 / 箱投影 | 切 / 切 | 入 / 入 | 入 / 入 | 切 / 必要な室内だけ |
| 色調整 | LDR、表 32 | HDR、表 32 | HDR、表 32 | LDR、表 16〜32 |
| LOD の切替ぼかし | 入(青色雑音) | 入 | 入 | 切(透過テストを避ける) |
| SSAO(6.7 の Volume) | GTAO、強さ 0.4、半径 0.3m | 半径 0.3〜0.6m、全解像度 | 半解像度 | 切。焼いた AO を使う |

- 灯りの上限:画面内 PC 256、スマートフォンと WebGPU 32、GLES3.0 は 16。Forward は物ごとに最大 8、Forward+ は物ごとの上限なし。反射プローブは画面内で最大 64【実】[6]。
- MSAA は Deferred 系で使えない。TAA は MSAA、動的解像度、カメラの重ねと併用できない【実】[11][12]。
- 地面の質感を5層以上重ねるなら Forward+(Deferred は混ざり方が少し変わる)【実】[11]。
- タイル型 GPU(スマートフォン、Quest)では深度の事前描画は切、PC と家庭用機では Auto か Forced【実】[13]。
- Surface Cache GI:条件は URP、計算シェーダー、Static Batching 切、Default Mesh Buffer Target = Raw。動くと、不透明な面のライトマップと APV の間接光は使われない。透明な面は照らさない。標準の体積は 128m・4段【実】[6][14]。
### 1.2 HDRP の初期値
| 設定 | 初期値【実】[5] | 写実の出発点【経】 |
|---|---|---|
| 影の距離 / 段 / 区切り | 500m / 4 / 5・15・30% | 屋外 150〜300m。Metric で 8 / 25 / 70m |
| 反射 | SSR と反射プローブ | 床と水たまりは平面反射1枚まで |
| アップスケール | 一覧に足した順に使う | DLSS → FSR2 → STP の順に並べ、Force Screen Percentage 67% |
### 1.3 影の細かさ(1刻みの大きさ、mm)【算】
視野60度・16:9、カスケードを包む球の直径 ÷ 1段の画素数。URP は1枚の地図を分け合い、4段では1段が半分の解像度になる【実】[6]。

| 方式 / 地図 | 影の距離 | 1段目(〜m) | 2段目 | 3段目 | 4段目 |
|---|---|---|---|---|---|
| URP 4096・4段 | 50m | 3.9(3.4) | 12 | 27 | 58 |
| URP 4096・4段 | 100m | 7.7(6.7) | 23 | 54 | 115 |
| URP 4096・4段 | 150m | 12(10) | 35 | 81 | 173 |
| URP 4096・4段 | 300m | 23(20) | 69 | 161 | 345 |
| URP 2048・1段 | 50m | 58 | - | - | - |
| HDRP 1段2048・4段 | 150m | 8.6(7.5) | 26 | 52 | 173 |
| HDRP 1段2048・4段 | 500m(初期値) | 29(25) | 86 | 173 | 575 |

- 判断:手すりや電線(径 20〜30mm)の影を出したい距離では、1刻みを径の 1/2 以下にする。それより遠くは焼き付けか SSAO に任せる【経】。
## 2. 取り込み
### 2.1 軸、縮尺、法線、接線
| 項目 | 値と手順 |
|---|---|
| FBX の縮尺 | Unity の物理は 1m=1単位を前提【実】[15]。Blender は Scale 1.0、Apply Scalings = FBX Units Scale か FBX All(既定のままだと節に 100 倍が残る)【実】[16] |
| FBX の軸(一般) | Forward -Z、Up Y。Unity 側で Bake Axis Conversion を入れると根の -90 度が消える【実】[15][16] |
| FBX の軸(この工房の方式) | 軸の変換を頂点に書き込み、全節を回転0・大きさ1で出す。手本は `kit/scene.py` の `export()`、検査は `kit/check.py`【実】 |
| Apply Transform(実験機能) | 骨つきで崩れる報告があり、静物だけに使う【実】[16] |
| glTF | 右手系、+Y 上、正面 +Z、単位 m【規】[1]。three.js はそのまま読む。Unity では glTFast 6.20 が X を反転して左手系にする(URP/HDRP、meshopt、Draco、KTX2、網の量子化、GPU instancing に対応。UV は2組まで)【実】[17] |
| 法線 | Import(既定)。割れた角は書き出し側で決める【実】[18] |
| 接線 | MikkTSpace で計算【実】[18]。glTF も接線が無ければ MikkTSpace【規】[1]。焼きと表示で同じ方式にする |
| 法線マップの緑 | Unity と glTF は Y+(OpenGL 型)、Unreal は Y-(DirectX 型)【実】[19]。取り込みの Flip Green Channel で直す【実】[20] |
| 見分け方 | 出っ張りの上側が緑がかっていれば Y+【実】[19] |
| 面の向き | Unity は片面表示。裏返りは Blender の Cycles では見えないので、片面表示で必ず確かめる |
| 階層 | 空の根は Unity が取り除く。根の名前に頼るなら Preserve Hierarchy を入れる【実】[18] |
### 2.2 テクスチャの詰め方と sRGB
| 用途 | R | G | B | A | sRGB |
|---|---|---|---|---|---|
| ベースカラー | R | G | B | 不透明度 | 入 |
| URP Lit(金属と遮蔽に同じ絵を割当) | 金属 | 遮蔽(AO) | 未使用 | なめらかさ | 切【実】[21] |
| HDRP Lit マスク | 金属 | 遮蔽 | 細部の強さ(1で出る) | なめらかさ | 切【実】[5] |
| HDRP 細部 | 無彩色の明暗(0.5 中立) | 法線 Y | なめらかさ(0.5 中立) | 法線 X | 切【実】[5] |
| glTF / three.js | 遮蔽 | 粗さ | 金属 | - | 切(線形)【規】[1] |
| 法線 | X | Y | Z | - | 切 |
| 発光 | R | G | B | - | 入【規】[1] |

- なめらかさ = 1 - 粗さ。変換は8bitのまま、ミップを作る前に行う。URP と HDRP は同じ1枚で両方に使える(B に細部の強さを入れておく)。
- 質感の種類を1枚の配列(Texture2DArray)にまとめると、材質1つで路面や壁の種類を描き分けられる【経】。
### 2.3 圧縮、大きさ、容量【算】(ミップ込み、MiB)
| 一辺 | 無圧縮 RGBA8(32bpp) | BC7 / ASTC 4x4 / UASTC(8bpp) | ASTC 6x6(3.56bpp) | BC1 / ETC1S→ETC(4bpp) | RGBA16F |
|---|---|---|---|---|---|
| 1024 | 5.3 | 1.3 | 0.6 | 0.7 | 10.7 |
| 2048 | 21.3 | 5.3 | 2.4 | 2.7 | 42.7 |
| 4096 | 85.3 | 21.3 | 9.5 | 10.7 | 170.7 |
| 8192 | 341 | 85.3 | 38 | 42.7 | 683 |

| 先 | 色 | 法線 | マスク | HDR |
|---|---|---|---|---|
| PC、家庭用機 | BC7(遠景や無地は BC1)【実】[22] | BC5 か BC7【経】 | BC7 | BC6H【実】[22] |
| スマートフォン、Quest | ASTC 6x6 標準、近景 4x4、遠景 8x8【実】[22] | ASTC 4x4〜5x5【経】 | ASTC 5x5〜6x6 | ASTC HDR【実】[22] |
| ブラウザ | KTX2(ETC1S、主役は UASTC) | KTX2 UASTC【実】[23] | KTX2 UASTC | 小さな HDR/EXR、UASTC HDR |

- 必要な解像度 = 近づく距離の画素密度。1080p・視野60度で 1m 先の1画素は 1.1mm、5m で 5.3mm、10m で 10.7mm【算】。歩く目線の路面 512〜1024 px/m、2階以上の壁 128〜256 px/m、遠景 32〜64 px/m【経】。
- 最大サイズ:PC と家庭用機 4096(主役と地形だけ 8192)、スマートフォン 2048、ブラウザは 4096 以下【経】。
- ミップ配信(Mipmap Streaming)の標準の上限は 512MB。実測した値より少し上に直す【実】[24]。
### 2.4 網の設定
| 設定 | 値 | 理由 |
|---|---|---|
| Index Format | Auto | 16bit は約 64k 頂点で分割される【実】[15]。16bit に収まると添字が半分。スマートフォンも 65,535 頂点以下を推奨【実】[25] |
| Read/Write | 切 | 入だとCPU側にも残る。必要なのは MeshCollider の一部、Terrain の細部、粒子の形【実】[15] |
| Mesh Compression | 切(配布容量が問題のときだけ低) | 保存容量だけを減らし、読み込みの手間が増える。Vertex Compression と同時には効かない【実】[26] |
| Vertex Compression | 位置は切のまま | 標準で法線、接線、UV0、UV2、UV3 が 16bit 小数になる(位置と UV1 は除外)【実】[26] |
| **UV0 の落とし穴** | UV を 0〜数枚に収める | 16bit 小数の刻み:UV 1〜2 で 2048px の2画素分、8〜16 で16画素分、32〜64 で64画素分【算】。広い路面は区画ごとに UV を整数ぶん引く |
| Generate Lightmap UVs | 自前の UV2 があるときは切 | 入だと上書きされる |
### 2.5 名前、原点、プレハブ、フォルダ【経】
| 対象 | 決まり |
|---|---|
| 網 | `SM_種類_番号_LOD0`。`_LOD0`〜の名前なら Unity が LOD Group を自動で作る【実】[27] |
| 当たり判定 | `COL_…`。Unreal に渡す分は `UCX_描画名_00`【実】[28] |
| 材質 / 質感 | `M_…` / `T_…_BC`、`_N`、`_MA`(URP/HDRP)、`_ORM`(glTF) |
| 原点 | 建物=床面の正面左角、街路樹と柱=地面の根元、扉=蝶番の軸、車輪=車軸、区画=区画の南西角の地面 |
| プレハブ | 読み込んだモデルを直接置かず、包んだプレハブ(見た目・当たり・LOD・灯り)を置く。再取り込みで壊れない |
| 材質 | 取り込んだ材質を使わず、名前の表から `.mat` を割り当てる。1区画 10 種以下 |
| フォルダ | `Assets/場所名/` の下に `Models`、`Textures`、`Materials`、`Prefabs`、`Collision`、`Light`、`Scenes`、`Scripts`、`Shaders` |
## 3. 光の焼き付け
### 3.1 焼く道具(6000.7)
| 道具 | 状態 |
|---|---|
| Progressive GPU | 6.3 から新規の標準【実】[29]。将来の廃止の方向が公式掲示板で示されている【実】[30] |
| Unity Compute Light Baker | 6.6 で登場、Unity 7 の期間に標準となる見込み【実】[30] |
| Progressive CPU | 6.6 で廃止予定に。新しく頼らない【実】[31] |
| GPU メモリー | 旧版の説明で 2〜4GB 以上。4096 の地図は家庭用 GPU をすぐ超える【実】[32] |
### 3.2 ライトマップの密度と余白
| 場所 | texel/m【経】 | 1 texel | 2048 の地図1枚に入る面積(充填 70%)【算】 |
|---|---|---|---|
| 遠くの建物、地形 | 1〜4 | 25〜100cm | 18.4万 m2(4/m) |
| 屋外の道と壁(太陽は実時間) | 4〜10 | 10〜25cm | 2.9万 m2(10/m) |
| 室内の壁と床 | 16〜40 | 2.5〜6cm | 7,300 m2(20/m) |
| 動画用の室内、焼いた影の縁を見せる所 | 40〜100 | 1〜2.5cm | 1,800 m2(40/m) |

- 倍にすると texel は4倍【実】[33]。物ごとの増減は Mesh Renderer の Scale In Lightmap で行う【実】[33]。
- 標準値:解像度 40 texel/単位(API の記載。窓の説明は版で異なる)、地図 1024、余白 2 texel、反射 2回。間接の標本は屋外 128 で足りることが多い【実】[33]。室内は反射 4〜6 回【経】。
- UV2 の余白(Pack Margin)は 1024 の地図に1枚で広げた時の画素数。標準 4、範囲 1〜64【実】[34]。必要値 = 2 × 1024 ÷ その物が実際に占める画素数【算】。

| 物が占める大きさ | 64px | 128px | 256px | 512px | 1024px |
|---|---|---|---|---|---|
| 必要な余白 | 32 | 16 | 8 | 4 | 2 |

- 自動計算にするなら Margin Method = Calculate に、最小の解像度と最小の縮尺を入れる【実】[34]。ミップを使うなら余白を2〜4倍にする【経】。

| 符号化 | 範囲(線形)【実】[35] | 使う所 |
|---|---|---|
| HDR(BC6H、ASTC HDR) | 0〜65504 | PC、家庭用機、新しいスマートフォン |
| RGBM | 0〜34.49 | 中位 |
| dLDR | 0〜2 で頭打ち | 直射日光を焼かない軽い場面だけ |
### 3.3 Mixed Lighting
| 方式 | 中身【実】[36] | 使い所 |
|---|---|---|
| Baked Indirect | 直接光と影は実時間、間接光だけ焼く | 影の距離内で完結する街路、室内。最初の選択 |
| Shadowmask | 影の距離の外も焼いた影が残る。1 texel に重なる灯りは4つまで | 遠くまで見渡す場所 |
| Subtractive | 直接光も焼く。実時間の影は平行光1つだけ | 低い性能のスマートフォン |
### 3.4 Adaptive Probe Volumes(APV)
| 項目 | 値【実】[5][6] |
|---|---|
| 構造 | 1ブロック 4×4×4=64点。標準の間隔 1 / 3 / 9 / 27m。画素ごとに近い8点を使う |
| 有効化 | URP の初期値は旧 Light Probe Groups。URP Asset の Light Probe System を切り替える |
| メモリーの段 | 地図の幅 512 / 1024 / 2048。初期値は中。係数は L1(軽い)か L2 |
| 光もれ | 壁の厚みを点の間隔に近づける。間隔 1m に対し壁 0.1m の日本の木造はもれやすい。対策:Rendering Layers(屋内と屋外、最大4組)、Probe Adjustment Volume、Leak Reduction Mode、室内だけ間隔 0.3〜0.5m【経】 |
| 大きな地図 | GPU 配信とディスク配信。Addressables で配るなら、ディスク配信とは併用できない |
| 地形 | 専用のレイヤーにし、間隔を粗くした局所の体積で囲む |
### 3.5 時刻を動かす
| 方法 | 長所 | 制約 |
|---|---|---|
| APV + 空の遮蔽 | 1回焼けば1日を通して使え、軽い【実】[37] | 空の光だけが動く。太陽の照り返しの色は近似 |
| APV の Lighting Scenario を混ぜる | 時刻ごとに正確【実】[37] | 時刻の数だけ焼く。焼きの間に形を動かすと混ぜられない |
| 両方 | 空は遮蔽、太陽と室内灯は Scenario【実】[37] | 容量 |
| Surface Cache GI(URP 6.7) | 焼き不要、扉や破壊にも追従【実】[14] | GPU 負荷、透明な面は別扱い |
| ライトマップを差し替え | 固定の2〜3時刻なら最高画質 | 地図の枚数が時刻の数だけ増える |

- 反射プローブは時刻ごとに焼いた立方体を2枚用意して混ぜるか、主役の1つだけを1面ずつ更新する【経】。
### 3.6 Blender Cycles で焼いた地図を Unity(URP)に入れる手順
1. Blender で2枚目の UV を作る(重なりなし、島の間 4〜8px)。Unity では2枚目が `uv2` になる。取り込みの Generate Lightmap UVs は切。
2. Diffuse を Direct + Indirect、Color 切で 32bit 小数に焼く。にじみ(Margin)8〜16px。太陽を実時間にするなら Direct も切。
3. 線形の EXR(half)で保存し、Unity で種類 Lightmap、読み込み後に色が白飛びしていないか灰色の板で見る。
4. 明るさ:URP は拡散反射を π で割らず、強さ1の平行光で白い面が輝度1になる【実】[6]。Cycles の太陽 S W/m2 は S/π に当たる【算】。灰色の板1枚で両方を撮り、倍率を1つだけ決める。
5. 実行時に `LightmapSettings.lightmaps` を作り、各 Renderer の `lightmapIndex` と `lightmapScaleOffset` を入れる【実】[38]。添字の上限は 65533、-1 は「なし」【実】[38]。
6. この値は場面を開き直すと消えるため、プレハブに持たせた小さな C# が `OnEnable` で入れ直す【実】[38]。
7. 別案:自作シェーダーで UV2 の絵を間接光として直接読む。エンジンの版に左右されず、ブラウザ版と同じ絵になる【経】。
8. 動く物(車、人)には別に APV か環境光が要る。焼いた地図だけでは動く物が浮く。
9. 形を変えたら必ず焼き直す(古い影が残る)。HDRP は露出と光の単位が違うので、上の倍率は使えない。
### 3.7 反射プローブ【経】
| 場所 | 数 | 解像度 | 設定 |
|---|---|---|---|
| 室内 | 1部屋に1(細長い部屋は 2) | 256(鏡面の床は 512) | 箱投影 入。箱は内壁に合わせる |
| 通り | 30〜50m ごと | 128〜256 | 混合 入。高さ 2〜4m |
| 車や濡れた路面の主役 | 1 | 512 | SSR か平面反射と組み合わせる |

- 1つの物に効くのは最大2つ。重みは Importance、箱の小ささの順【実】[39]。箱投影は URP Asset とプローブの両方で入れる【実】[39]。
## 4. 軽くする仕組み(Unity 6.7)
| 仕組み | 条件と値 | 落とし穴 |
|---|---|---|
| SRP Batcher | 標準で入【実】[6] | 材質が違っても、シェーダーの変種が同じなら速い。変種の数を減らす |
| GPU Resident Drawer | BatchRendererGroup Variants = Keep All、SRP Batcher 入、Instanced Drawing、Forward+ か Deferred+。初期値は切【実】[6][40] | MaterialPropertyBlock、Animator の階層、OnBecameVisible などの呼び出し、材質 128 超、Enlighten の実時間 GI は対象外【実】[40]。ビルドが長くなる。GPU 側が限界のときは遅くなることがある【実】[40] |
| 同上の効果を出す形 | 同じ網を多く使い回す。Static Batching は切【実】[5] | 1点物の大きな網ばかりでは効かない |
| GPU オクルージョン | GRD の上で Universal Renderer の GPU Occlusion を入【実】[41] | 隠れる側は球で近似。細長い物(電柱、ガードレール 50m 続き)は消えにくい【実】[41]。10〜20m に切る【経】 |
| 小さい物の間引き | Small-Mesh Screen-Percentage。0 で無効【実】[6] | 自前の LOD とは噛み合わないことがある。除外は Disallow Small Mesh Culling【実】[40] |
| Static Batching | 1まとまり 64,000 頂点【実】[42]。6.7 の新規では標準で切【実】[43] | GRD、Surface Cache GI と両立しない |
| GPU Instancing(材質の印) | SRP Batcher が優先される【実】[42] | 256 頂点未満の網には向かない(旧版の説明)【実】[42] |
| 焼き付けオクルージョン | 6.7 で廃止予定。新規では窓ごと隠される【実】[44] | 6.6 以前の標準は 遮る物 5m、穴 0.25m、裏面 100【実】[45] |
| LOD Group | 最大8段。割合は画面の高さに対する物の高さ【実】[27] | GRD では時間で切り替えるぼかしが使えない【実】[40]。LOD Bias 2 なら切替距離が2倍【実】[46] |
| Mesh LOD(6.2〜) | 256 三角形以上で作られ、1段ごとに約半分、下限は約 64【実】[47] | 頂点は減らず、材質も減らせない。自作の `RenderMeshInstanced` では `forceMeshLod` を自分で入れる【実】[47] |
| Addressables | 場面は必ず独立した束になる【実】[48] | 非対応の場面に直接置くと中身が二重に入る【実】[48] |
| Terrain | 高さの格子は 2^n+1。Draw Instanced 入【実】[49] | Terrain に植えた木は GRD の対象外という報告(2024年頃、未確認)【実】[50] |
### 4.1 LOD の切り替え【経】と距離【算】
距離 = 物の高さ ÷(2 × tan(視野/2) × 割合)× LOD Bias。下は縦の視野60度、Bias 1。

| 段 | 三角形 | 切替の割合 | 高さ 1m | 3m | 10m(3階建て) | 30m(9階建て) |
|---|---|---|---|---|---|---|
| LOD0 → 1 | 100 → 50% | 30% | 2.9m | 8.7m | 29m | 87m |
| LOD1 → 2 | → 15〜25% | 10〜15% | 6〜9m | 17〜26m | 58〜87m | 173〜260m |
| LOD2 → 3(絵か箱) | → 2〜5% | 3〜5% | 17〜29m | 52〜87m | 173〜290m | 520〜870m |
| 消す | 0 | 1%(細かい小物 2%) | 87m | 260m | 870m | 2.6km |

- 判断の元は画素:1画素未満の三角形が並ぶ前に落とす。1〜10画素の三角形は「微小」で無駄が大きい【実】[25]。
- LOD0 だけ作り込み、LOD1 で面取りとネジ、LOD2 で窓枠の凹み、LOD3 で屋根以外の凹凸を捨てる。輪郭と平均の色は残す。
### 4.2 草と木【経】
| 距離 | 草 | 木 |
|---|---|---|
| 0〜15m | 葉の形に切った網(1株 20〜60 三角形)。透過テストの余白を減らす | 枝葉の網 1〜3万 |
| 15〜40m | 1株 6〜12 三角形、密度 1/2〜1/4 | 3,000〜8,000、葉は大きな束 |
| 40〜100m | 地面の色と法線だけで草の面に | 500〜1,500、十字板 |
| 100m〜 | - | 8方向の絵(インポスター)2〜8 三角形。影は省くか1枚板 |

- 重さの正体は重なった葉の塗り。面積の余りが 30% を超える板は切り抜き直す。透過テストの材質は不透明と分けて後に描く。
- 影を落とす草は 10〜20m 以内だけ。遠い木の影は低い LOD を専用に使う(Shadows Only)。
- 大量の木は GameObject + GRD か、`RenderMeshIndirect` の自作(1枚の網につき 1,000〜)で描く。
### 4.3 区画と先読み【経】
| 項目 | 街 | 山道や郊外 |
|---|---|---|
| 区画 | 64〜128m | 128〜256m |
| 常に読む範囲 | 3×3 | 進む方向に 500〜800m |
| 遠景 | 区画ごとにまとめた1枚の網(HLOD、材質1、2,000〜1万三角形) | 同左、500m 先から |
| 読み始め | 速度 × 読み込み時間 × 2 より手前。200km/h で3秒なら 330m【算】 | 同じ |
## 5. 予算の目安
### 5.1 出典のある値
| 先 | 値 |
|---|---|
| 1コマの時間 | 60fps 16.66ms、30fps 33.33ms。スマートフォンは熱のため 65% まで(60fps で約 11ms、30fps で約 22ms)【実】[51] |
| Quest 3 / 3S | 72fps 以上(約 13.9ms)。描画呼び出し:重い処理 200〜300、中 400〜600、軽い処理 700〜1,000。三角形 130万〜180万【実】[10] |
| Quest 2 / Pro | 80〜200 / 200〜300 / 400〜600。75万〜100万【実】[10] |
| スマートフォンの例 | 約21万三角形で 30fps を安定させた Google の例【実】[25]。50万頂点を予算にした Unity と Arm の例【実】[52] |
| ブラウザ | 低い性能のスマートフォンは描画呼び出し 100〜200、高性能 PC は数千(PlayCanvas)【実】[53] |
| Xbox Series S | 10GB のうち速い側が 8GB【実】[54] |
| PS5 | 16GB 共有【実】[54]。ゲームが使える量は未確認 |
| PC の分布 | 2026年7月の Steam:16GB の GPU が 25.9%、8GB が 25.3%。2026年11月の最多は RTX 5070(3.68%)【実】[55] |
### 5.2 出発点の目安【経】(場所だけ。車や人は別に 20〜30% を残す)
| 先 | 目標 | 1コマ GPU | 見える三角形 | 描画呼び出し / SetPass | 場所のテクスチャ | 影 |
|---|---|---|---|---|---|---|
| PC 低(4GB) | 1080p60 | 14ms | 100万〜200万 | 1,500 / 150 | 1〜1.5GB | 2048、2段、60m |
| PC 中(8GB) | 1440p60 | 14ms | 300万〜600万 | 3,000 / 250 | 3〜4GB | 4096、4段、120m |
| PC 高(12〜16GB) | 4K60(拡大あり) | 14ms | 800万〜1,500万 | 5,000 / 400 | 6〜8GB | 4096×2、4段、200m |
| PS5 / Series X | 4K出力60 | 14ms | 400万〜800万 | 3,000 / 250 | 4〜5GB | 4096、4段、150m |
| Series S | 1440p出力60 | 14ms | 200万〜400万 | 2,500 / 250 | 2〜3GB | 2048、3段、100m |
| スマートフォン 高 | 60 | 9〜11ms | 50万〜100万 | 300 / 80 | 400〜600MB | 2048、2段、40m |
| スマートフォン 中 | 30〜60 | 11〜20ms | 20万〜50万 | 200 / 50 | 200〜300MB | 1024、1段、25m |
| Quest 3 | 72〜90 | 9〜11ms | 80万〜130万 | 200〜300 / 60 | 500〜800MB | 焼き付け。実時間は1灯 1024 |
| ブラウザ PC | 60 | 12ms | 100万〜300万 | 300〜500 | 300〜600MB | 2048×3、80〜120m |
| ブラウザ スマートフォン | 30〜60 | 11〜20ms | 20万〜50万 | 100〜200 | 100〜200MB | 1024×2、30m |

- 影を落とす物は段の数だけもう一度描かれる。三角形の総数は「見た目+影」で数える。
- 画面の記憶も効く:4K の RGBA16F は1枚 63MiB、4096 の影(32bit)は 64MiB【算】。
- ブラウザの最初の読み込み:PC 20〜40MB、スマートフォン 8〜15MB。残りは遊びながら読む。
## 6. 座標の精度と大きな地図
### 6.1 32bit 小数の刻み【算】
| 原点からの距離 | 刻み | 起きること |
|---|---|---|
| 0.5〜1km | 0.06mm | 問題なし |
| 1〜2km | 0.12mm | 手元の道具や一人称の腕まで安全 |
| 2〜4km | 0.24mm | 計算の積み重ねで近くの頂点が 1mm 前後揺れ始める |
| 4〜8km | 0.49mm | 近接の揺れ、影のちらつき。車はまだ走れる |
| 8〜16km | 0.98mm | 物理の接触が不安定。原点の移動が要る |
| 16〜32km | 1.95mm | 歩く場面は破綻 |
| 65〜131km | 7.8mm | 遠景専用 |

- 設計の上限【経】:一人称 2km、車 5km、飛行 10km。第三者の資料も「細かい追跡をするなら 5km 程度」とする【実】[56]。
- 手順:①地図の中心を原点に置く(15km の道でも端は 7.5km)②2km を超えて動くなら 1,000〜2,000m ごとに全体を引き戻す ③物理、粒子、軌跡、Cinemachine にも知らせる(`OnTargetObjectWarped`)【実】[56] ④シェーダーで世界座標の模様を作るときは、区画の原点を引いてから計算する。
- 近い面を 0.1→0.3m に離すと奥行きの精度が上がる。近い面はできるだけ遠くへ【実】[57]。
### 6.2 16bit 量子化の刻み【算】
| 1つの網の広さ(UV も同じ長さを張る場合) | 16bit | 14bit(gltfpack の位置の標準) | 12bit(gltfpack の UV の標準) |
|---|---|---|---|
| 10m | 0.15mm | 0.6mm | 2.4mm |
| 50m | 0.8mm | 3mm | 12mm |
| 120m | 1.8mm | 7mm | 29mm |
| 500m | 7.6mm | 31mm | 122mm |
| 1km | 15mm | 61mm | 244mm |
| 15.8km | 241mm(石畳の目地が波打った実例) | - | - |

- 判断:近くで見る面は位置 2mm 以下、UV 5mm 以下。gltfpack の標準は位置 14、UV 12、法線 8bit【実】[68]なので、道や壁は `-vp 16 -vt 16` を付ける。区画を 50〜120m に切り、隣の区画と縁の頂点を同じ格子にそろえる(すき間防止)。
- 隣り合う網の縁は、量子化の箱を共通の大きさと原点にすると一致する【経】。
## 7. 当たり判定と NavMesh
| 項目 | 値と判断 |
|---|---|
| 凸の網 | 1つ 255 三角形まで【実】[58]。分割の道具:V-HACD の標準は1個 64(資料の中で頂点と三角形の説明が食い違う)【実】[59]、CoACD は 4〜24 個ほどで収まりやすい(二次資料)【実】[59] |
| 動く物 | 箱、球、カプセルの組み合わせ。凹んだ網は、力で動く Rigidbody には付けられない(Kinematic には可)【実】[60] |
| 動かない物 | 道、地形、階段は専用の粗い網。建物は箱 1〜20 個。見た目の網をそのまま使わない |
| 網の質 | 穴なし、裏返りなし、細長い三角形なし。実行時に作るなら `Physics.BakeMesh` を読み込み中に【実】[60] |
| 車の路面 | 網の継ぎ目に引っかかる「幽霊の衝突」が起きる【実】[61]。1〜2m 格子のなめらかな網、縁石と側溝は斜面に置き換え、継ぎ目の頂点を一致させる。車輪は光線で地面を読む【経】 |
| すり抜け | 300km/h は 0.02 秒で 1.67m 進む【算】。壁の箱は厚さ 1m 以上、車は Continuous、または計算を 0.01 秒に【経】 |
| ガードレール、垣根 | 連続した1枚の面(高さ 3m 以上)を別に置く【経】 |
| 歩行者 | Character Controller の段差は身長 2m で 0.1〜0.4m、Skin Width は半径の 10%【実】[62]。階段は斜面の網に(蹴上げ 0.15〜0.2m なら段差 0.3m で可)【経】 |
| 接触の余白 | Default Contact Offset 0.01m【実】[63]。1cm より細かい形は当たりに入れない |

| NavMesh | 値 |
|---|---|
| 格子 | 標準は半径の 1/3、1タイル 256 格子。広い屋外は半径あたり 1〜2、狭い室内は 4〜6。半分にすると記憶と時間が4倍【実】[64] |
| 日本の室内 | 有効幅 0.78m の廊下は半径 0.5m の設定では通れない。半径 0.25〜0.3m の種類を別に作る【算】 |
| 入力 | 見た目の網でなく当たりの網から作る(Use Geometry = Physics Colliders)【経】 |
## 8. three.js(r188)
### 8.1 上限の表
| 項目 | WebGL2 | WebGPU(標準の上限 / 互換モード)【規】[65] |
|---|---|---|
| 1つの段のテクスチャ | 16 が 99.94% の端末。24 以上は 18%【実】[66] | 16 / 16 |
| 最大の一辺 | 4096 は 100%、8192 は 86%、16384 は 32%【実】[66] | 8192 / 4096 |
| 定数 / 記憶の箱 | 大量の値は絵に入れる / なし | 64KiB(互換 16KiB) / 128MiB を1段に 8 本 |
| 1つのバッファー | 端末による | 256MiB |
| 頂点属性 | 16 | 16。頂点バッファーは 8 本 |

- WebGLRenderer は絵の差し込み口を uniform ごとに1つ使う(同じ絵でも別に数える)【実】[67]。内訳の例:色、法線、粗さ、金属、遮蔽、ライトマップ、発光、環境=8、影3段=3、スポットの影=4 で合計 15【算】。追加の細部2枚で超える。
- 減らし方:粗さ・金属・遮蔽を自作の読み方で1回に、質感を配列に、影の段を1枚の地図に。
- InstancedMesh の行列は頂点属性を4つ、色で1つ使う(16 のうち)。
### 8.2 描く数を減らす道具
| 道具 | 使い所 | 注意【実】[67] |
|---|---|---|
| InstancedMesh | 同じ網+同じ材質(窓、手すり、木) | まとめて1つの範囲で間引かれる。区画ごとに分ける |
| BatchedMesh | 違う網+同じ材質 | WEBGL_multi_draw が無い端末では1つずつ描く。物ごとの視野の間引きと並べ替えは標準で入(CPU を使う) |
| 網の結合 | 動かない小物 | 1つ 50〜120m の区画まで |
| SceneOptimizer | 自動で BatchedMesh に | 実験段階 |
| MeshletDrawingPipeline、Impostor | 大量の細かい網(WebGPU) | 実験段階。インポスターは標準で周囲 8 方向 |
| ClusteredLighting | 点光源とスポット多数(WebGPU) | 標準 1024 灯、32px の枠、奥行き 24、1枠 64 灯 |
### 8.3 圧縮と読み込み
| 項目 | 選び方 |
|---|---|
| KTX2 の行き先 | UASTC → ASTC 4x4 / BC7(8bpp)。ETC1S → ETC(4bpp)、無ければ BC7(8bpp)【実】[67] |
| 使い分け | 法線とマスクは UASTC、色は ETC1S から試す【実】[23]。JPG と PNG は展開されて GPU で数倍(13MB → 96MB の例、KTX2 で 21MB)【実】[23] |
| 網 | meshopt(`gltfpack -cc`)を標準に。Draco は通信量が最優先のときだけ。meshopt は KHR 版と EXT 版の両方を読める【実】[67][68] |
| 頂点の大きさ | 位置・UV・法線・接線を小数のまま 48 バイト → 量子化で 20〜24 バイト【規】[69]。4バイト境界にそろえる【規】[69] |
| 順番 | gltfpack で重複除去 → 頂点の並べ替え → 量子化 → 圧縮。タイル型 GPU では塗り重ねの最適化は効かない【実】[68] |
### 8.4 影
| 道具 | 標準値【実】[67] | 直す所 |
|---|---|---|
| DirectionalLight | 512、bias 0 | 2048、normalBias 0.02〜0.05【経】 |
| CSM(WebGL) | 3段、2048、maxFar 100000、余白 200 | maxFar を 80〜200 に必ず下げる |
| CSMShadowNode(WebGPU) | 3段、maxFar 100000 | 同上 |
| SunLight(r188 にあり) | 2段で固定、1段 1024 | `shadow.camera.far` を影の距離に。小さな室内には不向き |

- 影の種類:PCFSoftShadowMap は廃止の方向、PCFShadowMap がやわらかくなった(r182〜)【実】[70]。
- 動かない街なら `shadow.autoUpdate=false` で太陽が動いた時だけ描く【経】。
### 8.5 WebGPU / TSL の状況と版の注意
| 事 | 内容 |
|---|---|
| 位置づけ | 公式の手引きは WebGPURenderer を「実験段階」とし、WebGL2 だけで足りるなら WebGLRenderer を勧める【実】[71] |
| ブラウザ | Chrome/Edge 113〜(Windows、Mac)、Android 121〜(12 以上、Arm/Qualcomm/Intel)、Safari 26(iOS も)、Firefox 141〜(Windows)と 147〜(Apple Silicon)。Linux と Firefox Android は一部だけ【実】[72] |
| 材質 | GLSL の ShaderMaterial と onBeforeCompile、EffectComposer は移らない。TSL と RenderPipeline で書き直す【実】[71] |
| r188 で消えた物 | GTAOPass、SSAOPass、SAOPass、SSRPass、TAARenderPass、Refractor、Water2、ProgressiveLightMap【実】[70]。WebGL で AO を使う作品は r187 以前に固定するか、自前に移す |
| r188 で見え方が変わる | AmbientLight と HemisphereLight が鏡面にも効く、AO が弱まる、LightProbe は無効【実】[70] |
| r181、r187 | 粗い面が明るくなる、環境の映り込みの作り方が変わる【実】[70] |
| 対策 | `three` の版を固定し、上げるときは 10 版ずつ【実】[70]、同じカメラの絵を比べる |
| 焼き付け | WebGPU 専用の LightMapper、LightProbeGrid、GutterFillGenerator(縁の穴埋め)がある。地図の島の間は 3 texel 以上【実】[67] |
### 8.6 精度
| 描画器 | 大きな座標 |
|---|---|
| WebGLRenderer | 物の行列とカメラの行列を JavaScript の 64bit で掛けてから送る【実】[67]。頂点を区画の局所座標にし、区画の位置を行列に入れれば、遠くでも揺れない |
| WebGPURenderer | 標準は GPU の 32bit。`renderer.highPrecision = true` で 64bit になるが、InstancedMesh と SkinnedMesh には効かない【実】[67] |
| 奥行き | `reversedDepthBuffer`(EXT_clip_control が要る)を先に試す。`logarithmicDepthBuffer` は重い【経】 |
### 8.7 スマートフォンでの注意
- `setPixelRatio(Math.min(devicePixelRatio, 1.5〜2))`【経】。画面効果は半分の解像度で。
- iOS の Safari は記憶の上限が非公開で、絵の多いページは落ちて読み直しを繰り返す【実】[73]。テクスチャ合計 200MB 以下、切り替え時に `dispose()`、4096 の無圧縮を使わない【経】。
- 最初の1コマのつまずきは `compileAsync()` で先に組み立てる【実】[67]。
- `renderer.info.render.calls` と `triangles`、`info.memory` を画面の隅に出す仕組みを最初から入れる。
## 9. Unreal Engine 5 に渡すとき(渡す側が知る事だけ)
| 項目 | 値 |
|---|---|
| 単位と軸 | cm、Z 上、X 前、左手系【実】[74]。FBX は Convert Scene、Convert Scene Unit、必要なら Force Front XAxis【実】[74]。glTF は Interchange で直接読める【実】[28] |
| 法線 | Y-(DirectX 型)。Y+ の絵は取り込みで緑を反転【実】[19] |
| 当たり | `UCX_`、`UBX_`、`USP_`、`UCP_` + 描画の網と同じ名前 + 番号。迷ったら UCX【実】[28] |
| Nanite | 不透明と透過テストだけ。半透明は不可。UV 複数と頂点色は可。場面の個数は 1,600万まで【実】[75]。LOD は作らず細かい1つを渡し、粗い代理(fallback)を確認。透過テストの葉は塗らない画素も重いので葉の形の網で【実】[75] |
| 揺れ | World Position Offset は小さな塊ごとに間引かれるため、動く幅の上限を伝える【実】[75] |
| Lumen | 壁は 10cm 以上。薄い片面は光がもれる。壁・床・天井は別の網に分ける(1部屋1つの網にしない)【実】[76] |
| 大きな座標 | 標準の世界の上限は 8,800万km(64bit)。UE4 は 21km【実】[77] |
| ライトマップ | Lumen なら UV2 は不要。焼く計画なら渡す |
| Datasmith / PCG | 受け側の推奨設定は未確認。PCG に渡す部品は、原点が足元、寸法がそろい、名前で種類が分かる形にする【経】 |
## 10. 計測と、遅いときに疑う順番
| 道具 | 見る物 |
|---|---|
| Unity Profiler(Timeline) | 主スレッドの `Gfx.WaitForPresentOnGfxThread` が長く、描画スレッドが `Gfx.PresentFrame` なら GPU 待ち。描画スレッドが `Camera.Render` なら描画の数が原因【実】[78] |
| Frame Debugger | 1回ずつの描画。GRD は `Hybrid Batch Group` と出る【実】[5] |
| Rendering Debugger | 塗り重ね(Overdraw)、影の地図、ミップ配信、APV の点、GPU の間引き【実】[79] |
| RenderDoc(Windows/Linux) | 1コマの全テクスチャと網。自作シェーダーの名前を残すには `#pragma enable_debug_symbols`(6.7)、以前は `enable_d3d11_debug_symbols`。納品前に消す【実】[80] |
| Memory Profiler | 2回撮って比べる。最後は必ず実機のビルドで撮る【実】[81] |
| ブラウザ | `renderer.info`、Spector.js、Chrome の Performance、`EXT_disjoint_timer_query_webgl2` |

1. 本番に近い機器とビルドで測る(エディターの数字は当てにしない)。フレームレートでなく ms で見る【実】[51]。
2. 描画倍率を半分にする。速くなれば画素側(塗り重ね、影の標本、画面効果、解像度)。
3. 変わらなければ影を切る。速くなれば影の段、距離、落とす物の数。
4. 変わらなければ遠景を隠す。速くなれば三角形、LOD、区画。
5. それでも変わらなければ CPU 側:SetPass、物の数、スクリプト、物理(MeshCollider の数)。
6. 時々だけ止まるなら:読み込み、シェーダーの組み立て、記憶の解放、テクスチャの転送。
7. 記憶が足りないなら:無圧縮のまま入った絵、Read/Write、不要な 4096、重複した材質。

- 写実的な場所で多い順【経】:①葉の塗り重ね ②影に入る三角形 ③画面効果(AO、反射、霧)の解像度 ④材質と変種の数 ⑤無圧縮の質感。
## 11. Unity が無い環境で、出荷前に確かめられること
| 確かめる事 | 方法(この工房の手本) | 合格 |
|---|---|---|
| FBX の軸、大きさ、回転 | 別の読み取り口で読み直す(`kit/check.py`:GlobalSettings、節の回転と縮尺) | 1m の基準が 1.000、回転0、縮尺1 |
| 面の向き、0面積、数でない値 | 角の法線と面の法線の内積、面積、UV の範囲 | 裏向き 0.2% 以下、0面積 0、NaN 0 |
| 名前の対 | 材質名 ⇔ 質感の表、LOD の番号、当たりの網の対 | 食い違い 0 |
| 予算 | 三角形、材質の数(=描画呼び出しの下限)、圧縮後のテクスチャ容量を計算 | 5.2 以内 |
| UV2 | 重なりと余白を 1024 の格子で塗って数える | 重なり 0、余白 3.2 の表以上 |
| 見た目 | 完成した一式だけ(FBX、質感、表)を読んで描く(`unity/look.py`) | 元と同じ絵 |
| C# | 参照アセンブリで組み立てる(`unity/check_cs.sh`、`mcs`) | エラー 0 |
| シェーダー | URP の関数の代役を付けて `glslangValidator -D -V` に通す(`unity/check_shader.py`) | 全パスのエラー 0 |
| 名前の存在 | 6000.7 の公開ソース(UnityCsReference、Graphics)で API 名を検索【実】[6][82] | 廃止の印なし |

- C# の注意:NuGet の `UnityEngine.Modules` は 2021.3.33 だけで、Unity 6 の新しい書き方は通しても確認にならない【実】[83]。Unity 6 では `Rigidbody.linearVelocity`【実】[82]、6.4 から InstanceID の代わりに EntityId【実】[84]。両方で動かすなら `#if UNITY_6000_0_OR_NEWER` で分ける。

- 確かめられない事(必ず「未確認」と書いて、開いてもらう):画面での見え方・明るさ・影のちらつき / 取り込みの結果(法線、接線、材質の割当、LOD Group の自動生成) / シェーダーの変種の数とビルドの時間、Shader Graph の中身 / SRP Batcher と GRD に乗るか / 当たりの手触り、NavMesh、物理の安定 / 実機の速さ・記憶・発熱、GPU ごとの不具合 / 焼き付けの時間と仕上がり、APV の光もれ。
- 依頼者に最初に見てもらう5つ:①桃色の面がないか ②1m の箱と背比べ ③歩いて壁と段差 ④Stats の三角形と SetPass ⑤正午と夕方の明るさ。
## 12. 未確認のまま残した事
- Unity 6.7 の説明書の本文、Meta の最新ページ、ニューラルテクスチャ圧縮の条件、WebGPU 書き出しが実験段階を抜けたか。
- PS5 と Switch 2 でゲームが使える記憶の量、iPhone の Safari の記憶の上限、家庭用機の三角形の公式の目安。
- Terrain の木と細部が 6.7 で GPU Resident Drawer に乗るか。Datasmith と PCG の最新の推奨。
- 5.2 の予算、3.2 の密度、4.1 の割合は出発点の経験則。実機の計測で置き換える。
## 出典(確認日 2027-01-01。◎ 本文かソースを読んだ、△ 検索結果の抜粋で確かめた)
1. ◎ glTF 2.0 Specification(Khronos)https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc
2. △ Unity 6.7 LTS: The best Unity to date https://unity.com/blog/unity-6.7-lts-is-now-available
3. △ Unity 6.3 LTS is now available https://unity.com/blog/unity-6-3-lts-is-now-available
4. △ Render Pipelines strategy for 2026 https://unity.com/topics/render-pipelines-strategy-for-2026 
5. ◎ HDRP 17.7 の説明文と既定値(Unity-Technologies/Graphics、internal/6000.7/staging、2026-11-13)https://github.com/Unity-Technologies/Graphics/tree/internal/6000.7/staging/Packages/com.unity.render-pipelines.high-definition
6. ◎ URP 17.7 の変更履歴とソースの既定値(同上)https://github.com/Unity-Technologies/Graphics/tree/internal/6000.7/staging/Packages/com.unity.render-pipelines.universal
7. △ Unity 6000.7.0b1 release notes https://unity.com/releases/editor/beta/6000.7.0b1 (◎ ソースでも確認)
8. △ Render pipeline feature comparison https://docs.unity3d.com/6000.6/Documentation/Manual/render-pipelines-feature-comparison.html
9. △ Deep learning super sampling https://docs.unity3d.com/Manual/deep-learning-super-sampling.html 、Introduction to changing resolution scale https://docs.unity.com/en-us/engine/7000.0/manual/cameras/resolution-scale/introduction
10. △ Testing and Performance Analysis(Meta)https://developers.meta.com/horizon/documentation/unity/unity-perf/ 、Graphics settings(Unity OpenXR: Meta)https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.5/manual/get-started/graphics-settings.html 、https://developers.meta.com/vr/documentation/unity/unity-ovrcamerarig/
11. △ Choose a rendering path in URP https://docs.unity3d.com/6000.4/Documentation/Manual/urp/rendering-paths-comparison.html
12. △ Add anti-aliasing in URP https://docs.unity3d.com/6000.1/Documentation/Manual/urp/anti-aliasing.html
13. △ Configure for better performance in URP https://docs.unity3d.com/6000.6/Documentation/Manual/urp/configure-for-better-performance.html
14. △ Real-time global illumination with Surface Cache https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/direct-and-indirect-lighting/lightmapping/surface-cache-gi-introduction 、https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/surface-cache-gi/set-up
15. △ Model tab Import Settings reference https://docs.unity3d.com/6000.0/Documentation/Manual/FBXImporter-Model.html
16. △ Blender - FBX Export Settings https://discussions.unity.com/t/blender-fbx-export-settings/661419 、https://app.cinevva.com/guides/blender-to-unity-export-checklist
17. ◎ glTFast features(6.20)https://github.com/Unity-Technologies/com.unity.cloud.gltfast/blob/main/Packages/com.unity.cloud.gltfast/Documentation~/features.md
18. △ Model tab(法線、接線、階層、溶接)https://docs.unity3d.com/Manual/FBXImporter-Model.html
19. △ OpenGL と DirectX の法線の違い(Adobe)https://experienceleague.adobe.com/en/docs/substance-3d/bakers/common-questions/what-is-the-difference-between-the-opengl-and-directx-normal-format 、https://discussions.unity.com/t/normal-map-format-directx-opengl-incosistency-among-material-libraries/838091
20. △ TextureImporterSettings.flipGreenChannel https://docs.unity3d.com/ScriptReference/TextureImporterSettings-flipGreenChannel.html
21. △ Assign a channel-packed texture to a URP material https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@14.0/manual/shaders-in-universalrp-channel-packed-texture.html
22. △ Recommended, default, and supported texture formats https://docs.unity3d.com/2023.2/Documentation/Manual/class-TextureImporterOverride.html
23. ◎ KTX Artist Guide(Khronos)https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXArtistGuide.md
24. △ Configure mipmap streaming https://docs.unity.com/en-us/engine/6000.7/manual/materials-and-shaders/textures/texture-loading/texture-streaming/configure
25. △ Geometry(Android Developers)https://developer.android.com/games/optimize/geometry
26. △ Configure vertex compression https://docs.unity3d.com/6000.0/Documentation/Manual/configure-vertex-compression.html 、https://docs.unity3d.com/6000.4/Documentation/Manual/types-of-mesh-data-compression.html
27. △ LOD Group component reference https://docs.unity3d.com/6000.3/Documentation/Manual/class-LODGroup.html 、https://docs.unity3d.com/Manual/importing-lod-meshes.html
28. △ FBX Static Mesh Pipeline(Epic)https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine 、Interchange Import Reference https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-import-reference-in-unreal-engine
29. △ New in Unity 6.3 https://docs.unity3d.com/6000.3/Documentation/Manual/WhatsNewUnity63.html
30. △ New Unity Compute Light Baker available in 6.6 https://discussions.unity.com/t/new-unity-compute-light-baker-available-in-6-6/1734762
31. △ Choose a lighting setup(6000.6)https://docs.unity.com/zh-cn/engine/6000.6/manual/lighting-overview/direct-and-indirect-lighting/lightmapping/choose-a-lighting-setup
32. △ The Progressive GPU Lightmapper https://docs.unity3d.com/2023.2/Documentation/Manual/GPUProgressiveLightmapper.html
33. △ Lightmapping settings reference https://docs.unity3d.com/6000.2/Documentation/Manual/Lightmaps-reference.html 、LightingSettings.lightmapResolution https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/lightingsettings/lightmapresolution
34. △ Lightmap UVs settings reference https://docs.unity3d.com/6000.1/Documentation/Manual/LightingGiUvs-Reference.html
35. △ Lightmap data format https://docs.unity3d.com/Manual/Lightmaps-TechnicalInformation.html
36. △ Lighting Mode https://docs.unity3d.com/Manual/lighting-mode.html
37. ◎△ Choose how to change lighting at runtime https://docs.unity3d.com/6000.5/Documentation/Manual/urp/probevolumes-understand-changing-lighting-at-runtime.html (HDRP 版の本文は [5])
38. △ Using external lightmaps https://support.unity.com/hc/en-us/articles/206869046-Using-external-lightmaps-in-Unity-5-0 、Renderer.lightmapIndex https://docs.unity3d.com/ScriptReference/Renderer-lightmapIndex.html
39. △ Reflection Probes in URP https://docs.unity3d.com/6000.0/Documentation/Manual/urp/lighting/reflection-probes-introduction.html
40. △ Enable the GPU Resident Drawer in URP https://docs.unity3d.com/6000.5/Documentation/Manual/urp/gpu-resident-drawer.html 、performance considerations https://docs.unity3d.com/6000.7/Documentation/Manual/urp/gpu-resident-drawer-performance.html
41. △ Enable GPU occlusion culling in URP https://docs.unity3d.com/6000.5/Documentation/Manual/urp/gpu-culling.html
42. △ Introduction to static batching https://docs.unity3d.com/Manual/static-batching.html 、GPU instancing https://docs.unity3d.com/2020.3/Documentation/Manual/GPUInstancing.html
43. △ New in Unity 6.7 https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67
44. △ Occlusion culling(6000.7)https://docs.unity.com/en-us/engine/6000.7/manual/cameras/occlusion-culling
45. △ Occlusion culling in Unity 4.3: The basics https://unity.com/blog/engine-platform/occlusion-culling-basics-unity-4-3
46. △ Quality project settings(6000.7)https://docs.unity.com/en-us/engine/6000.7/manual/unity-editor/editor-settings-reference/comp-manager-group/class-quality-settings
47. △ How the Mesh LOD generator works https://docs.unity3d.com/6000.3/Documentation/Manual/lod/mesh-lod-generator.html 、Introduction to Mesh LOD https://docs.unity3d.com/6000.3/Documentation/Manual/lod/mesh-lod-introduction.html
48. △ Addressables: Load a scene https://docs.unity3d.com/Packages/com.unity.addressables@2.2/manual/LoadingScenes.html
49. △ Terrain Settings reference https://docs.unity3d.com/6000.2/Documentation/Manual/terrain-OtherSettings.html
50. △ GPU Driven Rendering In Unity(利用者の報告)https://discussions.unity.com/t/gpu-driven-rendering-in-unity/930675
51. △ Best practices for profiling game performance https://unity.com/how-to/best-practices-for-profiling-game-performance
52. △ Tackling profiling for mobile games with Unity and Arm https://unity.com/blog/games/tackling-profiling-for-mobile-games-with-unity-and-arm
53. △ PlayCanvas Optimization Guidelines https://developer.playcanvas.com/user-manual/optimization/guidelines/
54. △ Xbox Series S https://www.xbox.com/en-us/consoles/xbox-series-s (PS5 は比較記事 https://tech-insider.org/?p=13711 )
55. △ Steam 調査 https://www.tomshardware.com/pc-components/16gb-gpus-and-8-core-cpus-officially-become-the-most-popular-configs-on-steam-latest-hardware-survey-shows-modern-gamings-growing-hunger-for-more-resources 、https://www.techpowerup.com/355460/steam-hardware-survey-rtx-5070-retakes-top-spot-as-linux-keeps-climbing
56. △ Floating origin(coherence)https://docs.coherence.io/0.10/coherence-sdk-for-unity/floating-origin
57. △ Camera(旧版の説明書)https://docs.unity3d.com/510/Documentation/Manual/class-Camera.html
58. △ Mesh collider component reference https://docs.unity3d.com/6000.3/Documentation/Manual/class-MeshCollider.html
59. △ Unity-Technologies/VHACD https://github.com/Unity-Technologies/VHACD/blob/main/README.md 、比較(二次資料)https://simready.artlabs.ai/compare/v-hacd-vs-coacd-vs-manual-hulls
60. △ Mesh cooking options https://docs.unity.com/en-us/engine/7000.0/manual/physics-section/physics-overview/physics-optimization/cpu/mesh-cooking-options 、Collider types https://docs.unity.com/en-us/engine/6000.7/manual/physics-section/physics-overview/physics-optimization/cpu/collider-types
61. △ Ghost collisions(Unity Physics)https://docs.unity3d.com/Packages/com.unity.physics@1.4/manual/ghost-collisions.html
62. △ Character Controller component reference https://docs.unity3d.com/6000.0/Documentation/Manual/class-CharacterController.html
63. △ Physics settings https://docs.unity.com/en-us/engine/6000.7/manual/unity-editor/editor-settings-reference/comp-manager-group/class-physics-manager
64. △ NavMesh Surface component reference https://docs.unity3d.com/Packages/com.unity.ai.navigation@2.0/manual/NavMeshSurface.html 、Advanced settings https://docs.unity3d.com/560/Documentation/Manual/nav-AdvancedSettings.html
65. ◎ WebGPU 仕様の上限表(W3C)https://github.com/gpuweb/gpuweb/blob/main/spec/index.bs
66. △ Web3DSurvey https://web3dsurvey.com/webgl2/parameters/MAX_TEXTURE_IMAGE_UNITS 、https://web3dsurvey.com/webgl2/parameters/MAX_TEXTURE_SIZE
67. ◎ three.js r188 のソース(npm three@0.188.0、2026-12-21)https://github.com/mrdoob/three.js
68. ◎ meshoptimizer / gltfpack https://github.com/zeux/meshoptimizer
69. ◎ KHR_mesh_quantization https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_mesh_quantization/README.md
70. ◎ three.js Migration Guide https://github.com/mrdoob/three.js/wiki/Migration-Guide
71. △ WebGPURenderer manual https://threejs.org/manual/en/webgpurenderer.html
72. ◎ WebGPU Implementation Status https://github.com/gpuweb/gpuweb/wiki/Implementation-Status
73. △ WebKit bug 300782 ほか https://bugs.webkit.org/show_bug.cgi?id=300782 、https://discourse.threejs.org/t/memory-limit-crash-on-ios-26/86978
74. △ FBX Import Options Reference(Epic)https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-import-options-reference-in-unreal-engine 、Migrating Assets from Unity https://dev.epicgames.com/documentation/unreal-engine/migrating-assets-from-unity-to-unreal-engine
75. △ Nanite Virtualized Geometry(Epic)https://dev.epicgames.com/documentation/unreal-engine/nanite-virtualized-geometry-in-unreal-engine
76. △ Lumen Technical Details(Epic)https://dev.epicgames.com/documentation/unreal-engine/lumen-technical-details-in-unreal-engine
77. △ Large World Coordinates(Epic)https://dev.epicgames.com/documentation/unreal-engine/large-world-coordinates-in-unreal-engine-5
78. △ Profiler markers reference https://docs.unity3d.com/Manual/profiler-markers.html
79. △ Rendering Debugger reference for URP https://docs.unity3d.com/6000.3/Documentation/Manual/urp/features/rendering-debugger-reference.html
80. △ RenderDoc integration https://docs.unity3d.com/Manual/RenderDocIntegration.html
81. △ Memory Profiler: Compare two snapshots https://docs.unity3d.com/Packages/com.unity.memoryprofiler@1.1/manual/snapshots-comparison.html 、https://unity.com/blog/engine-platform/inspecting-memory-with-the-new-memory-profiler-package
82. ◎ UnityCsReference 6000.7(参照専用の公開ソース)https://github.com/Unity-Technologies/UnityCsReference/tree/6000.7
83. ◎ NuGet UnityEngine.Modules の版一覧 https://api.nuget.org/v3-flatcontainer/unityengine.modules/index.json
84. △ New in Unity 6.4 https://docs.unity3d.com/6000.4/Documentation/Manual/WhatsNewUnity64.html
