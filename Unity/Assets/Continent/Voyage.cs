using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Skykeeper.Voyage
{
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    [DefaultExecutionOrder(-150)]
    public partial class Voyage : MonoBehaviour
    {
        public Material stone, glass;
        public AudioClip score;
        public RegionData data { get; private set; }
        public ArtStream stream { get; private set; }
        public readonly Dictionary<string, Place> lots=new();
        public readonly Dictionary<string, Vector3> anchors=new();
        public Camera eye { get;private set; }
        public static Voyage Active {get;private set;}
        public float yaw, pitch;
        public bool night;
        public Vector3 Aim=>eye.transform.forward;
        public Vector3 At=>transform.position;
        public void Look(Vector3 at,Vector3 towards,bool cut=true) {
            transform.SetPositionAndRotation(at,Quaternion.LookRotation(towards-at));
            yaw=transform.eulerAngles.y;pitch=Mathf.DeltaAngle(0,transform.eulerAngles.x);
            if(cut){Climate();stream.Refresh(at,true);Physics.SyncTransforms();}
        }
        Texture2D streets;
        void Awake(){
            Active=this;
            eye=GetComponent<Camera>();eye.fieldOfView=59;eye.nearClipPlane=.075f;
            data=JsonUtility.FromJson<RegionData>(File.ReadAllText(Path.Combine(Art.Root,"world.json")));
            foreach(var b in data.buildings)lots[b.id]=b;
            foreach(var a in data.sites)anchors[a.id]=a.p;
            streets=new Texture2D(8192,4608,TextureFormat.R8,false,true){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            streets.LoadRawTextureData(File.ReadAllBytes(Path.Combine(Art.Root,"stones.r8")));
            streets.Apply(false,true);Shader.SetGlobalTexture("_RoadWidths",streets);
            Gardens();
            stream=new ArtStream(data.buildings,stone,glass,new GameObject("Settlements and roads").transform);
            Shader.SetGlobalFloat("_Voyage",1);
            RenderSettings.sun.transform.rotation=Quaternion.LookRotation(new Vector3(.567f,-.559f,.605f));
            RenderSettings.sun.shadowBias=.38f;RenderSettings.sun.shadowNormalBias=.44f;
            if(!Application.isBatchMode && score){
                var song=gameObject.AddComponent<AudioSource>();song.clip=score;song.volume=.37f;song.loop=true;song.Play();
            }
            var porch=lots["L-01"];
            Look(porch.entrance-porch.Rotation*Vector3.forward*19+Vector3.up*1.67f,porch.p+Vector3.up*11);
        }
        void Climate(){
            float lake=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(370,950,Vector3.Distance(At,anchors["M3"])));
            float deep=At.x>1200 && At.z<230 && At.z> -360 ? 1-Mathf.InverseLerp(193,315,At.y):0;
            Shader.SetGlobalFloat("_Moonlight",night?1:lake);
            Shader.SetGlobalFloat("_Hollow",deep);
            Shader.SetGlobalVector("_WarmPool",new Vector4(At.x,At.y,At.z,.19f));
            Shader.SetGlobalFloat("_LanternPower",.6f+deep);
        }
        void Update(){
            Climate();
            stream.Refresh(At);
        }
        void OnDestroy(){
            if(Active==this)Active=null;
            foreach(var key in new[]{"_Moonlight","_Hollow","_Voyage","_Squall","_LanternPower"})Shader.SetGlobalFloat(key,0);
            foreach(var g in gardens.Values)g.art.Dispose();
            if(streets)Destroy(streets);
            stream?.Dispose();
        }
    }
}
