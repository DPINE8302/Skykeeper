using UnityEngine;

namespace Skykeeper
{
    public sealed class RouteGuide : MonoBehaviour
    {
        public Transform[] starts, ends;
        public string[] modes;

        void OnDrawGizmosSelected()
        {
            if (starts == null) return;
            for (int i = 0; i < starts.Length; i++)
            {
                if (!starts[i] || !ends[i]) continue;
                Gizmos.color = modes[i] == "walk" ? Color.yellow : modes[i] == "ship" ? Color.cyan : Color.magenta;
                Gizmos.DrawLine(starts[i].position, ends[i].position);
                Gizmos.DrawWireSphere(starts[i].position, 7);
                Gizmos.DrawWireSphere(ends[i].position, 7);
            }
        }
    }
}
