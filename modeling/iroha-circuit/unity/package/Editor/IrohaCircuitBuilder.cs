// Menu "Iroha Circuit": makes the materials for the render pipeline in use, builds the mountain as a terrain with its forest, places everything.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

public class IrohaCircuitBuilder : AssetPostprocessor
{
    [Serializable] class Mat { public string name, kind, a, n, m, e; public float r, g, b, glow, porous, metal; public bool ground, cut, twoSided, soft; }
    [Serializable] class Mats { public Mat[] items; }
    [Serializable] class Prop { public string name; public float[] at; }          // x y z yaw scale, one after the other
    [Serializable] class Props { public Prop[] items; }
    [Serializable] class Lamp { public string kind; public float x, y, z, dx, dy, dz, r, g, b, power, angle; }
    [Serializable] class Lamps { public Lamp[] items; }
    [Serializable] class Land { public float x, z, low, sizeX, sizeZ, height, sunX, sunY, sunZ, sunR, sunG, sunB; public int resolution, count; public string[] plants, layers; public float[] tiles; }

    static string root;
    static string Root { get { if (string.IsNullOrEmpty(root) || !AssetDatabase.IsValidFolder(root)) { string g = AssetDatabase.FindAssets("IrohaCircuitBuilder t:MonoScript").First(); root = Path.GetDirectoryName(Path.GetDirectoryName(AssetDatabase.GUIDToAssetPath(g))).Replace('\\', '/'); } return root; } }
    static T Read<T>(string f) => JsonUtility.FromJson<T>(File.ReadAllText(Root + "/Data/" + f));
    static bool Ours(string p) => p.Contains("/IrohaCircuit/");

    void OnPreprocessModel()
    {
        if (!Ours(assetPath)) return; var i = (ModelImporter)assetImporter; i.materialImportMode = ModelImporterMaterialImportMode.ImportStandard; i.importNormals = ModelImporterNormals.Import; i.importTangents = ModelImporterTangents.CalculateMikk; i.isReadable = assetPath.EndsWith("Collision.fbx"); i.indexFormat = ModelImporterIndexFormat.UInt32; i.importCameras = i.importLights = i.importAnimation = false; i.meshCompression = ModelImporterMeshCompression.Off;
    }
    void OnPreprocessTexture()
    {
        if (!Ours(assetPath)) return; var i = (TextureImporter)assetImporter; string f = Path.GetFileNameWithoutExtension(assetPath);
        if (f.EndsWith("_Normal")) i.textureType = TextureImporterType.NormalMap;
        if (f.EndsWith("_Mask") || f.StartsWith("lm_")) i.sRGBTexture = false;
        if (f.StartsWith("lm_")) { i.wrapMode = TextureWrapMode.Clamp; i.mipmapEnabled = false; i.textureCompression = TextureImporterCompression.CompressedHQ; }
        i.maxTextureSize = 4096; i.anisoLevel = 8; i.streamingMipmaps = !f.StartsWith("lm_");
    }

