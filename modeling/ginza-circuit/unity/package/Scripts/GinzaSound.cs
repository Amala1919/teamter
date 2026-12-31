using System;
using UnityEngine;

/// <summary>Engine, tyres and wind, made by calculation (no sound files). Sits beside the camera's AudioListener.</summary>
[RequireComponent(typeof(AudioSource))]
public class GinzaSound : MonoBehaviour
{
    public GinzaCar car; [Range(0, 1)] public float volume = .6f; readonly GinzaSynth synth = new GinzaSynth(); float rate = 48000;
    void Start() { rate = AudioSettings.outputSampleRate; var a = GetComponent<AudioSource>(); a.spatialBlend = 0; a.loop = true; a.Play(); }
    void Update()
    {
        var d = car ? car.Drive : null; if (d == null) return; float far = Vector3.Distance(transform.position, car.transform.position), sp = Mathf.Sqrt(d.u * d.u + d.v * d.v);
        synth.Set(d.rpm, car.data.cylinders, d.gas, d.Shift > 0, sp, d.slip, d.scrape, volume / (1 + Mathf.Pow(far / 9, 1.4f)), car.driving || sp > .5f);
    }
    void OnAudioFilterRead(float[] data, int channels) => synth.Fill(data, channels, rate);
}

/// <summary>The sound itself, without Unity calls.</summary>
public class GinzaSynth
{
    struct Band { double a, b; public double Low(double x, double f, double q, double rate) { double g = 2 * Math.Sin(Math.PI * Math.Min(f, rate * .16) / rate); double h = x - b - a / q; a += g * h; b += g * a; return b; } public double Mid => a; }
    readonly double[] tune = { 1, .5, 1.503, 2.01, .25 }, part = { .42, .3, .16, .3, .35 }, turn = new double[5]; readonly System.Random dice = new System.Random(5); Band tone, rough, wet, roll, cry, cry2, air, rub; double brown;
    volatile float rpm = 1500, cyl = 3, gas, cut = 1, speed, slip, scrape, near; double rpm_ = 1500, gas_, cut_ = 1, speed_, slip_, scrape_, near_;
    public void Set(float rpm, float cylinders, float gas, bool shifting, float speed, float slip, float scrape, float near, bool on) { this.rpm = rpm; cyl = cylinders; this.gas = gas; cut = shifting ? .35f : 1; this.speed = speed; this.slip = slip; this.scrape = scrape; this.near = on ? near : 0; }
    static double Saw(double p) => 2 * (p - Math.Floor(p)) - 1;
    public void Fill(float[] data, int channels, double rate)
    {
        double k = 1 - Math.Exp(-1 / (.02 * rate));
        for (int i = 0; i < data.Length; i += channels)
        {
            rpm_ += (rpm - rpm_) * k; gas_ += (gas - gas_) * k; cut_ += (cut - cut_) * k; speed_ += (speed - speed_) * k; slip_ += (slip - slip_) * k; scrape_ += (scrape - scrape_) * k; near_ += (near - near_) * k; if (near_ < 1e-5) { for (int c = 0; c < channels; c++) data[i + c] = 0; continue; }
            double w = dice.NextDouble() * 2 - 1; brown = brown * .985 + w * .015; double noise = w * .6 + brown * 3, f = rpm_ / 60 * cyl / rate, x = 0; for (int q = 0; q < 5; q++) { double p = turn[q] = (turn[q] + f * tune[q]) % 1; x += part[q] * (q == 1 ? (p < .5 ? 1 : -1) : q == 3 ? 4 * Math.Abs(p - .5) - 1 : q == 4 ? Math.Sin(p * 2 * Math.PI) : Saw(p)); }
            rough.Low(noise, 420, .8, rate); x = Math.Tanh((x + rough.Mid * (.06 + .16 * gas_)) * 2.6); double y = tone.Low(x, 380 + gas_ * 2300 + rpm_ * .16, .9, rate) * (.045 + .085 * gas_ + .05 * rpm_ / 9000) * cut_;
            double v = Math.Min(speed_ / 60, 1), sl = Math.Max(0, slip_ - .12) * Math.Min(speed_ / 9, 1); y += (noise - wet.Low(noise, 1700 + 2300 * v, .7, rate)) * (.004 + .05 * v) * Math.Min(speed_ / 3, 1); roll.Low(noise, 240, .8, rate); y += roll.Mid * .1 * v; cry.Low(noise, 700 + 260 * sl + 3 * speed_, 7, rate); cry2.Low(noise, 1370, 9, rate); y += cry.Mid * sl * .15 / 3 + cry2.Mid * sl * .06 / 3; y += air.Low(noise, 260 + 900 * v, .6, rate) * v * v * .3; rub.Low(noise, 2600, 1.2, rate); y += rub.Mid * scrape_ * .2;
            float o = (float)Math.Tanh(y * near_ * 3); for (int c = 0; c < channels; c++) data[i + c] = o;
        }
    }
}
