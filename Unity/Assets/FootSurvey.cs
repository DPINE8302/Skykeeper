using UnityEngine;

namespace Skykeeper
{
    // A measuring capsule. Keep its contact on the saved collider, including
    // triangle edges where SampleHeight can disagree with a physics hit.
    public sealed class FootSurvey : MonoBehaviour
    {
        public TerrainCollider land;
        public MeshCollider water;
        public GameObject volumes;
        public const int VolumeLayer=2; // Ignore Raycast, queried explicitly below.
        public const float Eye=1.65f;
        public bool Active { get; private set; }
        bool show;
        Vector3 foot;

        public void ToggleVolumes()
        {
            show=!show;
            volumes.SetActive(show || Active);
        }

        public void Leave()
        {
            Active=false;
            volumes.SetActive(show);
        }

        public bool Dry(Vector3 p,out Vector3 contact)
        {
            var ray=new Ray(new Vector3(p.x,1800,p.z),Vector3.down);
            bool solid=land.Raycast(ray,out var ground,2000);
            contact=ground.point;
            return solid && (!water.Raycast(ray,out var wet,2000) || wet.point.y+.1f<contact.y);
        }

        public bool Clear(Vector3 p)
        {
            return !Physics.CheckCapsule(p+Vector3.up*.32f,p+Vector3.up*1.48f,
                .32f,1<<VolumeLayer,QueryTriggerInteraction.Ignore);
        }

        bool Supported(Vector3 p,Vector3 origin)
        {
            if (!Dry(p,out var q)) return false;
            var dx=q.x-origin.x;
            var dz=q.z-origin.z;
            // About 27 degrees in the direction of travel or across a footfall.
            return Mathf.Abs(q.y-origin.y)<=.5f*Mathf.Sqrt(dx*dx+dz*dz)+.006f;
        }

        bool Stable(Vector3 p)
        {
            if(!Clear(p)) return false;
            return Supported(p+.36f*Vector3.right,p) && Supported(p-.36f*Vector3.right,p)
                && Supported(p+.36f*Vector3.forward,p) && Supported(p-.36f*Vector3.forward,p);
        }

        public bool Enter(Vector3 start)
        {
            Leave();
            volumes.SetActive(true);
            Physics.SyncTransforms();
            if(!Dry(start,out var p) || !Stable(p)) { Leave(); return false; }
            foot=p;
            Active=true;
            transform.position=foot+Eye*Vector3.up;
            return true;
        }

        public bool Move(Vector3 delta)
        {
            if(!Active) return false;
            delta.y=0;
            float length=delta.magnitude;
            if(length<.00001f) return true;
            var direction=delta/length;
            int steps=Mathf.CeilToInt(length/.22f);
            for(int i=0;i<steps;i++)
            {
                if(!Dry(foot+delta/steps,out var next) || !Stable(next)
                    || Mathf.Abs(next.y-foot.y)>.5f*length/steps+.001f
                    || !Supported(next+direction*.65f,next)) return false;
                foot=next;
                transform.position=foot+Vector3.up*Eye;
            }
            return true;
        }
    }
}
