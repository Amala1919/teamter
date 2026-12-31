using UnityEngine;

/// <summary>Holds car, walker and camera together: 1 walk, 2 drive, C camera, V next car, R back to the road, T drives by itself, H lamps, Space hand brake / over the barrier, F1 help.</summary>
[RequireComponent(typeof(Camera))]
public class IrohaPlay : MonoBehaviour
{
    public IrohaCourse course; public IrohaCar[] cars; public IrohaWalker walker; public IrohaSound sound; public string title = "IROHA MOUNTAIN CIRCUIT";
    public enum View { Chase, Bonnet, Driver } public View view; public bool driving;
    [Tooltip("Focal length on foot, 35 mm film")] public float walkLens = 28;
    IrohaCar car; IrohaLapTimer timer; int pick; Camera cam; float chase, back = 4.9f, shown = 60; Vector2 look; bool fresh = true, help = true; GUIStyle big, small; Texture2D bar;

    void Start() { cam = GetComponent<Camera>(); cam.nearClipPlane = .08f; cam.farClipPlane = 6000; Pick(0); if (walker) walker.Put(course.Point(car.startAt - 7, -.4f), course.Forward(car.startAt)); Mode(driving); }
    void Mode(bool drive) { driving = drive; car.driving = drive; walker.active = !drive; fresh = true; look = Vector2.zero; }
    void Pick(int k)
    {
        pick = k % cars.Length; var old = car; car = cars[pick]; foreach (var c in cars) c.gameObject.SetActive(c == car); timer = car.GetComponent<IrohaLapTimer>(); if (sound) sound.car = car;
        if (old && old != car && old.Drive != null) { car.lamps = old.lamps; car.Put(old.Drive.s, Mathf.Clamp(old.Drive.d, -3, 3)); } car.driving = driving; fresh = true;
    }
    void Lock(bool on) { Cursor.lockState = on ? CursorLockMode.Locked : CursorLockMode.None; Cursor.visible = !on; }

