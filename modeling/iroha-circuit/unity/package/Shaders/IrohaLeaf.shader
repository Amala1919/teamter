// Leaves, grass and needles as cards: both sides lit by the stored normal (it points out of the crown), light shines through towards the sun. For URP.
Shader "IrohaCircuit/Leaf (URP)"
{
    Properties
    {
        [MainTexture] _BaseMap("Leaves", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1,1,1,1)
        _Cutoff("Cut at", Range(0,1)) = 0.35
        _Through("Light shining through", Range(0,1)) = 0.5
        _Wind("Wind", Range(0,1)) = 0.25
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
        Cull Off
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #pragma multi_compile_fragment _ LOD_FADE_CROSSFADE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST; float4 _BaseColor; float _Cutoff, _Through, _Wind;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        float3 Sway(float3 w, float h) { float t = _Time.y; float k = _Wind * saturate(h * .12); return w + float3(sin(t * 1.3 + w.x * .31 + w.z * .23), 0, cos(t * 1.1 + w.z * .29)) * .09 * k + float3(sin(t * 5.1 + w.x * 2.3 + w.y * 1.9), sin(t * 4.3 + w.z * 2.1), 0) * .012 * k; }
        void Cut(float2 uv, float4 cs)
        {
            clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv).a - _Cutoff);
            #if defined(LOD_FADE_CROSSFADE)
            float d = frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))); clip(unity_LODFade.x - (unity_LODFade.x >= 0 ? d : -d));
            #endif
        }
        ENDHLSL
        Pass
        {
            Name "ForwardLit" Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; float3 n : TEXCOORD2; float2 k : TEXCOORD3; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };
            V Vert(A i)
            {
                V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.ws = Sway(TransformObjectToWorld(i.p.xyz), i.p.y); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.k = float2(ComputeFogFactor(o.cs.z), 0); return o;
            }
            half4 Frag(V i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); Cut(i.uv, i.cs);
                half3 a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb * _BaseColor.rgb; float3 n = normalize(i.n), v = GetWorldSpaceNormalizeViewDir(i.ws); Light l = GetMainLight(TransformWorldToShadowCoord(i.ws));
                float w = saturate((dot(n, l.direction) + .35) / 1.35); float t = pow(saturate(dot(-v, l.direction)), 4) * _Through + saturate(-dot(n, l.direction)) * _Through * .35;
                half3 c = a * (SampleSH(n) + l.color * l.shadowAttenuation * (w * w + t * half3(1.15, 1, .7))); c = MixFog(c, i.k.x); return half4(c, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" } ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            V Vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); float3 w = Sway(TransformObjectToWorld(i.p.xyz), i.p.y);
                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 l = normalize(_LightPosition - w);
                #else
                float3 l = _LightDirection;
                #endif
                o.cs = TransformWorldToHClip(ApplyShadowBias(w, l, l));
                #if UNITY_REVERSED_Z
                o.cs.z = min(o.cs.z, UNITY_NEAR_CLIP_VALUE);
                #else
                o.cs.z = max(o.cs.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o;
            }
            half4 Frag(V i) : SV_Target { UNITY_SETUP_INSTANCE_ID(i); Cut(i.uv, i.cs); return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            V Vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); o.cs = TransformWorldToHClip(Sway(TransformObjectToWorld(i.p.xyz), i.p.y)); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half4 Frag(V i) : SV_Target { UNITY_SETUP_INSTANCE_ID(i); Cut(i.uv, i.cs); return i.cs.z; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" } ZWrite On
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 n : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            V Vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); o.cs = TransformWorldToHClip(Sway(TransformObjectToWorld(i.p.xyz), i.p.y)); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 Frag(V i) : SV_Target { UNITY_SETUP_INSTANCE_ID(i); Cut(i.uv, i.cs); return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
    FallBack "Universal Render Pipeline/Lit"
}
