# 3Dモデリング用スクリプト

4面図や写真から車の3Dモデルを作ったときのスクリプト。図の線を座標として書き取り、
外板の曲面を計算してモデルを書き出す。最初の2台は部品ごとの Partdown ファイル
(3D Builds の部品の書式)と色付きの GLB、`crz-gt300`、`vemac-rd350r`、`ts010` はゲーム用の FBX とテクスチャになる。

| フォルダ | 車 | 部品 | 配置数 | GLB の三角形 |
|---|---|---|---|---|
| `compact-hatchback/` | 5ドアのコンパクトカー | 69 | 110 | 約43万 |
| `gt300/` | GT300レースカー(ゼッケン101) | 105 | 166 | 約50万 |
| `crz-gt300/` | GT300レースカー(ゼッケン55) | - | - | 約9万 |
| `vemac-rd350r/` | GT300レースカー(ゼッケン62) | - | - | 約8万 |
| `ts010/` | Toyota TS010(1993年ル・マン、ゼッケン36) | - | - | 約8万 |
| `rolling-houses/` | 歩いて入れる家2台(車ではない。オリジナル) | - | - | 約15万と約14万 |

上の2台は、ゲームにそのまま載せるには重い。軽量化、UV、マテリアルの統合はまだ入っていない。
下の3台と `rolling-houses` は最初からゲーム用で、それぞれの節にまとめた。

## 使い方

```bash
pip install -r modeling/requirements.txt
modeling/build.sh gt300 parts
```

`parts` は Python だけで動く。1台あたり1〜4分ほどかかる。

| 段階 | すること | 必要なもの |
|---|---|---|
| `parts` | 部品ファイルを書き出す | Python |
| `check` | 車全体を組み立てて、エラーと重なりを調べる | `CAD` |
| `mesh` | 部品ごとに STL を書き出す(部品名を続けると、その部品だけ) | `CAD` |
| `glb` | STL をまとめて色付きの GLB にする | Python |
| `overlay` | 図に重ねて、ずれを測る | 元の図(1台目は playwright と three も) |
| `all` | 上を順に全部 | 全部 |

- `CAD` は、3D Builds のビルド用コマンド。このリポジトリには入れていない。更新が
  多いので、作業のたびに 3D Builds の説明にある手順で取り直し、`export CAD="<コマンド>"`
  としてから使う。
- 出力先は `modeling/work/<車>/`。環境変数 `MODEL_WORK` で変えられる。
- 元の図は `modeling/drawings/<車>.jpg` に置くか、環境変数 `DRAWING` で指す。
- `work/` と `drawings/` は Git に入らない。元の図は他者の著作物なので、入れないこと。

## ゲーム用の車(crz-gt300)

```bash
modeling/build.sh crz-gt300 parts
```

`CAD` は要らず、Python だけで1分以内に終わる。`work/crz-gt300/` に、Unity に入れるフォルダ
`CRZ_GT300/`(FBX とテクスチャ)とその zip、確認用の GLB ができる。

- 三角形は LOD0 が約9万1千、LOD1 が約4万3千、LOD2 が約1万。マテリアルは7つ。
- 塗装は1枚のテクスチャ。左、右、上、前、後ろを平らに展開し、図の色分けを点の位置から塗る。
- 車輪は `Hub_*`(操舵)の下に `Wheel_*`(回転)があり、原点は車軸。

| ファイル | 役割 |
|---|---|
| `views.py` | 図の px と mm の変換 |
| `body.py` | 車体とキャビンの曲面の点 |
| `mesh.py` | 細分化、切り抜き、パネルの隙間、回転体などの共通の関数 |
| `car.py`, `parts2.py` | 部品の定義と、3段階の詳しさ |
| `paint.py` | UV の展開と、塗装、陰影、カーボン、網のテクスチャ |
| `scene.py` | マテリアル、部品の親子関係、FBX と GLB の書き出し |
| `make.py` | 全部を順に実行する |
| `check.py`, `compare.py`, `view.py` | FBX の読み直しと寸法、図との重ね合わせ、確認用の画像 |

## ゲーム用の車(vemac-rd350r)

```bash
modeling/build.sh vemac-rd350r parts
```

図がなく、写真5枚から形を読んだ車。30秒ほどで `work/vemac-rd350r/VEMAC_RD350R/` と zip ができる。
三角形は LOD0 が約8万3千、LOD1 が約4万2千、LOD2 が約1万2千。

公表値(ホイールベース、トレッド、タイヤ)を固定して、各写真のカメラ位置と車体の目印の位置を同時に解き、
その視線を曲面に当てて座標を読む。写真は他者の著作物なので入れていない。`PHOTOS` で置き場所を指す。

| ファイル | 役割 |
|---|---|
| `photos.py` | 写真のカメラ位置を解き、写真の px を車体の座標に直す |
| `body.py` | 車体の曲面の点 |
| `car.py`, `parts.py` | 切り抜きと、部品の定義。3段階の詳しさ |
| `paint.py` | 塗り分け(展開の場所、線の座標、色) |
| `make.py`, `compare.py` | 全部を順に実行する、写真と重ねる |

## ゲーム用の車(ts010)

```bash
modeling/build.sh ts010 parts
```

