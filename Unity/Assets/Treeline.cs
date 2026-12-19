using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Skykeeper
{
    // Indicative tree heights only. Generate local, culled chunks in Play Mode.
    public sealed class Treeline : MonoBehaviour
    {
        public Material material;
        public FieldDetail field;
        readonly List<Mesh> chunks=new List<Mesh>();
        Texture2D canopyLight;
        void OnDestroy()
        {
            foreach (var mesh in chunks) Destroy(mesh);
            if (canopyLight)
            {
                Shader.SetGlobalTexture("_CanopyLight",Texture2D.whiteTexture);
                Shader.SetGlobalFloat("_ForestActive",0);
                Destroy(canopyLight);
            }
        }
        void Start()
        {
            var terrain=Terrain.activeTerrain;
            var data=terrain.terrainData;
            var masks=(Texture2D)terrain.materialTemplate.GetTexture("_Catchment");
            var bed=(Texture2D)terrain.materialTemplate.GetTexture("_Bathymetry");
            var starts=Camera.main.GetComponent<SurveyCamera>().views;
            var rng=new System.Random(3137);
            var stream=new System.Random(34987);
            float Unit()=>(float)rng.NextDouble();
            var vertices=new List<Vector3>();
            var colors=new List<Color>();
            var indices=new List<int>();
            // Leave a clear corridor around every sampled walk leg.
            var paths=new HashSet<Vector2Int>();
            foreach(var trail in Camera.main.GetComponent<SurveyCamera>().trails)
            foreach(var pt in trail.points)
            {
                var tile=new Vector2Int(Mathf.FloorToInt(pt.x/4),Mathf.FloorToInt(pt.z/4));
                for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)paths.Add(tile+new Vector2Int(i,j));
            }
            var tex=new List<Vector2>();
            // Approximate crown contact and projected afternoon shade at 2 m per texel.
            const int width=4096,rows=2304;
            var transmission=new byte[width*rows];
            System.Array.Fill(transmission,(byte)255);
            void Shade(float x,float z,float height,float radius)
            {
                int cx=Mathf.FloorToInt(x*.5f+width/2),cz=Mathf.FloorToInt(z*.5f+rows/2);
                for(int dx=-2;dx<height+2;dx++)
                for(int dz=-3;dz<=3;dz++)
                {
                    int col=cx+dx,row=cz+dz-Mathf.RoundToInt(dx*.212f);
                    if(col<0 || row<0 || col>=width || row>=rows)continue;
                    float w=radius*.53f*Mathf.Clamp01(1-dx/height)+.62f;
                    float cover=Mathf.Clamp01(w-Mathf.Abs(dz))*Mathf.Clamp01(dx+2)*Mathf.Clamp01((height-dx)*.4f);
                    int index=row*width+col;
                    transmission[index]=(byte)Mathf.Min(transmission[index],255-187*cover);
                }
            }
            int count=0;
            for(int sectorZ=0;sectorZ<9;sectorZ++)
            for(int sectorX=0;sectorX<16;sectorX++)
            {
                vertices.Clear(); tex.Clear(); indices.Clear(); colors.Clear();
                var forest=rng;
                for(int k=0;k<6800;k++)
                {
                    // A separate seed keeps the distant stands unchanged.
                    bool bank=k>=2950;
                    if(bank)rng=stream;
                    float x=(sectorX+Unit())*512-4096, z=(sectorZ+Unit())*512-2304;
                    float u=x/8192+.5f,v=z/4608+.5f;
                    var mask=masks.GetPixelBilinear(u,v);
                    if(mask.r>.05f || (bank ? mask.b<.13f : mask.b>.84f))continue;
                    if(bank)
                    {
                        if(!bed || z>720 || bed.GetPixelBilinear((.5f+2048*u)/2049,(.5f+2048*v)/2049).r*65.535f>15.34f)continue;
                        if(Mathf.PerlinNoise(509+x*.029f,710+z*.029f)<.48f)continue;
                        if(System.Array.Exists(starts,p=>Mathf.Abs(p.position.x-x)<10 && Mathf.Abs(p.position.z-z)<10))continue;
                    }
                    if(Voyage.Voyage.Active && Voyage.Voyage.Active.IsLot(x,z,7))continue;
                    if(paths.Contains(new Vector2Int(Mathf.FloorToInt(x/4),Mathf.FloorToInt(z/4))))continue;
                    float y=data.GetInterpolatedHeight(u,v);
                    if(y<(bank?144.8f:150) || y>(bank?630:819) || data.GetInterpolatedNormal(u,v).y<.79f) continue;
                    float clump=Mathf.PerlinNoise(117+x/145,80+z/145)*.65f+Mathf.PerlinNoise(120+x/39,30+z/39)*.35f;
                    float density=Mathf.Clamp01((clump-.45f)*4.8f+mask.g*.5f)*Mathf.Clamp01((819-y)/105);
                    bool orchard=x < -1840 && z < -310;
                    float riparian=orchard ? Mathf.Clamp01(mask.b*4)*Mathf.Clamp01(6*(clump-.36f)) : 0;
                    if(orchard) density=Mathf.Lerp(.145f*density,.92f,riparian);
                    if(!orchard && mask.b>.025f && y<690)
                        density=Mathf.Max(density,Mathf.Clamp01((clump-.37f)*4.35f));
                    if(bank)density=.79f;
                    if(Unit()>density) continue;
                    float height=(orchard?4+3*riparian:7)+Unit()*(orchard?5+6*riparian:12);
                    if(bank)height=4.7f+Unit()*8.8f;
                    float radius=height*(orchard?.33f:.13f+Unit()*.085f);
                    float light=(.52f+mask.a*.48f)*(.67f+.65f*Unit());
                    var origin=new Vector3(x,y-1.15f,z);
                    float phase=Unit()*6.28f;
                    if(field)field.Register(origin,height,radius,phase,orchard);
                    // Three vertical fans share a silhouette function in the fragment shader.
                    float seed=Unit();
                    for(int j=0;j<3;j++)
                    {
                        int first=vertices.Count;
                        float angle=phase+j*Mathf.PI/3;
                        var span=new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle))*radius*1.35f;
                        for(int m=0;m<4;m++)
                        {
                            float sideUV=m%2*2-1, heightUV=m/2;
                            vertices.Add(origin+span*sideUV+Vector3.up*(heightUV*height));
                            colors.Add(new Color(light,orchard?1f:0f,seed,1));
                            tex.Add(new Vector2(sideUV,heightUV));
                        }
                        indices.Add(first); indices.Add(first+1); indices.Add(first+2);
                        indices.Add(first+1); indices.Add(first+3); indices.Add(first+2);
                    }
                    Shade(x,z,height,radius);
                    count++;
                }
                rng=forest;
                if (vertices.Count==0) continue;
                var mesh=new Mesh {name="Relative heights"};
                mesh.SetVertices(vertices); mesh.SetUVs(0,tex); mesh.SetColors(colors); mesh.SetTriangles(indices,0);
                chunks.Add(mesh);
                var go=new GameObject("Stand");
                go.transform.SetParent(transform,false);
                go.AddComponent<MeshFilter>().sharedMesh=mesh;
                var renderer=go.AddComponent<MeshRenderer>();
                renderer.sharedMaterial=material;
                renderer.shadowCastingMode=ShadowCastingMode.Off;
            }
            canopyLight=new Texture2D(width,rows,TextureFormat.R8,true,true);
            canopyLight.SetPixelData(transmission,0);
            canopyLight.Apply(true,true);
            Shader.SetGlobalTexture("_CanopyLight",canopyLight);
            Shader.SetGlobalFloat("_ForestActive",1);
            Debug.Log("RF-03 scale trees: "+count);
        }
    }
}
