using System.IO;
using UnityEditor;
using UnityEngine;

namespace Skykeeper.Editor
{
    // Fractured beds in the fault and smaller groups at exposed shorelines.
    internal static class Outcrops
    {
        const string Input="Assets/Outcrops/";
        static Mesh Read(string name)
        {
            using var reader=new BinaryReader(File.OpenRead(Input+name+".bytes"));
            int n=reader.ReadInt32(),count=reader.ReadInt32();
            Atlas.Check(n>0 && n<65536 && count>0 && count%3==0 &&
                8L+32L*n+4L*count==reader.BaseStream.Length,"Invalid stone mesh");
            var pos=new Vector3[n];var normals=new Vector3[n];
            var uv=new Vector2[n];var indices=new int[count];
            Vector3 Vec()=>new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
            for(int i=0;i<n;i++)
            {
                pos[i]=Vec();normals[i]=Vec();uv[i]=new Vector2(reader.ReadSingle(),reader.ReadSingle());
            }
            for(int i=0;i<count;i++)indices[i]=reader.ReadInt32();
            var mesh=new Mesh {name=name,vertices=pos,normals=normals,uv=uv,triangles=indices};
            mesh.RecalculateTangents();
            AssetDatabase.CreateAsset(mesh,WorldStudy.Output+"/"+name+".asset");
            return mesh;
        }

        static Material MaterialFor(string name,string size,Texture mask)
        {
            var m=new Material(Shader.Find("Skykeeper/Outcrop"));
            string path=Input+name+"_nor_gl_"+size+".jpg";
            var importer=(TextureImporter)AssetImporter.GetAtPath(path);
            if(importer.sRGBTexture)
            {
                importer.sRGBTexture=false;
                importer.SaveAndReimport();
            }
            m.SetTexture("_Rock",AssetDatabase.LoadAssetAtPath<Texture2D>(Input+name+"_diff_"+size+".jpg"));
            m.SetTexture("_Detail",AssetDatabase.LoadAssetAtPath<Texture2D>(path));
            m.SetTexture("_Catchment",mask);
            AssetDatabase.CreateAsset(m,WorldStudy.Output+"/"+name+".mat");
            return m;
        }

