using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        public struct Orders {
            public Vector2 move,look;
            public bool run,slow,jump,jumpHeld,use,board,deck,lower,higher,glide,reset,guide;
        }
        public CharacterController body {get;private set;}
        public Transform ship {get;private set;}
        Transform port,starboard;
        readonly List<Art> apparatus=new();
        Terrain land;
        MeshCollider water;
        Vector3 velocity, refuge, berth;
        float rise,grace,jumpWindow,step,heading,bank,cruise,cameraTurn,recall;
        bool firstPerson,autopilot,flying,gliding,opening;
        public bool Aboard=>flying;
        public bool Guided=>autopilot;
        public Vector3 Foot=>body.transform.position;
        public string Destination {get;private set;}="L4";
        public Vector3 Target=>anchors[Destination];
        public bool IsReview=>Application.isBatchMode;
        const float eyeHeight=1.65f;
        const int Solid=~(1<<4);
        Transform Mechanism(string id,Transform parent,Vector3 p){
            var obj=new GameObject(id);var t=obj.transform;
            if(parent)t.SetParent(parent,false);
            t.localPosition=p;
            var art=new Art(File.ReadAllBytes(Path.Combine(Art.Root,id+"-0.meshdata")),id,stone,glass);
            art.Show(obj.AddComponent<MeshFilter>(),obj.AddComponent<MeshRenderer>());
            apparatus.Add(art);return t;
        }
        public void StartPassage(){
            land=Terrain.activeTerrain;
            water=GetComponent<SurveyCamera>().walk.water;
            // Water is sampled independently of the walkable collision layer.
            water.isTrigger=false;
            var avatar=new GameObject("Keeper • footfall");
            avatar.layer=2;
            body=avatar.AddComponent<CharacterController>();
            body.height=1.78f;body.radius=.299f;body.center=Vector3.up*.899f;
            body.skinWidth=.029f;body.stepOffset=.38f;body.slopeLimit=48;body.minMoveDistance=0;
            ship=Mechanism("Cutter",null,Vector3.zero);
            port=Mechanism("Port",ship,new Vector3(-1.68f,.97f,.25f));
            starboard=Mechanism("Starboard",ship,new Vector3(1.68f,.97f,.25f));
            RigCutter();
            body.enabled=false;
            berth=anchors["L6"]+new Vector3(5,5,14);
            ship.position=berth;
            if(!IsReview){
                Application.targetFrameRate=90;
                Cursor.lockState=CursorLockMode.Locked;Cursor.visible=false;
                if(!Restore())Arrival();
            }
        }
        public void Arrival(){
            body.enabled=false;flying=true;opening=true;autopilot=true;firstPerson=false;Destination="L4";
            heading=74;pitch=10;cruise=34;cameraTurn=0;bank=0;
            ship.position=new Vector3(-4340,502,-1295);
            ship.rotation=Quaternion.Euler(0,heading,0);
            CameraShip(0);Climate();stream.Refresh(At,true);
            Tell("The last dispatch reads “No one on watch.”   •   Make for the western light.",9);
        }
        public void SetCourse(string site){
            if(!anchors.ContainsKey(site))return;
            Destination=site;autopilot=flying;opening=false;
            Tell(flying?"Course set. Steer to take the helm.":"Bearing set. Follow the brass needle.");
        }
        public void Stand(Vector3 foot,float azimuth,float elevation=0){
            body.enabled=false;body.transform.position=foot;body.enabled=true;
            refuge=foot;velocity=Vector3.zero;rise=grace=jumpWindow=0;
            yaw=azimuth;pitch=elevation;flying=gliding=autopilot=opening=false;recall=0;
            transform.SetPositionAndRotation(foot+Vector3.up*eyeHeight,Quaternion.Euler(pitch,yaw,0));
        }
        bool Sea(Vector3 p,out float stage){
            stage=0;
            if(!Physics.Raycast(new Vector3(p.x,1800,p.z),Vector3.down,out var hit,2200,1<<4,QueryTriggerInteraction.Ignore))return false;
            stage=hit.point.y;
            if(Mathf.Abs(stage-Bellwake)<.06 || Mathf.Abs(stage-Moonreach)<.06)stage+=Swell(p,Time.time);
            return stage>land.SampleHeight(p)+.12f;
        }
        float Floor(Vector3 p){
            if(p.x<-4095||p.x>4095||p.z<-2303||p.z>2303)return -300;
            float h=land.SampleHeight(p);
            if(Sea(p,out float level))h=Mathf.Max(h,level);
            return h;
        }
        public bool SafeLand(Vector3 p,out Vector3 candidate){
            for(int i=0;i<90;i++){
                float r=i==0?0:1.68f*Mathf.Sqrt(i);
                Vector3 here=p+new Vector3(Mathf.Cos(i*2.4f)*r,9,Mathf.Sin(i*2.4f)*r);
                if(!Physics.Raycast(here,Vector3.down,out var hit,72,Solid & ~(1<<2),QueryTriggerInteraction.Ignore))continue;
                if(hit.normal.y<.81f||hit.point.y<60||hit.point.y>p.y+2.5f)continue;
                var q=hit.point+Vector3.up*.071f;
                if(Sea(q,out var stage) && q.y<stage+.1f)continue;
                if(Physics.CheckCapsule(q+Vector3.up*.34f,q+Vector3.up*1.58f,.317f,Solid & ~(1<<2)))continue;
                candidate=q;return true;
            }
            candidate=p;return false;
        }
        public void Dock(){
            if(!flying)return;
            if(Mathf.Abs(cruise)>22){cruise=0;autopilot=false;Tell("Heave to. Press F again once the ship slows.");return;}
            var p=ship.position;
            if(Vector2.Distance(new Vector2(p.x,p.z),new Vector2(Target.x,Target.z))<23 && Mathf.Abs(Target.y-p.y)<45)p=Target+Vector3.up*2;
            if(!SafeLand(p,out var next)){Tell("Seek a clear patch of ground or a quay within reach.");return;}
            berth=ship.position;
            if((berth-next).magnitude<8)berth=next-ship.forward*9+Vector3.up*6;
            var home=Destination=="L4" && (next-anchors["L4"]).sqrMagnitude<28*28;
            // An incoming crew follows the light back to the leading door.
            // Let the cutter drift to the clear side of the approach after alighting.
            if(home)berth=next+new Vector3(12,17,8);
            Stand(next,home?lots["L-01"].yaw:heading,home?-15:0);
            Tell("On foot   •   F calls the cutter    E operates a station");
        }
        void Board(){
            if(flying){Dock();return;}
            if(Physics.Raycast(At,Vector3.up,24,Solid & ~(1<<2)) || At.y<land.SampleHeight(At)-3){
                Tell("Reach open sky to call the cutter.");return;
            }
            if((ship.position-Foot).sqrMagnitude>28*28){
                berth=Foot-Quaternion.Euler(0,yaw,0)*Vector3.forward*8+Vector3.up*13;
                berth.y=Mathf.Max(berth.y,Floor(berth)+8);
                ship.position=berth+Vector3.up*36;
                ship.rotation=Quaternion.Euler(0,yaw,0);
                recall=2.15f;Tell("The cutter is coming down.");return;
            }
            flying=true;autopilot=opening=firstPerson=false;body.enabled=false;
            pitch=9;cruise=0;heading=yaw;cameraTurn=bank=0;
            CameraShip(0);
            Tell("W S  speed    A D  helm    Space / Q  altitude    C  deck    F  land    T  follow bearing",8);
        }
        void Walk(Orders o,float dt){
            if(TravelLift(o,dt))return;
            yaw+=o.look.x;pitch=Mathf.Clamp(pitch-o.look.y,-86,86);
            bool grounded=body.isGrounded && rise<=0;
            grace=grounded?.095f:grace-dt;
            jumpWindow=o.jump?.115f:jumpWindow-dt;
            if(grounded){rise=-2.5f;gliding=false;}
            if(grace>0&&jumpWindow>0){rise=6.45f;grace=jumpWindow=0;grounded=false;}
            if(!grounded && o.jumpHeld && rise<-.5f && HasGlider)gliding=true;
            if(!o.jumpHeld)gliding=false;
            rise=gliding?Mathf.MoveTowards(rise,-2.32f,56*dt):Mathf.Max(-52,rise-21*dt);
            var h=Quaternion.Euler(0,yaw,0);
            var wish=h*new Vector3(o.move.x,0,o.move.y);
            if(gliding)wish=(wish+h*Vector3.forward).normalized;
            var stride=gliding?16.8f:o.run?7.5f:o.slow?1.65f:3.8f;
            velocity=Vector3.MoveTowards(velocity,Vector3.ClampMagnitude(wish,1)*stride,dt*(grounded?34:gliding?19:9));
            var delta=(velocity+Vector3.up*rise)*dt;
            int steps=Mathf.Clamp(Mathf.CeilToInt(delta.magnitude/.19f),1,16);
            for(int i=0;i<steps;i++)body.Move(delta/steps);
            if(body.isGrounded && !gliding){
                step+=velocity.magnitude*dt*1.83f;
                if(!Sea(Foot,out var stage)||Foot.y>stage)refuge=Foot;
            }
            if(Foot.y<38 || (Sea(Foot,out var level)&&Foot.y<level-.82f && Foot.y>land.SampleHeight(Foot)-3)){
                Stand(refuge+Vector3.up*.11f,yaw);Tell("Back on the last dry footing.");
            }
            float head=grounded?Mathf.Sin(step*2)*Mathf.Min(.022f,.004f*velocity.magnitude):0;
            transform.SetPositionAndRotation(Foot+Vector3.up*(eyeHeight+head),Quaternion.Euler(pitch,yaw,gliding?-o.move.x*9:0));
            if(recall>0){
                recall-=dt;ship.position=berth+Vector3.up*(Mathf.Max(0,recall)*Mathf.Max(0,recall)*7.79f);
                if(recall<=0 && (Foot-berth).sqrMagnitude<729)Board();
            }
            else {
                var target=berth+Vector3.up*.18f*Mathf.Sin(Time.time);
                ship.position=Vector3.MoveTowards(ship.position,target,dt*6);
            }
        }
        void CameraShip(float dt)=>ViewCutter(dt);
        void Fly(Orders o,float dt){
            if(o.deck)firstPerson=!firstPerson;
            cameraTurn+=o.look.x;pitch=Mathf.Clamp(pitch-o.look.y,firstPerson?-75:-27,firstPerson?78:66);
            if(o.guide){autopilot=!autopilot;opening=false;}
            float vertical=(o.higher?1:0)-(o.lower?1:0),rudder=o.move.x;
            if(o.move.sqrMagnitude>.01f || vertical!=0 || o.slow){opening=autopilot=false;}
            Vector3 p=ship.position;

            float altitude=p.y;
            if(autopilot){
                var offset=Target-p;offset.y=0;
                float distance=offset.magnitude;
                rudder=Mathf.Clamp(Mathf.DeltaAngle(heading,Mathf.Atan2(offset.x,offset.z)*Mathf.Rad2Deg)/22,-1,1);
                float goal=distance<7?0:Mathf.Clamp(distance*.38f,4,opening?47:77);
                cruise=Mathf.MoveTowards(cruise,goal*(1-.81f*Mathf.Abs(rudder)),dt*33);
                altitude=Target.y+Mathf.Clamp(distance*.225f,11,125);
                for(int j=0;j<5;j++)altitude=Mathf.Max(altitude,Floor(p+offset.normalized*Mathf.Min(distance,j*35))+Mathf.Min(53,distance*.29f+10));
                if(distance<12 && Mathf.Abs(cruise)<6 && Mathf.Abs(p.y-Target.y)<46){
                    cruise=0;autopilot=false;opening=false;Tell("Over the approach. Press F to step ashore.");
                }
            }else{
                if(o.slow)cruise=Mathf.MoveTowards(cruise,0,dt*46);
                else cruise=Mathf.MoveTowards(cruise,o.move.y*(o.run?89:38),dt*24);
                altitude+=vertical*dt*(o.run?46:22);
            }
            heading+=rudder*dt*(autopilot?61:47);
            bank=Mathf.Lerp(bank,-rudder*18,dt*2.9f);
            var direction=Quaternion.Euler(0,heading,0)*Vector3.forward;
            var next=p+direction*cruise*dt;
            var seabed=Floor(next);bool onLake=Sea(next,out float lake);
            float minimum=onLake?lake:Mathf.Max(125,seabed+4.2f);
            if(seabed<40)minimum=149;
            if(!autopilot && onLake && p.y-lake<.62f && !o.higher)altitude=lake;
            var verticalGoal=Mathf.Clamp(altitude,minimum,1950);
            float targetHeight=Mathf.MoveTowards(p.y,verticalGoal,(autopilot?54:49)*dt);
            if(targetHeight<minimum-.08f){next=p;targetHeight=Mathf.MoveTowards(p.y,minimum,45*dt);cruise*=.92f;}
            if(Mathf.Abs(next.x)>4930||Mathf.Abs(next.z)>3150){next=p;cruise=0;Tell("Turn back toward the Divide.");}
            if(Mathf.Abs(cruise)>1 && Physics.SphereCast(p+Vector3.up*3,2.1f,direction*Mathf.Sign(cruise),out var hit,7.3f,Solid & ~(1<<2),QueryTriggerInteraction.Ignore)){
                next=p;cruise=0;targetHeight=p.y+dt*24;
            }
            next.y=targetHeight;
            float availableRoll=onLake?Mathf.SmoothStep(8,18,Mathf.Clamp01((next.y-lake)/4.5f)):18;
            float heel=bank*(availableRoll/18);
            float trim=Mathf.Clamp((p.y-next.y)*.1f/Mathf.Max(.001f,dt),-5,5);
            ship.SetPositionAndRotation(next,Quaternion.Euler(trim,heading,heel));
            yaw=heading;CameraShip(dt);
        }
        static Orders ReadOrders(float dt){
            var k=Keyboard.current;var m=Mouse.current;var pad=Gamepad.current;
            Orders o=default;
            if(k!=null){
                o.move=new Vector2((k.dKey.isPressed?1:0)-(k.aKey.isPressed?1:0),(k.wKey.isPressed?1:0)-(k.sKey.isPressed?1:0));
                o.run=k.shiftKey.isPressed;o.slow=k.ctrlKey.isPressed;
                o.higher=o.jumpHeld=k.spaceKey.isPressed;o.jump=k.spaceKey.wasPressedThisFrame;o.lower=k.qKey.isPressed;
                o.board=k.fKey.wasPressedThisFrame;o.use=k.eKey.wasPressedThisFrame;o.guide=k.tKey.wasPressedThisFrame;
                o.deck=k.cKey.wasPressedThisFrame;o.reset=k.rKey.wasPressedThisFrame;
            }
            if(m!=null && Cursor.lockState==CursorLockMode.Locked)o.look=m.delta.ReadValue()*.095f;
            if(pad!=null){
                o.move+=pad.leftStick.ReadValue();o.look+=pad.rightStick.ReadValue()*dt*159;
                o.jump|=pad.buttonSouth.wasPressedThisFrame;o.jumpHeld|=pad.buttonSouth.isPressed;
                o.higher|=pad.buttonSouth.isPressed;o.lower|=pad.buttonEast.isPressed;
                o.board|=pad.buttonNorth.wasPressedThisFrame;o.use|=pad.buttonWest.wasPressedThisFrame;
                o.run|=pad.rightTrigger.isPressed;o.deck|=pad.leftShoulder.wasPressedThisFrame;
                o.guide|=pad.rightShoulder.wasPressedThisFrame;
            }
            return o;
        }
        public void Advance(Orders o,float dt){
            if(o.reset){
                if(flying){cameraTurn=0;pitch=10;cruise=0;autopilot=false;}
                else Stand(refuge+Vector3.up*.105f,yaw);
            }
            if(o.board && !passenger)Board();
            if(flying)Fly(o,dt);
            else Walk(o,dt);
            if(!flying)RestCutter(dt);
            Interact(o);
        }
    }
}