    static Texture2D Tex(string n) { if (string.IsNullOrEmpty(n)) return null; foreach (string e in new[] { ".jpg", ".png" }) { var t = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Textures/" + n + e); if (t) return t; } Debug.LogWarning("Iroha Circuit: picture missing: " + n); return null; }
    enum Pipe { BuiltIn, Urp, Hdrp }
    static Pipe Now { get { var p = GraphicsSettings.currentRenderPipeline; if (!p) return Pipe.BuiltIn; return p.GetType().Name.Contains("HD") ? Pipe.Hdrp : Pipe.Urp; } }

    static Dictionary<string, Material> Materials()
    {
        string dir = Root + "/Materials"; if (!AssetDatabase.IsValidFolder(dir)) AssetDatabase.CreateFolder(Root, "Materials"); Pipe p = Now; var all = new Dictionary<string, Material>();
        Shader sh = p == Pipe.BuiltIn ? Shader.Find("Standard") : p == Pipe.Hdrp ? Shader.Find("HDRP/Lit") : Shader.Find("Universal Render Pipeline/Lit"); Shader leaf = p == Pipe.Urp ? Shader.Find("IrohaCircuit/Leaf (URP)") : null; if (!sh) throw new Exception("Iroha Circuit: shader not found");
        foreach (Mat m in Read<Mats>("materials.json").items)
        {
            string f = dir + "/" + m.name + ".mat"; var x = AssetDatabase.LoadAssetAtPath<Material>(f); Shader use = leaf && m.cut && !m.name.Contains("fence") ? leaf : sh; if (!x) { x = new Material(use); AssetDatabase.CreateAsset(x, f); } else x.shader = use;
            Texture2D a = Tex(m.a), n = Tex(m.n), k = Tex(m.m), e = Tex(m.e); var tint = new Color(m.r, m.g, m.b, 1); bool lit = m.glow > 0 || e; Color shine = e ? Color.white * 2 : tint * m.glow;
            Color c = tint.maxColorComponent > 1 ? tint / tint.maxColorComponent : tint; c = c.gamma; c.a = 1;       // the lists hold linear values
            if (p == Pipe.Hdrp)
            {
                x.SetTexture("_BaseColorMap", a); x.SetColor("_BaseColor", c); if (n) x.SetTexture("_NormalMap", n); if (k) x.SetTexture("_MaskMap", k); else x.SetFloat("_Smoothness", .6f);
                if (lit) { x.SetTexture("_EmissiveColorMap", e ? e : a); x.SetColor("_EmissiveColor", shine * 100); }   // 1 = 100 cd/m2
                if (m.cut) { x.SetFloat("_AlphaCutoffEnable", 1); x.SetFloat("_AlphaCutoff", .4f); } if (m.twoSided) x.SetFloat("_DoubleSidedEnable", 1);
            }
            else if (use != sh) { x.SetTexture("_BaseMap", a); x.SetColor("_BaseColor", tint.gamma); }
            else
            {
                bool u = p == Pipe.Urp; x.SetTexture(u ? "_BaseMap" : "_MainTex", a); x.SetColor(u ? "_BaseColor" : "_Color", c); if (n) { x.SetTexture("_BumpMap", n); x.EnableKeyword("_NORMALMAP"); }
                if (k) { x.SetTexture("_MetallicGlossMap", k); x.SetTexture("_OcclusionMap", k); x.EnableKeyword(u ? "_METALLICSPECGLOSSMAP" : "_METALLICGLOSSMAP"); x.EnableKeyword("_OCCLUSIONMAP"); x.SetFloat(u ? "_Smoothness" : "_GlossMapScale", 1); } else { x.SetFloat("_Metallic", m.metal); x.SetFloat(u ? "_Smoothness" : "_Glossiness", .6f); }
                if (lit) { x.EnableKeyword("_EMISSION"); x.SetTexture("_EmissionMap", e ? e : a); x.SetColor("_EmissionColor", shine); x.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive; }
                if (m.cut) { x.EnableKeyword("_ALPHATEST_ON"); x.SetFloat("_Cutoff", .4f); if (u) x.SetFloat("_AlphaClip", 1); else x.SetFloat("_Mode", 1); x.renderQueue = (int)RenderQueue.AlphaTest; } if (m.twoSided && u) x.SetFloat("_Cull", 0);
            }
            if (m.soft)      // falling water and its mist: seen through, no shadow of the cards
            {
                x.renderQueue = (int)RenderQueue.Transparent + (m.name.Contains("mist") ? 10 : 0); if (p != Pipe.BuiltIn) { x.SetFloat(p == Pipe.Urp ? "_Surface" : "_SurfaceType", 1); x.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); } else { x.SetFloat("_Mode", 2); x.EnableKeyword("_ALPHABLEND_ON"); }
                x.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha); x.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha); x.SetFloat("_ZWrite", 0); x.SetFloat(p == Pipe.BuiltIn ? "_Glossiness" : "_Smoothness", .25f); x.SetOverrideTag("RenderType", "Transparent"); x.SetShaderPassEnabled("ShadowCaster", false);
            }
            x.enableInstancing = true; EditorUtility.SetDirty(x); all[m.name] = x;
        }
        AssetDatabase.SaveAssets(); return all;
    }
    static void Remap(Dictionary<string, Material> all)
    {
        foreach (string f in Directory.GetFiles(Root + "/Models", "*.fbx"))
        {
            string q = f.Replace('\\', '/'); var i = AssetImporter.GetAtPath(q) as ModelImporter; if (!i) continue; bool any = false;
            foreach (var m in AssetDatabase.LoadAllAssetsAtPath(q).OfType<Material>()) if (all.TryGetValue(m.name, out var x)) { i.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), m.name), x); any = true; }
            if (any) i.SaveAndReimport();
        }
    }
    static GameObject Model(string n, Transform t, bool still = true)
    {
        var a = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Models/" + n + ".fbx"); if (!a) { Debug.LogWarning("Iroha Circuit: model missing: " + n); return null; }
        var o = (GameObject)PrefabUtility.InstantiatePrefab(a, t); if (still) foreach (var c in o.GetComponentsInChildren<Transform>()) GameObjectUtility.SetStaticEditorFlags(c.gameObject, StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.ReflectionProbeStatic | StaticEditorFlags.ContributeGI); return o;
    }

    static void AddLods(GameObject o, string n)
    {
        var r = new List<Renderer[]>(); foreach (string k in new[] { "_LOD0", "_LOD1", "_LOD2" }) { var t = o.transform.Find(n + k); if (t) r.Add(t.GetComponents<Renderer>()); } if (r.Count == 0) return;
        float[] at = r.Count == 3 ? new[] { .28f, .09f, .006f } : r.Count == 2 ? new[] { .12f, .008f } : new[] { .008f }; var l = o.GetComponent<LODGroup>(); if (!l) l = o.AddComponent<LODGroup>(); l.fadeMode = LODFadeMode.CrossFade; l.animateCrossFading = true; l.SetLODs(r.Select((x, i) => new LOD(at[i], x)).ToArray()); l.RecalculateBounds();
    }
    static byte[] Raw(string f) => File.ReadAllBytes(Root + "/Data/" + f);

    /// <summary>The mountain: heights, holes where the strips beside the road take over, four painted layers, all trees and plants.</summary>
    static Terrain Mountain(Transform top, Dictionary<string, Transform> kinds)
    {
        Land q = Read<Land>("land.json"); int n = q.resolution; var td = new TerrainData { heightmapResolution = n, name = "Iroha mountain" }; td.size = new Vector3(q.sizeX, q.height, q.sizeZ); AssetDatabase.CreateAsset(td, Root + "/IrohaMountain.asset");
        byte[] b = Raw("terrain_heights.bytes"); var h = new float[n, n]; for (int z = 0, i = 0; z < n; z++) for (int x = 0; x < n; x++, i += 2) h[z, x] = (b[i] | b[i + 1] << 8) / 65535f; td.SetHeights(0, 0, h);
        b = Raw("terrain_holes.bytes"); int m = n - 1; var on = new bool[m, m]; for (int z = 0; z < m; z++) for (int x = 0; x < m; x++) on[z, x] = (b[z * (m / 8) + (x >> 3)] >> (x & 7) & 1) == 0; td.SetHoles(0, 0, on);
        var ls = new TerrainLayer[q.layers.Length]; for (int k = 0; k < ls.Length; k++) { ls[k] = new TerrainLayer { diffuseTexture = Tex(q.layers[k] + "_BaseColor"), normalMapTexture = Tex(q.layers[k] + "_Normal"), tileSize = Vector2.one * q.tiles[k], smoothness = .1f, name = q.layers[k] }; AssetDatabase.CreateAsset(ls[k], Root + "/Materials/Layer_" + q.layers[k] + ".terrainlayer"); }
        td.terrainLayers = ls; const int A = 1024; td.alphamapResolution = A; b = Raw("terrain_layers.bytes"); var w = new float[A, A, 4]; for (int z = 0, i = 0; z < A; z++) for (int x = 0; x < A; x++) for (int k = 0; k < 4; k++, i++) w[z, x, k] = b[i] / 255f; td.SetAlphamaps(0, 0, w);
        if (!AssetDatabase.IsValidFolder(Root + "/Prefabs")) AssetDatabase.CreateFolder(Root, "Prefabs"); var protos = new List<TreePrototype>(); var slot = new int[q.plants.Length];
        for (int k = 0; k < slot.Length; k++)
        {
            slot[k] = -1; if (!kinds.TryGetValue(q.plants[k], out var src)) continue; var o = UnityEngine.Object.Instantiate(src.gameObject); o.name = q.plants[k]; if (o.transform.childCount == 0) { var c = UnityEngine.Object.Instantiate(src.gameObject, o.transform); c.name = o.name + "_LOD0"; UnityEngine.Object.DestroyImmediate(o.GetComponent<MeshRenderer>()); UnityEngine.Object.DestroyImmediate(o.GetComponent<MeshFilter>()); }
            AddLods(o, o.name); slot[k] = protos.Count; protos.Add(new TreePrototype { prefab = PrefabUtility.SaveAsPrefabAsset(o, Root + "/Prefabs/" + o.name + ".prefab"), bendFactor = 0 }); UnityEngine.Object.DestroyImmediate(o);
        }
        td.treePrototypes = protos.ToArray(); td.RefreshPrototypes(); b = Raw("plants.bytes"); var f = new float[b.Length / 4]; Buffer.BlockCopy(b, 0, f, 0, b.Length); var all = new List<TreeInstance>(q.count);
        for (int i = 0; i + 5 < f.Length; i += 6) { int s = slot[(int)f[i + 5]]; if (s >= 0) all.Add(new TreeInstance { position = new Vector3(f[i], f[i + 1], f[i + 2]), rotation = f[i + 3], widthScale = f[i + 4], heightScale = f[i + 4], color = Color.white, lightmapColor = Color.white, prototypeIndex = s }); }
        td.SetTreeInstances(all.ToArray(), false); var g = Terrain.CreateTerrainGameObject(td); g.name = "Mountain"; g.transform.SetParent(top, false); g.transform.localPosition = new Vector3(q.x, q.low, q.z); var t = g.GetComponent<Terrain>(); var rp = GraphicsSettings.currentRenderPipeline; if (rp && rp.defaultTerrainMaterial) t.materialTemplate = rp.defaultTerrainMaterial;
        t.treeDistance = 1500; t.treeMaximumFullLODCount = 4000; t.heightmapPixelError = 4; t.basemapDistance = 400; t.drawInstanced = true; EditorUtility.SetDirty(td); return t;
    }

    [MenuItem("Iroha Circuit/Put in the cars, a walker and the camera")] static void Play()
    {
        var course = UnityEngine.Object.FindObjectOfType<IrohaCourse>(); if (!course) { EditorUtility.DisplayDialog("Iroha Circuit", "Build the scene first.", "OK"); return; }
        var old = GameObject.Find("Iroha Play"); if (old) Undo.DestroyObjectImmediate(old); var top = new GameObject("Iroha Play"); Undo.RegisterCreatedObjectUndo(top, "Iroha Play"); var cars = new List<IrohaCar>();
        foreach (var d in IrohaCarData.All())
        {
            string file = AssetDatabase.FindAssets(d.model + " t:Model").Select(AssetDatabase.GUIDToAssetPath).OrderBy(q => Ours(q) ? 0 : 1).FirstOrDefault(q => Path.GetFileNameWithoutExtension(q) == d.model); if (file == null) { Debug.LogWarning("Iroha Circuit: car model not found: " + d.model); continue; }
            if (Ours(file)) CarMaterials(file); var root = new GameObject("Car " + d.model); root.transform.SetParent(top.transform, false); var o = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(file), root.transform); o.transform.localPosition = Vector3.zero; o.transform.localRotation = Quaternion.identity;
            if (!o.GetComponent<LODGroup>() && !o.GetComponentInChildren<LODGroup>()) { var all = o.GetComponentsInChildren<Renderer>(); var g = o.AddComponent<LODGroup>(); g.SetLODs(new[] { "_LOD0", "_LOD1", "_LOD2" }.Select((e, i) => new LOD(new[] { .35f, .08f, .004f }[i], all.Where(r => r.name.EndsWith(e)).ToArray())).ToArray()); g.RecalculateBounds(); }
            var box = root.AddComponent<BoxCollider>(); box.center = new Vector3(0, .72f, (d.front - d.rear) / 2); box.size = new Vector3(d.halfWidth * 2, 1.05f, d.front + d.rear); root.transform.position = course.Point(START, -1.6f); root.transform.rotation = Quaternion.LookRotation(course.Forward(START));
            var car = root.AddComponent<IrohaCar>(); car.course = course; car.data = d; car.body = o.transform; car.startAt = START; root.AddComponent<IrohaLapTimer>().course = course; cars.Add(car);
        }
        if (cars.Count == 0) { EditorUtility.DisplayDialog("Iroha Circuit", "No car model found. Put the folder Cars (CRZ_GT300, VEMAC_RD350R, TOYOTA_TS010) into Assets.", "OK"); return; }
        var man = new GameObject("Walker"); man.transform.SetParent(top.transform, false); man.transform.position = course.Point(START - 7, -.4f); var w = man.AddComponent<IrohaWalker>(); w.course = course;
        foreach (var c in UnityEngine.Object.FindObjectsOfType<Camera>()) if (c.CompareTag("MainCamera")) c.gameObject.SetActive(false); var eye = new GameObject("Camera") { tag = "MainCamera" }; eye.transform.SetParent(top.transform, false); var cam = eye.AddComponent<Camera>(); cam.allowHDR = true; eye.AddComponent<AudioListener>();
        var sound = new GameObject("Sound"); sound.transform.SetParent(eye.transform, false); sound.AddComponent<AudioSource>(); var snd = sound.AddComponent<IrohaSound>(); var play = eye.AddComponent<IrohaPlay>(); play.course = course; play.cars = cars.ToArray(); play.walker = w; play.sound = snd; Look(top.transform, eye); Selection.activeGameObject = eye; Debug.Log("Iroha Circuit: ready. Press Play, click into the picture: 1 walk, 2 drive.");
    }
    static Type Kind(string n) => AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType(n)).FirstOrDefault(t => t != null);
    /// <summary>Picture effects of URP: tone curve, glow, vignette, a little grain. Looked up by name, so that this file also compiles without URP.</summary>
    static void Look(Transform top, GameObject eye)
    {
        if (Now != Pipe.Urp) return; const string U = "UnityEngine.Rendering.Universal.";
        try
        {
            string f = Root + "/Look.asset"; AssetDatabase.DeleteAsset(f); Type profile = Kind("UnityEngine.Rendering.VolumeProfile"), volume = Kind("UnityEngine.Rendering.Volume"); var p = ScriptableObject.CreateInstance(profile); AssetDatabase.CreateAsset(p, f);
            Action<string, object[]> add = (name, v) =>
            {
                var c = (ScriptableObject)profile.GetMethod("Add", new[] { typeof(Type), typeof(bool) }).Invoke(p, new object[] { Kind(U + name), false }); c.name = name; AssetDatabase.AddObjectToAsset(c, p);
                for (int i = 0; i < v.Length; i += 2) { object q = c.GetType().GetField((string)v[i]).GetValue(c); var set = q.GetType().GetMethod("Override"); Type t = set.GetParameters()[0].ParameterType; set.Invoke(q, new[] { t.IsEnum ? Enum.ToObject(t, v[i + 1]) : Convert.ChangeType(v[i + 1], t) }); }
            };
            add("Tonemapping", new object[] { "mode", 2 }); add("Bloom", new object[] { "threshold", .95f, "intensity", .2f, "scatter", .7f }); add("ColorAdjustments", new object[] { "contrast", 8f, "saturation", 4f }); add("Vignette", new object[] { "intensity", .22f, "smoothness", .4f }); add("FilmGrain", new object[] { "intensity", .12f }); add("ChromaticAberration", new object[] { "intensity", .05f }); add("MotionBlur", new object[] { "intensity", .12f });
            EditorUtility.SetDirty(p); AssetDatabase.SaveAssets(); var o = new GameObject("Look"); o.transform.SetParent(top, false); var comp = o.AddComponent(volume); volume.GetField("sharedProfile").SetValue(comp, p);
            Type data = Kind(U + "UniversalAdditionalCameraData"); var cam = eye.AddComponent(data); data.GetProperty("renderPostProcessing").SetValue(cam, true);
        }
        catch (Exception e) { Debug.LogWarning("Iroha Circuit: picture effects not set, add a Global Volume by hand (Tonemapping ACES, Bloom, Vignette). " + e.Message); }
    }
    const float START = 15797;
    /// <summary>The seven materials of a car, for the render pipeline in use.</summary>
    static void CarMaterials(string file)
    {
        var imp = AssetImporter.GetAtPath(file) as ModelImporter; string at = Path.GetDirectoryName(file).Replace('\\', '/'); Pipe p = Now; var sh = Shader.Find(p == Pipe.BuiltIn ? "Standard" : p == Pipe.Hdrp ? "HDRP/Lit" : "Universal Render Pipeline/Lit"); if (!AssetDatabase.IsValidFolder(at + "/Materials")) AssetDatabase.CreateFolder(at, "Materials");
        foreach (var m in AssetDatabase.LoadAllAssetsAtPath(file).OfType<Material>().Select(q => q.name).Distinct().ToArray())
        {
            string f = at + "/Materials/" + m + ".mat"; var x = AssetDatabase.LoadAssetAtPath<Material>(f); if (!x) { x = new Material(sh); AssetDatabase.CreateAsset(x, f); } else x.shader = sh; var a = AssetDatabase.LoadAssetAtPath<Texture2D>(at + "/Textures/" + m + ".png"); var k = AssetDatabase.LoadAssetAtPath<Texture2D>(at + "/Textures/" + m + "_Mask.png"); bool glass = m.EndsWith("Glass"), cut = m.EndsWith("Grille"), lamp = m.EndsWith("Light");
            x.SetTexture(p == Pipe.Hdrp ? "_BaseColorMap" : p == Pipe.Urp ? "_BaseMap" : "_MainTex", a); x.SetColor(p == Pipe.BuiltIn ? "_Color" : "_BaseColor", glass ? new Color(.05f, .06f, .07f, .45f) : lamp ? (m.Contains("Tail") ? new Color(.45f, .02f, .02f) : new Color(.8f, .82f, .85f)) : Color.white); float smooth = m.EndsWith("Carbon") ? .72f : glass ? .95f : lamp ? .85f : .6f; x.SetFloat(p == Pipe.BuiltIn ? "_Glossiness" : "_Smoothness", smooth);
            if (k) { if (p == Pipe.Hdrp) { x.SetTexture("_MaskMap", k); x.EnableKeyword("_MASKMAP"); } else { x.SetTexture("_MetallicGlossMap", k); x.SetTexture("_OcclusionMap", k); x.EnableKeyword(p == Pipe.Urp ? "_METALLICSPECGLOSSMAP" : "_METALLICGLOSSMAP"); x.EnableKeyword("_OCCLUSIONMAP"); x.SetFloat(p == Pipe.Urp ? "_Smoothness" : "_GlossMapScale", 1); } }
            if (m.EndsWith("Paint") && p == Pipe.Hdrp) { x.SetFloat("_CoatMask", 1); x.EnableKeyword("_MATERIAL_FEATURE_CLEAR_COAT"); }
            if (cut) { x.renderQueue = (int)RenderQueue.AlphaTest; if (p == Pipe.Hdrp) { x.SetFloat("_AlphaCutoffEnable", 1); x.SetFloat("_AlphaCutoff", .4f); } else { x.EnableKeyword("_ALPHATEST_ON"); x.SetFloat("_Cutoff", .4f); if (p == Pipe.Urp) x.SetFloat("_AlphaClip", 1); else x.SetFloat("_Mode", 1); } }
            if (glass) { x.renderQueue = (int)RenderQueue.Transparent; if (p != Pipe.BuiltIn) { x.SetFloat(p == Pipe.Urp ? "_Surface" : "_SurfaceType", 1); x.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); } else x.SetFloat("_Mode", 3); x.SetFloat("_SrcBlend", (float)BlendMode.One); x.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha); x.SetFloat("_ZWrite", 0); x.EnableKeyword("_ALPHAPREMULTIPLY_ON"); x.SetOverrideTag("RenderType", "Transparent"); }
            if (lamp) { x.EnableKeyword("_EMISSION"); x.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive; x.SetColor("_EmissionColor", Color.black); } EditorUtility.SetDirty(x); imp.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), m), x);
        }
        imp.SaveAndReimport();
    }
    [MenuItem("Iroha Circuit/Build scene")] static void Build()
    {
        try
        {
            EditorUtility.DisplayProgressBar("Iroha Circuit", "Materials", .1f); var all = Materials(); Remap(all);
            var old = GameObject.Find("Iroha Circuit"); if (old) Undo.DestroyObjectImmediate(old); var top = new GameObject("Iroha Circuit"); Undo.RegisterCreatedObjectUndo(top, "Iroha Circuit"); Transform t = top.transform;
            EditorUtility.DisplayProgressBar("Iroha Circuit", "Road", .3f); foreach (string n in new[] { "Ground", "Landmarks" }) { var o = Model(n, t); if (o) foreach (var f in o.GetComponentsInChildren<MeshFilter>()) { f.gameObject.AddComponent<MeshCollider>().sharedMesh = f.sharedMesh; if (f.name == "falls") f.gameObject.AddComponent<IrohaFalls>(); } }
            var lib = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Models/Props.fbx"); var kinds = new Dictionary<string, Transform>(); if (lib) foreach (Transform c in lib.transform) kinds[c.name] = c;
            EditorUtility.DisplayProgressBar("Iroha Circuit", "Mountain and forest", .5f); Mountain(t, kinds);
            EditorUtility.DisplayProgressBar("Iroha Circuit", "Things beside the road", .75f); var group = new GameObject("Props").transform; group.SetParent(t, false);
            foreach (var p in Read<Props>("props.json").items)
            {
                if (!kinds.TryGetValue(p.name, out var src)) continue; var g = new GameObject(p.name).transform; g.SetParent(group, false);
                for (int i = 0; i + 4 < p.at.Length; i += 5) { var o = UnityEngine.Object.Instantiate(src.gameObject, g); o.name = p.name; o.transform.localPosition = new Vector3(p.at[i], p.at[i + 1], p.at[i + 2]); o.transform.localRotation = Quaternion.Euler(0, p.at[i + 3], 0); o.transform.localScale = Vector3.one * p.at[i + 4]; AddLods(o, p.name); }
            }
            EditorUtility.DisplayProgressBar("Iroha Circuit", "Light", .9f); var course = top.AddComponent<IrohaCourse>(); course.data = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/Data/course.json"); Land q = Read<Land>("land.json");
            foreach (var l in UnityEngine.Object.FindObjectsOfType<Light>()) if (l.type == LightType.Directional) l.gameObject.SetActive(false);
            var sun = new GameObject("Morning sun").AddComponent<Light>(); sun.transform.SetParent(t, false); sun.type = LightType.Directional; sun.transform.rotation = Quaternion.LookRotation(-new Vector3(q.sunX, q.sunY, q.sunZ)); sun.color = new Color(q.sunR, q.sunG, q.sunB).gamma; sun.intensity = Now == Pipe.Hdrp ? 60000 : 2.6f; sun.shadows = LightShadows.Soft; RenderSettings.sun = sun;
            var lamps = new GameObject("Tunnel lamps").transform; lamps.SetParent(t, false); foreach (var l in Read<Lamps>("lights.json").items) { var o = new GameObject(l.kind); o.transform.SetParent(lamps, false); o.transform.localPosition = new Vector3(l.x, l.y, l.z); var k = o.AddComponent<Light>(); k.type = LightType.Point; k.color = new Color(l.r, l.g, l.b).gamma; k.intensity = Now == Pipe.Hdrp ? l.power * 4 : Mathf.Clamp(l.power / 40, .3f, 12); k.range = Mathf.Clamp(Mathf.Sqrt(l.power) * 1.6f, 5, 25); k.shadows = LightShadows.None; }
            var sky = Tex("Sky"); if (sky) { var x = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Materials/SkyBox.mat"); if (!x) { x = new Material(Shader.Find("Skybox/Panoramic")); AssetDatabase.CreateAsset(x, Root + "/Materials/SkyBox.mat"); } x.SetTexture("_MainTex", sky); x.SetFloat("_Exposure", 1.1f); RenderSettings.skybox = x; }
            RenderSettings.ambientMode = AmbientMode.Skybox; RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared; RenderSettings.fogDensity = .00055f; RenderSettings.fogColor = new Color(.62f, .66f, .72f); DynamicGI.UpdateEnvironment(); AssetDatabase.SaveAssets();
            Selection.activeGameObject = top; Debug.Log("Iroha Circuit: done.");
        }
        finally { EditorUtility.ClearProgressBar(); }
    }
}
