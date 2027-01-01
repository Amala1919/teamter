# 70 データの入手先と、公開するときの権利・手続き

確認日 2027-01-01。法律の助言ではなく、調べた事実の整理。迷う行は「窓口」列の先か、知財の弁護士・弁理士に確かめる。
記号:【規】法令・規約・公式の回答 /【実】資料や実測で確かめた値 /【経】経験則。出典欄の「直」は本文を直接読んだ物、「抜」は検索で出た公式本文の抜粋だけで確かめた物(公開前に原文を開く)。

## 0. 先に結論

| 問い | 答え | 根拠 |
|---|---|---|
| 地理院の**標高タイル**から作った地形を、売るゲームや動画に入れてよいか | 申請なしでよい。出典と「加工して作成」を書く【規】。公式の一覧と「模型の販売」の回答による。「ゲーム」と名指しした公式の文は見つからない | [1][6] |
| **道路中心線ベクトルタイル**(experimental_rdcl)は | 申請なしでよい。提供実験の公式ページが「国土地理院コンテンツ利用規約に従って利用できます(実験的に提供するもので、基本測量成果ではありません)」と書いている。出典を書く【規】。rdcl の名を挙げて「申請不要」と書いた文は無い | [8][8a][18] |
| **全国最新写真**(seamlessphoto)を地面の絵に焼き込む | 申請なしでよい。出典を書く【規】 | [1] |
| **標準地図・淡色地図**(z5〜18)を焼き込む | 基本測量成果。使い方しだいで申請。ゲームに焼く前に 2-3 の順で判定【規】 | [1][18] |
| **基盤地図情報**(GML をダウンロードした標高・建物・道路縁)から3D地形 | 基本測量成果。標高から立体を作る例は 30条「使用」に挙がる。**同じ標高ならタイル版を使う**【規】 | [16][18][21] |
| **PLATEAU** | 手続き不要・商用可。出典と加工の表示【規】 | [23][24] |
| Google / Apple / Mapbox の地図や3Dから形をなぞる | しない【規】 | [51]〜[55] |
| 実在の建物の外観を作る(日本) | 著作権法46条で原則できる。看板・ロゴ・ポスターは別【規】 | [59][61] |

[1][6][7][8a] の要点(区分、STL 模型の販売、申請が要る例、ベクトルタイルの位置づけ)は、まとめるときに本文をもう一度開いて確かめた。

## 1. データの入手先

### 1-1 国土地理院タイル(取得元 `https://cyberjapandata.gsi.go.jp/xyz/{ID}/{z}/{x}/{y}.{拡張子}`)

| ID | 中身 | 最大z | 格子・精度 | 区分 | 注意 | 根拠 |
|---|---|---|---|---|---|---|
| `dem1a_png` | 標高。航空レーザ | 17 | 約1 m。標準偏差 0.3 m以内(格子内に計測点が無いと 2.0 m以内)【実】 | 2 | 無い地域がある。404 なら 5A→5B→5C→10B の順に落とす | [1][2] |
| `dem5a_png` | 標高。航空レーザ | 15 | 約5 m。0.3 m以内(同上)【実】 | 2 | 市街地の基本 | [2] |
| `dem5b_png` / `dem5c_png` | 標高。写真測量 | 15 | 約5 m。0.7 m以内 / 1.4 m以内【実】 | 2 | 5C は一部の島など | [2] |
| `dem_png` | 標高 DEM10B。1/2.5万の等高線から | 14 | 約10 m。5 m以内【実】 | 2 | 全国。路面の起伏には粗い | [2] |
| `demgm_png` | 全球の標高 | 8 | 約500 m【実】 | 2 | 遠景だけ | [2] |
| `seamlessphoto` (jpg) | 全国最新写真 | 18 | z14〜18 | 2 | 複数の機関の写真の合成。北緯20度24〜27分・東経136度4〜8分の範囲だけ「GRUS画像(© Axelspace)」も書く | [1] |
| `ort`、年代別写真 | 空中写真(1928年頃〜) | 18 ほか | — | 2 | 昔の街並みの資料 | [1] |
| `std` / `pale` | 標準 / 淡色地図 | 18 | — | **1**(z5〜18の日本) | 絵として焼くなら 2-3 で判定 | [1] |
| `experimental_rdcl` (geojson) | 道路中心線。`rnkWidth`(3 m未満/3〜5.5/5.5〜13/13〜19.5/19.5 m以上)、`state`(通常部・橋・高架・トンネルなど)、`motorway` | 16 | z16 だけ。`name` は空【実】 | 実験 | 確かめた2枚は 2017年3月の物。新しい道は bvmap で確かめる【実】 | [8][9] |
| `experimental_railcl`、`_rvrcl`、`_anno`、`_nrpt` ほか | 鉄道、河川、注記、地名 | 15〜16 | — | 実験 | 注記は実名。看板に流し込まない | [9] |
| `experimental_fgd` | 基盤地図情報の基本項目(点と線) | 18 | 道路縁・建物の線 | 実験 | | [9] |
| `experimental_bvmap` (pbf) | 道路・建物・等高線ほか一式 | 16 | z4〜16、2026-10-01 時点のデータ | 実験 | rdcl より新しい | [10] |
| `optimal_bvmap-v1` (pmtiles) | 上の改良版 | 16 | 2026-10-01 時点のデータ | 試験 | 1ファイル。範囲読み出しで必要分だけ取る | [11] |
| 点群タイル(3D Tiles .pnts) | 航空レーザ点群 | — | 福島県いわき市南部の2面だけ | 試験 | 標高改定の前の高さ | [13] |

区分:1=基本測量成果 / 2=「基本測量成果以外で出典の記載のみで利用可能なもの」/ 3=出典のほかに注意がある物(避難場所、地質図など他機関の物)/ 実験・試験=「基本測量成果と位置付けているものではない」と明記。

| 扱い方 | 値・決まり | 根拠 |
|---|---|---|
| 1枚の大きさ(北緯35度、計算値) | z14 2,004 m(7.8 m/画素)、z15 1,002 m(3.9)、z16 501 m(2.0)、z17 250 m(0.98)、z18 125 m(0.49) | 計算 |
| 1 km² の枚数(同) | z15 約1枚、z16 約4枚、z17 約16枚、z18 約64枚 | 計算 |
| 標高PNGの読み方 | x = R×65536 + G×256 + B、x<2²³ なら h=0.01x、x>2²³ なら h=0.01(x−2²⁴)、(128,0,0) は値なし。単位 m【規】 | [3] |
| 標高に**入っていない**物 | 建物、高架橋、水面の正しい高さ。橋の上の道は別に高さを作る【規】 | [2] |
| テキスト形式(.txt) | 2024年10月から更新停止。PNG を使う【規】 | [1] |
| 測地系 | 日本の範囲は JGD2024。PLATEAU は JGD2011。高さの基準改定の前後を混ぜると段差が出るので、重ねる前に平らな1点で差を測る | [4][27][21] |
| まとめ取り | 「1枚あたり平均1回以上は実際に使う」のがキャッシュの目安。使う範囲だけ取る【規】 | [12] |
| 止められる条件 | 運用を妨げる負荷をかける通信は予告なく遮断されうる。枚数や速さの数字は公表を見つけられず(未確認)【規】 | [5] |
| 取り方の目安 | 同時2〜4本、失敗時は待って再試行、手元に保存して二度取らない、生のタイルは配らない【経】 | — |
| 取った日の記録 | 取得日時、z/x/y の範囲、応答の `Last-Modified`(置き場の引っ越し日のことがあるので `x-amz-meta-mtime` も)【実】 | 6章 |

