using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace Skykeeper.Editor
{
    // Batch only. Keep captures in the local Library, outside the source tree.
    [InitializeOnLoad]
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup] // The batch runner spans entry into Play Mode.
    public static class StudySmoke
    {
        const string Flag = "Skykeeper.RF03.Smoke";
        static double start;
        static int step, filmFrame, lastFrame;
        static bool film;
        static readonly int[] shots={24,18,19,23};

        static StudySmoke()
        {
            if (Application.isBatchMode && SessionState.GetBool(Flag, false)) Watch();
        }

        public static void Run()
        {
            if (!Application.isBatchMode) throw new InvalidOperationException("Run in batch mode without -quit.");
            WorldStudy.Validate();
            SessionState.SetBool(Flag, true);
            Watch();
            EditorApplication.delayCall += () => EditorApplication.EnterPlaymode();
        }

        static void Watch()
        {
            step = 0;
            filmFrame = 0;
            lastFrame = -1;
            film = Array.IndexOf(Environment.GetCommandLineArgs(),"-rf03Tour")>=0;
            start = EditorApplication.timeSinceStartup;
            EditorApplication.update -= Tick;
            EditorApplication.update += Tick;
        }

        static void Tick()
        {
            try
            {
                if (EditorApplication.timeSinceStartup - start > (film ? 240 : 100)) throw new TimeoutException();
                if (!Application.isPlaying || Time.frameCount < 8) return;
                var cam = Camera.main;
                var survey = cam.GetComponent<SurveyCamera>();
                if (film && step>=survey.views.Length)
                {
                    if(Time.frameCount==lastFrame)return;
                    lastFrame=Time.frameCount;
                    const int shotFrames=96;
                    int shot=filmFrame/shotFrames;
                    int pose=shots[shot];
                    float t=(filmFrame%shotFrames)/(shotFrames-1f);
                    if(filmFrame%shotFrames==0)survey.Jump(pose);
                    float metres=shot==0?47:shot==1?23:shot==2?99:370;
                    cam.transform.position=survey.views[pose].position+cam.transform.forward*(metres*t)
                        +cam.transform.right*(metres*.24f*t);
                    Capture(cam,filmFrame,true);
                    if(++filmFrame==shotFrames*shots.Length)
                    {
                        Debug.Log("RF-03 Tour PASS • "+filmFrame+" frames");
                        Finish(0);
                    }
                    return;
                }
                // Render overview, orchard and rift. Exercise all 14 authored poses.
                survey.Jump(step);
                if (step == 0 || step == 1 || step == 13 || step >= 15) Capture(cam, step);
                if (step == 0 || step == 19 || step == 15 || step == 24)
                {
                    survey.SetMode(1);
                    Capture(cam,step+100);
                    survey.SetMode(2);
                    Capture(cam,step+200);
                    survey.SetMode(0);
                }
                if (++step < survey.views.Length) return;
                for(int j=0;j<survey.trails.Length;j++)
                {
                    survey.Follow(j);
                    survey.Along(25,true);
                    Atlas.Check(Mathf.Abs(cam.transform.position.y-Terrain.activeTerrain.SampleHeight(cam.transform.position)-1.65f)<.01f,"Eye height");
                    if (j==0) Capture(cam,300);
                }
                survey.Jump(0);
                Debug.Log("RF-03 Play Mode PASS • " + SystemInfo.graphicsDeviceType);
                if(film)
                {
                    Directory.CreateDirectory("Library/RF03Tour");
                    Time.captureFramerate=24;
                    return;
                }
                Finish(0);
            }
            catch (Exception e) { Debug.LogException(e); Finish(1); }
        }

        static void Finish(int result)
        {
            SessionState.EraseBool(Flag);
            EditorApplication.update -= Tick;
            EditorApplication.Exit(result);
        }

        static void Capture(Camera camera, int index, bool frame=false)
        {
            var target = RenderTexture.GetTemporary(1600, 900, 24);
            var previous = RenderTexture.active;
            var image = new Texture2D(1600,900,TextureFormat.RGB24,false);
            try
            {
                camera.targetTexture = target;
                camera.Render();
                RenderTexture.active = target;
                image.ReadPixels(new Rect(0,0,1600,900),0,0);
                image.Apply();
                if(frame)
                {
                    File.WriteAllBytes($"Library/RF03Tour/{index:D4}.jpg", image.EncodeToJPG(95));
                    return;
                }
                File.WriteAllBytes($"Library/Study-{index}.png", image.EncodeToPNG());
                int pink = 0, variation = 0;
                var pixels = image.GetPixels32();
                foreach (var p in pixels)
                {
                    if (p.r > 220 && p.g < 45 && p.b > 220) pink++;
                    if (Math.Abs(p.g - pixels[0].g) > 10) variation++;
                }
                Atlas.Check(pink < 100 && variation > pixels.Length/50, "Flat or magenta frame " + index);
            }
            finally
            {
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                UnityEngine.Object.DestroyImmediate(image);
            }
        }
    }
}
