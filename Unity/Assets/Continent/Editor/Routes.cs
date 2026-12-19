using System;
using System.IO;
using System.Linq;
using System.Diagnostics;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using Debug=UnityEngine.Debug;

namespace Skykeeper.Voyage.Editor
{
    public static partial class Launch
    {
        static readonly Dictionary<string,float[]> stops=new();
        static readonly Stopwatch watch=new();
        static readonly List<double> ms=new();
        static int frame;
        static void SurveyPoints(){
            stops.Clear();
            var csv=Environment.GetEnvironmentVariable("POINTS");
            if(string.IsNullOrEmpty(csv))return;
            foreach(var row in File.ReadAllLines(csv)){
                var a=row.Split(',');
                if(a.Length>=7)stops[a[0]]=a.Skip(1).Select(i=>float.Parse(i,System.Globalization.CultureInfo.InvariantCulture)).ToArray();
            }
        }
        static void Inspect(Voyage v,string job){
            job=Lens(v,job);
            Vector3 at,target;
            if(stops.TryGetValue(job,out var p)){
                at=new Vector3(p[0],p[1],p[2]);target=new Vector3(p[3],p[4],p[5]);
                if(at.y<0)at.y=Terrain.activeTerrain.SampleHeight(at)+1.65f;
            }else{
                var b=v.lots[job];float back=job=="K-01"?46:job=="L-02"?13:26;
                at=b.entrance+b.Rotation*new Vector3(-back*.163f,0,-back);
                at.y=Mathf.Max(Terrain.activeTerrain.SampleHeight(at),b.entrance.y)+1.66f;
                target=b.p+Vector3.up*(job=="K-01"?28:job=="L-02"?2.6f:job=="C-09"?7:12);
            }
            v.eye.fieldOfView=stops.TryGetValue(job,out var lens)&&lens.Length>6?lens[6]:59;
            v.eye.aspect=job=="Waylight"?1.6f:16f/9f;
            if(at.y<Terrain.activeTerrain.SampleHeight(at)-.11f)
                Debug.LogWarning("Below surface inspection "+job+" • interior or failed placement at "+at);
            v.Look(at,target);
            v.GetComponent<SurveyCamera>().field.Refresh(at);
            Debug.Log($"Review {job} • {at} to {target} FOV {v.eye.fieldOfView}");
        }
        static void Movement(Voyage v,string job){
            if(Time.frameCount==frame)return;
            frame=Time.frameCount;
            bool film=Environment.GetEnvironmentVariable("FILM")=="1";
            int count=job=="arrival"?850:job=="quay"?460:320;
            if(tick==0){
                if(job=="arrival" || job=="bank")v.Arrival();
                else if(job=="quay"){
                    v.Arrival();v.ship.position=new Vector3(-2900,364.2f,360);
                }else{
                    string id=job.Split('_')[1];var b=v.lots[id];
                    var p=b.entrance-b.Rotation*Vector3.forward*9;
                    p.y=Terrain.activeTerrain.SampleHeight(p)+.12f;
                    v.Stand(p,b.yaw);v.Look(v.At,v.At+b.Rotation*Vector3.forward);
                }
                ms.Clear();watch.Restart();
            }
            var o=new Voyage.Orders();
            if(job=="bank"){
                o.move.y=.9f;
                o.move.x=tick>90&&tick<164?-.57f:0;
                o.look.x=tick<75?-.84f:tick>180&&tick<255?.84f:0;
                o.look.y=tick<57?.185f:0;
                o.deck=tick==263;
            }else if(job=="arrival"){
                if(!v.Guided && v.Aboard)o.board=true;
            }else if(job=="quay"){
                o.move.y=1;o.higher=tick>=96;o.deck=tick==204;
            }else{
                if(tick<210)o.move.y=1;
                else o.look.x=360f/110;
            }
            v.Advance(o,1f/30);
            if(tick%30==0)Debug.Log($"Input {job} frame {tick} eye={v.At} ship={v.ship.position} body={v.Foot} guided={v.Guided} flying={v.Aboard} grounded={v.body.isGrounded}");
            if(film || (job=="bank" && tick%38==2) || tick%120==20 || tick==count-1)Capture(v.eye,job+"-"+tick.ToString("D4"));
            if(++tick>=count){
                Debug.Log($"Input {job} • {tick} steps at 30 Hz, wall seconds {watch.Elapsed.TotalSeconds:0.0}");
                tick=0;shot++;
            }
        }
        static RenderTexture measure;
        static void Timing(Voyage v,string job){
            if(frame==Time.frameCount)return;
            frame=Time.frameCount;
            if(tick==0){
                var id=job.Split('_')[1];Inspect(v,id);
                measure=RenderTexture.GetTemporary(1920,1080,24);
                v.eye.targetTexture=measure;
                ms.Clear();watch.Restart();
            }
            v.eye.Render();
            var readback=UnityEngine.Rendering.AsyncGPUReadback.Request(measure,0,0,1,0,1,0,1);
            readback.WaitForCompletion();
            if(readback.hasError)throw new IOException("GPU readback failed");
            if(tick>=41)ms.Add(watch.Elapsed.TotalMilliseconds);
            watch.Restart();
            v.transform.Rotate(Vector3.up,.72f,Space.World);
            if(++tick==541){
                v.eye.targetTexture=null;
                RenderTexture.ReleaseTemporary(measure);
                File.WriteAllLines(Path.Combine(folder,job+".csv"),ms.Select(t=>t.ToString("F4")));
                ms.Sort();
                Debug.Log($"Frame test {job} • Editor 1920x1080 {ms.Count} rendered frame gaps including GPU synchronisation mean={ms.Average():F2} ms p50={ms[250]:F2} p95={ms[475]:F2}  {1000/ms.Average():F1} fps   memory={UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong()/1048576} MiB, {v.stream.Live} rendered assemblies sharing {v.stream.MeshCount} variants, {v.stream.ShapeCount} active hulls");
                shot++;tick=0;
            }
        }
    }
}
