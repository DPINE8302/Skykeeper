using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEditor;
using UnityEditor.SceneManagement;
using Skykeeper.Editor;
using System;
using System.IO;

namespace Skykeeper.Voyage.Editor
{
    [InitializeOnLoad]
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public static partial class Launch
    {
        public const string Scene="Assets/Generated/Continent.unity";
        const string Key="Skykeeper.Continent.Review";
        static Launch(){
            if(Application.isBatchMode && SessionState.GetBool(Key,false)) Start();
        }
        [MenuItem("Skykeeper/Continent/Assemble playable world")]
        public static void Build(){
            if(!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            if(!File.Exists(WorldStudy.ScenePath))WorldStudy.Build();
            var renderer=AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/RefreshRenderer.asset");
            if(!renderer.postProcessData){
                renderer.postProcessData=AssetDatabase.LoadAssetAtPath<PostProcessData>(
                    "Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
                if(!renderer.postProcessData)throw new IOException("URP post processing resources unavailable");
                renderer.SetDirty();
                EditorUtility.SetDirty(renderer);
            }
            var scene=EditorSceneManager.OpenScene(WorldStudy.ScenePath);
            var camera=Camera.main;
            var survey=camera.GetComponent<SurveyCamera>();
            survey.enabled=false;
            UnityEngine.Object.DestroyImmediate(survey.walk.volumes);
            UnityEngine.Object.DestroyImmediate(survey.plots);
            var v=camera.gameObject.AddComponent<Voyage>();
            camera.gameObject.name="The keeper";
            camera.gameObject.AddComponent<AudioListener>();
            camera.GetUniversalAdditionalCameraData().antialiasing=AntialiasingMode.FastApproximateAntialiasing;
            Material Save(string name,string shader){
                var mat=new Material(Shader.Find(shader)){enableInstancing=true};
                AssetDatabase.CreateAsset(mat,"Assets/Generated/"+name+".mat");
                return mat;
            }
            v.cutterFinish=Save("Cutter","Skykeeper/Cloud cutter");
            v.stone=Save("Ivory and brass","Skykeeper/Worn masonry");
            v.blossoms=Save("Botanic collection","Skykeeper/First Light flora");
            v.glass=Save("Observatory glazing","Skykeeper/Cobalt glazing");
            v.streamWater=Save("Falls","Skykeeper/Falling spring");
            var track="Assets/Generated/Between.mp3";
            var imp=AssetImporter.GetAtPath(track) as AudioImporter;
            if(imp!=null){
                var settings=imp.defaultSampleSettings;
                settings.loadType=AudioClipLoadType.Streaming;settings.quality=.87f;
                imp.defaultSampleSettings=settings;imp.SaveAndReimport();
                v.score=AssetDatabase.LoadAssetAtPath<AudioClip>(track);
            }
            if(!EditorSceneManager.SaveScene(scene,Scene))throw new IOException(Scene);
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Scene,true)};
            AssetDatabase.SaveAssets();
        }
        static int tick,shot;
        static string folder;
        static double since;
        static string[] jobs;
        public static void Review(){
            if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
            if(!File.Exists(Scene)||Environment.GetEnvironmentVariable("REBUILD")=="1")Build();
            EditorSceneManager.OpenScene(Scene);
            SessionState.SetBool(Key,true);Start();
            EditorApplication.delayCall+=()=>EditorApplication.EnterPlaymode();
        }
        static void Start(){
            tick=shot=0;SurveyPoints();
            folder=Environment.GetEnvironmentVariable("SHOTS")??"Library/ContinentReview";
            Directory.CreateDirectory(folder);
            jobs=(Environment.GetEnvironmentVariable("ROUTE")??"L-01 B-01 C-09 S-01 M-01 K-01 R-01 L-02").Split(' ');
            since=EditorApplication.timeSinceStartup;
            EditorApplication.update-=Tick;EditorApplication.update+=Tick;
        }
        static void Finish(int code){SessionState.SetBool(Key,false);EditorApplication.update-=Tick;EditorApplication.Exit(code);}
        static void Tick(){
            try {
                if(EditorApplication.timeSinceStartup-since>1800)throw new TimeoutException();
                if(!Application.isPlaying || Time.frameCount<7)return;
                var v=Voyage.Active;if(!v)return;
                if(shot==jobs.Length){Debug.Log("Continent • complete "+shot);Finish(0);return;}
                var job=jobs[shot];
                if(job=="GardenWalk"||job=="UpHill"){Footsteps(v,job);return;}
                if(job=="arrival"||job=="bank"||job=="quay"||job.StartsWith("walk_")){Movement(v,job);return;}
                if(job.StartsWith("time_")){Timing(v,job);return;}
                if(tick==0)Inspect(v,job);
                if(++tick==6){
                    Capture(v.eye,job);
                    shot++;tick=0;
                }
            } catch(Exception ex){Debug.LogException(ex);Finish(1);}
        }
        static void Capture(Camera camera,string name){
            bool lens=name=="Waylight"||name.EndsWith("--Waylight",StringComparison.Ordinal);
            int w=lens?1280:1600,h=lens?800:900;
            var target=RenderTexture.GetTemporary(w,h,24);
            var previous=RenderTexture.active;var old=camera.targetTexture;
            if(Environment.GetEnvironmentVariable("REFLECTIONS")=="1" && Shader.GetGlobalTexture("_ShoreReflection") is RenderTexture mirror){
                var check=new Texture2D(mirror.width,mirror.height,TextureFormat.RGB24,false);
                RenderTexture.active=mirror;
                check.ReadPixels(new Rect(0,0,mirror.width,mirror.height),0,0);check.Apply();
                RenderTexture.active=previous;
                File.WriteAllBytes(Path.Combine(folder,name+"-mirror.png"),check.EncodeToPNG());
                UnityEngine.Object.DestroyImmediate(check);
            }
            var image=new Texture2D(w,h,TextureFormat.RGB24,false);
            try{
                camera.targetTexture=target;
                var oldLines=GL.wireframe;
                try{GL.wireframe=wire;camera.Render();}
                finally{GL.wireframe=oldLines;}
                RenderTexture.active=target;
                image.ReadPixels(new Rect(0,0,w,h),0,0);image.Apply();
                File.WriteAllBytes(Path.Combine(folder,name+".png"),image.EncodeToPNG());
            }finally{
                camera.targetTexture=old;RenderTexture.active=previous;
                RenderTexture.ReleaseTemporary(target);UnityEngine.Object.DestroyImmediate(image);
            }
        }
    }
}
