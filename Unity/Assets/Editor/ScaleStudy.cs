using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Skykeeper.Editor
{
    // Disposable distance references. No dependencies on the production asset library.
    static class ScaleStudy
    {
        public static void Install(Atlas atlas, SurveyCamera camera)
        {
            var walk=camera.gameObject.AddComponent<FootSurvey>();
            camera.walk=walk;
            walk.land=Terrain.activeTerrain.GetComponent<TerrainCollider>();
            var water=GameObject.Find("Water • level guide");
            walk.water=water.AddComponent<MeshCollider>();
            walk.water.sharedMesh=water.GetComponent<MeshFilter>().sharedMesh;
            water.layer=4; // Water
            walk.volumes=new GameObject("Survey • ground floor clearance");
            Material Finish(string name,Color tint)
            {
                var m=new Material(Shader.Find("Universal Render Pipeline/Lit"));
                m.SetColor("_BaseColor",tint);
                m.SetFloat("_Smoothness",.07f);
                AssetDatabase.CreateAsset(m,WorldStudy.Output+"/"+name+".mat");
                return m;
            }
            var plaster=Finish("Envelope",new Color(.81f,.76f,.64f));
            var threshold=Finish("Entrance",new Color(.22f,.24f,.26f));
            void Volume(string id,Vector3 location,Quaternion rotation,Vector3 size,Material finish)
            {
                var box=GameObject.CreatePrimitive(PrimitiveType.Cube);
                box.name=id;
                box.transform.SetParent(walk.volumes.transform);
                box.transform.SetPositionAndRotation(location,rotation);
                box.transform.localScale=size;
                box.layer=FootSurvey.VolumeLayer;
                box.GetComponent<MeshRenderer>().sharedMaterial=finish;
                box.GetComponent<BoxCollider>().enabled=finish==plaster;
            }
            var plots = new GameObject("Survey • footprint, eaves and clear door");
            var vertices = new List<Vector3>();
            var triangles = new List<int>();
            void Bar(Vector3 a, Vector3 b, float r)
            {
                var forward=(b-a).normalized;
                var side=Vector3.Cross(forward,Mathf.Abs(forward.y)>.9f?Vector3.forward:Vector3.up).normalized*r;
                var up=Vector3.Cross(forward,side);
                var axes=new[]{side,up,-side,-up};
                for(int i=0;i<4;i++)
                {
                    int k=vertices.Count;
                    vertices.Add(a+axes[i]); vertices.Add(a+axes[(i+1)%4]);
                    vertices.Add(b+axes[i]); vertices.Add(b+axes[(i+1)%4]);
                    triangles.AddRange(new[]{k,k+1,k+2,k+2,k+1,k+3});
                }
            }
            foreach(var b in atlas.production.buildings)
            {
                var rot=Quaternion.Euler(0,b.yawIn,0);
                var center=new Vector3(b.centre[0],b.y+.14f,b.centre[1]);
                var u=rot*Vector3.right*(b.width*.5f);
                var v=rot*Vector3.forward*(b.depth*.5f);
                var corners=new[]{center-u-v,center+u-v,center+u+v,center-u+v};
                for(int j=0;j<4;j++)
                {
                    var a=corners[j]; var next=corners[(j+1)%4];
                    var high=Vector3.up*b.wallHeight;
                    Bar(a,next,.18f); Bar(a,a+high,.12f); Bar(a+high,next+high,.105f);
                }
                var door=new Vector3(b.doorXZ[0],b.y,b.doorXZ[1])-rot*Vector3.forward*.24f;
                if(b.foundation!="Pier deck" && b.foundation!="Cavern insert")
                {
                    Volume(b.id,center+Vector3.up*(b.wallHeight/2-.24f),rot,
                        new Vector3(b.width,b.wallHeight+.20f,b.depth),plaster);
                    Volume(b.id+" threshold",door+rot*Vector3.forward*.20f+Vector3.up*1.2f,
                        rot,new Vector3(1.5f,2.4f,.10f),threshold);
                }
                Vector3 l=door-rot*Vector3.right*.8f,r=door+rot*Vector3.right*.8f;
                var lintel=Vector3.up*2.45f;
                Bar(l,l+lintel,.05f); Bar(r,r+lintel,.05f); Bar(l+lintel,r+lintel,.05f);
            }
            walk.volumes.SetActive(false);
            foreach(var trail in camera.trails)
            {
                var pts=trail.points;
                for (int i=1;i<pts.Length;i++)
                {
                    var a=pts[i-1]; var b=pts[i];
                    a.y=Terrain.activeTerrain.SampleHeight(a)+.32f;
                    b.y=Terrain.activeTerrain.SampleHeight(b)+.32f;
                    Bar(a,b,.26f);
                    if(i%10==1) Bar(a,a+Vector3.up*1.65f,.12f);
                }
            }
            var mesh=new Mesh {indexFormat=IndexFormat.UInt32};
            mesh.SetVertices(vertices); mesh.SetTriangles(triangles,0);
            var mat=new Material(Shader.Find("Universal Render Pipeline/Unlit"));
            mat.SetColor("_BaseColor",new Color(1,.63f,.13f));
            mat.SetFloat("_Cull",0);
            AssetDatabase.CreateAsset(mesh,WorldStudy.Output+"/Envelopes.asset");
            AssetDatabase.CreateAsset(mat,WorldStudy.Output+"/SurveyLines.mat");
            plots.AddComponent<MeshFilter>().sharedMesh=mesh;
            plots.AddComponent<MeshRenderer>().sharedMaterial=mat;
            plots.SetActive(false);
            camera.plots=plots;
            var trees=new GameObject("Scale • indicative treeline");
            var thicket=trees.AddComponent<Treeline>();
            var leaves=new Material(Shader.Find("Skykeeper/Canopy"));
            AssetDatabase.CreateAsset(leaves,WorldStudy.Output+"/Canopy.mat");
            thicket.material=leaves;
            var field=trees.AddComponent<FieldDetail>();
            var floor=new Material(Shader.Find("Skykeeper/Understory"));
            floor.SetTexture("_Twig",Soils.Map("fir_tree_01_twig_diff"));
            floor.SetTexture("_Cut",Soils.Map("fir_tree_01_twig_alpha",true));
            floor.SetTexture("_Bark",Soils.Map("fir_tree_01_bark_diff"));
            floor.SetTexture("_Land",Terrain.activeTerrain.materialTemplate.GetTexture("_Catchment"));
            AssetDatabase.CreateAsset(floor,WorldStudy.Output+"/Understory.mat");
            field.ground=floor;
            thicket.field=field;
            camera.field=field;
            camera.trees=trees;
        }
    }
}
