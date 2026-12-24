Toyota TS010 No.36 (1993年ル・マン仕様) ゲーム用モデル

■ 入っているもの
TOYOTA_TS010.fbx             車本体(近距離・中距離・遠距離の3段階)
Textures/TS010_Paint.png     塗装 4096px(左、右、上、前、後ろ、屋根まわりを平らに展開した図。ロゴはここに描き足せる)
Textures/*_Mask.png          マスク(R=金属度、G=陰影、A=なめらかさ)
Textures/その他              小物の色見本、ガラス、カーボン、グリルの網

■ Unity に入れる
1. TOYOTA_TS010 フォルダごと、プロジェクトの Assets に入れる。
2. TOYOTA_TS010 をシーンに置く。1 = 1m、上が +Y、前が +Z。
3. 名前の末尾が _LOD0、_LOD1、_LOD2 なので、LOD Group は普通は自動で付く。
   付かないときは、親に LOD Group を足して、番号ごとに割り当てる。
4. 色が出ないときは、FBX の Materials タブで Extract Materials を押し、
   TS010_Paint には TS010_Paint.png のように、同じ名前の画像を割り当てる。
5. TS010_Glass は透明(Surface Type = Transparent)にする。
6. マスク画像は、画像の設定で sRGB のチェックを外す。
   HDRP: Mask Map に入れる。
   URP: Metallic Map と Occlusion Map の両方に同じ画像を入れる。

■ 部品のつながり
TOYOTA_TS010
  Paint / Trim / Glass / Wing / Cockpit
  Hub_FL, FR, RL, RR        ハンドルを切るとき Y 軸で回す(前輪)。ブレーキも一緒に向く
    Wheel_FL, FR, RL, RR    走るとき X 軸で回す。原点は車軸
Wheel Collider の半径は 前 0.305m、後ろ 0.345m。ホイールベースは 2.750m。

■ マテリアル(7つ)
TS010_Paint, TS010_Trim, TS010_Carbon, TS010_Grille, TS010_Glass, TS010_HeadLight, TS010_TailLight
ブレーキランプは TS010_TailLight の Emission を上げると光る。ヘッドライトは TS010_HeadLight。

■ 寸法の根拠
全長 4800、全幅 2000、全高 1030、ホイールベース 2750 は公表値に合わせた。
それ以外の形は、1993年ル・マンの写真(側面の上の輪郭は1992年モンツァの写真も)から測ったもの(目安で 3〜5cm の誤差)。
室内、床下、ディフューザーまわり、後端のパネルは、写真で見えない所を推測で作った。
