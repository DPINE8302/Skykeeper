using UnityEngine;
using UnityEngine.Rendering;
using System.Collections.Generic;

namespace Skykeeper
{
    // Stream a fixed neighbourhood at walking height. Coordinates seed each
    // tile so returning from another region restores the same stones and trees.
    public sealed class FieldDetail : MonoBehaviour
    {
        public Material ground;
        const int Span=24;
        struct Stand { public Vector3 foot; public float height, radius, phase; public bool orchard; }
        readonly Dictionary<Vector2Int,List<Stand>> stands=new Dictionary<Vector2Int,List<Stand>>();
        readonly Dictionary<Vector2Int,MeshFilter> active=new Dictionary<Vector2Int,MeshFilter>();
        readonly Stack<MeshFilter> spare=new Stack<MeshFilter>();
        readonly List<Vector2Int> expired=new List<Vector2Int>();
        readonly List<Vector3> verts=new List<Vector3>();
        readonly List<Color> colors=new List<Color>();
        readonly List<Vector2> uv=new List<Vector2>();
        readonly List<int> indices=new List<int>();
        TerrainData terrain;
        Texture2D cover, trails, depth;
        Camera eye;
        System.Random rng;
        float R(float a,float b)=>Mathf.Lerp(a,b,(float)rng.NextDouble());
        static Vector2Int Key(Vector3 p)=>new Vector2Int(Mathf.FloorToInt(p.x/Span),Mathf.FloorToInt(p.z/Span));
        public void Register(Vector3 foot,float h,float r,float phase,bool orchard)
        {
            var cell=Key(foot);
            if(!stands.TryGetValue(cell,out var items)) stands[cell]=items=new List<Stand>();
            items.Add(new Stand{foot=foot,height=h,radius=r,phase=phase,orchard=orchard});
        }
        void Start()
        {
            var surface=Terrain.activeTerrain;
            terrain=surface.terrainData;
            cover=(Texture2D)surface.materialTemplate.GetTexture("_Catchment");
            depth=(Texture2D)surface.materialTemplate.GetTexture("_Bathymetry");
            trails=(Texture2D)surface.materialTemplate.GetTexture("_Walk");
            eye=Camera.main;
        }
        void LateUpdate() { if(eye) Refresh(eye.transform.position,3); }
        void OnDestroy()
        {
            foreach(var item in active.Values)if(item)Destroy(item.sharedMesh);
            foreach(var item in spare)if(item)Destroy(item.sharedMesh);
        }
        public void Refresh(Vector3 pos,int budget=int.MaxValue)
        {
            if(!terrain || !isActiveAndEnabled)return;
            var key=Key(pos);
            float height=terrain.GetInterpolatedHeight(.5f+pos.x/8192,.5f+pos.z/4608);
            int reach=Mathf.Abs(height-pos.y)<110 ? 4 : -1;
            expired.Clear();
            foreach(var pair in active)
            {
                var d=pair.Key-key;
                if(Mathf.Max(Mathf.Abs(d.x),Mathf.Abs(d.y))>reach) expired.Add(pair.Key);
            }
            foreach(var cell in expired)
            {
                var filter=active[cell];
                filter.gameObject.SetActive(false);
                spare.Push(filter);
                active.Remove(cell);
            }
            for(int ring=0;ring<=reach;ring++)
            for(int x=-ring;x<=ring;x++)
            for(int z=-ring;z<=ring;z++)
            {
                if(Mathf.Max(Mathf.Abs(x),Mathf.Abs(z))!=ring)continue;
                var cell=key+new Vector2Int(x,z);
                if(active.ContainsKey(cell))continue;
                if(budget--<=0)return;
                MeshFilter f;
                if(spare.Count>0)f=spare.Pop();
                else
                {
                    var go=new GameObject("Undergrowth");
                    go.transform.SetParent(transform,false);
                    f=go.AddComponent<MeshFilter>();
                    f.sharedMesh=new Mesh{name="Ground cover",indexFormat=IndexFormat.UInt32};
                    var renderer=go.AddComponent<MeshRenderer>();
                    renderer.sharedMaterial=ground;
                    renderer.shadowCastingMode=ShadowCastingMode.On;
                }
                active[cell]=f;
                Build(cell,f.sharedMesh);
                f.gameObject.SetActive(verts.Count>0);
            }
        }