### 1-2 国のその他のデータ

| データ | 中身・形式 | 条件 | 注意 | 根拠 |
|---|---|---|---|---|
| 基盤地図情報 | 道路縁・建物・標高(1 m/5 m/10 m)。GML。利用者登録と無償 | **基本測量成果**。複製・使用の申請が要る場合あり【規】 | 2025-07-31 以降の提供分は標高改定を反映、JGD2024 | [21] |
| PLATEAU | 3D都市モデル。CityGML が基本、都市により FBX・OBJ、配信は 3D Tiles・MVT | PDL1.0。CC BY 4.0、ODC BY、ODbL でも使える。手続き不要・商用可【規】 | 下の 1-3 | [23][24] |
| 国土数値情報 | 行政界、河川、土地利用、駅など | **データごとに違う**。CC BY 4.0 系、商用可、非商用がある【規】 | 「非商用」はソフトへの同梱販売が不可。各データの「使用許諾条件」欄を写して残す | [28] |
| 国土地理院の点群データ(刊行) | 航空レーザの点群 | 有償の頒布。条件は未確認 | 買う前に使用承認の要否を窓口へ | [13] |

### 1-3 PLATEAU の中身(配信カタログを 2027-01-01 に集計)

| 項目 | 値 | 根拠 |
|---|---|---|
| 公開の数 | 公式ページは 306 地点(2026-05-11 更新)。カタログの集計では 315 市区町村【実】。2027年度までに約500都市が目標 | [25][27][24] |
| LOD0 | 外形の線(屋根の縁か足元) | [26] |
| LOD1 | 箱。高さは建物の中央値なので、塔屋や勾配屋根では実物の最高点と合わない | [26] |
| LOD2 | 屋根の形。写真テクスチャ付きは 255 市区町村【実】 | [26][27] |
| LOD3 | 窓・扉(1 m以上の開口)。建物は 18 市区町村、道路は 40、橋は 15、街路設備は 40、植栽は 22【実】 | [26][27] |
| LOD4 | 屋内。建物は東京都台東区と横浜市、地下街は 7 市区町村【実】 | [26][27] |
| 精度 | 地図情報レベル2500。水平 1.75 m以内、高さ 0.66 m以内(標準偏差)【規】 | [24][26] |
| テクスチャ | 航空写真が元。壁はぼけて斜めの影が入る。**近くで見る壁は作り直す**。写った看板・広告は消す【経】 | 3-2 |
| 更新 | おおむね1〜5年。建物の建て替えは年度を見る | [24] |
| API(一覧) | `https://api.plateauview.mlit.go.jp/datacatalog/plateau-datasets`(JSON、7,920件) | [27] |
| API(範囲) | `https://api.plateauview.mlit.go.jp/datacatalog/citygml/m:<メッシュ番号>`。種別ごとの GML の URL、最大 LOD、地物数が返る | [27] |
| 著作権者 | 各地方公共団体。出典に市区町村名とデータの年度も書くと後で追える | [23] |

### 1-4 都道府県の点群

| 提供元 | 中身 | 条件 | 根拠 |
|---|---|---|---|
| 静岡県 VIRTUAL SHIZUOKA | LAS。平面直角8系、JGD2011。北部は 4点/m²以上、1ファイル平均約300 MB【実】 | CC BY 4.0 と ODbL のどちらか。**CC BY 4.0 を選ぶ**。北部の赤色立体地図は別権利(アジア航測) | [29] |
| 東京都(区部・多摩・島しょ) | LAS、格子、地形表現図。16点/m²以上、区部は 9系【実】 | 都の発表は商用を含む二次利用可。多摩は CC BY 4.0、区部は「利用規約による」。頁で確認 | [30] |
| 兵庫県 | 全県 1 m の DEM・DSM(2010〜2018年度)、山間部は 50 cm【実】 | 県の規約(CC 4.0 に準拠) | [31] |
| 長崎県 オープンナガサキ | 全県の点群 | 条件は未確認 | [32] |
| 岐阜県 | 県域統合型GISぎふで 2025年9月に公開 | 条件は未確認 | [33] |
| 和歌山県 | 県域の約65%の点群 | 条件は未確認 | [34] |
| 広島県 | 森林の航空レーザは PDL1.0。DoboX の点群は未確認。中国地方整備局との共有基盤は専用規約 | 左のとおり | [35] |

県や市の測量は「公共測量」で、複製・使用の承認先は国ではなくその県や市(測量法43条・44条)[36]。オープンデータの頁に承認の扱いが書いてあるかを見る。
G空間情報センターの各データの頁は、確認日には運営者のお知らせへ転送され、本文を直接は読めなかった。使う日に「ライセンス」欄を写して残す。

### 1-5 世界のデータ

| データ | 格子・中身 | 条件と書き方 | 根拠 |
|---|---|---|---|
| SRTM(SRTMGL1 v3) | 約30 m | 制限なし。引用のお願いだけ。DOI 10.5067/MEASURES/SRTM/SRTMGL1.003 | [42] |
| Copernicus DEM GLO-30 | 約30 m。表面(樹木・建物を含む) | 無償・商用可。加工時は「produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved」 | [43] |
| AW3D30(JAXA) | 約30 m。表面 | 商用も無償。登録が要る。表示の正確な文は未確認 | [44] |
| USGS 3DEP(米国) | 1 m、1/3秒、点群。アラスカは 5 m | パブリックドメイン。制限なし | [45] |
| OpenStreetMap | 道路、建物の外形、階数 | ODbL。1-6 | [37]〜[40] |
| Overture Maps | 建物・道路・基盤・行政界は ODbL、場所は CDLA Permissive 2.0 と Apache 2.0、住所は元ごと | 場所だけは OSM を含まない。ほかは OSM と同じ扱い | [41] |
| オランダ 3DBAG | 全国 LoD1.2 / 1.3 / 2.2 | CC BY 4.0。「© 3DBAG by tudelft3d and 3DGI」とライセンスへのリンク、変更の有無 | [46] |
| ヘルシンキ | LoD1・LoD2(テクスチャあり)、メッシュ | CC BY 4.0 | [47] |
| ベルリン | 全市 LoD2(約55万棟) | dl-de/zero 2.0 とされる。**二次資料だけ**。公式の頁で確認 | [48] |
| ニューヨーク | CityGML・Multipatch・DGN。2014年の調査 | NYC Open Data の規約。商用の文言は未確認 | [49] |
| スイス swissBUILDINGS3D | 全国 | 自由利用、出典が必須 | [50] |
| Mapillary(路上写真) | 参考写真 | CC BY-SA。テクスチャに焼くと、その絵に継承がかかる。見て参考にするだけにする | [57] |

