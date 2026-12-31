using UnityEngine;

/// <summary>Put it on a car. Counts laps and three sectors; a lap only counts if the car has been all the way round.</summary>
public class IrohaLapTimer : MonoBehaviour
{
    public IrohaCourse course;
    [Tooltip("Start line, metres along the lap")] public float startLine = 15813;
    public float LapTime { get; private set; }
    public float LastLap { get; private set; }
    public float BestLap { get; private set; } = float.PositiveInfinity;
    public int Laps { get; private set; }
    public bool WrongWay { get; private set; }
    public float S { get; private set; }
    public float D { get; private set; }
    public readonly float[] sectors = new float[3];
    float last = -1, lastR = -1; int sector; bool running;
    void FixedUpdate()
    {
        course.Nearest(transform.position, out float s, out float d, last); float n = course.Length, r = Mathf.Repeat(s - startLine, n);
        if (running) LapTime += Time.fixedDeltaTime;
        if (last >= 0)
        {
            float step = Mathf.Repeat(r - lastR + n / 2, n) - n / 2; WrongWay = step < -.02f;
            int now = Mathf.Min(2, (int)(r / n * 3)); if (running && now == sector + 1) { sectors[sector] = LapTime; sector = now; }
            if (lastR > n * .9f && r < n * .1f && step > 0)
            {
                if (running && sector == 2) { LastLap = LapTime; BestLap = Mathf.Min(BestLap, LapTime); Laps++; }
                running = true; LapTime = 0; sector = 0;
            }
        }
        S = last = s; lastR = r; D = d;
    }
}
