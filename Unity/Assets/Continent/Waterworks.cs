using System;
using System.IO;
using UnityEngine;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        Transform car, bellHead;
        float swing;
        const float Lower=180.19f,Upper=524.22f;
        readonly Vector3 liftAxis=new(1656,0,280);
        float level=Lower, arrival=Lower, liftTime, departure;
        bool liftMoving,passenger;
        TerrainData original,sculpt;
        void Landscape(){
            var terrain=Terrain.activeTerrain;
            original=terrain.terrainData;
            sculpt=Instantiate(original);sculpt.name="Divide • terraced relief";
            var path=Path.Combine(Art.Root,"relief.f32");
            if(File.Exists(path)){
                int n=sculpt.heightmapResolution;
                var heights=new float[n,n];
                var b=File.ReadAllBytes(path);Buffer.BlockCopy(b,0,heights,0,b.Length);
                sculpt.SetHeights(0,0,heights);
            }
            // The surface remains continuous over the mirror gallery, with
            // actual terrain apertures where the shaft and tunnel break through.
            var holes=sculpt.GetHoles(0,0,2048,2048);
            for(int j=890;j<1170;j++) for(int i=1390;i<1450;i++){
                float x=i*4+2-4096,z=j*2.25f+1.125f-2304;
                bool mouth=z>=-232 && z<=-214 && Mathf.Abs(x-1568)<5;
                if((Mathf.Abs(x-1656)<4.1f && Mathf.Abs(z-280)<4.51f)||mouth)holes[j,i]=false;
            }
            sculpt.SetHoles(0,0,holes);
            terrain.terrainData=sculpt;
            terrain.GetComponent<TerrainCollider>().terrainData=sculpt;
            terrain.heightmapPixelError=1;
            terrain.Flush();
            // Clear talus struck by the gallery cut, including its old collision.
            var cut=new Bounds(new Vector3(1568,193.5f,-238),new Vector3(18,15,38));
            // These four original escarpment pieces cut across the new switchback.
            // Retain the adjoining overhangs and their shadow on the stone gallery.
            Vector3[] encroachments={
                new(993.4f,379.6f,-26.2f),new(994.6f,428.6f,-14.6f),
                new(1099.7f,374.4f,-55.3f),new(1221.9f,320.2f,-67.5f)};
            foreach(string group in new[]{"Blue Arch • exposed beds","Waterline • exposed stone"}){
                var stones=GameObject.Find(group);
                if(!stones)continue;
                foreach(var r in stones.GetComponentsInChildren<MeshRenderer>()){
                    bool across=r.bounds.size.y<34 && r.bounds.Intersects(cut);
                    foreach(var p in encroachments)if((r.transform.position-p).sqrMagnitude<.25f)across=true;
                    if(!across)continue;
                    if(IsReview)Debug.Log($"Cut passage through {r.name} {r.bounds}");
                    r.gameObject.SetActive(false);
                }
            }
        }
        void Lift(){
            var tower=lots["L-01"];
            var vane=Mechanism("Crest",null,tower.p+Vector3.up*70.22f);
            vane.rotation=tower.Rotation;vane.localScale=Vector3.one*1.4f;
            Mechanism("Fireglass",vane,Vector3.zero);
            var quay=lots["B-01"];
            float scale=1.96f*quay.scale.x;
            bellHead=new GameObject("Bearing of the great bell").transform;
            bellHead.position=quay.p+Vector3.up*(quay.scale.x*18+(17.94f-5.04f)*scale);
            bellHead.localScale=Vector3.one*scale;
            Mechanism("ST02-Bronze",bellHead,new Vector3(0,-17.94f,-12.6f));
            car=Mechanism("Carriage",null,liftAxis+Vector3.up*Lower);
            var platform=car.gameObject.AddComponent<BoxCollider>();
            platform.size=new Vector3(8,.7f,8);platform.center=Vector3.down*.36f;
            var t=Mechanism("Shaft",null,liftAxis+Vector3.up*Lower);
            foreach(int axis in new[]{-1,1}){
                var wall=t.gameObject.AddComponent<BoxCollider>();wall.center=new Vector3(4.54f*axis,172,0);wall.size=new Vector3(.55f,344,10);
            }
            var room=Mechanism("Crest",null,new Vector3(1650,185,40));
            room.rotation=Quaternion.Euler(0,90,0);
            Mechanism("Fireglass",room,Vector3.zero);
        }
        void SoundBell(){
            float angle=Mathf.Sin(Time.time*.81f)*1.15f+Mathf.Sin(swing*3.28f)*14*Mathf.Clamp01(swing*.31f);
            bellHead.localRotation=Quaternion.Euler(angle,0,0);
            swing=Mathf.Max(0,swing-Time.deltaTime);
        }
        bool AtLift=>Vector2.Distance(new Vector2(Foot.x,Foot.z),new Vector2(liftAxis.x,liftAxis.z))<7;
        bool TravelLift(Orders o,float dt){
            if(liftMoving){
                liftTime+=dt/17;
                level=Mathf.SmoothStep(departure,arrival,liftTime);
                car.position=liftAxis+Vector3.up*level;
                if(passenger){
                    yaw+=o.look.x;pitch=Mathf.Clamp(pitch-o.look.y,-82,82);
                    body.transform.position=car.position+Vector3.up*.068f;
                    transform.SetPositionAndRotation(Foot+Vector3.up*eyeHeight,Quaternion.Euler(pitch,yaw,0));
                }
                if(liftTime>=1){
                    liftMoving=false;
                    if(passenger){Stand(car.position+Vector3.up*.07f,yaw,pitch);passenger=false;}
                }
                return passenger;
            }
            if(o.use && AtLift){
                if(!Lit(5)){Tell("Open the return line at the Blue Arch first.");return false;}
                passenger=Mathf.Abs(level-Foot.y)<2.4f;
                if(passenger)body.enabled=false;
                departure=level;arrival=level==Lower?Upper:Lower;
                liftTime=0;liftMoving=true;
                Tell(passenger?"The counterweight is free.":"The lift is coming.");
                return passenger;
            }
            return false;
        }
        AudioSource bell;
        AudioClip bellSound;
        void Chime(float hz){
            if(IsReview)return;
            if(!bell){
                bell=gameObject.AddComponent<AudioSource>();
                var samples=new float[44100*3];
                for(int i=0;i<samples.Length;i++){
                    float t=i/44100f, a=t*330*2*Mathf.PI;
                    samples[i]=.21f*Mathf.Min(1,t*60)*Mathf.Exp(-1.85f*t)*(Mathf.Sin(a)+.42f*Mathf.Sin(a*2.005f)+.16f*Mathf.Sin(a*2.83f));
                }
                bellSound=AudioClip.Create("Return vane",samples.Length,1,44100,false);
                bellSound.SetData(samples,0);bell.clip=bellSound;
            }
            bell.pitch=hz/330;bell.Play();
        }
        readonly Transform[] replies=new Transform[7];
        void Ping(int i){
            if(i>=7||replies[i])return;
            var p=lots[Landmarks[i]];
            var pos=p.p+Vector3.up*(new float[]{59.51f,56,20,35,20,15,40}[i]*p.scale.y);
            replies[i]=Mechanism("Fireglass",null,pos);
            replies[i].localScale=Vector3.one*1.9f;
        }
    }
}
