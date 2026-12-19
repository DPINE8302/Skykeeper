using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEngine.Rendering;
using static Skykeeper.Editor.Atlas;

namespace Skykeeper.Editor
{
    // Trace exposed cell edges of the saved collider. Adjacent faces share
    // every vertical column, including the corner of each recessed bay.
    internal static class CloudCliffs
    {
        internal const int Steps=13;
        public static void Build(bool[,] land,float[,] heights)
        {
            const int steps=Steps;
            var columns=new Dictionary<int,int>();
            var points=new List<Vector3>();
            var faces=new List<int>();
            var tints=new List<Color>();
            bool Inside(int x,int z)=>x>=0 && z>=0 && x<N-1 && z<N-1 && land[z,x];
            int Column(int x,int z)
            {
                int key=z*N+x;
                if(columns.TryGetValue(key,out int index))return index;
                index=points.Count;
                columns.Add(key,index);
                var a=Vertex(x,z,heights[z,x]*Size.y);
                Vector3 inward=Vector3.zero;
                for(int j=-14;j<14;j+=2)
                for(int i=-8;i<8;i++)
                    if(Inside(x+i,z+j))
                        inward+=new Vector3((i+.5f)*4,0,(j+1)*2.25f);
                inward.Normalize();
                float phase=Mathf.PerlinNoise(183+a.x*.0046f,291+a.z*.0046f);
                float breakage=Mathf.PerlinNoise(60+a.x*.031f,70+a.z*.031f);
                float drop=Mathf.Min(515,a.y+120);
                for(int k=0;k<=steps;k++)
                {
                    float t=k/(float)steps;
                    float y=a.y-drop*t*t;
                    float seam=Mathf.PerlinNoise(110+a.x*.019f+.002f*y,93+a.z*.019f-.004f*y);
                    float run=(phase-.49f)*30+(seam-.48f)*25+5*(breakage-.5f)+t*t*12;
                    // Taper independent of the grid normal to preserve narrow inlets.
                    float taper=1-.055f*t*t;

                    Vector3 v=a+inward*Mathf.Clamp01(k*.4f)*Mathf.Clamp(run,-6,57);
                    v.x*=taper;v.z*=taper;v.y=y;
                    points.Add(v);
                    tints.Add(new Color(phase,breakage,seam,t));
                }
                return index;
            }
            void Edge(int x,int z,int xx,int zz)
            {
                int start=Column(x,z),end=Column(xx,zz);
                for(int k=0;k<steps;k++)
                {
                    int i=start+k,j=end+k;
                    faces.Add(i);faces.Add(j);faces.Add(i+1);
                    faces.Add(i+1);faces.Add(j);faces.Add(j+1);
                }
            }
            for(int z=0;z<N-1;z++)
            for(int x=0;x<N-1;x++)
            {
                if(!land[z,x])continue;
                if(!Inside(x,z-1)) Edge(x,z,x+1,z);
                if(!Inside(x+1,z)) Edge(x+1,z,x+1,z+1);
                if(!Inside(x,z+1)) Edge(x+1,z+1,x,z+1);
                if(!Inside(x-1,z)) Edge(x,z+1,x,z);
            }
            Check(columns.Count>0,"No shoreline");
            // The top edge belongs to the terrain. Below it, follow the
            // cyclic coastline in both directions. This removes the repeated
            // rectangular teeth at diagonal shores without moving contacts.
            int stride=steps+1;
            var before=new int[columns.Count];
            var after=new int[columns.Count];
            for(int k=0;k<faces.Count;k+=6*steps)
            {
                int a=faces[k]/stride,b=faces[k+1]/stride;
                after[a]=b;
                before[b]=a;
            }
            var drift=new Vector3[columns.Count];
            for(int row=1;row<=steps;row++)
            for(int pass=0;pass<(row==1?6:12);pass++)
            {
                for(int i=0;i<columns.Count;i++)
                {
                    int a=before[i]*stride,b=after[i]*stride,j=i*stride;
                    float left=(points[j]-points[a]).magnitude;
                    float right=(points[j]-points[b]).magnitude;
                    var centre=Vector3.Lerp(points[a+row],points[b+row],left/(left+right));
                    var motion=(centre-points[j+row])*.44f;
                    motion.y=0;
                    drift[i]=motion;
                }
                for(int i=0;i<columns.Count;i++)points[i*stride+row]+=drift[i];
            }
            var mesh=new Mesh{name="Cloud cliffs",indexFormat=IndexFormat.UInt32};
            mesh.SetVertices(points);mesh.SetColors(tints);mesh.SetTriangles(faces,0);
            mesh.RecalculateNormals();
            // Share lighting along the rounded shoulder even where two
            // orthogonal cell edges meet the same diagonal cliff.
            var normals=mesh.normals;
            for(int pass=0;pass<5;pass++)
            for(int row=0;row<3;row++)
            {
                for(int i=0;i<columns.Count;i++)
                {
                    var adjacent=normals[before[i]*stride+row]+normals[after[i]*stride+row];
                    drift[i]=(normals[i*stride+row]*2+adjacent).normalized;
                }
                for(int i=0;i<columns.Count;i++)normals[i*stride+row]=drift[i];
            }
            mesh.normals=normals;
            AssetDatabase.CreateAsset(mesh,WorldStudy.Output+"/CloudCliffs.asset");
            var cliff=new GameObject("Rim • exposed bedrock");
            cliff.AddComponent<MeshFilter>().sharedMesh=mesh;
            var mat=new Material(Shader.Find("Skykeeper/CloudCliffs"));
            mat.SetTexture("_Rock",Soils.Map("cliff_side_diff"));
            mat.SetTexture("_RockN",Soils.Map("cliff_side_nor_gl",true));
            AssetDatabase.CreateAsset(mat,WorldStudy.Output+"/CloudCliffs.mat");
            var renderer=cliff.AddComponent<MeshRenderer>();
            renderer.sharedMaterial=mat;
            renderer.shadowCastingMode=ShadowCastingMode.Off;
            Debug.Log($"RF-03 coastline • {columns.Count} shared columns, {faces.Count/3} triangles");
        }
    }
}