### 1-6 OpenStreetMap をゲームに使うとき(ODbL)

| 物 | 扱い | 根拠 |
|---|---|---|
| レンダリングした絵、動画、印刷物 | Produced Work。好きな条件で配れる。表示は必要【規】 | [38][39] |
| 建物の外形を一定の高さで押し出した3D | メーリングリストでは「派生データベースに当たらない」との意見。公式の判断ではない(ライセンス作業部会へ確認) | [40] |
| OSM に自分の測量値や高さを足して作った表・GeoJSON | 派生データベース。求められたら ODbL で渡せる形にしておく【規】 | [39] |
| OSM の道路と、別の元の建物を**種類ごとに分けて**使う | 建物の側に継承はかからない。**同じ種類の中で混ぜない**【規】 | [38] |
| 少量 | 100 地物未満、または住民1,000人までの範囲は「実質的でない」とする目安(法的拘束力は無い) | [38] |
| ゲームの表示場所 | 起動画面、ゲーム画面、クレジット、メニューのどれか。操作しなくても届く形。文は「© OpenStreetMap contributors」+ ODbL とわかるリンク【規】 | [37] |
| 実務の逃げ方 | 日本なら道路は地理院、建物は PLATEAU で作れる。OSM は別の層に分け、変換スクリプトと中間ファイルを保存しておく【経】 | — |

### 1-7 民間の地図と3D:形を取ってよいか

| 提供元 | なぞる・抽出 | 保存・同梱 | 使える形 | 根拠 |
|---|---|---|---|---|
| Google Maps / Earth / Street View | 不可。衛星や路上写真から道路・建物の外形をなぞる、斜め写真から3D建物、標高APIから地形、の各例が禁止に挙がる【規】 | まとめ取り・保存は不可 | 自分の目で見て雰囲気を知る所まで。寸法は公的データから取る | [51][53] |
| Google Photorealistic 3D Tiles | 不可。抽出・物体の検出・測って記録も不可【規】 | オフライン不可 | Unity / Unreal で**流しながら表示**は可。ロゴと各タイルの著作権表示を画面に出す | [52] |
| Apple マップ / Look Around | 派生物の作成を禁じる条項がある(中国語版で確認。英語・日本語版は未確認)。使わない | 同左 | 参考に見るだけ | [54] |
| Mapbox(衛星写真) | 商用のなぞり・抽出は不可。OSM の編集と非商用だけ可【規】 | 30日以内の一時保存だけ | 別契約(Commercial Satellite、Atlas) | [55] |
| Cesium ion(World Terrain、OSM Buildings) | ダウンロード・書き出し不可【規】 | オフラインは別契約 | 流しながら表示と帰属表示。自分で上げたデータは書き出せる | [56] |
| ゼンリン | 事前の申請が必要【規】 | 同左 | ゲーム・映像は事業所へ個別相談 | [58] |

## 2. 測量法:国土地理院のデータを加工して配るとき

### 2-1 言葉

| 言葉 | 意味 | 例(公式) | 根拠 |
|---|---|---|---|
| 複製(29条) | 基本測量の成果を、測量に使う・刊行する・ネットで不特定多数に提供するために写す。国土地理院の長の承認【規】 | コピー、スキャンして背景に敷く。一部を間引く | [15][18] |
| 使用(30条) | 基本測量の成果を使って、基本測量以外の測量をする。承認【規】 | なぞり、投影の変換、座標付け、**標高データからの陰影・立体表現・立体模型** | [15][16][18] |
| 基本測量成果 | 国土地理院が定めた成果の名前で決まる。**同じ標高でも、配り方で変わる** | 電子地形図、基盤地図情報、標準地図タイル | [1][18] |
| 43条・44条 | 県や市などの公共測量の成果の複製・使用。承認先はその県や市【規】 | 都市計画図、県の点群 | [36] |
| 2026-12-03 施行の改正 | 知事への通知と公示の廃止、公共測量の手続の変更。国土地理院の改正概要に 29条・30条は挙がっていない | — | [20] |

### 2-2 公式の説明の要旨(宿題への答えの根拠)

| # | 要旨 | 読み取れること | 根拠 |
|---|---|---|---|
| a | 地理院タイルは3区分。区分2は出典を書けば**申請なく使える**。標高タイル、写真、陰影起伏図、傾斜量図は区分2に並ぶ | 標高タイルと写真は申請なし。ゲーム・商用を除く文は無い | [1](2026-12-01 更新版) |
| b | 立体地図の公式FAQ:地理院地図から落とした **STL(形だけ)で模型を作って売る**のは「出所の明示のみで」可 | 標高タイル由来の立体を**商品として売る**場合の直接の回答 | [6] |
| c | 同じFAQ:**VRML(地図の絵が付く)**の模型を売るのは、基本測量成果の地図を使うなら使用申請が必要な場合がある | 形ではなく、**貼った標準地図の絵**が引き金になる | [6] |
| d | ベクトルタイル提供実験:「基本測量成果ではありません」と明記。コンテンツ利用規約に従って使える | rdcl・bvmap・optimal_bvmap は区分2と同じに扱える | [8a](本文を確認)、[8]〜[11] |
| e | 地理院地図Vector の見本の説明:出典を明示すれば自分のサイトやアプリでも使える | d の裏付け | [10] |
| f | 事例集:標高データから鳥瞰図・段彩図・3Dプリンタの模型を作るのは「使用」の申請対象。Q&A:電子地形図25000 と 10 m の数値標高モデルの段彩を重ねる立体地図も申請対象 | a・b と逆に見えるが、こちらは**基本測量成果(基盤地図情報など)を使う場合**の説明(この読み方は筆者の整理。窓口で確認) | [16][17] |
| g | 手続ナビ:**基本測量成果以外の地理院の成果は申請不要**(各規約に従う)。基本測量成果でも、地図として使わない物、不特定多数に出さない物、テレビ番組・書籍への挿入などは出典だけ | d と合わせて rdcl も申請なし。基本測量成果でも、すぐ申請とは限らない | [7][18] |
| h | 一般の人の使い方は「基本的に出典明示だけで使えます」。申請が要る例は、地図帳の出版、行政の管内図・ハザードマップなど | ゲームの背景は申請の例に挙がっていない。ただし「ゲーム」と書いた公式の文は見つからない(未確認) | [7] |
| i | テレビ番組・動画配信での利用は申請不要。出典は要る | 動画は基本測量成果の地図でも出典でよい | [7][19] |
| j | タイルをアプリで**その場で読み込んで表示**するなら、区分1でも出典だけ。一覧ページへのリンクを付ける | ゲーム内の実地図は、焼き込まず読み込み式にすると手続きが要らない | [1] |

### 2-3 判定の順番(上から見て、当てはまった所で止まる)

