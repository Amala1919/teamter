// Menu "Ginza Circuit": makes the materials for the render pipeline in use, sets up the import, builds the scene.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

public class GinzaCircuitBuilder : AssetPostprocessor
{
    [Serializable] class Mat { public string name, kind, a, n, m, e; public float r, g, b, glow, porous, metal; public bool ground, cut, twoSided; }
    [Serializable] class Mats { public Mat[] items; }
    [Serializable] class Prop { public string name; public float[] at; }          // x y z yaw scale, one after the other
    [Serializable] class Props { public Prop[] items; }
    [Serializable] class Lamp { public string kind; public float x, y, z, dx, dy, dz, r, g, b, power, angle; }
    [Serializable] class Lamps { public Lamp[] items; }
    [Serializable] class Range { public float gain_sky, gain_lamp, field_x, field_z, field_w, field_h; }

    static string root;
    static string Root { get { if (string.IsNullOrEmpty(root) || !AssetDatabase.IsValidFolder(root)) { string g = AssetDatabase.FindAssets("GinzaCircuitBuilder t:MonoScript").First(); root = Path.GetDirectoryName(Path.GetDirectoryName(AssetDatabase.GUIDToAssetPath(g))).Replace('\\', '/'); } return root; } }
    static T Read<T>(string f) => JsonUtility.FromJson<T>(File.ReadAllText(Root + "/Data/" + f));
    static bool Ours(string p) => p.Contains("/GinzaCircuit/");

    void OnPreprocessModel()
    {
        if (!Ours(assetPath)) return; var i = (ModelImporter)assetImporter; i.materialImportMode = ModelImporterMaterialImportMode.ImportStandard; i.importNormals = ModelImporterNormals.Import; i.importTangents = ModelImporterTangents.CalculateMikk; i.isReadable = assetPath.EndsWith("Collision.fbx"); i.indexFormat = ModelImporterIndexFormat.UInt32; i.importCameras = i.importLights = i.importAnimation = false; i.meshCompression = ModelImporterMeshCompression.Off;
    }
    void OnPreprocessTexture()
    {
        if (!Ours(assetPath)) return; var i = (TextureImporter)assetImporter; string f = Path.GetFileNameWithoutExtension(assetPath);
        if (f.EndsWith("_Normal")) i.textureType = TextureImporterType.NormalMap;
        bool light = f.StartsWith("lm_") || f.StartsWith("field_"); if (f.EndsWith("_Mask") || light) i.sRGBTexture = false;
        if (light) { i.wrapMode = TextureWrapMode.Clamp; i.mipmapEnabled = false; i.textureCompression = TextureImporterCompression.CompressedHQ; }
        i.maxTextureSize = 4096; i.anisoLevel = 8; i.streamingMipmaps = !light; if (f.StartsWith("field_")) i.npotScale = TextureImporterNPOTScale.None;
    }

