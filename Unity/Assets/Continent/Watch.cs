using System;
using UnityEngine;
using System.IO;
using UnityEngine.InputSystem;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        [Serializable] class Ledger {
            public int format=1;
            public int[] step=new int[8];
            public Vector3 at;
            public float yaw;
            public string next="L4";
        }
        Ledger ledger=new();
        string FileName=>Path.Combine(Application.persistentDataPath,"Keeper-Watershed-01.json");
        public bool HasGlider=>ledger.step[3]>=4;
        static readonly string[] Landmarks={"L-01","B-01","C-09","S-01","M-01","R-01","K-01","L-02"};
        static readonly string[] NextSite={"B5","C3","S2","M2","R2","K1","L1","L4"};
        static readonly string[] Chapter={"The empty watch","A borrowed answer","The breathing garden","The first boat","The missing interval","The blue arch","Five replies","The last house"};
        // Local mechanisms retain their selected stop. Each test can be repeated
        // and wrong settings have visible feedback without losing a solved step.
        readonly struct Mark {
            public readonly string clue,first,second,reply;
            public readonly int stop;
            public Mark(string clue,string a,string b,int correct,string reply){
                this.clue=clue;first=a;second=b;this.reply=reply;stop=correct;
            }
        }
        static readonly Mark[][] Rounds={
            new Mark[]{
                new("Your tally still hangs here. The glass says nobody came.","Read the chipped prism","Polish the lens",0,"The crack splits your mark in two. Dispatch received only one."),
                new("The grass bends toward the orchard. Where should the vane face?","Toward the stairs","Into the grass",1,"A strip of sailcloth rises beyond the sill."),
                new("The second vane catches the loose cloth.","Turn toward the bronze bell","Point back at the cloth",0,"The bronze tongue lifts. A little shutter rattles."),
                new("The last garden is still cold.","Light the court","Open the garden shutter",1,"The far window moves. Everwatch has a witness.")},
            new Mark[]{
                new("Try the short call on the old test wheel.","One opening","Split the shutters",0,"Both lines stamp a single mark."),
                new("Ask a different question.","Split the shutters","One opening",0,"Dispatch repeats one stripe. The vane cuts two."),
                new("Choose the line that answered today.","Dispatch repeater","Slipway vane",1,"Yesterday’s bearing cleared an empty quay. The launch never sailed.")},
            new Mark[]{
                new("A seed is pinned against the glass.","Steady wind","One short gust",1,"A seed lifts. A smaller hand held this shutter once."),
                new("Water circles inside the bowl.","Open the root channel","Raise the float",0,"The first roots darken with water."),
                new("A strip of silk hangs still behind the tongue.","Close the intake","Free the return",1,"The garden exhales. Chimes carry the note uphill.")},
            new Mark[]{
                new("The rescue beam falls short of the boat.","Use the worn extra notch","Stay on the index",0,"Aven forced the light past its stop. The crew caught the rope."),
                new("The brass catch has been bolted down.","Hold it at full sun","Expose the painted return",1,"The emergency order never ended. The wind had changed."),
                new("There is a pin under the gold track.","Withdraw it","Lock the track",0,"The mirror can listen again."),
                new("Set the prism. Take the folding wings.","Hold the rescue angle","Free the lens",1,"Shade begins to move. Hold jump in a fall to glide.")},
            new Mark[]{
                new("The mosaic breaks at the marble lip.","Join the two halves","Turn away from the pool",0,"The missing groove lies under the reflection."),
                new("Glare hides the return line.","Open the sunward side","Shade the pool",1,"Reflected stars pick out another track."),
                new("Follow the second track.","The dry rim","The reflected groove",1,"Every launch has a refuge receipt except yours. Follow the water down.")},
            new Mark[]{
                new("Look for the broken moon in the flood seal.","Use the submerged half","Use the high seal",0,"A notch gives way. The lower gallery runs under the ridge."),
                new("Water presses against the regulator.","Shut both valves","Redirect the return",1,"The head of water frees the incline lift.")},
            new Mark[]{
                new("Aven’s ledger sits beside Maera’s working folio.","Follow the two pins","Clasp the emergency track",0,"Aven kept the rescue light on. Maera drew a way to let it rest."),
                new("Each guide reads only one wind.","Fix the bearing here","Let the five mirrors answer",1,"There is movement at the far window."),
                new("Both trains are turning. The heart is held.","Clear both pins","Stop both trains",0,"In the silence, five points move."),
                new("Choose where the first light goes.","The high court","The last house",1,"The five guides answer in turn. Someone is coming home.")},
            new Mark[]{
                new("The sill is cold. A rope moves in the dark.","Set down your lamp","Send a copy of the old signal",0,"One pull. Then a different one. Someone is here.")}
        };
        public readonly Vector3[] controls=new Vector3[8];
        readonly Transform[] dials=new Transform[8], beacons=new Transform[8];
        public int nearby {get;private set;}=-1;
        public int choice {get;private set;}
        string toast="";
        float until,saveTimer;
        public void Tell(string words,float duration=5){toast=words;until=Time.unscaledTime+duration;}
        public int Stage(int i)=>ledger.step[i];
        public bool Lit(int i)=>Stage(i)>=Rounds[i].Length;
        bool Allowed(int i)=>i switch {
            5=>Lit(4), 6=>Lit(0)&&Lit(1)&&Lit(2)&&Lit(3)&&Lit(4)&&Lit(5),7=>Lit(6),_=>true
        };
        public void Stations(){
            for(int i=0;i<Landmarks.Length;i++){
                var l=lots[Landmarks[i]];
                var p=l.entrance+l.Rotation*new Vector3(i==6?3.1f:1.9f,0,-3.8f);
                p.y=Mathf.Max(land.SampleHeight(p),p.y-.11f)+.01f;
                // The returning Keeper reads the graft register on its old
                // sill. Keep the restored rain channel free of a pedestal.
                if(i==7)p=l.entrance+l.Rotation*new Vector3(-3.42f,-.063f,-1.56f);
                controls[i]=p;
                string family=i==7?"Scion":"";
                var plinth=Mechanism(family+"Reader",null,p);
                plinth.rotation=i==7?l.Rotation*Quaternion.Euler(0,-22,0):l.Rotation;
                var collider=plinth.gameObject.AddComponent<BoxCollider>();
                collider.size=new Vector3(.88f,1.15f,.88f);collider.center=new Vector3(0,.58f,0);
                if(i==7){
                    collider.size=new Vector3(1.02f,1.91f,.83f);
                    collider.center=new Vector3(0,.951f,.038f);
                }
                dials[i]=Mechanism(family+"Wheel",plinth,new Vector3(0,1.39f,0));
                beacons[i]=Mechanism(family+"Reply",plinth,new Vector3(0,1.39f,-.12f));
                beacons[i].gameObject.SetActive(Lit(i));
            }
        }
        public bool Operate(int i,int option){
            if(i<0||i>=8||flying || Vector3.Distance(Foot,controls[i])>3.7f)return false;
            if(!Allowed(i)){Tell(i==5?"The moon mosaic in the library holds the seal.":i==6?"Restore the five lights and the water regulator first.":"A reply from the Crown has yet to arrive.");return false;}
            if(Lit(i)){Tell(Rounds[i][^1].reply);return false;}
            var test=Rounds[i][Stage(i)];
            if(option!=test.stop){Tell("The dial falls back against its stop. Read the other side of the wheel.",3.5f);Chime(132);return false;}
            if(i==1)swing=7.66f;
            ledger.step[i]++;Tell(test.reply,7);Chime(330+i*44);
            if(Lit(i)){
                beacons[i].gameObject.SetActive(true);
                Destination=NextSite[i];Ping(i);
            }
            Save();return true;
        }
        void Interact(Orders o){
            int prev=nearby;nearby=-1;
            for(int i=0;i<8;i++){
                var dist=Vector3.Distance(Foot,controls[i]);
                if(!flying && dist<3.7f)nearby=i;
                if(dist<84){
                    float stop=Lit(i)?0:i==prev && choice==1?42:-42;
                    dials[i].localRotation=Quaternion.Slerp(dials[i].localRotation,Quaternion.Euler(0,0,stop+90*Stage(i)),Time.deltaTime*6);
                }
            }
            if(prev!=nearby)choice=0;
            if(!flying && nearby>=0){
                if(o.lower)choice=1-choice;
                if(o.use)Operate(nearby,choice);
            }
            if(!IsReview && Time.unscaledTime>saveTimer){Save();saveTimer=Time.unscaledTime+18;}
        }
        bool Restore(){
            if(!File.Exists(FileName))return false;
            try{
                var l=JsonUtility.FromJson<Ledger>(File.ReadAllText(FileName));
                if(l.format!=1||l.step==null||l.step.Length!=8||!anchors.ContainsKey(l.next)||l.at.y<50 || !float.IsFinite(l.at.sqrMagnitude))return false;
                ledger=l;Destination=l.next;
                stream.Refresh(l.at,true);
                Stand(l.at+Vector3.up*.15f,l.yaw);return true;
            }catch(Exception e){Debug.LogWarning(e.Message);return false;}
        }
        void Save(){
            if(IsReview||flying||!body||gliding||Math.Abs(rise)>5 || liftMoving || refuge.y<45)return;
            ledger.at=refuge;ledger.yaw=yaw;ledger.next=Destination;
            try {
                Directory.CreateDirectory(Application.persistentDataPath);
                File.WriteAllText(FileName+".part",JsonUtility.ToJson(ledger));
                if(File.Exists(FileName))File.Replace(FileName+".part",FileName,FileName+".prev");
                else File.Move(FileName+".part",FileName);
            }catch(IOException e){Debug.LogWarning(e.Message);}
        }
        void OnApplicationQuit()=>Save();
        void OnApplicationFocus(bool active){if(!active&&!IsReview)Save();}
    }
}
