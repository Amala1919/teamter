using System.Collections.Generic;
using UnityEngine;

/// <summary>Puts IrohaDrive on a car model with the parts Hub_FL.. and Wheel_FL.. (all three race cars have them): place, slope, body roll, wheels, lamps.</summary>
public class IrohaCar : MonoBehaviour
{
    public IrohaCourse course; public IrohaCarData data = new IrohaCarData();
    [Tooltip("Parent of the visible car")] public Transform body;
    [Tooltip("What the wheels may stand on")] public LayerMask road = ~0;
    public bool driving, auto, assist = true; public float startAt = 15797, startLeft = -1.6f;
    [Range(.5f, 1)] public float autoPace = .9f; public float autoLook = 4.2f, autoLookSpeed = .34f, autoSpace = 1.9f, autoStop = 6.5f;
    public bool lamps = true; public float headLight = 220;
    public IrohaDrive Drive { get; private set; }
    public float Height { get; private set; }
    public Vector3 Middle => middle;       // middle between the axles, in the model
    readonly string[] ends = { "FL", "FR", "RL", "RR" }; readonly Transform[] hub = new Transform[4], wheel = new Transform[4]; readonly Vector3[] hubAt = new Vector3[4]; readonly Quaternion[] hubTurn = new Quaternion[4], wheelTurn = new Quaternion[4]; Vector3 middle;
    readonly List<Material> tail = new List<Material>(), head = new List<Material>(); Light[] beams; float ahead, side, pitch, roll, pitchV, rollV; bool fresh = true;

    void Awake()
    {
        if (!body) body = transform; foreach (Transform t in body.GetComponentsInChildren<Transform>(true)) for (int i = 0; i < 4; i++) { if (t.name == "Hub_" + ends[i]) hub[i] = t; if (t.name == "Wheel_" + ends[i]) wheel[i] = t; }
        // directions are kept as they came in, so it does not matter which way the importer turned the parts
        for (int i = 0; i < 4; i++) { if (hub[i]) { hubAt[i] = body.InverseTransformPoint(hub[i].position); hubTurn[i] = Quaternion.Inverse(body.rotation) * hub[i].rotation; } if (wheel[i]) wheelTurn[i] = Quaternion.Inverse(body.rotation) * wheel[i].rotation; }
        middle = hub[0] && hub[3] ? (hubAt[0] + hubAt[3]) / 2 : Vector3.zero; middle.y = 0;
        foreach (var r in body.GetComponentsInChildren<Renderer>(true)) { var ms = r.materials; foreach (var m in ms) { if (m.name.Contains("TailLight")) { m.EnableKeyword("_EMISSION"); tail.Add(m); } if (m.name.Contains("HeadLight")) { m.EnableKeyword("_EMISSION"); head.Add(m); } } }
        beams = new Light[2]; for (int i = 0; i < 2; i++) { var o = new GameObject("Head lamp"); o.transform.SetParent(body, false); o.transform.localPosition = middle + new Vector3(i == 0 ? -.62f : .62f, .62f, data.front - .05f); o.transform.localRotation = Quaternion.Euler(4, i == 0 ? -1.5f : 1.5f, 0); var l = beams[i] = o.AddComponent<Light>(); l.type = LightType.Spot; l.spotAngle = 62; l.innerSpotAngle = 18; l.range = 90; l.intensity = headLight; l.color = new Color(1, .95f, .86f); l.shadows = i == 0 ? LightShadows.Hard : LightShadows.None; }
        Drive = new IrohaDrive(course, data); Put(startAt, startLeft);
    }
    public void Put(float s, float left, float speed = 0) { Drive.Place(Mathf.Repeat(s, course.Length), left, speed); fresh = true; Height = course.transform.InverseTransformPoint(course.Point(s)).y; Pose(.02f); }
    public void BackToRoad() => Put(Drive.s, Mathf.Clamp(Drive.d, -3, 3));

