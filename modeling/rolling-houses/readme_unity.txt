歩いて入れる家 2台(ゲーム用モデル)
湯わかし丸(Yuwakashimaru) / 夜便灯(Yobinto)

名前、形、色、乗組員、荷物はすべて、このために考えたオリジナルです。
既存のゲームに出てくる乗り物やキャラクターの再現ではありません。
大砲などの武器は付いていません。

■ 入っているもの
Yuwakashimaru.fbx   やかん形の、走るむしぱん屋(3階建て、車輪6つ)
Yobinto.fbx         ちょうちん形の、走る夜の郵便局(4階建て、車輪4つ)
Mame_Azuki.fbx, Mame_Edamame.fbx, Mame_Daizu.fbx     乗組員 豆の子3体(骨23本、1体1メッシュ)
Hotaru_Yoi.fbx, Hotaru_Ake.fbx                       乗組員 蛍の配達員2体(骨30本、1体1メッシュ)
Mame_Motions.fbx, Hotaru_Motions.fbx                 動き 各15種類(毎秒60コマ)
RH_Cargo.fbx        荷物8つ    Firewood 薪 / FlourSack 小麦粉 / Steamer せいろ / Pail 水おけ
                               GlowJar 光るびん / MailBag 郵便袋 / Letters 手紙の束 / Parcel 小包
Textures/           家は外側と内側で各4096px、乗組員と荷物は2048px
  *_BaseColor.png   色
  *_Normal.png      でこぼこ
  *_Mask.png        マスク(R=金属度、G=陰影、A=なめらかさ)
  *_Emission.png    光る所
  RH_Glass.png      窓とびんのガラス

■ 三角形の数(近く / 中くらい / 遠く)
湯わかし丸  148,900 / 72,000 / 22,400
夜便灯      約142,000 / 約70,000 / 約26,000
乗組員      1体 6,700〜8,200     荷物  1つ 約150〜1,500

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

■ 乗組員を動かす
1. 乗組員5つと *_Motions.fbx 2つの、Rig タブの Animation Type をすべて Generic にする。
   Root node は None のまま。前へ進む分は動きに入っていないので、スクリプトで動かす(その場で足踏みする作り)。
2. *_Motions.fbx の Animation タブで、下の表の「くり返す」動きの Loop Time を入れる。
3. Animator Controller を豆の子用と蛍用に1つずつ作り、動きを並べて、乗組員の Animator に付ける。
   骨の名前と並びは、人物のファイルと動きのファイルで同じ(Rig/Root/Hips/...)。
   豆の子3体は Mame_Motions、蛍2体は Hotaru_Motions を共用する。豆と蛍の動きは入れ替えられない。

  動き         長さ(秒) くり返す  使いどころ                      進む速さ(m/秒) 豆 / 蛍
  Idle          4.0     はい     待つ
  Walk          0.5     はい     歩く                            0.9 / 1.0
  Run           0.3     はい     走る                            3.5 / 3.5
  PickUp        0.8     いいえ   足もとの荷物を持ち上げる
  PutDown       0.65    いいえ   荷物を床へ置く
  Carry_Idle    2.0     はい     荷物を持って待つ
  Carry_Walk    0.5     はい     荷物を持って歩く                0.8 / 0.9
  Carry_Run     0.3     はい     荷物を持って走る                2.7 / 2.7
  Climb         0.6     はい     はしごをのぼる(逆再生でおりる)   上へ 1.1
  Carry_Climb   0.8     はい     荷物を片手で抱えてのぼる        上へ 0.825
  Slide         0.6     はい     棒をすべりおりる
  Carry_Slide   0.6     はい     荷物を抱えてすべりおりる
  Use           0.6     いいえ   ボタンやレバーを押す
  Steer         2.0     はい     舵輪をとる
  Cheer         1.2     いいえ   よろこぶ

  足がすべらない速さ  表の速さで動かすと、足が床に止まって見える。
                      違う速さで動かすときは、Animator の再生速度を「実際の速さ ÷ 表の速さ」にする。
  荷物を持つ          荷物を Hold という骨の子にして、位置と回転を 0 にする。
                      Firewood、FlourSack、Steamer、MailBag、Parcel は大きさを 0.8 倍、ほかは 1 倍。
                      PickUp は、人の原点から前へ 豆 0.60m / 蛍 0.53m の床に荷物を置いて始める。
                      手が付くのは始めから 0.40 秒。Hold はそれまで荷物の場所で待つので、始めから子にしてもよい。
                      PutDown で手を離すのは 0.33 秒。そこで Hold から外して、その場に残す。
                      はしごと棒では、豆は体の左、蛍は体の右に抱える。
  押す                Use の手が届くのは 0.27 秒。音や明かりはそこで出す。
  はしごと棒          人の原点を、はしごの横木の中心線(棒は棒の中心)から 0.29m 手前に置き、はしごへ向ける。
                      高さに手足を合わせるには、Climb と Carry_Climb の再生位置(0〜1)を
                        t = Mathf.Repeat((h - 0.192f) / 0.66f, 1f)      h = 下の階の床から人の原点までの高さ(m)
                      で決める。止まれば手足も止まり、おりると逆に動く。
  舵輪                人の原点を、舵輪の面から 豆 0.32m / 蛍 0.28m 手前に置く。
                      舵輪は Steer に合わせて 豆 ±22 度 / 蛍 ±18 度、2秒でひと往復。
                      角度 = 最大の角度 × sin(2π × 再生位置)。回る向きが手と逆なら、符号を変える。
  まばたき            Eye_* と Shine_* の骨の縮みで入れてある。
  明かり              蛍の Light_Tail に Point Light を付けると、しっぽが光って見える。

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
  はしごと棒の穴は、荷物を抱えた乗組員が通れる大きさにしてある。はしごは上の階の床から 1.25m 出ている。
  Col_Floor* は穴のない1枚の箱なので、はしご、棒、昇降台で移る間は、乗組員と床の当たりを切って位置を直接動かす。

■ 確かめたこと、確かめていないこと
  FBX を読み直して、大きさ、向き、車輪と戸の軸、裏返った面がないことを確かめた。
  乗組員は別の読み取りソフト(ufbx)でも開き、全部の動きで、皮の位置が計算と 1mm 以内で合うことを確かめた。
  足のすべり、床へのめり込み、荷物の食い込み、穴を通るときの余裕も測ってある
  (荷物は、走るときに小麦粉袋が帽子のつばへ最大 4cm ほど触れる)。
  Unity そのものでは開いていない。手順の3〜7と乗組員の1〜3は、Unity の版によって画面の名前が少し違うことがある。