| 順 | 問い | はい のとき |
|---|---|---|
| 1 | 使うのは標高タイル、写真、陰影・傾斜、白地図、実験・試験のベクトルタイルだけか | **申請なし**。出典+加工の表示 |
| 2 | 区分1のタイルを、実行中に地理院のサーバーから読むだけか | 申請なし。出典+一覧ページへのリンク |
| 3 | 成果品は地図として使わない物か(図柄、絵地図、誇張や縦横比の変更がある絵)。**標高から作った立体はこの公式例に入っていない**ので 6 へ | 申請なし。出典 |
| 4 | 配らないか(社内、試作、私的) | 申請なし。出典 |
| 5 | テレビ番組・動画配信か、書籍・パンフレットへの挿入か | 申請なし。出典 |
| 6 | 基盤地図情報や標準地図の絵を、配るゲームに焼き込むか | **先に窓口へ**。または 1 のデータに替える(こちらを標準にする) |
| 7 | 県・市の点群や都市計画図か | 配布ページの条件。書いてなければ県・市へ(43条・44条) |

### 2-4 出典の書き方(そのまま使える)

| 場面 | 文 | 根拠 |
|---|---|---|
| 標高だけ | `地理院タイル(標高タイル(基盤地図情報数値標高モデル))を加工して作成` | [14] |
| 標高+道路+写真 | `国土地理院の地理院タイル(標高タイル、全国最新写真)及び国土地理院ベクトルタイル提供実験(道路中心線)を加工して作成 https://maps.gsi.go.jp/development/ichiran.html` | [1][10] |
| 最適化ベクトルタイル | `国土地理院最適化ベクトルタイルを加工して作成` | [11] |
| PLATEAU | `3D都市モデル(Project PLATEAU)○○区(2025年度)(国土交通省・○○区)(https://www.mlit.go.jp/plateau/)を加工して作成` | [23] |
| 国土数値情報 | `「国土数値情報(○○データ)」(国土交通省)(当該ページのURL)を加工して作成` | [28] |
| 置き場所 | タイトルのクレジット画面、配布ページの説明、同梱の `CREDITS.txt` の3か所。画面に実地図を出す間は画面上にも【経】(表示中は見えるように、は公式[17]) | [17] |
| 禁止 | 加工した物を、国が作ったように見せる。「国土地理院監修」「PLATEAU公認」も書かない【規】 | [14][23] |

### 2-5 申請が要ると言われたら

| 項目 | 内容 | 根拠 |
|---|---|---|
| 出し方 | 測量成果ワンストップサービス(ネット)か郵送。手数料は原則なし | [17] |
| 日数 | 標準 7〜14日(休日・郵送を除く)。**公開日の1か月前**には出す【経】 | [17] |
| 承認後 | 承認番号と指定の文を成果品に必ず書く。「測量法に基づく国土地理院長承認(使用)R○JHs○○」の形 | [17] |

### 2-6 まだ残る点と、聞き方

| 残る点 | 確かめ先 |
|---|---|
| 「ゲーム」と名指しした公式の回答が無い。rdcl を名指しした「申請不要」の文が無い(d と g を合わせた読み) | 基本測量成果**以外**の窓口 https://geoinfo2.gsi.go.jp/contact/Inquiry2.aspx?pcode=1005&bcode=100503&mcode=10050305 |
| 標準地図や基盤地図情報も使いたい | 複製・使用の窓口 https://geoinfo2.gsi.go.jp/contact/Inquiry2.aspx?pcode=1005&bcode=100503&mcode=10050304 |
| 自分で判定をやり直す | 手続ナビ https://service.gsi.go.jp/onestop/navi/index/ |

問い合わせ文の型(窓口は「タイルの種類を書くこと」を求めている[1]):
> 地理院タイル(dem1a_png、dem5a_png、dem_png、seamlessphoto)と、ベクトルタイル提供実験(experimental_rdcl)を取得し、加工して3Dモデル(地形・道路)を作り、ダウンロード販売するゲームと紹介動画に入れます。元のタイルは同梱せず、地図としての利用はしません。出典と「加工して作成」を表示します。測量法29条・30条の申請は不要と理解してよいでしょうか。

回答は日付・担当の返信ごと保存し、6章の表から参照する。

## 3. 実在の場所を作るときの権利

### 3-1 日本

| 対象 | 扱い | 作るときの基準 | 根拠 |
|---|---|---|---|
| 建物の外観 | 46条:建築の著作物は方法を問わず利用できる。できないのは「建築で複製」など【規】。ふつうの建物は著作物に当たらないとした裁判例がある | 外観の再現はする。ゲーム内の絵は建築の複製ではない | [59][61] |
| 屋外の彫刻・壁画(原作品が常設) | 46条で可。ただし彫刻の増製、屋外常設用の複製、**専ら販売目的の美術の複製**は不可【規】 | 風景の一部に置くのは可。単体の模型・素材として売らない。太陽の塔のような美術寄りの塔は問い合わせる | [59] |
| 看板の写真・文章、ポスター、広告 | 46条の外(写真や言葉の著作物、複製物)【規】 | **全部、架空の物に差し替える** | [61] |
| 駅の構内、地下街、中庭の作品 | 「屋外の場所」に当たるか議論がある | 省くか、別の作品に替える | [61] |
| 写り込み(30条の2) | 2020-10-01 施行の改正で、CG化・配信・画面保存も対象になりうる。軽微、正当な範囲、利益を不当に害さないこと【規】 | 寄って大きく見える物、変形した物は当てはまるか議論あり。自由に歩けるゲームでは頼らない | [60][61] |
| 店名・ロゴ・商標 | 背景の再現は、ふつう出所を示す働きをしないので侵害になりにくい、という政府の整理(裁判所の判断ではない) | ロゴは出さない。題名・アイコン・宣伝画像・アイテム名には絶対に使わない | [61] |
| 建物・製品の意匠 | 物の意匠権は仮想の物に及びにくい、という整理。建築物の意匠は2020-04-01 以降の出願から。仮想の形を守る改正を審議中(2026-10-20 の小委員会。成立は確認できず) | 新しい有名建築は J-PlatPat で意匠も引く | [61][63] |
| 商品の形のまね | 不正競争防止法2条1項3号が2024-04-01 からネット上の提供にも及ぶ。発売から3年まで【規】 | 発売3年以内の家具・靴・車などを忠実に写した素材を売らない | [62] |
| 実在の車 | 「物のパブリシティ権」は最高裁が否定(2004-02-13)。車名・エンブレムは商標、形は意匠と上の3号が残る | 売る作品は架空の車名・形か、メーカーの許諾。米国では軍用車の登場を認めた地裁判決(2020)があるが、日本の基準ではない | [68][69] |
| ナンバープレート | 実在の番号は使わない。「お・し・へ・ん」は実物に使われない(報道による) | この4字を使うと架空とわかる。図柄入りの絵柄は権利の扱いが未確認なので描かない | [72] |
| 人の顔・名前 | 人の顧客吸引力を専ら使うのは侵害(最高裁 2012-02-02)。鑑賞の対象、商品への付加、広告の3つが典型【規】 | 実在の人に似せない。スキャンや写真の人は同意書 | [70] |
| 路上写真の顔・表札・番号 | 国の指針は、ぼかしに加えて申し出への対応の用意も求める(拘束力なし) | テクスチャに入れる前に消す | [71] |
| 絵画・キャラクター・音・映像 | 作者の死後70年まで保護【規】 | 街頭の画面・音楽は自作か CC0 | [59] |
| 敷地内での撮影・計測 | 著作権と別に、敷地の管理者の決まりがかかる。平等院は境内の写真の営利利用を巡り訴えた(結末は未確認)。東本願寺は許可のない収益目的の撮影と無許可ドローンを制限 | 公道からの観察と公開データで作る。敷地内の写真は素材にしない。寺社は作る前に一報 | [66][67] |

