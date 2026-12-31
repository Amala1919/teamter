using UnityEngine;

/// The waterfall's threads run down: moves the picture of the falling water on this object's materials. Added by the builder.
public class IrohaFalls : MonoBehaviour
{
    [Tooltip("How fast the water falls, in pictures per second (one picture is 9 m high)")] public float speed = 1.1f;
    static readonly int[] maps = { Shader.PropertyToID("_BaseMap_ST"), Shader.PropertyToID("_MainTex_ST"), Shader.PropertyToID("_BaseColorMap_ST") };
    Renderer body; MaterialPropertyBlock block; Material[] list;

    void Awake() { body = GetComponent<Renderer>(); block = new MaterialPropertyBlock(); if (body) list = body.sharedMaterials; }

    void Update()
    {
        if (!body || !body.isVisible) return;
        for (int i = 0; i < list.Length; i++)
        {
            if (!list[i] || !list[i].name.Contains("Leaf_falls")) continue;
            body.GetPropertyBlock(block, i); var st = new Vector4(1, 1, 0, Mathf.Repeat(Time.time * speed, 1)); foreach (int m in maps) block.SetVector(m, st); body.SetPropertyBlock(block, i);
        }
    }
}
