using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

/// <summary>Keyboard, mouse and pad in one place. Works with the new Input System and with the old Input Manager, whichever the project uses.</summary>
public static class IrohaKeys
{
    public enum Key { Walk, Drive, Camera, Lamps, Reset, Auto, Jump, Help, Free, Car }
#if ENABLE_INPUT_SYSTEM
    static bool On(params UnityEngine.InputSystem.Key[] k) { var b = Keyboard.current; if (b == null) return false; foreach (var q in k) if (b[q].isPressed) return true; return false; }
    static float Axis(bool plus, bool minus) => (plus ? 1 : 0) - (minus ? 1 : 0);
    public static Vector2 Move { get { var v = new Vector2(Axis(On(UnityEngine.InputSystem.Key.D, UnityEngine.InputSystem.Key.RightArrow), On(UnityEngine.InputSystem.Key.A, UnityEngine.InputSystem.Key.LeftArrow)), Axis(On(UnityEngine.InputSystem.Key.W, UnityEngine.InputSystem.Key.UpArrow), On(UnityEngine.InputSystem.Key.S, UnityEngine.InputSystem.Key.DownArrow))); var p = Gamepad.current; if (p != null) v += p.leftStick.ReadValue(); return Vector2.ClampMagnitude(v, 1); } }
    public static Vector2 Look { get { var v = Vector2.zero; if (Mouse.current != null) v += Mouse.current.delta.ReadValue() * .1f; var p = Gamepad.current; if (p != null) { var q = p.rightStick.ReadValue(); v += q * q.magnitude * 140 * Time.unscaledDeltaTime; } return v; } }
    public static float Steer { get { float v = Axis(On(UnityEngine.InputSystem.Key.A, UnityEngine.InputSystem.Key.LeftArrow), On(UnityEngine.InputSystem.Key.D, UnityEngine.InputSystem.Key.RightArrow)); var p = Gamepad.current; if (p != null) { float x = p.leftStick.ReadValue().x; v -= x * Mathf.Abs(x); } return Mathf.Clamp(v, -1, 1); } }
    public static float Gas { get { float v = On(UnityEngine.InputSystem.Key.W, UnityEngine.InputSystem.Key.UpArrow) ? 1 : 0; var p = Gamepad.current; return p != null ? Mathf.Max(v, p.rightTrigger.ReadValue()) : v; } }
    public static float Brake { get { float v = On(UnityEngine.InputSystem.Key.S, UnityEngine.InputSystem.Key.DownArrow) ? 1 : 0; var p = Gamepad.current; return p != null ? Mathf.Max(v, p.leftTrigger.ReadValue()) : v; } }
    public static bool Hand => On(UnityEngine.InputSystem.Key.Space) || Gamepad.current != null && Gamepad.current.buttonSouth.isPressed;
    public static bool Run => On(UnityEngine.InputSystem.Key.LeftShift, UnityEngine.InputSystem.Key.RightShift) || Gamepad.current != null && Gamepad.current.leftStickButton.isPressed;
    public static bool Click => Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame;
    static readonly UnityEngine.InputSystem.Key[] keys = { UnityEngine.InputSystem.Key.Digit1, UnityEngine.InputSystem.Key.Digit2, UnityEngine.InputSystem.Key.C, UnityEngine.InputSystem.Key.H, UnityEngine.InputSystem.Key.R, UnityEngine.InputSystem.Key.T, UnityEngine.InputSystem.Key.Space, UnityEngine.InputSystem.Key.F1, UnityEngine.InputSystem.Key.Escape, UnityEngine.InputSystem.Key.V };
    public static bool Down(Key k) => Keyboard.current != null && Keyboard.current[keys[(int)k]].wasPressedThisFrame;
#else
    public static Vector2 Move => Vector2.ClampMagnitude(new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")), 1);
    public static Vector2 Look => new Vector2(Input.GetAxisRaw("Mouse X"), Input.GetAxisRaw("Mouse Y")) * 2;
    public static float Steer => -Input.GetAxisRaw("Horizontal");
    public static float Gas => Mathf.Clamp01(Input.GetAxisRaw("Vertical"));
    public static float Brake => Mathf.Clamp01(-Input.GetAxisRaw("Vertical"));
    public static bool Hand => Input.GetKey(KeyCode.Space);
    public static bool Run => Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
    public static bool Click => Input.GetMouseButtonDown(0);
    static readonly KeyCode[] keys = { KeyCode.Alpha1, KeyCode.Alpha2, KeyCode.C, KeyCode.H, KeyCode.R, KeyCode.T, KeyCode.Space, KeyCode.F1, KeyCode.Escape, KeyCode.V };
    public static bool Down(Key k) => Input.GetKeyDown(keys[(int)k]);
#endif
}