    static Texture2D Tex(string n) { if (string.IsNullOrEmpty(n)) return null; foreach (string e in new[] { ".jpg", ".png" }) { var t = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Textures/" + n + e); if (t) return t; } Debug.LogWarning("Ginza Circuit: picture missing: " + n); return null; }
    enum Pipe { BuiltIn, Urp, Hdrp }
    static Pipe Now { get { var p = GraphicsSettings.currentRenderPipeline; if (!p) return Pipe.BuiltIn; return p.GetType().Name.Contains("HD") ? Pipe.Hdrp : Pipe.Urp; } }

    static Dictionary<string, Material> Materials(bool own)
    {
        string dir = Root + "/Materials"; if (!AssetDatabase.IsValidFolder(dir)) AssetDatabase.CreateFolder(Root, "Materials"); Pipe p = Now; var all = new Dictionary<string, Material>();
        Shader sh = p == Pipe.BuiltIn ? Shader.Find("Standard") : p == Pipe.Hdrp ? Shader.Find("HDRP/Lit") : own ? Shader.Find("GinzaCircuit/Street (URP)") : Shader.Find("Universal Render Pipeline/Lit"); if (!sh) throw new Exception("Ginza Circuit: shader not found");
        foreach (Mat m in Read<Mats>("materials.json").items)
        {
            string f = dir + "/" + m.name + ".mat"; var x = AssetDatabase.LoadAssetAtPath<Material>(f); if (!x) { x = new Material(sh); AssetDatabase.CreateAsset(x, f); } else x.shader = sh;
            Texture2D a = Tex(m.a), n = Tex(m.n), k = Tex(m.m), e = Tex(m.e); var tint = new Color(m.r, m.g, m.b, 1); bool lit = m.glow > 0 || e; Color shine = e ? Color.white * 2 : tint * m.glow;
            Color c = tint.maxColorComponent > 1 ? tint / tint.maxColorComponent : tint; c = c.gamma; c.a = 1;       // the lists hold linear values
            if (p == Pipe.Hdrp)
            {
                x.SetTexture("_BaseColorMap", a); x.SetColor("_BaseColor", c); if (n) x.SetTexture("_NormalMap", n); if (k) x.SetTexture("_MaskMap", k); else x.SetFloat("_Smoothness", .6f);
                if (lit) { x.SetTexture("_EmissiveColorMap", e ? e : a); x.SetColor("_EmissiveColor", shine * 100); }   // 1 = 100 cd/m2
                if (m.cut) { x.SetFloat("_AlphaCutoffEnable", 1); x.SetFloat("_AlphaCutoff", .4f); } if (m.twoSided) x.SetFloat("_DoubleSidedEnable", 1);
            }
            else if (p == Pipe.Urp && own)
            {
                x.SetTexture("_BaseMap", a); x.SetColor("_BaseColor", tint.gamma); if (n) x.SetTexture("_BumpMap", n); if (k) x.SetTexture("_MaskMap", k); if (e) x.SetTexture("_GlowMap", e); x.SetFloat("_Glow", m.glow); x.SetFloat("_Porous", m.porous); x.SetFloat("_GroundLike", m.ground ? 1 : 0); x.SetFloat("_Cull", m.twoSided ? 0 : 2);
                x.SetFloat("_AlphaClip", m.cut ? 1 : 0); CoreUtils.SetKeyword(x, "_ALPHATEST_ON", m.cut); if (m.cut) x.renderQueue = (int)RenderQueue.AlphaTest;
            }
            else
            {
                bool u = p == Pipe.Urp; x.SetTexture(u ? "_BaseMap" : "_MainTex", a); x.SetColor(u ? "_BaseColor" : "_Color", c); if (n) { x.SetTexture("_BumpMap", n); x.EnableKeyword("_NORMALMAP"); }
                if (k) { x.SetTexture("_MetallicGlossMap", k); x.SetTexture("_OcclusionMap", k); x.EnableKeyword(u ? "_METALLICSPECGLOSSMAP" : "_METALLICGLOSSMAP"); x.EnableKeyword("_OCCLUSIONMAP"); x.SetFloat(u ? "_Smoothness" : "_GlossMapScale", 1); } else { x.SetFloat("_Metallic", m.metal); x.SetFloat(u ? "_Smoothness" : "_Glossiness", .6f); }
                if (lit) { x.EnableKeyword("_EMISSION"); x.SetTexture("_EmissionMap", e ? e : a); x.SetColor("_EmissionColor", shine); x.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive; }
                if (m.cut) { x.EnableKeyword("_ALPHATEST_ON"); x.SetFloat("_Cutoff", .4f); if (u) x.SetFloat("_AlphaClip", 1); else x.SetFloat("_Mode", 1); x.renderQueue = (int)RenderQueue.AlphaTest; } if (m.twoSided && u) x.SetFloat("_Cull", 0);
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
        var a = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Models/" + n + ".fbx"); if (!a) { Debug.LogWarning("Ginza Circuit: model missing: " + n); return null; }
        var o = (GameObject)PrefabUtility.InstantiatePrefab(a, t); if (still) foreach (var c in o.GetComponentsInChildren<Transform>()) GameObjectUtility.SetStaticEditorFlags(c.gameObject, StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.ReflectionProbeStatic | StaticEditorFlags.ContributeGI); return o;
    }

    [MenuItem("Ginza Circuit/1. Build scene (URP: with the computed light)")] static void Own() => Build(true);
    [MenuItem("Ginza Circuit/2. Build scene (standard materials)")] static void Plain() => Build(false);
    [MenuItem("Ginza Circuit/3. Put in the cars, a walker and the camera")] static void Play()
    {
        var course = UnityEngine.Object.FindObjectOfType<GinzaCourse>(); if (!course) { EditorUtility.DisplayDialog("Ginza Circuit", "Build the scene first (menu 1 or 2).", "OK"); return; }
        var old = GameObject.Find("Ginza Play"); if (old) Undo.DestroyObjectImmediate(old); var top = new GameObject("Ginza Play"); Undo.RegisterCreatedObjectUndo(top, "Ginza Play"); var cars = new List<GinzaCar>();
        foreach (var d in GinzaCarData.All())
        {
            string file = AssetDatabase.FindAssets(d.model + " t:Model").Select(AssetDatabase.GUIDToAssetPath).OrderBy(q => Ours(q) ? 0 : 1).FirstOrDefault(q => Path.GetFileNameWithoutExtension(q) == d.model); if (file == null) { Debug.LogWarning("Ginza Circuit: car model not found: " + d.model); continue; }
            if (Ours(file)) CarMaterials(file); var root = new GameObject("Car " + d.model); root.transform.SetParent(top.transform, false); var o = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(file), root.transform); o.transform.localPosition = Vector3.zero; o.transform.localRotation = Quaternion.identity;
            if (!o.GetComponent<LODGroup>() && !o.GetComponentInChildren<LODGroup>()) { var all = o.GetComponentsInChildren<Renderer>(); var g = o.AddComponent<LODGroup>(); g.SetLODs(new[] { "_LOD0", "_LOD1", "_LOD2" }.Select((e, i) => new LOD(new[] { .35f, .08f, .004f }[i], all.Where(r => r.name.EndsWith(e)).ToArray())).ToArray()); g.RecalculateBounds(); }
            var box = root.AddComponent<BoxCollider>(); box.center = new Vector3(0, .72f, (d.front - d.rear) / 2); box.size = new Vector3(d.halfWidth * 2, 1.05f, d.front + d.rear); root.transform.position = course.Point(START, -1.6f); root.transform.rotation = Quaternion.LookRotation(course.Forward(START));
            var car = root.AddComponent<GinzaCar>(); car.course = course; car.data = d; car.body = o.transform; car.startAt = START; root.AddComponent<GinzaLapTimer>().course = course; cars.Add(car);
        }
        if (cars.Count == 0) { EditorUtility.DisplayDialog("Ginza Circuit", "No car model found. Put the folder Cars (CRZ_GT300, VEMAC_RD350R, TOYOTA_TS010) into Assets.", "OK"); return; }
        var man = new GameObject("Walker"); man.transform.SetParent(top.transform, false); man.transform.position = course.Point(START - 7, -.4f); var w = man.AddComponent<GinzaWalker>(); w.course = course;
        foreach (var c in UnityEngine.Object.FindObjectsOfType<Camera>()) if (c.CompareTag("MainCamera")) c.gameObject.SetActive(false); var eye = new GameObject("Camera") { tag = "MainCamera" }; eye.transform.SetParent(top.transform, false); var cam = eye.AddComponent<Camera>(); cam.allowHDR = true; eye.AddComponent<AudioListener>();
        var sound = new GameObject("Sound"); sound.transform.SetParent(eye.transform, false); sound.AddComponent<AudioSource>(); var snd = sound.AddComponent<GinzaSound>(); var play = eye.AddComponent<GinzaPlay>(); play.course = course; play.cars = cars.ToArray(); play.walker = w; play.sound = snd; Look(top.transform, eye); Selection.activeGameObject = eye; Debug.Log("Ginza Circuit: ready. Press Play, click into the picture: 1 walk, 2 drive.");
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
            add("Tonemapping", new object[] { "mode", 2 }); add("Bloom", new object[] { "threshold", .95f, "intensity", .35f, "scatter", .7f }); add("ColorAdjustments", new object[] { "contrast", 8f, "saturation", 4f }); add("Vignette", new object[] { "intensity", .22f, "smoothness", .4f }); add("FilmGrain", new object[] { "intensity", .12f }); add("ChromaticAberration", new object[] { "intensity", .05f }); add("MotionBlur", new object[] { "intensity", .12f });
            EditorUtility.SetDirty(p); AssetDatabase.SaveAssets(); var o = new GameObject("Look"); o.transform.SetParent(top, false); var comp = o.AddComponent(volume); volume.GetField("sharedProfile").SetValue(comp, p);
            Type data = Kind(U + "UniversalAdditionalCameraData"); var cam = eye.AddComponent(data); data.GetProperty("renderPostProcessing").SetValue(cam, true);
        }
        catch (Exception e) { Debug.LogWarning("Ginza Circuit: picture effects not set, add a Global Volume by hand (Tonemapping ACES, Bloom, Vignette). " + e.Message); }
    }
    const float START = 2286;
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
    static void Build(bool own)
    {
        own &= Now == Pipe.Urp;
        try
        {
            EditorUtility.DisplayProgressBar("Ginza Circuit", "Materials", .1f); var all = Materials(own); Remap(all);
            var old = GameObject.Find("Ginza Circuit"); if (old) Undo.DestroyObjectImmediate(old); var top = new GameObject("Ginza Circuit"); Undo.RegisterCreatedObjectUndo(top, "Ginza Circuit"); Transform t = top.transform;
            EditorUtility.DisplayProgressBar("Ginza Circuit", "Street and buildings", .4f); foreach (string n in new[] { "Ground", "Fronts", "Landmarks", "Background" }) Model(n, t);
            var col = Model("Collision", t, false); if (col) foreach (var f in col.GetComponentsInChildren<MeshFilter>()) { f.gameObject.AddComponent<MeshCollider>().sharedMesh = f.sharedMesh; var r = f.GetComponent<MeshRenderer>(); if (r) r.enabled = false; }
            EditorUtility.DisplayProgressBar("Ginza Circuit", "Things in the street", .6f); var lib = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Models/Props.fbx");
            if (lib)
            {
                var kinds = new Dictionary<string, Transform>(); foreach (Transform c in lib.transform) kinds[c.name] = c; var group = new GameObject("Props").transform; group.SetParent(t, false);
                foreach (var p in Read<Props>("props.json").items)
                {
                    if (!kinds.TryGetValue(p.name, out var src)) continue; var g = new GameObject(p.name).transform; g.SetParent(group, false);
                    for (int i = 0; i + 4 < p.at.Length; i += 5)
                    {
                        var o = UnityEngine.Object.Instantiate(src.gameObject, g); o.name = p.name; o.transform.localPosition = new Vector3(p.at[i], p.at[i + 1], p.at[i + 2]); o.transform.localRotation = Quaternion.Euler(0, p.at[i + 3], 0); o.transform.localScale = Vector3.one * p.at[i + 4];
                        var near = o.transform.Find(p.name + "_LOD0"); var far = o.transform.Find(p.name + "_LOD1"); if (near && far) { var l = o.AddComponent<LODGroup>(); l.SetLODs(new[] { new LOD(.12f, near.GetComponents<Renderer>()), new LOD(.008f, far.GetComponents<Renderer>()) }); l.RecalculateBounds(); }
                    }
                }
            }
            EditorUtility.DisplayProgressBar("Ginza Circuit", "Light", .85f); var course = top.AddComponent<GinzaCourse>(); course.data = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/Data/course.json");
            if (own) { var g = top.AddComponent<GinzaLight>(); var r = Read<Range>("light.json"); g.sky = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Light/lm_sky.jpg"); g.lamp = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Light/lm_lamp.jpg"); g.fieldSky = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Light/field_sky.png"); g.fieldLamp = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Light/field_lamp.png"); g.fieldArea = new Vector4(r.field_x, r.field_z, r.field_w, r.field_h); g.skyRange = r.gain_sky; g.lampRange = r.gain_lamp; g.Apply(); }
            var lamps = new GameObject(own ? "Lamps (off: their light is already in the pictures)" : "Lamps").transform; lamps.SetParent(t, false);
            foreach (var l in Read<Lamps>("lights.json").items)
            {
                var o = new GameObject(l.kind); o.transform.SetParent(lamps, false); o.transform.localPosition = new Vector3(l.x, l.y, l.z); var q = o.AddComponent<Light>(); q.type = l.angle > 0 ? LightType.Spot : LightType.Point; if (l.angle > 0) { q.spotAngle = Mathf.Min(l.angle, 170); o.transform.localRotation = Quaternion.LookRotation(new Vector3(l.dx, l.dy, l.dz)); }
                q.color = new Color(l.r, l.g, l.b).gamma; q.intensity = Now == Pipe.Hdrp ? l.power * 4 : Mathf.Clamp(l.power / 40, .3f, 30); q.range = Mathf.Clamp(Mathf.Sqrt(l.power) * 1.6f, 5, 40); q.lightmapBakeType = LightmapBakeType.Baked; q.shadows = LightShadows.Soft;
            }
            lamps.gameObject.SetActive(!own);
            var sky = Tex("Sky"); if (sky) { var x = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Materials/GC_SkyBox.mat"); var s = Shader.Find("Skybox/Panoramic"); if (!x) { x = new Material(s); AssetDatabase.CreateAsset(x, Root + "/Materials/GC_SkyBox.mat"); } x.SetTexture("_MainTex", sky); x.SetFloat("_Exposure", 1.2f); RenderSettings.skybox = x; }
            RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = own ? new Color(.30f, .34f, .42f) : new Color(.20f, .27f, .40f); RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared; RenderSettings.fogDensity = .0016f; RenderSettings.fogColor = new Color(.34f, .40f, .52f);
            var probes = new GameObject("Reflection probes").transform; probes.SetParent(t, false); for (int s = 0; s < course.Length; s += 60) { var o = new GameObject("Probe " + s); o.transform.SetParent(probes, false); o.transform.position = course.Point(s) + Vector3.up * 2.5f; o.transform.rotation = Quaternion.identity; var r = o.AddComponent<ReflectionProbe>(); r.size = new Vector3(80, 60, 80); r.boxProjection = true; r.resolution = 256; r.mode = ReflectionProbeMode.Baked; r.farClipPlane = 400; }
            Selection.activeGameObject = top; Debug.Log("Ginza Circuit: done. Now bake the reflection probes: Window > Rendering > Lighting > Generate Lighting.");
        }
        finally { EditorUtility.ClearProgressBar(); }
    }
}