        public static void Place(Terrain terrain,Atlas atlas)
        {
            var root=new GameObject("Blue Arch • exposed beds").transform;
            var data=terrain.terrainData;
            var mask=terrain.materialTemplate.GetTexture("_Catchment");
            foreach(string key in new[]{"rock_boulder_dry","aerial_grass_rock"})
            {
                string file=Input+key+"_nor_gl_1k.jpg";
                var importer=(TextureImporter)AssetImporter.GetAtPath(file);
                if(importer.sRGBTexture)
                {
                    importer.sRGBTexture=false;
                    importer.SaveAndReimport();
                }
                var prefix=key=="rock_boulder_dry"?"_Bed":"_Turf";
                terrain.materialTemplate.SetTexture(prefix,AssetDatabase.LoadAssetAtPath<Texture2D>(Input+key+"_diff_1k.jpg"));
                terrain.materialTemplate.SetTexture(prefix+"N",AssetDatabase.LoadAssetAtPath<Texture2D>(file));
                EditorUtility.SetDirty(terrain.materialTemplate);
            }
            var wall=MaterialFor("rock_face_02","2k",mask);
            var scree=MaterialFor("rock_moss_set_01","1k",mask);
            var face=Read("rock_face_02_1");
            var chips=new[]{Read("rock_moss_set_01_3"),Read("rock_moss_set_01_4")};
            var rng=new System.Random(5671);
            float R(float a,float b)=>Mathf.Lerp(a,b,(float)rng.NextDouble());
            float Y(float x,float z)=>data.GetInterpolatedHeight(.5f+x/8192,.5f+z/4608);
            bool shore=false;
            void Add(Mesh mesh,Material mat,Vector3 p,Quaternion rot,Vector3 size)
            {
                var scale=new Vector3(size.x/mesh.bounds.size.x,size.y/mesh.bounds.size.y,size.z/mesh.bounds.size.z);
                var extents=Vector3.Scale(mesh.bounds.extents,scale);
                float radius=extents.magnitude;
                if(mesh==face && p.y+size.y*.55f>Y(p.x,p.z+Mathf.Sign((rot*Vector3.forward).z)*32)+8)return;
                if(Mathf.Abs(p.x-1429)<size.x*.5f+13 && p.z>-225-radius && p.z<radius-120)return;
                foreach(var b in atlas.production.buildings)
                {
                    var delta=p-new Vector3(b.centre[0],Mathf.Clamp(p.y,b.y,b.y+b.wallHeight),b.centre[1]);
                    if(delta.magnitude<radius+.5f*Mathf.Sqrt(b.width*b.width+b.depth*b.depth)+5)return;
                }
                var part=new GameObject(mesh.name);
                part.transform.SetParent(root,false);
                part.transform.SetPositionAndRotation(p,rot);
                part.transform.localScale=scale;
                part.AddComponent<MeshFilter>().sharedMesh=mesh;
                var renderer=part.AddComponent<MeshRenderer>();
                renderer.sharedMaterial=mat;
                if(shore)
                {
                    part.layer=FootSurvey.VolumeLayer;
                    var box=part.AddComponent<BoxCollider>();
                    box.center=mesh.bounds.center;
                    box.size=mesh.bounds.size*.87f;
                    var group=part.AddComponent<LODGroup>();
                    group.SetLODs(new[]{new LOD(.007f,new Renderer[]{renderer})});
                    group.RecalculateBounds();
                }
            }
            // Find crossings in horizontal sections instead of stretching a flat
            // wall down from the rim. At each crossing the back is buried.
            for(int side=-1;side<=1;side+=2)
            for(float x=805;x<1850;x+=R(16,33))
            {
                float center=-50;
                for(float z=-55;z>-400;z-=4)if(Y(x,z)<Y(x,center))center=z;
                if(Y(x,center)>240)continue;
                float dip=R(-24,9);
                for(float h=R(188,230);h<525;h+=R(38,73))
                {
                    float sx=x+R(-13,13),z=center;
                    while(Mathf.Abs(z-center)<160 && Y(sx,z)<h)z-=side;
                    if(Mathf.Abs(z-center)>=160 || Y(sx,z)>h+35)continue;
                    var normal=data.GetInterpolatedNormal(.5f+sx/8192,.5f+z/4608);
                    if(normal.z*side<.3f)continue;
                    var dir=new Vector3(normal.x*.55f,0,side).normalized;
                    float thickness=R(30,53);
                    var point=new Vector3(sx,Y(sx,z),z);
                    Add(face,wall,point-dir*(thickness*.16f),
                        Quaternion.LookRotation(-dir)*Quaternion.Euler(R(-9,14),R(-16,16),dip+R(-15,11)),
                        new Vector3(R(39,85),R(57,119),thickness));
                }
                for(int i=0;i<14;i++)
                {
                    float sx=x+R(-20,20),z=center-side*R(22,106),y=Y(sx,z);
                    if(y<154 || y>225 || data.GetInterpolatedNormal(.5f+sx/8192,.5f+z/4608).y<.72f)continue;
                    float w=R(1.9f,11);
                    Add(chips[rng.Next(2)],scree,new Vector3(sx,y-w*.13f,z),
                        Quaternion.Euler(R(-26,26),R(0,360),R(-30,30)),new Vector3(w,w*R(.42f,1),w*R(.8f,1.6f)));
                }
            }
            // Slim fractured beds flanking the 24 m waterfall. Keep the throat open.
            foreach(float side in new[]{-1f,1f})
            for(float y=183;y<410;y+=R(42,59))
            {
                float x=1429+side*R(30,33);
                Add(face,wall,new Vector3(x,y,-172+(y-180)*.094f),
                    Quaternion.Euler(R(-6,4),side*R(-15,10),side*R(-12,13)),new Vector3(32,R(80,109),R(30,46)));
            }
            // Fractured shoreline. Gaps leave the plunge channel and landing clear.
            for(int i=0;i<85;i++)
            {
                float angle=R(-3.8f,.86f);
                float radius=R(.83f,1.09f);
                float x=1429+60*radius*Mathf.Cos(angle),z=-253+44*radius*Mathf.Sin(angle);
                float w=R(2.1f,14)*(.8f+.45f*Mathf.Cos(3*angle));
                float y=Y(x,z);
                if(y>168 || y<154-w*.45f)continue;
                Add(chips[rng.Next(2)],scree,new Vector3(x,y-.12f*w,z),
                    Quaternion.Euler(R(-28,28),R(0,360),R(-24,24)),new Vector3(w,w*R(.45f,.84f),w*1.44f));
            }
            Debug.Log("RF-03 anchored outcrops and talus: "+root.childCount);
            // Work from the actual waterline. Keep a clear route at the
            // path edges and skip all occupied parcels and start poses.
            shore=true;
            root=new GameObject("Waterline • exposed stone").transform;
            var starts=Camera.main.GetComponent<SurveyCamera>().views;
            var path=(Texture2D)terrain.materialTemplate.GetTexture("_Walk");
            var control=(Texture2D)mask;
            var level=atlas.Raster("Water.raw",2);
            const int n=Atlas.N;
            for(int k=0;k<level.Length/2;k++)
            {
                float w=Atlas.Height(level,k)*1600;
                if(w==0)continue;
                var q=Atlas.Vertex(k%n,k/n,w);
                if(q.x>480 && q.x<2090 && q.z<0 && q.z>-480)continue;
                float dh=Y(q.x,q.z)-w;
                bool cascade=w>575 && w<1006 && q.z>570;
                if(dh < (cascade?-2.6f:-.5f) || dh>1.75f)continue;
                float cluster=Mathf.PerlinNoise(423+q.x/61,607+q.z/61);
                float scatter= Mathf.Abs(w-402)<.02f || Mathf.Abs(w-364)<.02f ? .115f : .026f;
                bool chute=w>164 && w<287 && q.x< -1600 && q.z< -850;
                if(chute)scatter=.19f;
                else if(w<160)scatter=.067f;
                if(cascade)scatter=.15f;
                if(w>=1006)scatter=.14f;
                if(cluster<.46f || R(0,1)>scatter)continue;
                float axis=R(-.57f,.57f)+.35f;
                float size=cascade?R(3,11):chute?R(2,7.4f):R(1.3f,4.7f);
                int num=rng.Next(2,6);
                for(int j=0;j<num;j++)
                {
                    float width=size*Mathf.Pow(.71f,j);
                    float along=j==0?0:R(-2,2)*size;
                    float x=q.x+along*Mathf.Cos(axis)+R(-1,1);
                    float z=q.z+along*Mathf.Sin(axis)+R(-1,1);
                    float u=.5f+x/8192,v=.5f+z/4608;
                    if(path.GetPixelBilinear(u,v).r*8<3.5f+width ||
                        control.GetPixelBilinear(u,v).r>.03f)continue;
                    float y=Y(x,z);
                    if(y<w-width*.35f || y>w+4 || data.GetInterpolatedNormal(u,v).y<(cascade?.71f:.86f))continue;
                    var centre=new Vector3(x,y-width*.09f,z);
                    if(System.Array.Exists(starts,s=>(s.position-centre).sqrMagnitude<49))continue;
                    Add(chips[rng.Next(2)],scree,centre,
                        Quaternion.Euler(R(-22,22),-axis*Mathf.Rad2Deg+R(-24,24),R(-12,23)),
                        new Vector3(width,width*R(.47f,.83f),width*R(.61f,1.12f)));
                }
            }
            Debug.Log("RF-03 shoreline stones: "+root.childCount);
        }
    }
}
