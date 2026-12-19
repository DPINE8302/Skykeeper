using System;
using System.IO;
using System.Globalization;
using System.Collections.Generic;
using UnityEngine;
using Debug=UnityEngine.Debug;

namespace Skykeeper.Voyage.Editor
{
    // A continuous input recording, using precisely the shipping controller.
    // The first point is a spawn, subsequent points are desired foot positions
    // in the building's local frame. No floor projection or camera cuts.
    public static partial class Launch
    {
        readonly struct Leg
        {
            public readonly Vector2 end;
            public readonly float speed, pitch;
            public Leg(float x,float z,float tilt,float pace=1){
                end=new Vector2(x,z);pitch=tilt;speed=pace;
            }
        }
        static readonly Leg[] downhill={
            new(11.91f,-9.045f,4),new(9.74f,-8.986f,6),new(8.27f,-8.634f,9),
            new(6.7f,-8.423f,16),new(5.65f,-8.41f,23,.88f),new(3.245f,-8.401f,18,.85f),
            new(1.36f,-8.405f,8),new(.09f,-7.56f,1),new(-.17f,-5.22f,0),
            new(.008f,-2.46f,1),new(.008f,1.12f,2),new(.06f,2.55f,5),
            new(-.06f,3.425f,9,.71f)
        };
        static int index,stall,airborne;
        static Vector2 before;
        static float yawSpeed,tiltSpeed,distanceWalked;
        static readonly List<string> trace=new();
        static void Footsteps(Voyage v,string job){
            if(Time.frameCount==frame)return;
            frame=Time.frameCount;
            bool reverse=job=="UpHill";
            bool film=Environment.GetEnvironmentVariable("FILM")=="1";
            var b=v.lots["L-02"];
            Vector3 origin=b.entrance-Vector3.up*.12f;
            Quaternion rot=b.Rotation,inv=Quaternion.Inverse(rot);
            Leg Step(int i)=>downhill[reverse?downhill.Length-1-i:i];
            float rate=30f;
            var p=Step(0).end;
            if(tick==0){
                trace.Clear();trace.Add("frame,x,y,z,eyeY,yaw,pitch,grounded,surface");
                index=1;stall=airborne=0;before=p;distanceWalked=yawSpeed=tiltSpeed=0;
                Lens(v,"Sun--way");
                v.eye.fieldOfView=59;v.eye.aspect=16f/9;
                v.Stand(origin+rot*new Vector3(p.x,reverse?.178f:1.426f,p.y),b.yaw+(reverse?180:-90),4);
                v.Look(v.At,v.At+v.Aim);
                v.GetComponent<SurveyCamera>().field.Refresh(v.At);
                Time.captureDeltaTime=1/rate;
                watch.Restart();
            }
            var local=inv*(v.Foot-origin);
            var here=new Vector2(local.x,local.z);
            if(index<downhill.Length && (Step(index).end-here).magnitude < .065f){index++;stall=0;}
            var o=new Voyage.Orders{slow=true};
            bool walking=index<downhill.Length && tick>=9;
            Vector2 face;
            float tilt;
            if(walking){
                var l=Step(index);
                Vector2 delta=l.end-here;
                var move=delta.normalized*l.speed;
                var input=Quaternion.Euler(0,b.yaw-v.yaw,0)*new Vector3(move.x,0,move.y);
                o.move=new Vector2(input.x,input.z);
                float t=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.95f,0,delta.magnitude));
                face=Vector2.Lerp(delta.normalized,
                    index+1<downhill.Length?(Step(index+1).end-l.end).normalized:
                    reverse?Vector2.right:new Vector2(-1,.71f),t);
                tilt=Mathf.Lerp(Step(index-1).pitch,l.pitch,Mathf.Clamp01(1-delta.magnitude/
                    Mathf.Max(.001f,(l.end-Step(index-1).end).magnitude)));
                stall=Vector2.Distance(before,here)<.002f?stall+1:0;
            }else{
                face=tick<9?(reverse?Vector2.down:Vector2.left):reverse?Vector2.right:new Vector2(-1,.71f);
                tilt=tick<9?4:reverse?2:12;
            }
            float bearing=b.yaw+Mathf.Atan2(face.x,face.y)*Mathf.Rad2Deg;
            float angle=Mathf.SmoothDampAngle(v.yaw,bearing,ref yawSpeed,.282f,99,1/rate);
            o.look.x=Mathf.DeltaAngle(v.yaw,angle);
            o.look.y=v.pitch-Mathf.SmoothDampAngle(v.pitch,tilt,ref tiltSpeed,.283f,48,1/rate);
            v.Advance(o,1/rate);
            before=here;
            local=inv*(v.Foot-origin);
            float step=Vector2.Distance(here,new Vector2(local.x,local.z));
            distanceWalked+=step;
            if(step>.107f || stall>32 || tick>910)
                throw new InvalidOperationException($"Walk {job} failed at {local} near leg {index}, step {step} stall {stall}");
            if(!v.body.isGrounded && tick>9)airborne++;
            string surface=Physics.Raycast(v.Foot+Vector3.up*.24f,Vector3.down,out var hit,1.2f,~((1<<2)|(1<<4)))?
               hit.collider.name.Replace(',',' '):"unresolved";
            trace.Add(FormattableString.Invariant($"{tick},{local.x:F4},{local.y:F4},{local.z:F4},{v.At.y-v.Foot.y:F4},{v.yaw:F2},{v.pitch:F2},{v.body.isGrounded},{surface}"));
            if(tick%30==0)Debug.Log($"Walk {job} • {tick} at {local} on {surface}, grounded {v.body.isGrounded}");
            if(film || tick%47==0)Capture(v.eye,job+"-"+tick.ToString("D4",CultureInfo.InvariantCulture));
            tick++;
            if(index<downhill.Length||++stall<32)return;
            if(!v.body.isGrounded||!float.IsFinite(local.y)||distanceWalked<20 || distanceWalked>27 ||
               Mathf.Abs(local.y-(reverse?1.385f:.12f))>.087f)
                throw new InvalidOperationException("Unverified final foot contact "+local+" after "+distanceWalked);
            File.WriteAllLines(Path.Combine(folder,job+".csv"),trace);
            Debug.Log($"Crossing {job} • {tick} fixed steps at 30 Hz, distance {distanceWalked:F2} m, {airborne} airborne, ended {local} in {watch.Elapsed.TotalSeconds:F1} s");
            Time.captureDeltaTime=0;tick=0;shot++;
        }
    }
}