### 3-2 名前や画像の使い方を公式に案内している施設

| 施設 | 案内の中身 | 作るときの基準 | 根拠 |
|---|---|---|---|
| 東京タワー | 名称、ロゴ、外観(形・色・**照明**、写真・図案を含む)、キャラクターを、商品・サービス(NFT含む)・広告・媒体で使うには承諾が要るとする。塔の破壊や上下反転は禁止。形も商標登録されている | 主役・宣伝に使うなら申請。遠景の一部でも、売るなら問い合わせるのが安全 | [64] |
| 東京スカイツリー | 名称、ロゴ、シルエット、形、完成予想CGは許諾が要るとする。窓口はライセンス事務局だけ | 同上。題名やアイコンに形を使わない | [65] |
| エッフェル塔 | 昼の姿は自由。**夜の照明(金色、きらめき、灯台、催しの照明)は著作物**で、仕事での利用は事前の許可が要り、料金がかかることがある【規】 | 昼で作る。夜なら照明を独自の物に変えるか、運営会社 SETE へ | [74] |
| シドニー・オペラハウス | 画像・似姿・名前をブランドとし許可制。立体の形も商標 | 主役にするなら申請 | [76] |
| エンパイア・ステート・ビル | 名前と画像の許諾の仕組みがある | 同上 | [77] |
| ハリウッド・サイン | 商工会議所が商用の料金を主張。範囲には争いがある | 架空の文字に替える | [77] |
| イタリアの文化財 | 著作権が切れていても、営利の複製は許可と料金(文化財法典108条、省令161/2023 と 108/2024)【規】 | 名所をそのまま主役にしない。無名の街並みにするか専門家へ | [73][75] |

施設の「承諾が必要」という案内は施設側の主張を含み、法の上で必ず要るとは限らない。申し立てを受ける手間も込みで判断する【経】。

### 3-3 国ごとのパノラマの自由(商用で使う前提。Wikimedia Commons の整理)

| 国・地域 | 建物 | 屋外の彫刻など | 壁画など平面 | 注意 |
|---|---|---|---|---|
| ドイツ、スペイン、オーストリア、ベルギー、ポルトガル、オランダ | 可 | 可 | 可(オランダは写真・地図など除く) | ドイツは「絵・写真・映画で」と書き方が限られ、3Dは別に確認 |
| スイス | 可 | 可 | 可 | **立体での写しは不可**と明記。3Dモデルは専門家へ |
| 英国、カナダ、豪州、香港、シンガポール、インド | 可 | 可 | 不可が多い | 壁画とポスターを替える |
| 米国 | 可(1990-12-01 以降の建物も絵・写真は自由。橋や道路は保護の外) | **不可** | 不可 | 条文は「絵の表現」。3Dモデルを名指しした判断は見つからず(未確認) |
| 中国 | 可 | 可 | 不可に近い | 作者名と題名の表示が条件 |
| 台湾、デンマーク、フィンランド、ノルウェー、ロシア | 可 | 不可(北欧は主題の商用が不可) | 不可 | 人魚姫の像は避ける |
| 日本 | 可 | 可(専ら販売目的の複製は不可) | 同左 | 3-1 |
| フランス | **不可**(個人の非商用だけ) | 不可 | 不可 | 広場全体の一部なら可とした判例あり |
| イタリア | 不可 | 不可 | 不可 | 文化財の別の制限が重なる |
| 韓国、ギリシャ、アイスランド、ベトナム、インドネシア、UAE | 不可または非商用だけ | 不可 | 不可 | 近年の建物は架空に替える |
| スウェーデン | 不確か | 不確か | 不確か | 2016年の最高裁判断がネット公開の範囲を狭めた |
| どの国でも | 作者の死後70年(多くの国)を過ぎた建物は著作権の外 | 同左 | 同左 | 古い街並みを選ぶと楽 |

根拠はすべて [73]。配る先の国の法律がかかるので、世界で売るなら一番きびしい国に合わせる【経】。

## 4. 素材とフォント

### 4-1 ライセンスの違い

| 種類 | 商用 | 表示 | 変えた物の条件 | ゲーム・動画での判断 |
|---|---|---|---|---|
| CC0 | 可 | 不要 | なし | **第一候補**。Poly Haven、ambientCG が CC0。作者だと名乗らない [81] |
| PDL1.0 | 可 | 出典+加工の表示 | なし | CC BY 4.0 と互換。シンボルマーク、第三者の権利は対象外 [22] |
| CC BY 4.0 | 可 | 題名、作者、出典URL、ライセンスURL、変更の有無 | なし | 可。技術的な複製防止で受け手の権利を縛るのは不可。配信ストアの保護が当たるかは未決着 [80] |
| CC BY-SA 4.0 | 可 | 同上 | **変えた物は同じ条件で公開** | 動画に BY-SA の曲を合わせると動画に及ぶ、というのが CC の例。ゲームのどこまで及ぶかは専門家へ。**使わない**を標準に [80] |
| CC BY-NC | 不可 | 同上 | なし | 広告収入や有料版があると使えない。試作にも入れない(差し替え忘れが出る)[80] |
| CC BY-ND | 可 | 同上 | 変えた物を配れない | 切り抜き・色変えができず不向き |
| Fab Standard License | 可 | 未確認 | 素材単体の再配布は不可 | ゲームに入れて配るのは可、公開リポジトリに元ファイルを置かない [81] |
| Editorial only | 不可 | — | — | 車・名所の既製モデルに多い。買う前に見る【経】 |

CC の許諾は作者の著作権だけを扱う。写真に写った商標・顔・建物の権利は残る。公的データのテクスチャも同じ。

### 4-2 表示の例

```
路面の質感: "素材名" by Poly Haven (CC0)  ※表示は任意
石の壁:    "素材名" by 作者名, https://…, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ (色と大きさを変更)
道路データ: © OpenStreetMap contributors, ODbL https://www.openstreetmap.org/copyright
地形:      Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018
           provided under COPERNICUS by the European Union and ESA; all rights reserved
文字:      Noto Sans JP © 2014-2021 Adobe, SIL Open Font License 1.1 (licenses/OFL-NotoSansJP.txt)
```

### 4-3 フォント