        void V(Vector3 p,Color c,float u,float v)
        {
            verts.Add(p);colors.Add(c);uv.Add(new Vector2(u,v));
        }
        void Tri(int a,int b,int c){indices.Add(a);indices.Add(b);indices.Add(c);}
        void Sheet(Vector3 a,Vector3 b,Vector3 r,Vector3 s,Color tint,float l,float t,float w,float h)
        {
            int k=verts.Count;
            V(a-r,tint,l,t);V(a+r,tint,l+w,t);V(b-s,tint,l,t+h);V(b+s,tint,l+w,t+h);
            Tri(k,k+1,k+2);Tri(k+2,k+1,k+3);
        }
        static Vector3 Radial(float a)=>new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));
        void Tree(Stand tree)
        {
            var up=Vector3.up;
            float h=tree.height,phase=tree.phase,r=tree.radius;
            var p=tree.foot;
            var bark=new Color(.52f,.43f,.32f,2);
            for(int i=0;i<8;i++)
            {
                Vector3 a=Radial(phase+i*.785398f)*h*.016f,b=Radial(phase+(i+1)*.785398f)*h*.016f;
                int k=verts.Count;
                V(p+a,bark,i/8f,0);V(p+b,bark,(i+1)/8f,0);
                V(p+up*h*.95f+a*.12f,bark,i/8f,4);V(p+up*h*.95f+b*.12f,bark,(i+1)/8f,4);
                Tri(k,k+1,k+2);Tri(k+2,k+1,k+3);
            }
            float bottom=tree.orchard?.37f+.12f*Mathf.Sin(phase):R(.18f,.34f);
            for(int i=0;i<112;i++)
            {
                float u=i/112f;
                float level=Mathf.Lerp(bottom,.99f,u);
                float span=r*(tree.orchard?Mathf.Sin(.34f+u*2.74f):Mathf.Pow(1-u,.68f))*R(.62f,1.13f);
                var d=Radial(phase+i*2.4f+R(-.24f,.24f));
                var side=Vector3.Cross(up,d);
                var start=p+up*level*h;
                var tip=start+span*(d+up*R(-.31f,.46f));
                var light=R(.63f,1.28f)*(.38f+.75f*level)*(.83f-.27f*d.x);
                var tint=tree.orchard?new Color(light*1.09f,light*1.28f,light*.64f,3):
                    new Color(light*.47f,light*.88f,light*.82f,3);
                Sheet(start,tip,side*.055f,side*.008f,bark,0,0,.29f,1);
                for(int j=0;j<5;j++)
                {
                    var a=Vector3.Lerp(start,tip,j*.155f);
                    var end=a+span*((j==4?d:d*.44f+(j%2==0?side:-side)*.36f)*.85f+up*R(-.17f,.27f));
                    var cross=Vector3.Cross(end-a,side*.62f+up*R(-1,1)).normalized*span*.34f;
                    Sheet(a,end,cross,cross,tint,.31f,.21f,.33f,.40f);
                }
            }
        }

        void Build(Vector2Int cell,Mesh mesh)
        {
            verts.Clear();indices.Clear();colors.Clear();uv.Clear();mesh.Clear();
            rng=new System.Random(unchecked(cell.x*73856093 ^ cell.y*19349663 ^ 65713));
            if(stands.TryGetValue(cell,out var entries))foreach(var tree in entries)Tree(tree);
            for(int n=0;n<1840;n++)
            {
                float x=cell.x*Span+R(0,Span),z=cell.y*Span+R(0,Span);
                float u=.5f+x/8192,v=.5f+z/4608;
                if(u<0 || u>1 || v<0 || v>1)continue;
                if(Voyage.Voyage.Active && Voyage.Voyage.Active.IsLot(x,z,0))continue;
                float y=terrain.GetInterpolatedHeight(u,v);
                if(y<100 || y>1200)continue;
                float grade=terrain.GetInterpolatedNormal(u,v).y;
                if(grade<.69f)continue;
                float distance=trails.GetPixelBilinear(u,v).r*8;
                var site=cover.GetPixelBilinear(u,v);
                float patch=Mathf.PerlinNoise(315+x*.17f,824+z*.17f);
                var p=new Vector3(x,y-.044f,z);
                float angle=R(0,6.283f);
                float clump=Mathf.PerlinNoise(622+x*.082f,357+z*.082f);
                bool moraine=y>920 && site.b>.02f;
                if(R(0,1)<.024f+site.b*Mathf.Max(0,clump-.37f)*(moraine?.74f:.43f))
                {
                    float r=R(.045f,moraine?.2f:.143f)*(distance<1.6f?.45f:1+site.b*.92f);
                    p.y+=moraine?.012f:.034f;
                    var peak=p+Vector3.up*r*R(.24f,moraine?.53f:.71f)+Radial(angle)*.19f*r;
                    var axis=Radial(angle+1.57f);
                    Vector3 Rim(int j)
                    {
                        var v=Radial(angle+j*1.256637f);
                        return r*(v-.34f*axis*Vector3.Dot(v,axis))*(.86f+.13f*Mathf.Sin(3*j+angle));
                    }
                    float l=R(.44f,1.2f);
                    for(int j=0;j<5;j++)
                    {
                        var rock=moraine?new Color(.18f*l,.194f*l,.22f*l,1):new Color(.24f*l,.212f*l,.17f*l,1);
                        int k=verts.Count;
                        var a=Rim(j);
                        var b=Rim((j+1)%5);
                        V(peak,rock,.5f,1);
                        V(peak+a*.55f-Vector3.up*r*.09f,rock,.2f,.8f);
                        V(peak+b*.55f-Vector3.up*r*.09f,rock,.8f,.8f);
                        V(p+a,rock,0,0); V(p+b,rock,1,0);
                        Tri(k,k+1,k+2); Tri(k+1,k+3,k+2); Tri(k+2,k+3,k+4);
                    }
                }
                float submersion=site.b>.4f && depth ?
                    depth.GetPixelBilinear((.5f+2048*u)/2049,(.5f+2048*v)/2049).r*65.535f-16 : -16;
                if(submersion>.11f) continue;
                bool rushes=site.b>.68f && clump>.55f && grade>.966f && submersion> -1.6f;
                if(distance<1.08f+patch*.7f || y>820 || patch<.26f || (site.b>.995f && submersion>-.54f && !rushes))continue;
                float height=R(.28f,.82f)*patch*(1.27f-.41f*site.r);
                bool grain=x< -1840 && z< -310 && grade>.972f && site.b<.045f && site.r<.12f;
                height*=1-.68f*site.r;
                if(grain)height*=1.52f;
                float light=R(.66f,1.19f);
                var leaf=Color.Lerp(new Color(.07f,.165f,.022f),new Color(.48f,.30f,.046f),
                    Mathf.Clamp01((grain?.7f:.15f)+R(-.22f,.29f)+.65f*(.56f-patch)))*light;
                if(rushes)
                {
                    height*=1.96f;
                    leaf=Color.Lerp(new Color(.05f,.15f,.034f),new Color(.31f,.30f,.07f),patch)*light;
                }
                leaf.a=0;
                for(int j=0;j<8;j++)
                {
                    var d=Radial(angle+j*2.4f);
                    var a=p+d*R(.02f,.136f);
                    var w=Vector3.Cross(d,Vector3.up)*R(.009f,.023f);
                    var tip=a+(d*R(.1f,rushes?.24f:.67f)+Vector3.up*R(.64f,1.35f))*height;
                    int k=verts.Count;
                    V(a-w,leaf,0,0);V(a+w,leaf,1,0);V(tip,leaf,.5f,1);Tri(k,k+1,k+2);
                }
            }
            if(verts.Count==0)return;
            mesh.SetVertices(verts);mesh.SetColors(colors);mesh.SetUVs(0,uv);mesh.SetTriangles(indices,0);
        }
    }
}
