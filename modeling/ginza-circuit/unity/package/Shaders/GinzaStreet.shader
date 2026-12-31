// Dusk after rain, with the light that was computed beforehand (sky and lamps kept apart). For URP.
// Vertex colour alpha 1: the light is in the vertex colour (square root, range 12). Alpha 0: it is in the two light pictures, second uv set. Alpha .5: placed things, light from the map seen from above.
Shader "GinzaCircuit/Street (URP)"
{
    Properties
    {
        [MainTexture] _BaseMap("Base Color", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1,1,1,1)
        [Normal] _BumpMap("Normal", 2D) = "bump" {}
        _MaskMap("Mask (R metal, G occlusion, B height, A smoothness)", 2D) = "white" {}
        _Glow("Glow", Float) = 0
        _GlowMap("Light in windows", 2D) = "black" {}
        _Porous("Darkens in the rain", Range(0,1)) = 0.5
        _GroundLike("Can carry puddles", Range(0,1)) = 0
        [Toggle(_ALPHATEST_ON)] _AlphaClip("Cut out", Float) = 0
        _Cutoff("Cut at", Range(0,1)) = 0.4
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Cull [_Cull]
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST; float4 _BaseColor; float _Glow, _Porous, _GroundLike, _AlphaClip, _Cutoff, _Cull;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap); TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap); TEXTURE2D(_GlowMap); SAMPLER(sampler_GlowMap);
        ENDHLSL
        Pass
        {
            Name "ForwardLit" Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile _ _FORWARD_PLUS _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BLENDING
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BOX_PROJECTION
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_GinzaSky); SAMPLER(sampler_GinzaSky); TEXTURE2D(_GinzaLamp); SAMPLER(sampler_GinzaLamp); TEXTURE2D(_GinzaFieldSky); SAMPLER(sampler_GinzaFieldSky); TEXTURE2D(_GinzaFieldLamp); SAMPLER(sampler_GinzaFieldLamp);
            float4 _GinzaField;     // corner of the light map for placed things (x, z), 1 / width, 1 / depth
            float4 _GinzaLight;     // x strength of the sky light, y of the lamp light, z range of the sky picture, w of the lamp picture
            float _GinzaWet;        // 0 dry .. 1 just rained
            struct A { float4 p : POSITION; float3 n : NORMAL; float4 t : TANGENT; float2 uv : TEXCOORD0; float2 lm : TEXCOORD1; float4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float2 lm : TEXCOORD1; float3 ws : TEXCOORD2; float3 n : TEXCOORD3; float4 t : TEXCOORD4; half4 c : COLOR; half fog : TEXCOORD5; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };
            V Vert(A i)
            {
                V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                VertexPositionInputs p = GetVertexPositionInputs(i.p.xyz); VertexNormalInputs n = GetVertexNormalInputs(i.n, i.t);
                o.cs = p.positionCS; o.ws = p.positionWS; o.n = n.normalWS; o.t = float4(n.tangentWS, i.t.w * GetOddNegativeScale()); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.lm = i.lm; o.c = i.c; o.fog = ComputeFogFactor(p.positionCS.z); return o;
            }
            float Hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float Noise(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + 1), f.x), f.y); }
            half4 Frag(V i, bool front : SV_IsFrontFace) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half4 a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                #if defined(_ALPHATEST_ON)
                clip(a.a - _Cutoff);
                #endif
                half3 col = a.rgb * _BaseColor.rgb; half4 m = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, i.uv); half3 nt = UnpackNormal(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, i.uv));
                // water: open surfaces are darker and smoother, low spots of the ground hold puddles
                float up = saturate(i.n.y); float pud = Noise(i.ws.xz * .23) * .6 + Noise(i.ws.xz * .71 + 7.3) * .3 + Noise(i.ws.xz * 2.9) * .1; pud = smoothstep(.56, .66, pud - m.b * .12) * step(.9, up) * _GroundLike * _GinzaWet; float wet = _GinzaWet * lerp(.35, 1, up);
                col *= lerp(1, .42, _Porous * wet); half smooth = lerp(m.a, max(m.a, .78), wet * _GroundLike); smooth = lerp(smooth, .96, pud); nt = normalize(lerp(nt, half3(0, 0, 1), saturate(pud + wet * .25 * _GroundLike)));
                float3 n = normalize(i.n) * (front ? 1 : -1); float3 b = i.t.w * cross(n, i.t.xyz); n = normalize(mul(nt, float3x3(i.t.xyz, b, n)));
                half3 sky = SAMPLE_TEXTURE2D(_GinzaSky, sampler_GinzaSky, i.lm).rgb, lamp = SAMPLE_TEXTURE2D(_GinzaLamp, sampler_GinzaLamp, i.lm).rgb;
                if (i.c.a > .25 && i.c.a < .75)     // placed things: light from the map, more sky from above
                {
                    float2 q = (i.ws.xz - _GinzaField.xy) * _GinzaField.zw; sky = SAMPLE_TEXTURE2D(_GinzaFieldSky, sampler_GinzaFieldSky, q).rgb * sqrt(1 + 1.8 * saturate(n.y)); lamp = SAMPLE_TEXTURE2D(_GinzaFieldLamp, sampler_GinzaFieldLamp, q).rgb;
                }
                half3 baked = i.c.a >= .75 ? i.c.rgb * i.c.rgb * 12 * lerp(_GinzaLight.x, _GinzaLight.y, .6) : sky * sky * _GinzaLight.z * _GinzaLight.x + lamp * lamp * _GinzaLight.w * _GinzaLight.y;
                InputData d = (InputData)0; d.positionWS = i.ws; d.normalWS = n; d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.ws); d.shadowCoord = TransformWorldToShadowCoord(i.ws); d.fogCoord = i.fog; d.bakedGI = baked; d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); d.shadowMask = 1;
                SurfaceData s = (SurfaceData)0; s.albedo = col; s.metallic = m.r; s.smoothness = smooth; s.occlusion = m.g; s.emission = a.rgb * _BaseColor.rgb * _Glow + SAMPLE_TEXTURE2D(_GlowMap, sampler_GlowMap, i.uv).rgb * _GinzaLight.y * 2; s.alpha = 1; s.normalTS = nt;
                half4 c = UniversalFragmentPBR(d, s); c.rgb = MixFog(c.rgb, i.fog); return c;
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma multi_compile_instancing
            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; };
            V Vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); o.cs = TransformObjectToHClip(i.p.xyz); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half4 Frag(V i) : SV_Target
            {
                #if defined(_ALPHATEST_ON)
                clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff);
                #endif
                return i.cs.z;
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" } ZWrite On
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma multi_compile_instancing
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 n : TEXCOORD1; };
            V Vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); o.cs = TransformObjectToHClip(i.p.xyz); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 Frag(V i, bool front : SV_IsFrontFace) : SV_Target
            {
                #if defined(_ALPHATEST_ON)
                clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff);
                #endif
                return half4(normalize(i.n) * (front ? 1 : -1), 0);
            }
            ENDHLSL
        }
    }
    FallBack "Universal Render Pipeline/Lit"
}