    void Update()
    {
        float dt = Mathf.Min(Time.deltaTime, .1f); if (dt <= 0) return; Drive.assist = assist; Drive.slopeAhead = ahead; Drive.slopeSide = side; IrohaDrive.Control c;
        if (!driving) c = new IrohaDrive.Control { brake = Drive.u > .3f ? 1 : 0, hand = true };
        else { c = new IrohaDrive.Control { steer = IrohaKeys.Steer, gas = IrohaKeys.Gas, brake = IrohaKeys.Brake, hand = IrohaKeys.Hand }; if (auto && (c.gas > .2f || c.brake > .2f || Mathf.Abs(c.steer) > .3f)) auto = false; if (auto) c = Drive.Auto(autoPace, autoLook, autoLookSpeed, autoSpace, autoStop); }
        Drive.Step(dt, c); Pose(dt);
        foreach (var m in tail) m.SetColor("_EmissionColor", new Color(1, .03f, .015f) * (Drive.brake > .05f ? 9 : lamps ? 1.6f : 0)); foreach (var m in head) m.SetColor("_EmissionColor", new Color(1, .95f, .86f) * (lamps ? 7 : 0)); foreach (var l in beams) l.enabled = lamps;
    }
    float Ground(float forward, float left)
    {
        float cy = Mathf.Cos(Drive.yaw), sy = Mathf.Sin(Drive.yaw); var p = course.transform.TransformPoint(new Vector3(Drive.x + forward * cy - left * sy, Height + (fresh ? 2 : .6f), Drive.y + forward * sy + left * cy));
        return Physics.Raycast(p, Vector3.down, out var h, 8, road, QueryTriggerInteraction.Ignore) ? course.transform.InverseTransformPoint(h.point).y : course.transform.InverseTransformPoint(course.Point(Drive.s)).y;
    }
    void Pose(float dt)
    {
        float half = data.wheelbase / 2, m = Drive.ToMiddle, fl = Ground(m + half, .8f), fr = Ground(m + half, -.8f), rl = Ground(m - half, .8f), rr = Ground(m - half, -.8f), k = fresh ? 1 : 1 - Mathf.Exp(-dt * 22);
        Height = Mathf.Lerp(Height, (fl + fr + rl + rr) / 4, k); ahead = Mathf.Lerp(ahead, Mathf.Atan2((fl + fr - rl - rr) / 2, data.wheelbase), k); side = Mathf.Lerp(side, Mathf.Atan2((fl + rl - fr - rr) / 2, 1.6f), k); fresh = false;
        // springs: nose up when it pulls, outwards in bends
        float st = Mathf.Min(dt, .033f); pitchV += ((Drive.ax * .0021f - pitch) * 190 - pitchV * 15) * st; rollV += ((Drive.ay * .0024f - roll) * 190 - rollV * 15) * st; pitch += pitchV * st; roll += rollV * st;
        float cy = Mathf.Cos(Drive.yaw), sy = Mathf.Sin(Drive.yaw); var at = course.transform.TransformPoint(new Vector3(Drive.x + m * cy, Height, Drive.y + m * sy)); Quaternion flat = Turn(cy, sy, ahead, side), sprung = Turn(cy, sy, ahead + pitch, side + roll);
        transform.SetPositionAndRotation(at, flat); body.SetPositionAndRotation(at - sprung * middle, sprung); var foot = at - flat * middle;
        for (int i = 0; i < 4; i++)
        {
            if (!hub[i]) continue; var steer = i < 2 ? Quaternion.AngleAxis(-Drive.steer * Mathf.Rad2Deg, Vector3.up) : Quaternion.identity; hub[i].SetPositionAndRotation(foot + flat * hubAt[i], flat * steer * hubTurn[i]);
            if (wheel[i]) wheel[i].rotation = flat * steer * Quaternion.AngleAxis((i < 2 ? Drive.spinFront : Drive.spinRear) * Mathf.Rad2Deg, Vector3.right) * wheelTurn[i];
        }
    }
    Quaternion Turn(float cy, float sy, float up, float left) { var f = new Vector3(cy, Mathf.Tan(up), sy); var r = new Vector3(sy, -Mathf.Tan(left), -cy); return course.transform.rotation * Quaternion.LookRotation(f, Vector3.Cross(f, r)); }
}