`vemac-rd350r` と同じ作り方(写真からカメラ位置を解く)。三角形は LOD0 が約7万9千、LOD1 が約4万3千、LOD2 が約1万2千。
車体は `body.py` の1枚のかご(21断面×10列)から作り、全長、全幅、全高、ホイールベースは公表値に合わせた。
写真は1993年ル・マンの4枚と、側面の上の輪郭に使った1992年モンツァの1枚。`PHOTOS` で置き場所を指す。

`kit/` は次の車にも使う共通の部分。

| ファイル | 役割 |
|---|---|
| `mesh.py`, `shapes.py` | 細分化、切り抜き、隙間、回転体、輪郭 |
| `livery.py` | UV の展開、陰影、塗装の焼き付け、カーボン、網 |
| `scene.py` | マテリアル、部品の親子関係、FBX と GLB の書き出し |
| `check.py`, `view.py`, `viewer.py` | FBX の読み直しと寸法、確認用の画像、観察台のデータ |

次からゲーム用の車を作るときは、`vemac-rd350r/` か `ts010/` を写して始める。

## 歩いて入れる家(rolling-houses)

```bash
modeling/build.sh rolling-houses parts
modeling/build.sh rolling-houses check
```

やかん形のむしぱん屋「湯わかし丸」と、ちょうちん形の郵便局「夜便灯」。元の図はなく、名前も形も乗組員もオリジナル。
壁がひらいて中の部屋が見え、乗組員5体と荷物8つが付く。三角形は LOD0 が約14万9千と約14万2千、LOD1 が約7万ずつ、LOD2 が約2万2千と約2万6千。
乗組員は骨入りで、待つ、歩く、走る、持ち上げる、運ぶ、はしご、すべり棒、舵など15種類の動きが付く(その場で足踏みする作り、毎秒60コマ)。
テクスチャは Blender の Cycles で焼き付ける(4096px を4枚と2048px を1枚。2つ並べて10分ほど)。
看板の字に [Yuji Syuku](https://github.com/google/fonts/tree/main/ofl/yujisyuku)(SIL Open Font License)を使うので、
`modeling/work/rolling-houses/font/YujiSyuku-Regular.ttf` に置いておく。

| ファイル | 役割 |
|---|---|
| `lib.py`, `things.py` | 形を作る共通の関数、棚や樽などの小物 |
| `kettle.py`, `lantern.py`, `crew.py` | 湯わかし丸、夜便灯、乗組員と荷物の定義 |
| `looks.py`, `paint.py` | 表面の種類と色の表、焼き付けにだけ使う質感 |
| `bake.py` | UV の展開と、陰影、色、でこぼこ、光る所の焼き付け |
| `make.py` | 家2台と荷物の書き出し。部品の親子関係、3段階の詳しさ、当たり判定の箱、FBX と GLB |
| `rig.py`, `motions.py` | 乗組員の骨と皮の割り当て、15種類の動き |
| `crew_make.py` | 骨入りの乗組員と動きの書き出し(人物ごとの FBX と、種類ごとの動きの FBX) |
| `uvcheck.py`, `flips.py`, `check.py` | 焼き直しが要るか、裏返った面、FBX の読み直しと寸法 |
| `motioncheck.py` | 足のすべり、床へのめり込み、荷物の食い込み、はしごと棒の穴を通るときの余裕 |
| `crewcheck.py` | 乗組員の FBX を ufbx で読み直し、皮の位置と骨の名前の道筋を確かめる |
| `look.py`, `view.py`, `viewer.py` | 確認用の画像、観察台のデータ |

設計の向きは mm、壁がひらく側が +X、前が +Y、上が +Z。書き出すときに180度回して、ほかのモデルと同じ向きにそろえる。

## 座標

- 部品ファイル: mm、原点は車体中央の地面、前が -Y、上が +Z。左右対称の部品は +X 側だけ
  作って鏡写しにする。
- GLB: m、上が +Y、前が +Z。`gt300` の車輪は車軸を原点にして回せる。
  `compact-hatchback` の車輪は原点が車体と同じ。

## ファイルの役割

| ファイル | 役割 |
|---|---|
| `master.py` | 図の px を mm に直す式と、車体全体の曲面 |
| `tracer.py` | 図から書き取った点列を、なめらかな輪郭にする(2台で同じ中身) |
| `outlines.py` / `px.py` | 図から書き取った輪郭の座標 |
| `parts.py` / `lib.py` | 部品ファイルの書き出しと、面を作る共通の関数 |
| `build*.py` | 部品の定義。引数に関数名を渡すと、その部品だけ作り直す |
| `asm.py` | 部品の配置と車輪の回転軸(1台目は `build_det.py` の `main_asm`) |
| `prune.py`, `pruned.json` | 何も削らない切り取りを部品ファイルから除く |
| `overlay.py`, `view.py`, `ras.py`, `render.cjs` | 確認用の画像 |
| `chk.py`, `iso.py` | 曲面の寸法と、面のうねりの確認 |
| `mkglb.py` | STL から GLB を作る |
| `paths.py` | 出力先と図の場所 |

## 3D Builds 用の車を作るとき

`gt300/` のほうが後から作ったもので、共通の関数がまとまっている。これを写して始める。

1. `master.py` の `sYZ` `fXZ` `rXZ` `tXY`(図の px → mm)を新しい図の縮尺に合わせる。
2. 同じファイルの曲面の点を、新しい図から取り直す。`chk.py` で寸法を確かめる。
3. `px.py` の輪郭を取り直し、`build*.py` の部品を直す。
4. `overlay.py` の `BOX` と `MAP` を新しい図に合わせ、重ねて確かめる。
