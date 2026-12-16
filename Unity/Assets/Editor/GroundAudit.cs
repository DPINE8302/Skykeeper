using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using static Skykeeper.Editor.Atlas;

namespace Skykeeper.Editor
{
    // Independent of the route sampler. Test the saved scene and collider,
    // including submerged ground, isolated ridges, borders and unvisited tiles.
    public static class GroundAudit
    {
        const int Cells = N-1;
        internal static void Rim(TerrainData data)
        {
            var terrain = data.GetHeights(0,0,N,N);
            var solid = data.GetHoles(0,0,Cells,Cells);
            var mesh = GameObject.Find("Rim • exposed bedrock").GetComponent<MeshFilter>().sharedMesh;
            var vertices = mesh.vertices;
            var faces = mesh.triangles;
            var nodes = new HashSet<int>();
            var links = new HashSet<long>();
            long Edge(int a,int b) => (long)a*N*N+b;
            // Top, sides and base of every column are shared by both faces
            // meeting it, even where the cliff crosses a sector boundary.
            const int rows = CloudCliffs.Steps+1;
            int Key(int id)
            {
                Vector3 v=vertices[id];
                int x=Mathf.RoundToInt((v.x-Origin.x)/4),z=Mathf.RoundToInt((v.z-Origin.z)/2.25f);
                Check((v-Vertex(x,z,terrain[z,x]*Size.y)).sqrMagnitude<.000004f,"Detached rim top");
                return z*N+x;
            }
            Check(vertices.Length%rows==0 && faces.Length%(6*(rows-1))==0,"Rim topology");
            for(int k=0;k<vertices.Length;k+=rows)
            {
                Check(nodes.Add(Key(k)),"Repeated cliff column");
                for(int j=k+1;j<k+rows;j++) Check(vertices[j].y<vertices[j-1].y,"Inverted rim column");
            }
            for(int i=0;i<faces.Length;i+=6*(rows-1))
            {
                int a=faces[i], b=faces[i+1];
                Check(a%rows==0 && b%rows==0 && links.Add(Edge(Key(a),Key(b))),"Duplicate rim edge");
                for(int k=0;k<rows-1;k++)
                {
                    int m=i+6*k;
                    Check(faces[m]==a+k && faces[m+1]==b+k && faces[m+2]==a+k+1 &&
                          faces[m+3]==a+k+1 && faces[m+4]==b+k && faces[m+5]==b+k+1,"Broken cliff strip");
                    for(int t=m;t<m+6;t+=3)
                    {
                        Vector3 p=vertices[faces[t]];
                        Check(Vector3.Cross(vertices[faces[t+1]]-p,vertices[faces[t+2]]-p).sqrMagnitude>1e-7f,
                              "Degenerate rim face");
                    }
                }
            }
            int count=links.Count;
            float metres=0;
            void Consume(int a,int b,float length)
            {
                Check(links.Remove(Edge(a,b)),"Missing cliff at exposed edge");
                metres+=length;
            }
            for(int z=1;z<Cells-1;z++)
            for(int x=1;x<Cells-1;x++)
            {
                if(!solid[z,x])continue;
                int a=z*N+x;
                if(!solid[z-1,x]) Consume(a,a+1,4);
                if(!solid[z,x+1]) Consume(a+1,a+N+1,2.25f);
                if(!solid[z+1,x]) Consume(a+N+1,a+N,4);
                if(!solid[z,x-1]) Consume(a+N,a,2.25f);
            }
            Check(links.Count==0 && count==nodes.Count,"Unmatched rim edges");
            Debug.Log($"RF-03 rim {count} attached edges, {metres:F2} grid metres, {faces.Length/3} faces");
        }

        [MenuItem("Skykeeper/RF-03/Survey ground every metre")]
        public static void Run()
        {
            WorldStudy.Validate();
            var surface=Terrain.activeTerrain;
            var ground=surface.GetComponent<TerrainCollider>();
            var data=surface.terrainData;
            var y=data.GetHeights(0,0,N,N);
            var solid=data.GetHoles(0,0,Cells,Cells);
            int[] counts=new int[144];
            float[] worst=new float[144];
            int tested=0,voids=0,borders=0,missed=0;
            float maximum=0;
            bool Probe(float x,float z,bool seam)
            {
                double ix=x/4.0,iz=z/2.25;
                int i=(int)ix,j=(int)iz;
                if(!solid[j,i])return false;
                float u=(float)(ix-i),v=(float)(iz-j);
                float a=y[j,i],b=y[j+1,i],c=y[j,i+1],d=y[j+1,i+1];
                float expected=Size.y*(u>v?a+(c-a)*u+(d-c)*v:a+(b-a)*v+(d-b)*u);
                var origin=new Vector3(x+Origin.x,1800,z+Origin.z);
                if(!ground.Raycast(new Ray(origin,Vector3.down),out var hit,2000))
                {
                    if(missed++<5)Debug.LogError("Missing collider "+origin.ToString("F3"));
                    return true;
                }
                float error=Mathf.Abs(expected-hit.point.y);
                int index=(8-(int)z/512)*16+(int)x/512;
                if(!seam)counts[index]++;
                else borders++;
                worst[index]=Mathf.Max(worst[index],error);
                maximum=Mathf.Max(maximum,error);
                return true;
            }
            for(int z=0;z<4608;z++)
            for(int x=0;x<8192;x++)
                if(Probe(x+.5f,z+.5f,false))tested++;else voids++;
            // Check both sides 2 cm from every internal tile line. The map
            // remains continuous even where the border cuts across a triangle.
            for(int x=512;x<8192;x+=512)
            for(int z=0;z<4608;z++){Probe(x-.02f,z+.5f,true);Probe(x+.02f,z+.5f,true);}
            for(int z=512;z<4608;z+=512)
            for(int x=0;x<8192;x++){Probe(x+.5f,z-.02f,true);Probe(x+.5f,z+.02f,true);}
            var report=new List<string>{"tile,solid_metre_centres,max_height_error_m_including_borders"};
            for(int i=0;i<counts.Length;i++)
                report.Add(FormattableString.Invariant($"{(char)('A'+i%16)}{i/16+1},{counts[i]},{worst[i]:F5}"));
            Debug.Log($"RF-03 metre grid {tested} ground, {voids} outside, {borders} border probes, {missed} missed, {maximum:F5} m maximum error");
            Check(tested+voids==8192*4608 && tested>22000000 && missed==0 && maximum<.025f,"Ground audit failed");
            File.WriteAllLines("Library/GroundSurvey.csv",report);
        }
    }
}
