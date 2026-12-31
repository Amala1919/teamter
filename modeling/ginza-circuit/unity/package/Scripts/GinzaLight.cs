using UnityEngine;

/// <summary>Dusk to night and dry to wet for the shader "GinzaCircuit/Street (URP)".</summary>
[ExecuteAlways]
public class GinzaLight : MonoBehaviour
{
    public Texture2D sky, lamp;                    // Light/lm_sky, Light/lm_lamp (sRGB off)
    [Range(0, 1.5f)] public float skyLight = 1;    // 1 = 17:05, 0.1 = night
    [Range(0, 2)] public float lampLight = 1;
    [Range(0, 1)] public float wet = 1;
    public float skyRange = 2, lampRange = 12;     // written by the builder from light.json
    void OnEnable() => Apply();
    void OnValidate() => Apply();
    void Update() { if (!Application.isPlaying) Apply(); }
    public void Apply()
    {
        Shader.SetGlobalTexture("_GinzaSky", sky ? sky : Texture2D.blackTexture); Shader.SetGlobalTexture("_GinzaLamp", lamp ? lamp : Texture2D.blackTexture);
        Shader.SetGlobalVector("_GinzaLight", new Vector4(skyLight, lampLight, skyRange, lampRange)); Shader.SetGlobalFloat("_GinzaWet", wet);
    }
}
