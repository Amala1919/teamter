#!/bin/sh
# compile check against public reference assemblies (Unity itself is not here): check_cs.sh <folder with nu/>
L=$1/nu/unityengine.modules/lib/net45; R=$(ls $L/*.dll | sed 's/^/-r:/' | tr '\n' ' '); D=$(dirname "$0")
mcs -langversion:7.2 -nowarn:0649 -target:library -out:$1/run.dll $R $D/package/Scripts/*.cs && sed 's/q.lightmapBakeType = LightmapBakeType.Baked; //' $D/package/Editor/GinzaCircuitBuilder.cs > $1/ed.cs && mcs -langversion:7.2 -nowarn:0649 -target:library -out:$1/ed.dll $R -r:$1/nu/unity3d.sdk/lib/UnityEditor.dll -r:$1/run.dll $1/stub.cs $1/ed.cs 2>&1 | grep -v CS1701; [ $1/ed.dll -nt $1/ed.cs ] && echo compiled