| 場面 | 決まり | 根拠 |
|---|---|---|
| OFL のフォントを看板の**画像**に使う | 制限なし。表示も不要【規】 | [78] |
| OFL のフォントファイルをゲームに**同梱** | 可、販売も可。著作権表示と OFL 全文を入れる。単体で売るのは不可【規】 | [78] |
| 必要な字だけ抜く、形式を変える | 「改変版」に当たる。予約名(Reserved Font Name)は使えない。Noto Sans JP の予約名は「Source」(2027-01-01 の配布物)【規】 | [78] |
| 市販フォント(モリサワなど) | 画像にするのは可、**組み込みは別契約**。例:TBゲームパック50 は年 330,000円(税込)、50書体【規】 | [79] |
| フリーフォント | 「商用可」でも組み込み・再配布が不可の物がある。配布元の頁を保存【経】 | — |
| 実在の看板の書体・配色 | 書体だけ似せるのは避け、字形・色・配置のうち2つ以上を変える【経】 | — |

Google Fonts の日本語 OFL(各配布元の OFL.txt を確認):Noto Sans JP、Noto Serif JP、M PLUS 1p、Zen Kaku Gothic New、Shippori Mincho、DotGothic16、Dela Gothic One、BIZ UDPGothic。

## 5. 実在の場所をもとに架空の名前へ置き換える

| 順 | すること | 基準 |
|---|---|---|
| 1 | 場所の**形**(道の線形、勾配、幅、建物の量)だけを公的データから取る | 名前・注記の層は読み込まない |
| 2 | 画面に文字が出る所を一覧にする | 看板、袖看板、暖簾、自販機、車体、バス停、標識の地名、番地、電話、URL、ゴミ箱の市章、マンホール、旗、ポスター、窓の切り文字 |
| 3 | 1つの実物に1つの架空を割り当てる対応表を作る | 対応表は社内だけ。配布物に実名を残さない(オブジェクト名、ファイル名、メタデータ、画像の埋め込み情報も) |
| 4 | 名前を作る | 業種+架空の地名か名字の組み合わせ。実在の有名店の言い換え(1字違い、もじり)はしない |
| 5 | 同じ読み・似た読みを調べる | 下の表。1件でも同じ業種・同じ地域に当たれば作り直す |
| 6 | 見た目も離す | 色、形、書体、並びの4つのうち3つ以上を元と変える【経】 |
| 7 | 目立つ建物は変える | 階数、正面の割り付け、頂部の形、色。象徴の塔は別の形を設計する |
| 8 | 公的な印は使わない | 市章、県章、警察・消防、国章、鉄道会社の印。標識は記号だけにし地名を架空に |
| 9 | 連絡先 | URL は予約済みの `example.com` / `.example`(RFC 2606。今回は原文未確認)。電話番号は桁を欠けさせる(架空用の番号帯は日本では未確認) |
| 10 | 作品説明 | 「実在の人物・団体・店舗とは関係ありません。地形は○○のデータを加工」。実在地名で宣伝しない |

| 調べ先 | やり方 | 見る所 | 根拠 |
|---|---|---|---|
| J-PlatPat 商標 https://www.j-platpat.inpit.go.jp/ | 「称呼(類似検索)」にカタカナの読み。「商品・役務名検索」で「ゲーム」「飲食店」などを引き、出た類似群コードで絞る | 同じ読み、似た読み、図形。ヒット=類似と決まるわけではない。作品名は必ず引く | [82] |
| J-PlatPat 意匠 | 建物・車・家具の新しい物 | 権利が生きているか | [63] |
| 法人番号公表サイト https://www.houjin-bangou.nta.go.jp/ | 標準はあいまい検索。完全一致は「入力した文字そのままで検索」。多い時は Web-API(前方一致・部分一致・あいまい) | 同名の会社と所在地。**個人商店の屋号は出ない**ので次も見る | [83] |
| 一般の検索と地図検索 | 「名前+業種」「名前+舞台の地域」 | 実在の店、事件、俗語 | 【経】 |
| 外国語と記録 | 売る国の言葉で意味を見る。作品名は EUIPO・USPTO も引く。検索した日、語、件数、判断を1行で残す | 悪い意味、既存のゲーム | 【経】 |

## 6. 残す記録と、公開前の確認

### 6-1 出典表のひな型(`SOURCES.csv`。ビルドの時に自動で書き出す)

| 列 | 書くこと |
|---|---|
| id、使った所 | 連番(CREDITS と照合する鍵)。地形 / 道路 / 建物 / 質感 / 文字 / 音 |
| 名前、提供者、URL | データ名と版・年度、作者や機関、取得先と条件の頁 |
| 取得日、更新日、範囲、sha256 | 日時(UTC)、Last-Modified、z/x/y やメッシュ番号、取った物の指紋 |
| 条件 | CC0 / PDL1.0 / CC BY 4.0 … と版。**条件の頁の写し**を `licenses/` に保存 |
| 区分 | 測量法の 1 / 2 / 3 / 実験 / 公共測量 / 対象外 |
| 加工、表示する文 | 間引き、平滑化、写真の消し込みなど。文は 2-4、4-2 から |
| 許諾 | 不要の根拠、または番号・期限・返信の保存先 |
| 元が残るか | 配布物に元のデータが残るか。残るなら再配布の可否 |

```csv
id,使った所,名前,提供者,URL,取得日,更新日,範囲,sha256,条件,区分,加工,表示する文,許諾,元が残るか
T01,地形,標高タイル dem5a_png,国土地理院,https://maps.gsi.go.jp/development/ichiran.html,2027-01-01,(Last-Modified),15/x0-x1/y0-y1,…,国土地理院コンテンツ利用規約(PDL1.0),2,平滑化と格子の作り直し,地理院タイル(標高タイル)を加工して作成,不要(一覧の区分2),いいえ
B01,建物,3D都市モデル ○○区 2025年度,国土交通省・○○区,https://www.mlit.go.jp/plateau/,2027-01-01,…,メッシュ 53393680,…,PDL1.0,公共測量(手続き不要:公式FAQ),看板の消し込みと壁の作り直し,3D都市モデル(Project PLATEAU)を加工して作成,不要,いいえ
```

### 6-2 公開前の確認表(全部「はい」で公開)

| # | 確認 | 見方 |
|---|---|---|
| 1 | 全素材が SOURCES.csv にあるか | 配布物のファイル数と表を機械で照合。表に無い物があればビルドを止める |
| 2 | NC・ND・Editorial・条件不明が0件か | 条件の列で絞る |
| 3 | BY-SA・ODbL があるなら、分けた層と渡せる中間ファイルがあるか | 1-6 |
| 4 | 測量法の区分1と公共測量の行に、申請の番号か不要の根拠があるか | 2-3 |
| 5 | 出典がゲームの画面・配布ページ・同梱文書の3か所にあるか | 実機で文字が読めるか(切れていないか) |
| 6 | 「加工して作成」が入り、国や施設の公認に見えないか | 2-4 |
| 7 | 実在の店名・ロゴ・広告・番号・顔・表札が無いか | 全テクスチャの一覧画像を目で見る。文字の入った画像は全部拡大。歩ける範囲の最短距離から撮った画像でも見る |
| 8 | 名前・メタデータに実名や個人のパスが残っていないか | glTF / FBX / PNG を文字列検索 |
| 9 | 架空名を全部調べた記録があるか | 5章の記録 |
| 10 | 主役の建物・塔・夜の照明の許諾を確かめたか | 3-2 |
| 11 | 売る国のパノラマの自由に合うか | 3-3 |
| 12 | 題名・アイコン・宣伝画像に他人の商標や象徴的な建物が無いか | 本編より厳しく見る |
| 13 | フォントの組み込みの権利と全文の同梱 | 4-3 |
| 14 | 条件の頁の写しと問い合わせの返信を保存したか | `licenses/` |
| 15 | 公開リポジトリに生データや買った素材の元ファイルが無いか | 取得スクリプトだけを置く |
| 16 | 申し立てが来た時の差し替え手順と連絡先があるか | 看板・塔・車は差し替えやすい別ファイルにしておく |

