using System;

/// <summary>What the car needs to know about the lap. Plane coordinates: X = Unity x, Y = Unity z; angles turn left from +X.</summary>
public interface IGinzaLap
{
    float Length { get; }
    void Place(float s, float d, out float x, out float y);
    float Heading(float s);
    void Nearest(float x, float y, float last, out float s, out float d);
    float Half(float s); float BarrierLeft(float s); float BarrierRight(float s); float LineD(float s); float LineSpeed(float s);
}

/// <summary>One car as numbers.</summary>
[Serializable] public class GinzaCarData
{
    public string model = "CRZ_GT300"; public float wheelbase = 2.555f, frontPart = .5f, mass = 1200, power = 310, revs = 9000, height = .42f, downforce = .95f, drag = .6f, grip = 1.42f, topSpeed = 77, front = 2.21f, rear = 2.233f, halfWidth = .972f, wheelFront = .355f, wheelRear = .355f, cylinders = 3; public float[] eye = { -.27f, .93f, -.22f }, bonnet = { 0, 1.12f, .72f };       // right, up, forward from the middle between the axles
    public static GinzaCarData[] All() => new[] {
        new GinzaCarData(),
        new GinzaCarData { model = "VEMAC_RD350R", wheelbase = 2.728f, frontPart = .55f, mass = 1150, power = 300, revs = 8500, downforce = 1.05f, drag = .62f, topSpeed = 78, front = 2.44f, rear = 2.173f, halfWidth = .991f, wheelFront = .34f, wheelRear = .355f, eye = new[] { .1f, .9f, -.16f } },
        new GinzaCarData { model = "TOYOTA_TS010", wheelbase = 2.75f, frontPart = .55f, mass = 780, power = 640, revs = 11500, height = .34f, downforce = 2.6f, drag = .72f, grip = 1.5f, topSpeed = 92, front = 2.306f, rear = 2.496f, halfWidth = .999f, wheelFront = .305f, wheelRear = .345f, cylinders = 5, eye = new[] { .2f, .81f, .02f }, bonnet = new[] { 0, .93f, .95f } } };
}

/// <summary>Two-axle car: tyre slip, weight transfer, downforce, gears, barriers. No Unity calls, so it can be tested alone. The same model drives the browser version.</summary>
public class GinzaDrive
{
    public struct Control { public float steer, gas, brake; public bool hand, direct; }        // steer +1 = left
    public IGinzaLap lap; public GinzaCarData car; public bool assist = true;
    public float x, y, yaw, u, v, r, s, d, steer, gas, brake, ax, ay, rpm = 1500, slip, spin, hit, scrape, slopeAhead, slopeSide, spinFront, spinRear;
    public int gear = 1; public bool reverse; public float Shift { get; private set; }
    float[] gears; float a, b, inertia, hold;
    public float ToMiddle => (a - b) / 2;        // from the centre of gravity forward to the middle between the axles

    static float Clamp(float q, float lo, float hi) => q < lo ? lo : q > hi ? hi : q;
    static float Mix(float p, float q, float t) => p + (q - p) * t;
    static float F(double q) => (float)q;
    static float Lock(float speed) => Mix(.52f, .075f, F(Math.Pow(Clamp(speed / 62, 0, 1), .55)));
    static float Hyp(float p, float q) => F(Math.Sqrt(p * p + q * q));

    public GinzaDrive(IGinzaLap lap, GinzaCarData car)
    {
        this.lap = lap; this.car = car; a = car.wheelbase * car.frontPart; b = car.wheelbase - a; inertia = car.mass * 1.55f; gears = new float[6];
        for (int k = 0; k < 6; k++) gears[k] = car.topSpeed * F(Math.Pow((k + 1.35) / 6.35, .82));
    }
    public void Place(float s, float d, float speed = 0)
    {
        lap.Place(s, d, out x, out y); yaw = lap.Heading(s); u = speed; v = r = steer = gas = brake = ax = ay = slip = spin = hit = hold = 0; this.s = s; this.d = d; gear = 1; while (gear < 6 && u > gears[gear - 1] * .95f) gear++; Shift = 0; rpm = 1500; reverse = false;
    }
    public void Step(float dt, Control c) { int n = Math.Max(1, (int)Math.Ceiling(dt / .004f)); for (int i = 0; i < n; i++) Sub(dt / n, c); hit *= F(Math.Exp(-dt * 7)); scrape *= F(Math.Exp(-dt * 9)); }