    void Update()
    {
        if (IrohaKeys.Click) Lock(true); if (IrohaKeys.Down(IrohaKeys.Key.Free)) Lock(false); if (IrohaKeys.Down(IrohaKeys.Key.Help)) help = !help;
        if (IrohaKeys.Down(IrohaKeys.Key.Walk) && driving) { float d = Mathf.Clamp(car.Drive.d + (car.Drive.d > 0 ? -2.1f : 2.1f), -7, 7); var at = course.Point(car.Drive.s, d); if (Physics.Raycast(at + Vector3.up * 1.5f, Vector3.down, out var h, 5, ~0, QueryTriggerInteraction.Ignore)) at = h.point; walker.Put(at, course.Forward(car.Drive.s)); Mode(false); }
        if (IrohaKeys.Down(IrohaKeys.Key.Drive) && !driving) Mode(true);
        if (IrohaKeys.Down(IrohaKeys.Key.Camera)) { view = (View)(((int)view + 1) % 3); fresh = true; } if (IrohaKeys.Down(IrohaKeys.Key.Car) && cars.Length > 1) Pick(pick + 1); if (IrohaKeys.Down(IrohaKeys.Key.Lamps)) car.lamps = !car.lamps; if (driving && IrohaKeys.Down(IrohaKeys.Key.Reset)) { car.BackToRoad(); fresh = true; } if (driving && IrohaKeys.Down(IrohaKeys.Key.Auto)) car.auto = !car.auto;
    }
    void LateUpdate()
    {
        float dt = Mathf.Max(Time.deltaTime, .0001f), fov;
        if (!driving) { transform.SetPositionAndRotation(walker.Eye, Quaternion.Euler(walker.Pitch, walker.Yaw, 0)); fov = 2 * Mathf.Atan(12 / walkLens) * Mathf.Rad2Deg; }
        else
        {
            var D = car.Drive; float sp = Mathf.Abs(D.u); look += Cursor.lockState == CursorLockMode.Locked ? IrohaKeys.Look : Vector2.zero; look *= Mathf.Exp(-dt * 1.6f); look.y = Mathf.Clamp(look.y, -40, 30);
            if (view == View.Chase)
            {
                float want = D.yaw + Mathf.Clamp(Mathf.Atan2(D.v, Mathf.Max(D.u, 4)), -.5f, .5f) * .55f; if (fresh) { chase = want; back = 4.9f; } chase += Mathf.DeltaAngle(chase * Mathf.Rad2Deg, want * Mathf.Rad2Deg) * Mathf.Deg2Rad * (1 - Mathf.Exp(-dt * 7)); back = Mathf.Lerp(back, 4.75f + Mathf.Clamp(D.ax, -12, 9) * .035f + sp * .006f, 1 - Mathf.Exp(-dt * 4));
                float a = chase - look.x * Mathf.Deg2Rad; var dir = course.transform.TransformDirection(new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))); var c = car.transform.position; var p = c - dir * back + Vector3.up * (1.52f - look.y * .03f);
                course.Nearest(p, out float s, out float d, D.s); float l = course.BarrierLeft(s) - .25f, r = course.BarrierRight(s) - .25f; if (d > l || d < -r) { var q = course.Point(s, Mathf.Clamp(d, -r, l)); p.x = q.x; p.z = q.z; }      // stays inside the barriers
                if (Physics.Raycast(new Vector3(p.x, c.y + 1.4f, p.z), Vector3.down, out var h, 6, ~0, QueryTriggerInteraction.Ignore)) p.y = Mathf.Max(p.y, h.point.y + .4f); transform.SetPositionAndRotation(p, Quaternion.LookRotation(c + dir * 2.2f + Vector3.up * .82f - p)); fov = 52 + sp * .16f;
            }
            else { var t = car.transform; bool eye = view == View.Driver; var q = eye ? car.data.eye : car.data.bonnet; transform.SetPositionAndRotation(car.body.TransformPoint(car.Middle + new Vector3(q[0], q[1], q[2])), Quaternion.Slerp(Quaternion.LookRotation(Vector3.ProjectOnPlane(t.forward, Vector3.up), Vector3.up), car.body.rotation, .6f) * Quaternion.Euler(1 - look.y, look.x - D.steer * Mathf.Rad2Deg * .25f, 0)); fov = 60 + Mathf.Clamp01(sp / 75) * 12; }
            float k = Mathf.Clamp01((sp - 6) / 60) * (view == View.Chase ? .5f : 1) + D.hit * 6, T = Time.time * 31; transform.position += transform.up * ((Mathf.Sin(T * 1.3f) * .0025f + Mathf.Sin(T * 2.7f) * .0015f) * k);      // the road in the picture
        }
        shown = fresh ? fov : Mathf.Lerp(shown, fov, 1 - Mathf.Exp(-dt * 5)); cam.fieldOfView = shown; fresh = false;
    }

    static string Clock(float t) => float.IsInfinity(t) || t <= 0 ? "-:--.--" : (int)(t / 60) + ":" + (t % 60).ToString("00.00", System.Globalization.CultureInfo.InvariantCulture);
    void OnGUI()
    {
        float k = Screen.height / 1080f; if (big == null) { big = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.LowerRight }; small = new GUIStyle(GUI.skin.label); bar = Texture2D.whiteTexture; } big.fontSize = Mathf.RoundToInt(92 * k); small.fontSize = Mathf.RoundToInt(24 * k); big.normal.textColor = small.normal.textColor = Color.white;
        if (driving)
        {
            var D = car.Drive; float w = Screen.width, h = Screen.height; GUI.Label(new Rect(w - 420 * k, h - 190 * k, 250 * k, 120 * k), Mathf.RoundToInt(Mathf.Abs(D.u) * 3.6f).ToString(), big); GUI.Label(new Rect(w - 160 * k, h - 112 * k, 130 * k, 40 * k), "km/h   " + (D.reverse ? "R" : D.gear.ToString()), small);
            float f = Mathf.Clamp01(D.rpm / car.data.revs); GUI.color = new Color(0, 0, 0, .45f); GUI.DrawTexture(new Rect(w - 420 * k, h - 62 * k, 380 * k, 10 * k), bar); GUI.color = f > .94f ? new Color(1, .25f, .2f) : Color.white; GUI.DrawTexture(new Rect(w - 420 * k, h - 62 * k, 380 * k * f, 10 * k), bar); GUI.color = Color.white;
            if (timer) { GUI.Label(new Rect(40 * k, 30 * k, 500 * k, 40 * k), "LAP  " + Clock(timer.LapTime), small); GUI.Label(new Rect(40 * k, 62 * k, 500 * k, 40 * k), "LAST " + Clock(timer.LastLap), small); GUI.Label(new Rect(40 * k, 94 * k, 500 * k, 40 * k), "BEST " + Clock(timer.BestLap), small); if (timer.WrongWay && D.u > 3) GUI.Label(new Rect(w / 2 - 90 * k, 90 * k, 300 * k, 40 * k), "WRONG WAY", small); }
        }
        if (help) GUI.Label(new Rect(40 * k, Screen.height - 150 * k, 1100 * k, 120 * k), title + "\n1 walk   2 drive   WASD / arrows   mouse look (click first, Esc frees it)   Shift run\nC camera   V next car   T drives by itself   R back to the road   H lamps   Space hand brake, over the barrier   F1 hides this", small);
    }
}
