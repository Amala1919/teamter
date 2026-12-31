using System.Collections;
using UnityEngine;

/// <summary>On foot: eye at 1.6 m, soft start and stop, steps in the picture, climbs over the barrier with the jump key.</summary>
[RequireComponent(typeof(CharacterController))]
public class GinzaWalker : MonoBehaviour
{
    public GinzaCourse course; public float walk = 1.75f, run = 4.6f, eye = 1.6f, reach = 34; public bool headBob = true, active = true;
    public float Yaw { get; set; }
    public float Pitch { get; set; }
    public Vector3 Eye { get; private set; }
    CharacterController body; Vector3 speed; float phase, fall, last = -1, height, hop; bool over;

    void Awake() { body = GetComponent<CharacterController>(); body.height = 1.7f; body.radius = .3f; body.center = new Vector3(0, .87f, 0); body.stepOffset = .32f; body.slopeLimit = 50; body.skinWidth = .03f; }
    public void Put(Vector3 at, Vector3 look) { StopAllCoroutines(); over = false; hop = 0; if (!body) Awake(); body.enabled = false; transform.position = at + Vector3.up * .1f; body.enabled = true; Yaw = Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg; Pitch = 0; speed = Vector3.zero; fall = 0; last = -1; height = at.y; See(0); }

    void Update()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); if (!active || dt <= 0) return; Vector2 m = GinzaKeys.Move, l = Cursor.lockState == CursorLockMode.Locked ? GinzaKeys.Look : Vector2.zero; Yaw += l.x; Pitch = Mathf.Clamp(Pitch - l.y, -78, 78);
        if (over) { See(0); return; }
        var want = Quaternion.Euler(0, Yaw, 0) * new Vector3(m.x, 0, m.y) * (GinzaKeys.Run ? run : walk); speed = Vector3.Lerp(speed, want, 1 - Mathf.Exp(-dt * (m.magnitude > .05f ? 7 : 9))); fall = body.isGrounded ? -1 : Mathf.Max(fall - 9.81f * dt, -30);
        course.Nearest(transform.position, out float s, out float d, last); last = s; if (Mathf.Abs(d) > reach) { var back = course.Left(s) * -Mathf.Sign(d); float outwards = -Vector3.Dot(speed, back); if (outwards > 0) speed += back * outwards; }      // the modelled street ends here
        body.Move((speed + Vector3.up * fall) * dt); if (GinzaKeys.Down(GinzaKeys.Key.Jump)) Climb(s, d); See(dt);
    }
    void See(float dt)
    {
        var flat = new Vector2(speed.x, speed.z).magnitude; phase += flat * dt * (flat > 2.5f ? 1.12f : 1.42f); height = dt > 0 ? Mathf.Lerp(height, transform.position.y, 1 - Mathf.Exp(-dt * 12)) : transform.position.y; float a = headBob ? Mathf.Clamp(flat / 1.8f, 0, 1.4f) : 0;
        Eye = new Vector3(transform.position.x, height + eye + hop, transform.position.z) + Quaternion.Euler(0, Yaw, 0) * Vector3.right * (Mathf.Cos(phase * Mathf.PI) * .012f * a) + Vector3.up * (.014f * a - Mathf.Abs(Mathf.Sin(phase * Mathf.PI)) * .028f * a);
    }
    void Climb(float s, float d) { float b = d > 0 ? course.BarrierLeft(s) + .3f : -course.BarrierRight(s) - .3f; if (Mathf.Abs(d - b) > 2.2f) return; var to = course.Point(s, d > b ? b - 1.15f : b + 1.15f); float y = transform.position.y; to.y = Physics.Raycast(new Vector3(to.x, y + 1.5f, to.z), Vector3.down, out var h, 5, ~0, QueryTriggerInteraction.Ignore) ? h.point.y + .04f : y; StartCoroutine(Over(to)); }
    IEnumerator Over(Vector3 to)
    {
        over = true; body.enabled = false; var from = transform.position;
        for (float t = 0; t < 1; t += Time.deltaTime / .9f) { transform.position = Vector3.Lerp(from, to, Mathf.SmoothStep(0, 1, t)); hop = Mathf.Sin(t * Mathf.PI) * .75f; yield return null; }
        hop = 0; transform.position = to; speed = Vector3.zero; body.enabled = true; over = false;
    }
}
