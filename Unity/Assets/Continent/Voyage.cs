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
        Texture2D streets, horizon;
        void Awake(){
            Active=this;
            eye=GetComponent<Camera>();eye.fieldOfView=59;eye.nearClipPlane=.075f;
            data=JsonUtility.FromJson<RegionData>(File.ReadAllText(Path.Combine(Art.Root,"world.json")));
            foreach(var b in data.buildings)lots[b.id]=b;
            foreach(var a in data.sites)anchors[a.id]=a.p;
            streets=new Texture2D(8192,4608,TextureFormat.R8,false,true){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            streets.LoadRawTextureData(File.ReadAllBytes(Path.Combine(Art.Root,"stones.r8")));
            streets.Apply(false,true);Shader.SetGlobalTexture("_RoadWidths",streets);
            horizon=new Texture2D(2049,2049,TextureFormat.RGBA64,true,true){
                name="Ice and light",wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Trilinear};
            horizon.SetPixelData(File.ReadAllBytes(Path.Combine(Art.Root,"light.rgba64")),0);
            horizon.Apply(true,true);Shader.SetGlobalTexture("_DivideLight",horizon);
            OpenQuarry();Meadow();ReadDaylight();
            Landscape();River("Sill");River("Breath");
            Gardens();PlantBeds();
            stream=new ArtStream(data.buildings,stone,glass,new GameObject("Settlements and roads").transform);
            Shader.SetGlobalFloat("_Voyage",1);
            OrchardLight();SetSky(SkyState.Sun);
            RenderSettings.sun.shadowBias=.31f;RenderSettings.sun.shadowNormalBias=.387f;
            if(!Application.isBatchMode && score){
                var song=gameObject.AddComponent<AudioSource>();song.clip=score;song.volume=.37f;song.loop=true;song.Play();
            }
            StartPassage();DredgedBasin();Exposure();Lift();Stations();
            for(int i=0;i<7;i++)if(Lit(i))Ping(i);
        }
        void Climate(){
            float lake=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(323,840,Vector3.Distance(At,anchors["M3"])));
            lake*=Mathf.SmoothStep(0,1,Mathf.InverseLerp(-440,-740,At.z));
            float deep=At.x>1450 && At.z<290 ? Mathf.SmoothStep(0,1,Mathf.InverseLerp(-258,-193,At.z))*(1-Mathf.InverseLerp(193,315,At.y)):0;
            float Zone(string id,float near,float far)=>1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(near,far,Vector3.Distance(At,anchors[id])));
            Shader.SetGlobalFloat("_Eventide",weather==SkyState.Sunset?1:Mathf.Max(Zone("B2",420,1360),Zone("K4",215,1080))*(1-lake));
            Shader.SetGlobalFloat("_Cloudwood",Zone("C4",316,783));
            Shader.SetGlobalFloat("_Moonlight",night?1:lake);
            Shader.SetGlobalFloat("_Hollow",deep);
            Shader.SetGlobalVector("_WarmPool",new Vector4(At.x,At.y,At.z,.19f));
            Shader.SetGlobalFloat("_LanternPower",deep+(night?.24f:0));
        }
        void Update(){
            if(!IsReview)InputFrame();
            SoundBell();
            Shader.SetGlobalFloat("_Squall",opening?Mathf.SmoothStep(0,1,Mathf.InverseLerp(445,805,Vector3.Distance(ship.position,anchors["L4"]))):0);
            Climate();
            stream.Refresh(At);
        }
        void OnDestroy(){
            if(Active==this)Active=null;
            Harvest();CloseQuarry();CloseMeadow();CloseDaylight();
            ClearMirror();ShutdownOptics();
            foreach(var key in new[]{"_Moonlight","_Hollow","_Voyage","_Squall","_LanternPower","_Cloudwood","_Eventide","_CloudCover","_Redirected","_Inspection"})Shader.SetGlobalFloat(key,0);
            foreach(var g in gardens.Values){g.art.Dispose();g.tips?.Dispose();}
            if(leaves)Destroy(leaves);
            if(trunks)Destroy(trunks);
            if(streets)Destroy(streets);
            if(horizon)Destroy(horizon);
            foreach(var waterMesh in rivers)Destroy(waterMesh);
            if(!IsReview){Cursor.visible=true;Cursor.lockState=CursorLockMode.None;}
            if(sculpt){
                if(land){land.terrainData=original;land.GetComponent<TerrainCollider>().terrainData=original;}
                Destroy(sculpt);
            }
            if(bellSound)Destroy(bellSound);
            foreach(var a in apparatus)a.Dispose();
            stream?.Dispose();
        }
    }
}
