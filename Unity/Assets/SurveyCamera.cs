using UnityEngine;
using UnityEngine.InputSystem;

namespace Skykeeper
{
    [RequireComponent(typeof(Camera))]
    public sealed class SurveyCamera : MonoBehaviour
    {
        public Transform[] views;
        public float[] fieldsOfView;
        int current;

        public void Jump(int index)
        {
            current = (index + views.Length) % views.Length;
            var view = views[current];
            transform.SetPositionAndRotation(view.position, view.rotation);
            GetComponent<Camera>().fieldOfView = fieldsOfView[current];
            Debug.Log("RF-03 • " + view.name);
        }

        void Update()
        {
            var k = Keyboard.current;
            if (k == null) return;
            if (k.homeKey.wasPressedThisFrame || k.digit0Key.wasPressedThisFrame) Jump(0);
            if (k.digit1Key.wasPressedThisFrame) Jump(15);
            if (k.digit2Key.wasPressedThisFrame) Jump(16);
            if (k.digit3Key.wasPressedThisFrame) Jump(17);
            if (k.digit4Key.wasPressedThisFrame) Jump(18);
            if (k.rightArrowKey.wasPressedThisFrame) Jump(current + 1);
            if (k.leftArrowKey.wasPressedThisFrame) Jump(current - 1);
            var mouse = Mouse.current;
            if (mouse != null && mouse.rightButton.isPressed)
            {
                Vector2 delta = mouse.delta.ReadValue() * .13f;
                Vector3 e = transform.eulerAngles;
                transform.rotation = Quaternion.Euler(Mathf.Clamp(Mathf.DeltaAngle(0, e.x) - delta.y, -89, 89), e.y + delta.x, 0);
            }
            int Axis(Key positive, Key negative) => (k[positive].isPressed ? 1 : 0) - (k[negative].isPressed ? 1 : 0);
            var movement = transform.forward * Axis(Key.W, Key.S) + transform.right * Axis(Key.D, Key.A)
                + Vector3.up * Axis(Key.E, Key.Q);
            float speed = k.shiftKey.isPressed ? 420 : k.ctrlKey.isPressed ? 3.6f : 48;
            transform.position += movement.normalized * (speed * Time.unscaledDeltaTime);
        }
    }
}