    void Sub(float h, Control c)
    {
        const float g = 9.81f; float L = a + b, sp = Hyp(u, v), mass = car.mass;
        float aim = Clamp(c.steer, -1, 1) * Lock(sp), rate = c.direct ? 9 : 3.2f - 1.4f * Clamp(sp / 60, 0, 1); if (assist && sp > 6 && !c.direct) aim += Clamp(F(Math.Atan2(v, Math.Max(u, 3))) * .55f, -.16f, .16f);
        steer += Clamp(aim - steer, -rate * h, rate * h); gas += Clamp(c.gas - gas, -9 * h, 6 * h); brake += Clamp(c.brake - brake, -12 * h, 9 * h);
        bool rev = false; if (u < .6f && c.brake > .1f && c.gas < .1f) { hold += h; rev = hold > .25f || u < -.05f; } else if (!(c.gas > .1f && u < -.1f)) hold = 0;

        // load on the axles, then the side force of the tyres
        float aero = .6f * sp * sp, down = aero * car.downforce, W = mass * g; float Zf = Math.Max(W * b / L - mass * ax * car.height / L + down * .42f, W * .08f), Zr = Math.Max(W * a / L + mass * ax * car.height / L + down * .58f, W * .08f);
        float mu = car.grip * (Math.Abs(d) > lap.Half(s) + .4f ? .93f : 1), U = Math.Max(Math.Abs(u), 2.2f), sg = u < 0 ? -1 : 1, af = F(Math.Atan2(v + a * r, U)) - steer * sg, ar = F(Math.Atan2(v - b * r, U));
        float mf = mu * (1 - Zf / W * .05f), mr = mu * 1.045f * (1 - Zr / W * .05f), Ff = Tyre(af, mf, Zf), Fr = Tyre(ar, mr, Zr);

        // engine
        if (Shift > 0) Shift -= h; float top = gears[gear - 1], f = Clamp(Math.Abs(u) / top, 0, 1.08f), t = f < .25f ? .72f + f * .8f : f < .8f ? .92f + .08f * F(Math.Sin((f - .25) / .55 * Math.PI)) : f < 1 ? .95f - (f - .8f) * .55f : 0;
        float Fd = 0; if (rev) Fd = u > -7 ? -3600 * brake : 0; else if (Shift <= 0) Fd = gas * car.power * 1020 * t / Math.Max(top * .86f, 1); if (!rev && gas < .05f && u > 1) Fd -= 900 + 14 * u;
        float side = Clamp(Math.Abs(Fr) / (mr * Zr), 0, 1), cap = mr * Zr * .985f * F(Math.Sqrt(Math.Max(1 - side * .9f * side * .9f, .12f))); spin = 0;
        if (Fd > cap) { float over = Fd / cap - 1; spin = Clamp(over, 0, 1.2f); Fd = cap * (1 - .06f * Math.Min(over, 1)); Fr *= 1 - .2f * Clamp(over * (assist ? .5f : 1), 0, 1); }

        // brakes
        float Bf = 0, Br = 0; if (!rev && brake > 0 && u > .1f) { float tot = brake * mu * (Zf + Zr) * 1.02f, q = Ff / (mf * Zf); Bf = Math.Min(tot * .6f, mf * Zf * .96f * F(Math.Sqrt(Math.Max(1 - q * q * .75f, .1f)))); Br = Math.Min(tot * .4f, mr * Zr * .9f * F(Math.Sqrt(Math.Max(1 - side * side * .85f, .1f)))); }
        if (!rev && c.gas > .1f && u < 0) Fd = 5000; if (c.hand) { Br = Math.Max(Br, mr * Zr * .75f); Fr *= .62f; }

        float cs = F(Math.Cos(steer)), sn = F(Math.Sin(steer)), s1 = Math.Sign(u), roll = 190 + sp * 3, Fx = Fd - (Bf + Br + roll + aero * car.drag) * s1 * Clamp(Math.Abs(u) / .3f, 0, 1) - Ff * sn, Fy = Ff * cs + Fr - Bf * s1 * sn, Mz = a * (Ff * cs - Bf * s1 * sn) - b * Fr;
        if (assist && sp > 7 && !c.hand && !rev) { float m = mu * g / sp * 1.05f, want = Clamp(u * steer / (L + .0042f * sp * sp), -m, m), be = F(Math.Atan2(v, Math.Max(u, 3))); Mz -= inertia * (Clamp(r - want, -1.2f, 1.2f) * 5.5f - (Math.Abs(be) > .05f ? Clamp(be, -.4f, .4f) * 9 : 0)); }
        float ax_ = Fx / mass, ay_ = Fy / mass, k = 1 - F(Math.Exp(-h * 14)); ax += (ax_ - ax) * k; ay += (ay_ - ay) * k;
        float gx = -g * F(Math.Sin(slopeAhead)), gy = sp > 2.5f ? -g * F(Math.Sin(slopeSide)) : 0;
        u += (ax_ + gx + v * r) * h; v += (ay_ + gy - u * r) * h; r += Mz / inertia * h; if (Math.Abs(u) < .35f && c.gas < .02f && !rev) u = 0;
        if (sp < 2.5f) { float w = 1 - sp / 2.5f; v *= F(Math.Exp(-h * 9 * w)); r += (u * F(Math.Tan(steer)) / L - r) * (1 - F(Math.Exp(-h * 14 * w))); if (c.gas < .02f && c.brake < .02f) u *= F(Math.Exp(-h * .8)); if (c.brake > .3f && !rev && Math.Abs(u) < .15f) u = 0; }
        float cy = F(Math.Cos(yaw)), sy = F(Math.Sin(yaw)); x += (u * cy - v * sy) * h; y += (u * sy + v * cy) * h; yaw += r * h;
        slip += (Clamp((Math.Max(Math.Abs(af) - .09f, 0) + Math.Max(Math.Abs(ar) - .09f, 0)) * 5 * Clamp(sp / 8, 0, 1) + spin * .4f + (brake > .9f && sp > 5 ? .22f : 0), 0, 1) - slip) * (1 - F(Math.Exp(-h * 18)));

        // gearbox and wheels
        if (Shift <= 0 && !rev) { if (f > .985f && gear < 6 && gas > .2f) { gear++; Shift = .07f; } else if (gear > 1 && Math.Abs(u) < gears[gear - 2] * (gas > .8f ? .8f : .7f)) { gear--; Shift = .06f; } }
        float goal = rev ? 1800 + 300 * Math.Abs(u) : Math.Max(1300 + (sp < 3 ? gas * 900 : 0), Clamp(f * (1 + spin * .16f), 0, 1.03f) * car.revs); rpm += (goal - rpm) * (1 - F(Math.Exp(-h * 30))); reverse = rev;
        spinFront = (spinFront + u / car.wheelFront * h) % 6.2831853f; spinRear = (spinRear + u * (1 + spin * .5f) / car.wheelRear * h) % 6.2831853f; Barriers(h);
    }
    static float Tyre(float slip, float mu, float load) => F(-mu * load * Math.Sin(1.42 * Math.Atan(11.5 * slip)));