## 7. 出典

国土地理院の www.gsi.go.jp と service.gsi.go.jp は、確認した環境から本文を開けなかった。[1]〜[7] は同院の配信ドメイン cyberjapandata.gsi.go.jp にある同じ頁の本文を直接読んだ。

1. (直)地理院タイル一覧(2026-12-01 更新)https://cyberjapandata.gsi.go.jp/development/ichiran.html / 公開頁 https://maps.gsi.go.jp/development/ichiran.html
2. (直)標高タイルの作成方法と標高値 https://cyberjapandata.gsi.go.jp/development/hyokochi.html
3. (直)標高タイルの詳細仕様 https://cyberjapandata.gsi.go.jp/development/demtile.html
4. (直)地理院タイルについて https://cyberjapandata.gsi.go.jp/development/siyou.html
5. (直)地理院地図 利用規約 https://cyberjapandata.gsi.go.jp/help/termsofuse.html
6. (直)立体地図 FAQ(2025-03-07 更新)https://cyberjapandata.gsi.go.jp/3d/qa/qa.html
7. (直)地図の利用手続きを確認する(2025-03-07 更新)https://cyberjapandata.gsi.go.jp/help/intro/general/tetuduki.html
8. (直)experimental_rdcl https://github.com/gsi-cyberjapan/experimental_rdcl
8a. (直)国土地理院ベクトルタイル提供実験の位置づけ https://cyberjapandata.gsi.go.jp/development/vt_expt.html
9. (直)国土地理院ベクトルタイル提供実験 https://github.com/gsi-cyberjapan/vector-tile-experiment
10. (直)地理院地図Vector提供実験 https://github.com/gsi-cyberjapan/gsimaps-vector-experiment / 見本の説明 https://github.com/gsi-cyberjapan/gsivectortile-mapbox-gl-js
11. (直・要約で確認)最適化ベクトルタイル https://github.com/gsi-cyberjapan/optimal_bvmap
12. (直)地理院タイル目録の仕様 https://github.com/gsi-cyberjapan/mokuroku-spec
13. (直)点群タイル試験公開 https://github.com/gsi-cyberjapan/3dpc-3dtiles / (抜)高精度標高データ https://www.gsi.go.jp/gazochosa/gazochosa41022.html
14. (抜)国土地理院コンテンツ利用規約 https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html / 標高タイルの出典の例文 https://www.gsi.go.jp/REPORT/TECHNICAL/riyoukiyaku_gijutsushiryou.html
15. (抜)測量法 第29・30条 https://www.gsi.go.jp/LAW/2930-2930.html
16. (抜)測量成果の複製及び使用の事例集 https://www.gsi.go.jp/LAW/2930-sample.html
17. (抜)承認申請Q&A https://www.gsi.go.jp/LAW/2930-qa.html / 出典の記載 https://www.gsi.go.jp/LAW/2930-meizi.html / 流れ https://www.gsi.go.jp/LAW/2930-flow.html
18. (抜)地図の利用手続ナビ https://service.gsi.go.jp/onestop/navi/nav1/ 、nav5-1、nav5-2、nav5-3、nav5-6
19. (抜)地図の利用手続パンフレット https://www.gsi.go.jp/common/000223838.pdf
20. (抜)測量法の一部改正について https://www.gsi.go.jp/seisakuchousei/seisakuchousei41064.html
21. (抜)基盤地図情報ダウンロードサービス https://service.gsi.go.jp/kiban/ / FAQ https://www.gsi.go.jp/kiban/faq.html
22. (抜)公共データ利用規約 第1.0版 https://www.digital.go.jp/resources/open_data/public_data_license_v1.0
23. (直)PLATEAU サイトポリシー https://www.mlit.go.jp/plateau/site-policy/
24. (直)PLATEAU FAQ https://www.mlit.go.jp/plateau/faq/
25. (直)PLATEAU Open Data https://www.mlit.go.jp/plateau/open-data/
26. (直)PLATEAU TOPIC 1・3 https://www.mlit.go.jp/plateau/learning/tpc01-2/ 、https://www.mlit.go.jp/plateau/learning/tpc03-3/ / (抜)標準製品仕様書 https://www.mlit.go.jp/plateaudocument02/tocC/tocC_02/tocC_02_01/
27. (直・集計)PLATEAU 配信カタログ https://api.plateauview.mlit.go.jp/datacatalog/plateau-datasets
28. (抜)国土数値情報 利用規約 https://nlftp.mlit.go.jp/ksj/other/agreement.html / FAQ https://nlftp.mlit.go.jp/ksj/other/faq.html
29. (抜)VIRTUAL SHIZUOKA https://www.geospatial.jp/ckan/dataset/virtual-shizuoka-mw
30. (抜)東京都 点群 https://www.geospatial.jp/ckan/dataset/tokyopc-23ku-2024 / https://catalog.data.metro.tokyo.lg.jp/dataset/t000029d0000000020
31. (抜)兵庫県 https://web.pref.hyogo.lg.jp/kk26/hyogo-geo.html / https://www.geospatial.jp/ckan/dataset/2010-2018-hyogo-geo-dem
32. (抜)林野庁資料(長崎県の公開の記載)https://www.rinya.maff.go.jp/kyusyu/kaigi/kyogikai/attach/pdf/index-47.pdf
33. (抜)岐阜県 https://www.pref.gifu.lg.jp/uploaded/attachment/462180.pdf
34. (抜)和歌山県 https://www.pref.wakayama.lg.jp/prefg/012100/d00213012.html
35. (抜)広島県 森林管理基盤情報 https://www.pref.hiroshima.lg.jp/soshiki/86/lidar-resource-data.html / 点群共有基盤の規約 https://www.3dpcp.cgr.mlit.go.jp/manual/kiyaku.pdf
36. (抜)地理空間情報の二次利用促進に関するガイドライン(測量成果等編、2025年6月改正)https://www.gsi.go.jp/common/000270912.pdf
37. (抜)OSMF Attribution Guidelines https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
38. (抜)OSMF Produced Work / Horizontal Layers / Substantial https://osmfoundation.org/wiki/Licence/Community_Guidelines/Substantial_-_Guideline ほか同じ階層
39. (抜)OSMF Licence and Legal FAQ https://osmfoundation.org/wiki/Licence/Licence_and_Legal_FAQ
40. (抜・個人の意見)OSM legal-talk 2021-02 https://lists.openstreetmap.org/pipermail/legal-talk/2021-February/009055.html
41. (抜)Overture Attribution and Licensing https://docs.overturemaps.org/attribution/
42. (抜)SRTMGL1 v3 https://lpdaac.usgs.gov/products/srtmgl1v003/
43. (抜)Copernicus DEM https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
44. (抜)AW3D30 https://www.eorc.jaxa.jp/ALOS/en/dataset/aw3d30/aw3d30_e
45. (抜)USGS 3DEP https://www.usgs.gov/3d-elevation-program/about-3dep-products-services
46. (抜)3DBAG Copyright https://docs.3dbag.nl/en/copyright/
47. (抜)Helsinki 3D https://www.hel.fi/en/decision-making/information-on-helsinki/maps-and-geospatial-data/helsinki-3d
48. (抜・二次資料)https://3dcityplanner.com/en/articles/data-driven-urban-planning/examples-3d-city-models-eu-citygml/
49. (抜)NYC 3D Building Model の説明 https://github.com/CityOfNewYork/nyc-geo-metadata/blob/main/Metadata/Metadata_3DBuildingModel.md
50. (抜)swissBUILDINGS3D https://opendata.swiss/en/dataset/swissbuildings3d-3-0-beta
51. (抜)Google Maps Platform 規約 https://cloud.google.com/maps-platform/terms / EEA 版(禁止の例)https://cloud.google.com/terms/maps-platform/eea
52. (抜)Map Tiles API Policies https://developers.google.com/maps/documentation/tile/policies
53. (抜)Google 地図類の使い方の指針 https://about.google/brand-resource-center/products-and-services/geo-guidelines/
54. (抜)Apple Maps 規約(簡体字版)https://www.apple.com/legal/internet-services/maps/terms-szh.html
55. (抜)Mapbox https://www.mapbox.com/legal/product-terms / https://docs.mapbox.com/data/tilesets/guides/imagery/
56. (抜)Cesium ion 規約 https://cesium.com/legal/terms-of-service/ / 書き出し https://cesium.com/learn/ion/cesium-ion-archives-and-exports/
57. (抜)Mapillary https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data
58. (抜)ゼンリン 地図複製等利用 https://www.zenrin.co.jp/product/fukusei/index.html
59. (抜)著作権法46条 https://lawzilla.jp/law/345AC0000000048?n=ln46&mode=only / (直)Commons 日本 https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/Japan / 現行条文は e-Gov https://laws.e-gov.go.jp/ で確認
60. (抜)文化庁 令和2年改正の説明 https://www.bunka.go.jp/seisaku/chosakuken/hokaisei/r02_hokaisei/pdf/92359601_02.pdf / 著作権テキスト 令和8年度版 https://www.bunka.go.jp/seisaku/chosakuken/seidokaisetsu/pdf/94383901_01.pdf / 第55回分科会(CG化の議論)https://www.bunka.go.jp/seisaku/bunkashingikai/chosakuken/bunkakai/55/index.html
61. (抜)内閣府 メタバース上のコンテンツ等をめぐる論点の整理(2023年5月、課題1-3)https://www.kantei.go.jp/jp/singi/titeki2/metaverse/pdf/ronten_seiri.pdf
62. (抜)経済産業省 不正競争防止法等の改正 https://www.meti.go.jp/policy/economy/chizai/chiteki/pdf/r5kaisei06.pdf
63. (抜)特許庁 第23回意匠制度小委員会(2026-10-20)https://www.jpo.go.jp/resources/shingikai/sangyo-kouzou/shousai/isho_shoi/document/23-shiryou/03_shiryo-1.pdf / 新しい保護対象 https://www.jpo.go.jp/system/laws/rule/guideline/design/kaisei_hogo.html
64. (抜)東京タワー ライセンス https://www.tokyotower.co.jp/inquiry/license/
65. (抜)東京スカイツリー ライセンス https://www.tokyo-skytree.jp/business/property/contact/ / 東武鉄道の告知 https://www.tobu.co.jp/railway/important/info02.html
66. (抜・報道)平等院の訴え https://www.bengo4.com/c_18/n_9578/
67. (抜)東本願寺 撮影の決まり https://www.higashihonganji.or.jp/assets/pdf/worship/shooting.pdf
68. (抜)ギャロップレーサー事件の解説 https://chosakukenhou.jp/gallop-racer-jiken/
69. (抜)AM General 対 Activision(米国地裁 2020)https://www.aipla.org/detail/news/2020/04/08/activision-beats-humvee-trademark-claims-over-call-of-duty(その後の判例の動きは調べていない)
70. (抜)ピンク・レディー事件 判決 https://www.courts.go.jp/app/files/hanrei_jp/922/037922_hanrei.pdf
71. (抜)地理空間情報の活用における個人情報の取扱いに関するガイドライン https://www.cas.go.jp/jp/seisaku/sokuitiri/r050615/honbun01.pdf
72. (抜・報道)ナンバーに使われない字 https://trafficnews.jp/post/117147
73. (直)Commons の国別の整理 https://commons.wikimedia.org/wiki/Commons:Freedom_of_panorama / 各国は `Commons:Copyright_rules_by_territory/<国名>`
74. (抜)エッフェル塔 画像の利用 https://www.toureiffel.paris/en/business/use-image-of-eiffel-tower
75. (抜)省令 161/2023・108/2024 の論説 https://aedon.mulino.it/archivio/2024/2/calculli.htm
76. (抜)Sydney Opera House https://www.sydneyoperahouse.com/brand-requests
77. (抜)Empire State Building https://esbnyc.com/licensing-application / Hollywood Chamber https://hollywoodchamber.net/licensing-information/
78. (直)OFL 1.1 全文と Noto Sans JP の表示 https://github.com/google/fonts/blob/main/ofl/notosansjp/OFL.txt / (抜)OFL-FAQ https://openfontlicense.org/ofl-faq/
79. (抜)モリサワ アプリ・ゲーム組込み https://www.morisawa.co.jp/products/fonts/embedding/mat/ / TBゲームパック50 https://www.morisawa.co.jp/products/fonts/embedding/tb-gamepack50/
80. (抜)CC BY 4.0 https://creativecommons.org/licenses/by/4.0/legalcode / CC FAQ https://creativecommons.org/faq/ / 技術的保護手段 https://wiki.creativecommons.org/wiki/4.0/Technical_protection_measures
81. (抜)Poly Haven https://polyhaven.com/license / ambientCG https://docs.ambientcg.com/license/ / Fab(解説)https://support.fab.com/s/article/Can-I-use-Quixel-Megascans-content-in-my-Fab-product?language=en_US
82. (抜)INPIT 商標の操作 https://www.inpit.go.jp/content/100867235.pdf
83. (抜)法人番号公表サイト ご利用方法 https://www.houjin-bangou.nta.go.jp/website/riyo-hoho/index.html
