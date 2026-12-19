using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Skykeeper.Voyage
{
    // Group like specimens in a single draw. The transforms are authored in
    // world space, so fields never reshuffle with the camera or a saved game.
    public partial class Voyage
    {
        class Garden
        {
            public Art art, tips;
            public Matrix4x4[] draw, branches;
            public readonly List<Dressing> items=new();
            public readonly List<Matrix4x4> matrices=new();
        }
        readonly Dictionary<string,Garden> gardens=new();
        readonly Plane[] frustum=new Plane[6];
        readonly HashSet<int> paving=new();
        static int Cell(float x,float z)=>Mathf.FloorToInt(z*.5f)*8192+Mathf.FloorToInt(x*.5f);
        void Reserve(Vector3 p,float r){
            int d=Mathf.CeilToInt(.5f*r);
            for(int x=-d;x<=d;x++)for(int z=-d;z<=d;z++)
                if(x*x+z*z<=d*d)paving.Add(Cell(p.x,p.z)+x+z*8192);
        }
        public bool IsLot(float x,float z,float margin)=>paving.Contains(Cell(x,z));
        Texture2D leaves;
        GameObject trunks;
        void RegisterTrunk(Dressing p){
            if(p.bole<=0 || p.rise<=0)return;
            if(!trunks)trunks=new GameObject("Nursery • stems");
            var trunk=trunks.AddComponent<CapsuleCollider>();
            trunk.radius=p.bole;
            trunk.height=p.rise+.27f;
            trunk.center=p.p+Vector3.up*(p.rise*.5f-.135f);
        }
        void Gardens(){
            leaves=new Texture2D(1024,1024,TextureFormat.RGBA32,true,true){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Trilinear};
            var bytes=File.ReadAllBytes(Path.Combine(Art.Root,"shoots.rgba"));
            leaves.SetPixelData(bytes,0);leaves.Apply(true,true);
            Shader.SetGlobalTexture("_Shoots",leaves);
            foreach(var p in data.buildings)if(!p.staticMesh)Reserve(p.p,p.radius);
            foreach(var q in data.clear)Reserve(q,2.7f);
            foreach(var p in data.props){
                if(!gardens.TryGetValue(p.model,out var patch)){
                    patch=new Garden();
                    gardens.Add(p.model,patch);
                    string tips=Path.Combine(Art.Root,"Twig-"+p.model+".meshdata");
                    if(File.Exists(tips))patch.tips=new Art(File.ReadAllBytes(tips),p.model+" • leaf tips",stone,glass);
                    string id="FL-"+p.model;
                    patch.art=new Art(File.ReadAllBytes(Path.Combine(Art.Root,id+".meshdata")),id,stone,glass);
                }
                RegisterTrunk(p);
                patch.items.Add(p);
                patch.matrices.Add(Matrix4x4.TRS(p.p,Quaternion.Euler(p.angles),p.scale));
            }
            foreach(var g in gardens.Values){
                g.draw=new Matrix4x4[Mathf.Min(1000,g.items.Count)];
                if(g.tips!=null)g.branches=new Matrix4x4[g.draw.Length];
            }
        }
        void LateUpdate(){
            GeometryUtility.CalculateFrustumPlanes(eye,frustum);
            foreach(var g in gardens.Values){
                var mesh=g.art.mesh;
                var rp=new RenderParams(stone){shadowCastingMode=ShadowCastingMode.On,receiveShadows=true,layer=0};
                int n=0,nt=0;
                for(int j=0;j<g.items.Count;j++){
                    var p=g.items[j];float d=(p.p-At).sqrMagnitude;
                    if(d>p.radius*p.radius)continue;
                    if(d>2500){
                        float r=mesh.bounds.extents.magnitude*Mathf.Max(p.scale.x,p.scale.y,p.scale.z)*1.6f;
                        bool visible=true;
                        for(int i=0;i<6;i++)if(frustum[i].GetDistanceToPoint(p.p)<-r){visible=false;break;}
                        if(!visible)continue;
                    }
                    var m=g.matrices[j];
                    if(!string.IsNullOrEmpty(p.motion)){
                        var a=p.angles;
                        switch(p.motion){
                            case "mill":a.z+=Time.time*12;break;
                            case "solar":a.x+=9*Mathf.Sin(Time.time*.32f+p.p.z*.018f);break;
                            case "orbit":a.y+=Time.time*8;break;
                            case "bob":m.m13+=.075f*Mathf.Sin(1.21f*Time.time+p.p.x);break;
                        }
                        if(p.motion!="bob")m=Matrix4x4.TRS(p.p,Quaternion.Euler(a),p.scale);
                    }
                    if(g.tips!=null && d<16900){
                        g.branches[nt++]=m;
                        if(nt==g.branches.Length){
                            Graphics.RenderMeshInstanced(rp,g.tips.mesh,0,g.branches,nt);nt=0;
                        }
                    }
                    g.draw[n++]=m;
                    if(n==g.draw.Length){
                        Graphics.RenderMeshInstanced(rp,mesh,0,g.draw,n);n=0;
                    }
                }
                if(nt>0)Graphics.RenderMeshInstanced(rp,g.tips.mesh,0,g.branches,nt);
                if(n>0)Graphics.RenderMeshInstanced(rp,mesh,0,g.draw,n);
            }
            Blossom();ReflectBank();
        }
    }
}
