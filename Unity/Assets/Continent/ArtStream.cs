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
        public float yaw, radius, spin, reach;
        public bool staticMesh, solid;
        public Quaternion Rotation => Quaternion.Euler(0,yaw,0);
    }
    [Serializable] public class Dressing {
        public string model, motion;
        public Vector3 p, scale, angles;
        public float radius, bole, rise;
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
        Material[] materials;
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
            materials??=mesh.subMeshCount>1?new[]{finish,glazing}:new[]{finish};
            r.sharedMaterials=materials;
            r.enabled=true;
        }
        public void Dispose(){
            if(mesh)Destroy(mesh);
            if(owns){Destroy(paint);Destroy(relief);Destroy(finish);Destroy(glazing);}
        }
    }

    // A loaded variant has one GPU mesh, paint array and material pair, shared
    // across all its lots. Keep the old variant until its successor is resident.
    public sealed class ArtStream : IDisposable
    {
        sealed class Variant
        {
            public Art art;
            public Task<byte[]> read;
            public bool requested;
            public int users;
        }
        sealed class Hull
        {
            public Mesh mesh;
            public int users;
        }
        sealed class Lot
        {
            public Place p;
            public MeshFilter filter;
            public MeshRenderer renderer;
            public MeshCollider solid;
            public Variant current;
            public int level=3,wanted=3;
            public bool monument;
            public float range;
            public void Clear(){
                if(current==null)return;
                renderer.enabled=false;filter.sharedMesh=null;
                current.users--;current=null;level=3;
            }
            public void Apply(Variant next,int step){
                Clear();
                current=next;next.users++;
                next.art.Show(filter,renderer);level=step;
            }
        }
        readonly List<Lot> lots=new(),requests=new();
        readonly Dictionary<(string,int),Variant> variants=new();
        readonly Dictionary<string,Hull> hulls=new();
        readonly List<(string,int)> retire=new();
        readonly Material stone,glass;
        readonly string root=Art.Root;
        public int Pending {get;private set;}
        public int Near {get;private set;}
        public int Live {get;private set;}
        public int MeshCount=>variants.Count;
        public int ShapeCount=>hulls.Count;
        public ArtStream(Place[] places,Material stone,Material glass,Transform owner){
            this.stone=stone;this.glass=glass;
            foreach(var p in places){
                var go=new GameObject(p.id+" • "+p.title);
                go.transform.SetParent(owner,false);
                go.transform.SetPositionAndRotation(p.p,p.Rotation);
                go.transform.localScale=p.scale;
                var l=new Lot{p=p,filter=go.AddComponent<MeshFilter>(),renderer=go.AddComponent<MeshRenderer>(),
                              monument=p.model.StartsWith("ST",StringComparison.Ordinal)||p.model.StartsWith("LM",StringComparison.Ordinal)};
                l.renderer.enabled=false;
                l.renderer.shadowCastingMode=ShadowCastingMode.TwoSided;
                if(p.solid)l.solid=go.AddComponent<MeshCollider>();
                lots.Add(l);
            }
        }
        void Collide(Lot l,float d){
            var s=l.solid;
            if(!s)return;
            var id=l.p.model;
            if(!s.sharedMesh && d<64){
                if(!hulls.TryGetValue(id,out var h)){
                    h=new Hull{mesh=Art.Collision(File.ReadAllBytes(Path.Combine(root,id+".hull")),id)};
                    hulls.Add(id,h);
                }
                h.users++;s.sharedMesh=h.mesh;
            }else if(s.sharedMesh && d>105){
                s.sharedMesh=null;
                var h=hulls[id];
                if(--h.users==0){Destroy(h.mesh);hulls.Remove(id);}
            }
        }
        static int Priority(Lot a,Lot b){
            int compare=a.wanted.CompareTo(b.wanted);
            return compare==0?a.range.CompareTo(b.range):compare;
        }
        public void Refresh(Vector3 eye,bool immediate=false){
            Near=Live=Pending=0;requests.Clear();
            foreach(var l in lots){
                var p=l.p;
                float d=Vector3.Distance(p.p,eye)-p.radius;
                l.range=d;
                if(p.spin!=0)l.filter.transform.localRotation=p.Rotation*Quaternion.AngleAxis(Time.time*p.spin,Vector3.forward);
                l.wanted=p.staticMesh ? (d<(p.reach>0?p.reach:980)?0:3) :
                    d < (l.monument?86:41)+(l.level==0?10:0)?0:
                    d < (l.monument?460:228)+(l.level==1?28:0)?1:
                    d < (p.reach>0?p.reach:l.monument?18000:p.radius>=7?12200:1430)?2:3;
                Collide(l,d);
                if(l.wanted!=l.level){
                    if(l.wanted==3)l.Clear();
                    else requests.Add(l);
                }
                if(l.level==0)Near++;
                if(l.level<3)Live++;
            }
            if(requests.Count>1)requests.Sort(Priority);
            int inflight=0,uploads=0;
            foreach(var asset in variants.Values){
                asset.requested=false;
                if(asset.read!=null)inflight++;
            }
            foreach(var l in requests){
                var id=l.p.model;int step=l.wanted;
                var key=(id,step);
                if(!variants.TryGetValue(key,out var asset)){
                    if(inflight>=4 && !immediate){Pending++;continue;}
                    variants[key]=asset=new Variant();
                    if(!immediate){
                        string path=Path.Combine(root,id+"-"+step+".meshdata");
                        asset.read=Task.Run(()=>File.ReadAllBytes(path));inflight++;
                    }
                }
                asset.requested=true;
                if(asset.art==null){
                    if(!immediate && (uploads>=4 || !asset.read.IsCompleted)){Pending++;continue;}
                    byte[] bytes;
                    if(asset.read!=null){
                        bytes=asset.read.GetAwaiter().GetResult();asset.read=null;inflight--;
                    }else bytes=File.ReadAllBytes(Path.Combine(root,id+"-"+step+".meshdata"));
                    asset.art=new Art(bytes,id,stone,glass);
                    uploads+=step==0?4:1;
                }
                l.Apply(asset,step);
            }
            // An abandoned read after a sharp turn must release its buffer even
            // when that object is no longer in the visible request queue.
            retire.Clear();
            foreach(var pair in variants){
                var asset=pair.Value;
                if(asset.users>0)continue;
                if(asset.read!=null){
                    if(asset.requested || !asset.read.IsCompleted)continue;
                    if(asset.read.IsFaulted)throw asset.read.Exception;
                }
                asset.art?.Dispose();retire.Add(pair.Key);
            }
            foreach(var key in retire)variants.Remove(key);
        }
        public void Dispose(){
            foreach(var a in variants.Values)a.art?.Dispose();
            foreach(var a in hulls.Values)Destroy(a.mesh);
            hulls.Clear();variants.Clear();
        }
    }
}
