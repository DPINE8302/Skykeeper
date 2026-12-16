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
        static int step;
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
            start = EditorApplication.timeSinceStartup;
            EditorApplication.update -= Tick;
            EditorApplication.update += Tick;
        }

        static void Tick()
        {
            try
            {
                if (EditorApplication.timeSinceStartup - start > 120) throw new TimeoutException();
                if (!Application.isPlaying || Time.frameCount < 8) return;
                var cam = Camera.main;
                var survey = cam.GetComponent<SurveyCamera>();
                // Render overview, orchard and rift. Exercise all 14 authored poses.
                survey.Jump(step);
                if (step == 0 || step == 1 || step == 13 || step >= 15) Capture(cam, step);
                if (step==20 || step==21 || (step>=27 && step<=30) || step==32 || step==33 || step==35 || step==37 || step==40 || (step>=41 && step<=51))
                {
                    Atlas.Check(survey.walk.Enter(cam.transform.position),"Start "+step);
                    if(step==20 || step==21 || step>=43) Capture(cam,step+400);
                    survey.walk.Leave();
                }
                if (step == 0 || step == 17 || step == 19 || step == 15 || step == 24 || step == 31 || step == 34 || step == 39 || step == 52)
                {
                    survey.SetMode(1);
                    Capture(cam,step+100);
                    survey.SetMode(2);
                    Capture(cam,step+200);
                    survey.SetMode(0);
                }
                if(step>=58 && step<=62)
                {
                    survey.ExposeBed(true);
                    Atlas.Check(!survey.walk.water.GetComponent<MeshRenderer>().enabled &&
                        !survey.walk.Dry(new Vector3(-2240,0,-865),out _),"Water collision in bed view");
                    Capture(cam,500+step);
                    survey.ExposeBed(false);
                    Atlas.Check(survey.walk.water.GetComponent<MeshRenderer>().enabled,"Restore water");
                }
                if(step==25)
                {
                    Atlas.Check(SurveyCamera.Sector(new Vector3(-4096,0,-2304))=="Tile A9" &&
                        SurveyCamera.Sector(new Vector3(4095,0,2303))=="Tile P1" &&
                        SurveyCamera.Sector(new Vector3(704,575,536))=="Tile J4","Tile coordinates");
                    survey.Grid(true);
                    Capture(cam,525);
                    survey.Grid(false);
                }
                if (++step < survey.views.Length) return;
                for(int j=0;j<survey.trails.Length;j++)
                {
                    survey.Follow(j);
                    survey.Along(25,true);
                    Atlas.Check(Mathf.Abs(cam.transform.position.y-Terrain.activeTerrain.SampleHeight(cam.transform.position)-1.65f)<.01f,"Eye height");
                    if (j==0) Capture(cam,300);
                }
                FootChecks(survey);
                survey.Jump(0);
                Debug.Log("RF-03 Play Mode PASS • " + SystemInfo.graphicsDeviceType);
                Finish(0);
            }
            catch (Exception e) { Debug.LogException(e); Finish(1); }
        }

        static void FootChecks(SurveyCamera survey)
        {
            var walk=survey.walk;
            int count=0;
            float worst=0;
            foreach(var trail in survey.trails)
            {
                var points=trail.points;
                Atlas.Check(walk.Enter(points[0]),"Spawn "+trail.id);
                for(int i=1;i<points.Length;i++)
                {
                    Vector3 delta=points[i]-walk.transform.position;
                    delta.y=0;
                    Atlas.Check(walk.Move(delta),"Obstruction "+trail.id+" at "+walk.transform.position);
                    var offset=walk.transform.position-points[i];
                    offset.y=0;
                    Atlas.Check(offset.magnitude<.01f,"Drift "+trail.id);
                    Vector3 side=Vector3.Cross(delta.normalized,Vector3.up);
                    for(int k=0;k<4;k++)
                    {
                        var p=Vector3.Lerp(points[i-1],points[i],k*.25f);
                        Atlas.Check(walk.Dry(p,out var centre),"Wet path "+trail.id);
                        for(int edge=-1;edge<=1;edge+=2)
                        {
                            var q=p+edge*1.5f*side;
                            Atlas.Check(walk.Dry(q,out var margin) && walk.Clear(margin),"Shoulder "+trail.id+" "+q);
                            worst=Mathf.Max(worst,Mathf.Abs(centre.y-margin.y));
                        }
                        count++;
                    }
                }
            }
            Debug.Log($"RF-03 crossing {count} samples, worst side rise over 1.5 m = {worst:F3} m");
            Atlas.Check(worst<.39f,"Trail edge exceeds 39 cm rise");
            Atlas.Check(!walk.Enter(new Vector3(-2240,0,-865)),"Spawn in river");
            Atlas.Check(!walk.Enter(new Vector3(-4092,0,-2300)),"Spawn outside island");
            Atlas.Check(walk.Enter(survey.views[27].position) && !walk.Move(Vector3.back*60),
                "Walked across water");
            Atlas.Check(walk.Dry(walk.transform.position,out var bank) &&
                Mathf.Abs(bank.y+FootSurvey.Eye-walk.transform.position.y)<.01f,"Lost bank contact");
            int entries=0;
            var atlas=Atlas.Read();
            var spurs=new System.Collections.Generic.List<string>{"building,site,origin,run_m,peak_degrees"};
            foreach(var b in atlas.production.buildings)
            {
                if(b.foundation=="Pier deck" || b.foundation=="Cavern insert") continue;
                var rot=Quaternion.Euler(0,b.yawIn,0);
                var door=new Vector3(b.doorXZ[0],b.y,b.doorXZ[1]);
                var site=atlas.world.sites[b.site];
                Vector3 approach=site.Position-door;
                approach.y=0;
                if(b.site=="C3") approach=approach.normalized*10;
                var origin=door+approach;
                Atlas.Check(walk.Enter(origin),"Court spawn "+b.id);
                var leg=door+approach.normalized*.55f-origin;
                leg.y=0;
                int samples=Mathf.CeilToInt(leg.magnitude/.42f);
                float peak=0;
                for(int j=0;j<samples;j++)
                {
                    float before=walk.transform.position.y;
                    Atlas.Check(walk.Move(leg/samples),"Court obstruction "+b.id);
                    float dy=Mathf.Abs(walk.transform.position.y-before);
                    peak=Mathf.Max(peak,Mathf.Rad2Deg*Mathf.Atan2(dy,leg.magnitude/samples));
                }
                Atlas.Check(peak<5f,"Steep entrance "+b.id);
                Atlas.Check(Vector3.Distance(walk.transform.position,door+approach.normalized*.55f+
                    Vector3.up*FootSurvey.Eye)<.18f,"Door contact "+b.id);
                string source=b.site=="C3"?"bridge landing":"site";
                spurs.Add(FormattableString.Invariant($"{b.id},{b.site},{source},{leg.magnitude:F1},{peak:F2}"));
                for(int j=-1;j<=1;j++)
                {
                    var start=door+rot*new Vector3(.65f*j,0,-4);
                    Atlas.Check(walk.Enter(start) && walk.Move(rot*Vector3.forward*3.45f),"Approach "+b.id);
                    Atlas.Check(!walk.Move(rot*Vector3.forward),"Missing blocker "+b.id);
                }
                entries++;
            }
            Atlas.Check(entries==90,"Ground plot count");
            File.WriteAllLines("Library/AccessSurvey.csv",spurs);
            Debug.Log("RF-03 reached "+entries+" ground entrances");
            walk.Leave();
        }

        static void Finish(int result)
        {
            SessionState.EraseBool(Flag);
            EditorApplication.update -= Tick;
            EditorApplication.Exit(result);
        }

        static void Capture(Camera camera, int index)
        {
            camera.GetComponent<SurveyCamera>().field.Refresh(camera.transform.position);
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
