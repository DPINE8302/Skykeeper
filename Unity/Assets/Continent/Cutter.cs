using UnityEngine;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        // The vessel retains the original Passage waterline, root, and wing pivots.
        // Transform ownership stays with Passage, including docking and recall.
        public Material cutterFinish;
        Transform helmWheel, rudderBlade, compassNeedle, speedLever;
        Renderer[] sailcloth;
        MaterialPropertyBlock sheet;
        int pressureID;
        float needleBearing, cameraReach, pressureSet=-1;
        bool sheltered;

        const float HelmShift=.264f;

        void RigCutter()
        {
            // These origins coincide with the shaft and pintles in cutter.py.
            helmWheel=Mechanism("CutterWheel",ship,new Vector3(0,2.28f,-1.126f+HelmShift));
            rudderBlade=Mechanism("CutterTiller",ship,new Vector3(0,0,-6.119f));
            compassNeedle=Mechanism("CutterNeedle",ship,new Vector3(1.146f,2.4118f,-.9656f+HelmShift));
            speedLever=Mechanism("CutterThrottle",ship,new Vector3(-.953f,2.013f,-.91f+HelmShift));
            foreach(var part in new[]{ship,port,starboard,helmWheel,rudderBlade,compassNeedle,speedLever})
                if(cutterFinish)part.GetComponent<Renderer>().sharedMaterial=cutterFinish;

            sheet=new MaterialPropertyBlock();
            pressureID=Shader.PropertyToID("_SheetPressure");
            sailcloth=new[]{ship.GetComponent<Renderer>(),port.GetComponent<Renderer>(),starboard.GetComponent<Renderer>()};
            TrimCutter(0,0,0,0);
        }

        static void FeatherWing(Transform wing,float side,float incidence,float cant)
        {
            // Passage mounts are on the hull. Offset the rotation to keep the
            // driving gear centred on its outboard axle as the wing feathers.
            var axle=new Vector3(side*.876f,.086f,.049f);
            var mount=new Vector3(side*1.68f,.97f,.25f);
            var rotation=Quaternion.Euler(incidence,0,Mathf.Clamp(cant,-21,21));
            wing.SetLocalPositionAndRotation(mount+axle-rotation*axle,rotation);
        }

        void TrimCutter(float dt,float roll,float speed,float clearance)
        {
            float time=Time.time;
            float pressure=Mathf.Clamp01(Mathf.Abs(speed)/75);
            float water=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.5f,5.5f,clearance));
            // Wings spill lift into the bank. Feather them clear of the surface
            // on landing and keep both tips above stage at full rudder.
            float beat=Mathf.Sin(time*1.58f)*3.1f+Mathf.Sin(time*3.06f)*.89f;
            float cant=5.55f+pressure*.8f+beat*(.4f+.26f*pressure)+water*1.66f;
            float correction=-roll*Mathf.Lerp(.338f,.63f,water);
            float incidence=Mathf.Lerp(-5.6f,-.5f,pressure)+.62f*Mathf.Cos(time*1.58f);
            FeatherWing(port,-1,incidence,-cant+correction);
            FeatherWing(starboard,1,incidence,cant+correction);
            helmWheel.localRotation=Quaternion.Euler(0,0,roll*7.5f);
            rudderBlade.localRotation=Quaternion.Euler(0,roll*1.8f,0);
            speedLever.localRotation=Quaternion.Euler(Mathf.Clamp(speed*.64f,-47,47),0,0);

            // The hand sits over a sloping compass rose. It points to the
            // current bearing, including while looking astern or changing route.
            Vector3 offset=Target-ship.position;
            if(offset.x*offset.x+offset.z*offset.z>.09f) {
                float bearing=Mathf.Atan2(offset.x,offset.z)*Mathf.Rad2Deg-ship.eulerAngles.y;
                needleBearing=Mathf.LerpAngle(needleBearing,bearing,dt>0 ? 1-Mathf.Exp(-13*dt) : 1);
            }
            compassNeedle.localRotation=Quaternion.AngleAxis(53.1301f,Vector3.right)*
                                          Quaternion.AngleAxis(-needleBearing,Vector3.forward);
            if(!Mathf.Approximately(pressureSet,pressure)) {
                pressureSet=pressure;
                sheet.SetFloat(pressureID,pressure);
                foreach(var canvas in sailcloth)canvas.SetPropertyBlock(sheet);
            }
        }

        void RestCutter(float dt)
        {
            if(flying || !ship)return;
            // The wings remain under tension during recall. Take out the last
            // flight bank when the player disembarks.
            float t=Time.time;
            var level=Quaternion.Euler(.47f*Mathf.Sin(.81f*t),ship.eulerAngles.y,.85f*Mathf.Sin(t*1.16f));
            ship.rotation=Quaternion.Slerp(ship.rotation,level,1-Mathf.Exp(-4*dt));
            TrimCutter(dt,0,0,0);
        }

        void ViewCutter(float dt)
        {
            float clearance=ship.position.y-Floor(ship.position);
            TrimCutter(dt,bank,cruise,clearance);
            float pressure=Mathf.Clamp01(Mathf.Abs(cruise)/75);
            var view=Quaternion.Euler(pitch,heading+cameraTurn,-bank*.14f);
            if(!firstPerson) {
                // Offset the follow point to leave the course visible beside the
                // sail. Orbit remains relative to the ship's actual heading.
                Vector3 centre=ship.position+Vector3.up*4.63f;
                Vector3 goal=centre+view*new Vector3(3.91f,0,-23.64f-2.74f*pressure);
                float floor=Floor(goal)+2.17f;
                if(goal.y<floor) {
                    goal.y=floor;
                    var aim=centre+view*Vector3.right*3.91f;
                    view=Quaternion.LookRotation(aim-goal,Vector3.up)*Quaternion.Euler(0,0,-bank*.14f);
                }
                Vector3 offset=goal-centre;
                float range=offset.magnitude;
                Vector3 axis=offset/range;
                if(Physics.SphereCast(centre,.38f,axis,out var hit,range,Solid & ~(1<<2),QueryTriggerInteraction.Ignore))
                    range=Mathf.Max(.1f,hit.distance-.24f);
                // Collapse immediately, then ease out after the obstruction has
                // cleared. If that puts the lens inside a wing, use the helm.
                cameraReach=dt>0 ? Mathf.Min(range,cameraReach+dt*25) : range;
                sheltered=cameraReach<(sheltered ? 14.8f : 12.9f);
                if(!sheltered) {
                    transform.SetPositionAndRotation(centre+axis*cameraReach,view);
                    return;
                }
            }
            var eyePoint=ship.TransformPoint(1.304f,3.138f,-2.087f);
            var deckView=Quaternion.Euler(pitch,heading+cameraTurn,bank*.36f);
            transform.SetPositionAndRotation(eyePoint,deckView);
        }
    }
}
