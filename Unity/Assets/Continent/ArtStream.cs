using System;
using System.IO;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Object;

namespace Skykeeper.Voyage
{
    [Serializable] public class Place
    {
        public string id, model, title, site;
        public Vector3 p, scale, entrance;
        public float yaw, radius;
        public bool staticMesh, solid;
        public Quaternion Rotation => Quaternion.Euler(0,yaw,0);
    }
    [Serializable] public class Dressing {
        public string model, motion;
        public Vector3 p, scale, angles;
        public float radius;
    }
    [Serializable] public class District {
        public string id, title;
        public Vector3 p;
    }
    [Serializable] public class RegionData {
        public Place[] buildings;
        public Dressing[] props;
        public District[] sites;
        public Vector3[] berths, clear;
    }

    // A near model owns its own maps. The two reduced meshes and all First Light
    // instances use baked pigments, so travelling does not pin distant textures.
    public sealed class Art : IDisposable
    {
        public Mesh mesh;
        public Material finish, glazing;
        Texture2DArray paint, relief;
        bool owns;
        public static string Root => Path.Combine(Application.streamingAssetsPath,"Continent");
        static readonly VertexAttributeDescriptor[] Layout = {
            new(VertexAttribute.Position,VertexAttributeFormat.Float32,3),
            new(VertexAttribute.Normal,VertexAttributeFormat.SNorm8,4),
            new(VertexAttribute.Color,VertexAttributeFormat.UNorm8,4),
            new(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,2),
            new(VertexAttribute.TexCoord1,VertexAttributeFormat.UNorm8,4)
        };
        static int Num(byte[] data,int index)=>BitConverter.ToInt32(data,index*4);
        static void Upload(Mesh m,byte[] data,int off,int vertices,int opaque,int glass,int stride) {
            int count=opaque+glass;
            var indices=new int[count];
            Buffer.BlockCopy(data,off+vertices*stride,indices,0,count*4);
            m.SetVertexBufferData(data,off,0,vertices*stride,0,MeshUpdateFlags.DontRecalculateBounds);
            m.SetIndexBufferParams(count,IndexFormat.UInt32);
            m.SetIndexBufferData(indices,0,0,count);
            m.subMeshCount=glass==0?1:2;
            m.SetSubMesh(0,new SubMeshDescriptor(0,opaque));
            if(glass>0)m.SetSubMesh(1,new SubMeshDescriptor(opaque,glass));
            m.RecalculateBounds();
        }
        public static Mesh Collision(byte[] b,string id){
            var m=new Mesh{name=id+" • walkable structure"};
            int n=Num(b,0);
            m.SetVertexBufferParams(n,new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3));
            Upload(m,b,8,n,Num(b,1),0,12);
            return m;
        }
        public Art(byte[] data,string id,Material stone,Material glass){
            int n=Num(data,0),opaque=Num(data,1),trans=Num(data,2),layers=Num(data,3),dim=Num(data,4);
            mesh=new Mesh{name=id};
            mesh.SetVertexBufferParams(n,Layout);
            Upload(mesh,data,20,n,opaque,trans,32);
            mesh.UploadMeshData(true);
            finish=stone;glazing=glass;
            if(layers==0)return;
            owns=true;
            Texture2DArray Array(bool linear){
                var array=new Texture2DArray(dim,dim,layers,TextureFormat.RGBA32,true,linear){
                    name=id+(linear?" minerals":" pigments"),wrapMode=TextureWrapMode.Repeat,
                    filterMode=FilterMode.Trilinear,anisoLevel=4
                };
                int length=dim*dim*4, offset=20+n*32+(opaque+trans)*4+(linear?length:0);
                for(int k=0;k<layers;k++)array.SetPixelData(data,0,k,offset+2*length*k);
                array.Apply(true,true);
                return array;
            }
            paint=Array(false);relief=Array(true);
            Material Bind(Material original){
                var m=new Material(original){name=id};
                m.SetTexture("_Pigment",paint);m.SetTexture("_Minerals",relief);
                return m;
            }
            finish=Bind(stone);glazing=Bind(glass);
        }
        public void Show(MeshFilter f,MeshRenderer r){
            f.sharedMesh=mesh;
            if(mesh.subMeshCount>1)r.sharedMaterials=new[]{finish,glazing};
            else r.sharedMaterial=finish;
            r.enabled=true;
        }
        public void Dispose(){
            if(mesh)Destroy(mesh);
            if(owns){Destroy(paint);Destroy(relief);Destroy(finish);Destroy(glazing);}
        }
    }

    public sealed class ArtStream : IDisposable
    {
        class Lot
        {
            public Place place;
            public MeshFilter filter;
            public MeshRenderer renderer;
            public MeshCollider solid;
            public Art current;
            public int level=3, wanted=3, loading;
            public Task<byte[]> job;
            public void Clear(){renderer.enabled=false;filter.sharedMesh=null;current?.Dispose();current=null;level=3;}
        }
        readonly List<Lot> lots=new();
        readonly Material stone,glass;
        readonly string root=Art.Root;
        public int Pending {get;private set;}
        public int Near {get;private set;}
        public int Live {get;private set;}
        public ArtStream(Place[] places,Material stone,Material glass,Transform owner){
            this.stone=stone;this.glass=glass;
            foreach(var p in places){
                var go=new GameObject(p.id+" • "+p.title);
                go.transform.SetParent(owner,false);
                go.transform.SetPositionAndRotation(p.p,p.Rotation);
                go.transform.localScale=p.scale;
                var l=new Lot{place=p,filter=go.AddComponent<MeshFilter>(),renderer=go.AddComponent<MeshRenderer>()};
                l.renderer.enabled=false;
                l.renderer.shadowCastingMode=ShadowCastingMode.TwoSided;
                if(p.solid) l.solid=go.AddComponent<MeshCollider>();
                lots.Add(l);
            }
        }
        void Switch(Lot l,int level,byte[] data){
            l.Clear();l.current=new Art(data,l.place.id,stone,glass);
            l.current.Show(l.filter,l.renderer);l.level=level;
        }
        public void Refresh(Vector3 eye,bool immediate=false){
            int inflight=0,uploads=0;
            Near=Live=Pending=0;
            foreach(var l in lots){
                var p=l.place;
                float d=Vector3.Distance(p.p,eye)-p.radius;
                bool hero=p.model.StartsWith("ST",StringComparison.Ordinal)||p.model.StartsWith("LM",StringComparison.Ordinal);
                l.wanted=p.staticMesh ? (d<980?0:3) :
                    d < (hero?86:41)+(l.level==0?10:0)?0:
                    d < (hero?460:228)+(l.level==1?28:0)?1:
                    d < (hero?18000:p.radius>=7?12200:1430)?2:3;
                if(l.job!=null)inflight++;
                if(l.solid){
                    if(!l.solid.sharedMesh && d<64){
                        var data=File.ReadAllBytes(Path.Combine(root,p.model+".hull"));
                        l.solid.sharedMesh=Art.Collision(data,p.id);
                    }
                    else if(l.solid.sharedMesh && d>105){
                        Destroy(l.solid.sharedMesh);l.solid.sharedMesh=null;
                    }
                }
                if(l.level==0)Near++;
                if(l.level<3)Live++;
            }
            // Nearest missing content wins. Keep last visible LOD until replacement arrives.
            for(int pass=0;pass<4;pass++)
            foreach(var l in lots){
                if(l.wanted!=pass)continue;
                if(l.job!=null){
                    if(!immediate && (!l.job.IsCompleted || uploads>=4)){Pending++;continue;}
                    var b=l.job.GetAwaiter().GetResult(); l.job=null;inflight--;
                    if(l.loading==pass){Switch(l,pass,b);uploads+=pass==0?4:1;}
                }
                if(pass==l.level)continue;
                if(pass==3){l.Clear();continue;}
                string path=Path.Combine(root,l.place.model+"-"+pass+".meshdata");
                if(immediate) Switch(l,pass,File.ReadAllBytes(path));
                else {
                    Pending++;
                    if(inflight>=3)continue;
                    l.loading=pass;l.job=Task.Run(()=>File.ReadAllBytes(path));inflight++;
                }
            }
        }
        public void Dispose(){
            foreach(var l in lots){l.current?.Dispose();if(l.solid && l.solid.sharedMesh)Destroy(l.solid.sharedMesh);}
        }
    }
}
