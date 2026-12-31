using System;
using UnityEngine;

/// <summary>The lap as numbers: s = metres from the start line in driving direction, d = metres to the left of the centre line.</summary>
public class IrohaCourse : MonoBehaviour, IIrohaLap
{
    [Serializable] class Rows { public float[] x, y, z, leftX, leftZ, half, barrierLeft, barrierRight, lineD, lineSpeed; }
    public TextAsset data;                 // Data/course.json
    Rows r;
    Rows R { get { if (r == null) r = JsonUtility.FromJson<Rows>(data.text); return r; } }
    public int Length => R.x.Length;       // one row per metre
    static float Lerp(float[] a, float s) { int n = a.Length; s = Mathf.Repeat(s, n); int i = (int)s % n; return Mathf.Lerp(a[i], a[(i + 1) % n], s - Mathf.Floor(s)); }
    public Vector3 Left(float s) => new Vector3(Lerp(R.leftX, s), 0, Lerp(R.leftZ, s)).normalized;
    public Vector3 Forward(float s) { Vector3 l = Left(s); return new Vector3(l.z, 0, -l.x); }
    public Vector3 Point(float s, float d = 0) => transform.TransformPoint(new Vector3(Lerp(R.x, s), Lerp(R.y, s), Lerp(R.z, s)) + Left(s) * d);
    public float HalfWidth(float s) => Lerp(R.half, s);
    /// <summary>Racing line: place across the track, and speed in m/s on the wet road.</summary>
    public float LineD(float s) => Lerp(R.lineD, s);
    public float LineSpeed(float s) => Lerp(R.lineSpeed, s);
    /// <summary>Nearest place on the lap. Give the last s to search near it only (cheap, for every frame).</summary>
    public void Nearest(Vector3 world, out float s, out float d, float last = -1)
    {
        Vector3 p = transform.InverseTransformPoint(world); int n = Length, best = 0; float m = float.MaxValue; int a = last < 0 ? 0 : (int)last - 40, b = last < 0 ? n : (int)last + 40;
        for (int k = a; k < b; k++) { int i = ((k % n) + n) % n; float q = (R.x[i] - p.x) * (R.x[i] - p.x) + (R.z[i] - p.z) * (R.z[i] - p.z); if (q < m) { m = q; best = i; } }
        Vector3 v = p - new Vector3(R.x[best], p.y, R.z[best]); s = Mathf.Repeat(best + Vector3.Dot(v, Forward(best)), n); d = Vector3.Dot(v, Left(best));
    }
    public float BarrierLeft(float s) => Lerp(R.barrierLeft, s);
    public float BarrierRight(float s) => Lerp(R.barrierRight, s);
    // the same lap for IrohaDrive: flat numbers, X = x, Y = z, without this object's own position
    float IIrohaLap.Length => Length;
    void IIrohaLap.Place(float s, float d, out float x, out float y) { Vector3 l = Left(s); x = Lerp(R.x, s) + l.x * d; y = Lerp(R.z, s) + l.z * d; }
    float IIrohaLap.Heading(float s) { Vector3 f = Forward(s); return Mathf.Atan2(f.z, f.x); }
    void IIrohaLap.Nearest(float x, float y, float last, out float s, out float d)
    {
        int n = Length, best = 0; float m = float.MaxValue; for (int k = (int)last - 14; k <= (int)last + 14; k++) { int i = ((k % n) + n) % n; float a = R.x[i] - x, b = R.z[i] - y, q = a * a + b * b; if (q < m) { m = q; best = i; } }
        Vector3 v = new Vector3(x - R.x[best], 0, y - R.z[best]); s = Mathf.Repeat(best + Vector3.Dot(v, Forward(best)), n); d = Vector3.Dot(v, Left(best));
    }
    float IIrohaLap.Half(float s) => HalfWidth(s);
    void OnDrawGizmosSelected()
    {
        if (!data) return;
        for (int i = 0; i < Length; i += 4) { Gizmos.color = Color.white; Gizmos.DrawLine(Point(i), Point(i + 4)); Gizmos.color = Color.red; Gizmos.DrawLine(Point(i, HalfWidth(i)), Point(i + 4, HalfWidth(i + 4))); Gizmos.DrawLine(Point(i, -HalfWidth(i)), Point(i + 4, -HalfWidth(i + 4))); }
    }
}
