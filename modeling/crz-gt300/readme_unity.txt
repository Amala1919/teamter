CR-Z GT300 No.55 ゲーム用モデル

■ 入っているもの
CRZ_GT300.fbx             車本体(近距離・中距離・遠距離の3段階)
Textures/CRZ_Paint.png    塗装 4096px(左、右、上、前、後ろを平らに展開した図。ロゴはここに描き足せる)
Textures/*_Mask.png       マスク(R=金属度、G=陰影、A=なめらかさ)
Textures/その他           小物の色見本、ガラス、カーボン、グリルの網

■ Unity に入れる
1. CRZ_GT300 フォルダごと、プロジェクトの Assets に入れる。
2. CRZ_GT300 をシーンに置く。1 = 1m、上が +Y、前が +Z。
3. 名前の末尾が _LOD0、_LOD1、_LOD2 なので、LOD Group は普通は自動で付く。
   付かないときは、親に LOD Group を足して、番号ごとに割り当てる。
4. 色が出ないときは、FBX の Materials タブで Extract Materials を押し、
   CRZ_Paint には CRZ_Paint.png のように、同じ名前の画像を割り当てる。
5. CRZ_Glass は透明(Surface Type = Transparent)にする。
6. マスク画像は、画像の設定で sRGB のチェックを外す。
   HDRP: Mask Map に入れる。
   URP: Metallic Map と Occlusion Map の両方に同じ画像を入れる。

■ 部品のつながり
CRZ_GT300
  Paint / Trim / Glass / Wing / Cockpit
  Hub_FL, FR, RL, RR        ハンドルを切るとき Y 軸で回す(前輪)。ブレーキも一緒に向く
    Wheel_FL, FR, RL, RR    走るとき X 軸で回す。原点は車軸
Wheel Collider の半径は 0.355m。ホイールベースは 2.555m。

■ マテリアル(7つ)
CRZ_Paint, CRZ_Trim, CRZ_Carbon, CRZ_Grille, CRZ_Glass, CRZ_HeadLight, CRZ_TailLight
ブレーキランプは CRZ_TailLight の Emission を上げると光る。
