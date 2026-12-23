VEMAC RD350R GT300 No.62 (2005年仕様) ゲーム用モデル

■ 入っているもの
VEMAC_RD350R.fbx             車本体(近距離・中距離・遠距離の3段階)
Textures/RD350R_Paint.png    塗装 4096px(左、右、上、前、後ろ、屋根まわりを平らに展開した図。ロゴはここに描き足せる)
Textures/*_Mask.png          マスク(R=金属度、G=陰影、A=なめらかさ)
Textures/その他              小物の色見本、ガラス、カーボン、グリルの網

■ Unity に入れる
1. VEMAC_RD350R フォルダごと、プロジェクトの Assets に入れる。
2. VEMAC_RD350R をシーンに置く。1 = 1m、上が +Y、前が +Z。
3. 名前の末尾が _LOD0、_LOD1、_LOD2 なので、LOD Group は普通は自動で付く。
   付かないときは、親に LOD Group を足して、番号ごとに割り当てる。
4. 色が出ないときは、FBX の Materials タブで Extract Materials を押し、
   RD350R_Paint には RD350R_Paint.png のように、同じ名前の画像を割り当てる。
5. RD350R_Glass は透明(Surface Type = Transparent)にする。
6. マスク画像は、画像の設定で sRGB のチェックを外す。
   HDRP: Mask Map に入れる。
   URP: Metallic Map と Occlusion Map の両方に同じ画像を入れる。

■ 部品のつながり
VEMAC_RD350R
  Paint / Trim / Glass / Wing / Cockpit
  Hub_FL, FR, RL, RR        ハンドルを切るとき Y 軸で回す(前輪)。ブレーキも一緒に向く
    Wheel_FL, FR, RL, RR    走るとき X 軸で回す。原点は車軸
Wheel Collider の半径は 前 0.340m、後ろ 0.355m。ホイールベースは 2.728m。

■ マテリアル(7つ)
RD350R_Paint, RD350R_Trim, RD350R_Carbon, RD350R_Grille, RD350R_Glass, RD350R_HeadLight, RD350R_TailLight
ブレーキランプは RD350R_TailLight の Emission を上げると光る。

■ 寸法の根拠
全長 4610、全幅 1995、ホイールベース 2728、トレッド 1625/1700 は公表値。
それ以外の形は、当時の写真から測ったもの(目安で 2〜4cm の誤差)。
室内、床下、ディフューザーまわりは、写真で見えない所を推測で作った。
