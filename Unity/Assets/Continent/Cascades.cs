using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        public Material streamWater;
        readonly List<Mesh> rivers=new();
        void River(string id){
            using var reader=new BinaryReader(File.OpenRead(Path.Combine(Art.Root,id+".rill")));
            int n=reader.ReadInt32();
            var line=new Vector3[n];var width=new float[n];
            for(int i=0;i<n;i++){
                line[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                width[i]=reader.ReadSingle();
            }
            const int count=24;
            int stride=count+1;
            var points=new Vector3[n*stride];
            var coord=new Vector4[n*stride];
            var triangles=new int[(n-1)*count*6];
            float length=0,foam=0;
            for(int j=0;j<n;j++){
                Vector3 tangent=(line[Mathf.Min(n-1,j+1)]-line[Mathf.Max(0,j-1)]).normalized;
                Vector3 side=Vector3.Cross(Vector3.up,tangent).normalized;
                float ds=j==0?0:Vector3.Distance(line[j-1],line[j]);
                length+=ds;
                float fall=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.15f,.68f,-tangent.y));
                foam=Mathf.Max(fall,foam-ds*.078f);
                for(int k=0;k<=count;k++){
                    float u=k*2f/count-1;
                    float widthAtBank=width[j]*(1.05f+.074f*Mathf.Sin(.41f*length+u*5));
                    int a=j*stride+k;
                    var p=line[j]+u*widthAtBank*side;
                    p.y+=.037f*(Mathf.Sin(u*24+length)*foam+Mathf.Sin(u*12+.41f*length));
                    points[a]=p;
                    coord[a]=new Vector4(u*width[j],length,Mathf.Abs(u),foam);
                    if(j==0||k==0)continue;
                    int t=6*((j-1)*count+k-1);
                    triangles[t]=a-stride-1;triangles[t+1]=a-1;triangles[t+2]=a;
                    triangles[t+3]=a;triangles[t+4]=a-stride;triangles[t+5]=a-stride-1;
                }
            }
            var bed=new Mesh{name=id+" • spillway"};
            bed.vertices=points;bed.SetUVs(0,coord);bed.triangles=triangles;
            bed.RecalculateNormals();bed.RecalculateBounds();
            var go=new GameObject(id+" • running water"){layer=4};
            go.AddComponent<MeshFilter>().sharedMesh=bed;
            var mr=go.AddComponent<MeshRenderer>();
            mr.sharedMaterial=streamWater;mr.shadowCastingMode=ShadowCastingMode.Off;
            var mc=go.AddComponent<MeshCollider>();mc.sharedMesh=bed;
            rivers.Add(bed);
        }
    }
}
