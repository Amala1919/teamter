"""syntax and type check of the package's shaders without Unity: every pass is compiled with glslang against stand-ins that have the
same names and parameters as the URP functions used.  python3 check_shader.py <file.shader> ...   (needs glslangValidator)"""
import re,subprocess,sys,tempfile,os
STUB='''
#define half float
#define half3 float3
#define half4 float4
#define CBUFFER_START(n) cbuffer n {
#define CBUFFER_END };
#define TEXTURE2D(t) Texture2D t
#define SAMPLER(s) SamplerState s
#define SAMPLE_TEXTURE2D(t,s,u) t.Sample(s,u)
#define TRANSFORM_TEX(u,t) ((u).xy*t##_ST.xy+t##_ST.zw)
#define UNITY_VERTEX_INPUT_INSTANCE_ID
#define UNITY_VERTEX_OUTPUT_STEREO
#define UNITY_SETUP_INSTANCE_ID(i)
#define UNITY_TRANSFER_INSTANCE_ID(i,o)
#define UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o)
#define UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i)
#define UNITY_REVERSED_Z 1
#define UNITY_NEAR_CLIP_VALUE 1.0
cbuffer G { float4x4 VP,M; float4 _Time,unity_LODFade; float3 _Cam; };
struct VertexPositionInputs { float3 positionWS; float3 positionVS; float4 positionCS; float4 positionNDC; };
struct VertexNormalInputs { float3 tangentWS; float3 bitangentWS; float3 normalWS; };
float3 TransformObjectToWorld(float3 p){ return mul(M,float4(p,1)).xyz; } float4 TransformWorldToHClip(float3 p){ return mul(VP,float4(p,1)); } float4 TransformObjectToHClip(float3 p){ return TransformWorldToHClip(TransformObjectToWorld(p)); }
float3 TransformObjectToWorldNormal(float3 n){ return normalize(mul((float3x3)M,n)); }
VertexPositionInputs GetVertexPositionInputs(float3 p){ VertexPositionInputs o; o.positionWS=TransformObjectToWorld(p); o.positionVS=o.positionWS; o.positionCS=TransformWorldToHClip(o.positionWS); o.positionNDC=o.positionCS; return o; }
VertexNormalInputs GetVertexNormalInputs(float3 n,float4 t){ VertexNormalInputs o; o.normalWS=n; o.tangentWS=t.xyz; o.bitangentWS=cross(n,t.xyz)*t.w; return o; }
float GetOddNegativeScale(){ return 1; } float ComputeFogFactor(float z){ return z; } float3 MixFog(float3 c,float f){ return c*f; } float3 GetWorldSpaceNormalizeViewDir(float3 p){ return normalize(_Cam-p); } float2 GetNormalizedScreenSpaceUV(float4 c){ return c.xy; }
float3 UnpackNormal(float4 c){ return c.xyz*2-1; } float4 TransformWorldToShadowCoord(float3 p){ return float4(p,1); } float3 ApplyShadowBias(float3 p,float3 n,float3 l){ return p+n*.01; }
'''
LIGHT='''
struct Light { float3 direction; float3 color; float distanceAttenuation; float shadowAttenuation; uint layerMask; }; Light GetMainLight(float4 s){ Light l; l.direction=float3(0,1,0); l.color=1; l.distanceAttenuation=1; l.shadowAttenuation=s.x; l.layerMask=0; return l; } float3 SampleSH(float3 n){ return n*.5+.5; }
struct InputData { float3 positionWS; float4 positionCS; float3 normalWS; float3 viewDirectionWS; float4 shadowCoord; float fogCoord; float3 vertexLighting; float3 bakedGI; float2 normalizedScreenSpaceUV; float4 shadowMask; float3x3 tangentToWorld; };
struct SurfaceData { float3 albedo; float3 specular; float metallic; float smoothness; float3 normalTS; float3 emission; float occlusion; float alpha; float clearCoatMask; float clearCoatSmoothness; };
float4 UniversalFragmentPBR(InputData d,SurfaceData s){ return float4(s.albedo*d.bakedGI*s.occlusion+s.emission+s.metallic+s.smoothness+d.normalWS+d.viewDirectionWS,s.alpha); }
'''
bad=0
for f in sys.argv[1:]:
    s=open(f).read(); inc=''.join(re.findall(r'HLSLINCLUDE(.*?)ENDHLSL',s,re.S))
    for name,body in zip(re.findall(r'Name "(\w+)"',s),re.findall(r'HLSLPROGRAM(.*?)ENDHLSL',s,re.S)):
        src=re.sub(r'#pragma.*','',re.sub(r'#include.*Lighting.*',lambda m:LIGHT,re.sub(r'#include.*(Core|Shadows)\.hlsl"','',inc+body)))
        for keys in ([],['_ALPHATEST_ON','LOD_FADE_CROSSFADE'],['_CASTING_PUNCTUAL_LIGHT_SHADOW']):
            for stage,entry in (('vert','Vert'),('frag','Frag')):
                with tempfile.NamedTemporaryFile('w',suffix='.hlsl',delete=False) as t: t.write(''.join('#define %s 1\n'%k for k in keys)+STUB+src)
                r=subprocess.run(['glslangValidator','-D','-V','--auto-map-bindings','--auto-map-locations','-S',stage,'-e',entry,'-o',os.devnull,t.name],capture_output=True,text=True); os.unlink(t.name)
                if r.returncode: bad+=1; print(os.path.basename(f),name,stage,keys,'\n'.join(l for l in r.stdout.splitlines() if 'ERROR' in l)[:600])
    print(os.path.basename(f),'passes',re.findall(r'Name "(\w+)"',s),'errors so far',bad)
sys.exit(bad>0)
