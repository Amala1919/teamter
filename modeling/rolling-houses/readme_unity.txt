歩いて入れる家 2台(ゲーム用モデル)
湯わかし丸(Yuwakashimaru) / 夜便灯(Yobinto)

名前、形、色、乗組員、荷物はすべて、このために考えたオリジナルです。
既存のゲームに出てくる乗り物やキャラクターの再現ではありません。
大砲などの武器は付いていません。

■ 入っているもの
Yuwakashimaru.fbx   やかん形の、走るむしぱん屋(3階建て、車輪6つ)
Yobinto.fbx         ちょうちん形の、走る夜の郵便局(4階建て、車輪4つ)
RH_Crew.fbx         乗組員5体  Mame_Azuki, Mame_Edamame, Mame_Daizu(豆の子)
                               Hotaru_Yoi, Hotaru_Ake(蛍の配達員)
RH_Cargo.fbx        荷物8つ    Firewood 薪 / FlourSack 小麦粉 / Steamer せいろ / Pail 水おけ
                               GlowJar 光るびん / MailBag 郵便袋 / Letters 手紙の束 / Parcel 小包
Textures/           家は外側と内側で各4096px、乗組員と荷物は2048px
  *_BaseColor.png   色
  *_Normal.png      でこぼこ
  *_Mask.png        マスク(R=金属度、G=陰影、A=なめらかさ)
  *_Emission.png    光る所
  RH_Glass.png      窓とびんのガラス

■ 三角形の数(近く / 中くらい / 遠く)
湯わかし丸  148,000 / 71,600 / 22,200
夜便灯      140,600 / 69,300 / 25,900
乗組員      1体 約6,000〜8,000   荷物  1つ 約150〜1,500

■ Unity に入れる
1. ROLLING_HOUSES フォルダごと、プロジェクトの Assets に入れる。
2. Yuwakashimaru か Yobinto をシーンに置く。1 = 1m、上が +Y、前が +Z、壁がひらく側が +X。
3. 名前の末尾が _LOD0、_LOD1、_LOD2 なので、LOD Group は普通は自動で付く。
   付かないときは、親に LOD Group を足して、番号ごとに割り当てる。
4. 色が出ないときは、FBX の Materials タブで Extract Materials を押し、
   RH_Yobinto_Exterior には RH_Yobinto_Exterior_BaseColor.png のように、同じ名前の画像を割り当てる。
5. *_Normal.png は Texture Type を Normal map にする。
   *_Mask.png は sRGB のチェックを外す。
   HDRP: Mask Map に入れる。 URP: Metallic Map と Occlusion Map の両方に同じ画像を入れる。
6. *_Emission.png は Emission Map に入れ、Emission の色を白、強さを 1〜3 にする。夜は強くするときれい。
7. RH_Glass は透明(Surface Type = Transparent)、Render Face = Both にする。
8. 内側の4096pxは、画像の設定の Max Size を 4096 にしないと 2048 に縮む。

■ 部品のつながり(回す・動かすのは名前の付いた親。数字は Unity での向き)
どちらの家にもあるもの
  Body_LOD*  外側とガラス      Rooms_LOD*  中の部屋
  Door_F     前の壁    Y 軸で -125 度(湯わかし丸) / -128 度(夜便灯) まで回すと、ひらく
  Door_R     うしろの壁 Y 軸で 125 度 / 128 度
  Hatch      一番上の階の引き戸  Y 軸で 178 度(家のまわりをすべって、反対側へ回る)
  Lid        ふた・屋根
  Steer_L, Steer_R   前輪の向き。Y 軸で回す
  Wheel_**   車輪。X 軸のプラスで前へ転がる。原点は車軸
             半径 湯わかし丸 1.35m / 夜便灯 1.50m
  SteeringWheel  舵輪。Z 軸
湯わかし丸だけ
  Lift       昇降台。上へ 2.9 m 動かすと2階に着く
  Crane      荷物をつるすクレーン。Y 軸
  FireDoor   罐の戸。Y 軸       OvenDoor   窯の戸
  Flywheel, Gear  X 軸で回す    Piston     Z 方向に 0.24m ほど往復させる
夜便灯だけ
  Lamp       竿の先のあかり。X 軸でゆらす
  Fan        うしろの扇。Y 軸   Gear, Gear2  X 軸で、逆向きに回す
  Stamp      消印の機械。下へ 0.36m 動かすと台に当たる
  Clock_Hour, Clock_Minute  時計の針。X 軸
  Globe      星の球。Y 軸       Telescope  望遠鏡
乗組員(歩く動きは入っていない。次の部品を、付け根で回して動かす)
  *_Arm_R, *_Arm_L, *_Leg_R, *_Leg_L   X 軸    *_Wing_R, *_Wing_L   Y 軸
  *_Hold  荷物を持つ場所。荷物をこの子にする    *_Head  頭の上    *_Light_Tail  しっぽのあかり

■ 目印(何も付いていない空のオブジェクト)
  Task_*     持ち場(罐、窯、仕分け台、舵輪など)
  Ladder_1_Low, Ladder_1_High ...  はしごの下と上
  Lift_Low, Lift_High / Pole_High, Pole_Mid, Pole_Low  昇降台、すべり棒
  Light_*    明かりの場所。Point Light を置く(範囲 6〜9m)
  Fire, Oven, Smoke_Chimney, Steam_Spout   火、湯気、煙を出す場所

■ 当たり判定(Colliders の中)
  Col_Floor*, Col_Wall*   床と、部屋の前後の壁。Box Collider を付け、Mesh Renderer を切る。
  Trigger_Ladder_*        はしごの範囲。Box Collider の Is Trigger を入れ、Mesh Renderer を切る。
  横から見て左右と上下に走る動きに合わせてある(歩く線は X = 湯わかし丸 1.7m / 夜便灯 1.2m)。

■ 確かめたこと、確かめていないこと
  FBX を読み直して、大きさ、向き、車輪と戸の軸、裏返った面がないことを確かめた。
  Unity そのものでは開いていない。手順の3〜7は、Unity の版によって画面の名前が少し違うことがある。