    void Barriers(float h)
    {
        lap.Nearest(x, y, s, out s, out d); if (Math.Abs(d) < Math.Min(lap.BarrierLeft(s), lap.BarrierRight(s)) - 3.2f) return; float cy = F(Math.Cos(yaw)), sy = F(Math.Sin(yaw)), mass = car.mass;
        for (int q = 0; q < 4; q++)
        {
            float lx = (q < 2 ? car.front : -car.rear) + ToMiddle, ly = q % 2 == 0 ? car.halfWidth : -car.halfWidth, wx = x + lx * cy - ly * sy, wy = y + lx * sy + ly * cy; lap.Nearest(wx, wy, s, out float cs, out float cd);
            float over = cd > 0 ? cd - lap.BarrierLeft(cs) + .03f : -cd - lap.BarrierRight(cs) + .03f; if (over <= 0 || over > 4) continue; float w = lap.Heading(cs), tx = F(Math.Cos(w)), ty = F(Math.Sin(w)), sg = cd > 0 ? -1 : 1, nx = -ty * sg, ny = tx * sg; x += nx * Math.Min(over, .4f); y += ny * Math.Min(over, .4f);
            float vx = u * cy - v * sy, vy = u * sy + v * cy, rx = wx - x, ry = wy - y, px = vx - r * ry, py = vy + r * rx, vn = px * nx + py * ny; if (vn >= 0) continue;
            float rn = rx * ny - ry * nx, im = -1.22f * vn / (1 / mass + rn * rn / inertia), vt = px * tx + py * ty, rt = rx * ty - ry * tx, jt = Clamp(-vt / (1 / mass + rt * rt / inertia), -.2f * im, .2f * im), ux = vx + (nx * im + tx * jt) / mass, uy = vy + (ny * im + ty * jt) / mass;
            r = Clamp(r + (rn * im + rt * jt) / inertia * .6f, -4, 4); u = ux * cy + uy * sy; v = -ux * sy + uy * cy; hit = Math.Max(hit, Clamp(-vn / 9, 0, 1)); scrape = Clamp(Math.Abs(vt) / 30, 0, 1);
        }
    }

    /// <summary>Drives by itself along the racing line. pace 1 = the full speed of the line.</summary>
    public Control Auto(float pace = .9f, float look = 2.5f, float lookSpeed = .3f, float space = 2.4f, float stop = 7.5f)
    {
        float w = Math.Max(u, 2), at = s + look + w * lookSpeed; lap.Place(at, Clamp(lap.LineD(at), space - lap.BarrierRight(at), lap.BarrierLeft(at) - space), out float px, out float py); float dx = px - x, dy = py - y; double q = Math.Atan2(dy, dx) - yaw; float al = F(Math.Atan2(Math.Sin(q), Math.Cos(q))), st = F(Math.Atan2(2 * (a + b) * Math.Sin(al), Hyp(dx, dy))), goal = 99;
        for (float k = 2; k < 2 + w * 1.1f; k += 2) { float e = lap.LineSpeed(s + k) * pace; goal = Math.Min(goal, F(Math.Sqrt(e * e + 2 * stop * pace * pace * Math.Max(k - 3, 0)))); }
        float m = goal - u; return new Control { steer = Clamp((st - r * .02f - F(Math.Atan2(v, w)) * .2f) / Lock(Hyp(u, v)), -1, 1), gas = Clamp(m * .45f + .12f, 0, 1) * (Math.Abs(v) > 3 ? .5f : 1), brake = Clamp(-m * .32f - .05f, 0, 1), direct = true };
    }
}
