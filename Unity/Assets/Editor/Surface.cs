using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using static Skykeeper.Editor.Atlas;

namespace Skykeeper.Editor
{
    internal sealed class Surface
    {
        readonly float[,] heights = new float[N,N];
        readonly bool[,] solid = new bool[N-1,N-1];
        readonly byte[] raw, water, ground;

        public Surface(Atlas atlas)
        {
            raw = atlas.Raster("Relief.raw", 2);
            var land = atlas.Raster("Land.u8", 1);
            water = atlas.Raster("Water.raw", 2);
            ground = atlas.Raster("Ground.rgb", 3);
            int cells = 0;
            for (int z = 0; z < N; z++)
            for (int x = 0; x < N; x++)
            {
                int i = z*N+x;
                heights[z,x] = Height(raw, i);
                if (x == N-1 || z == N-1) continue;
                solid[z,x] = (land[i] & land[i+1] & land[i+N] & land[i+N+1]) == 1;
                if (solid[z,x]) cells++;
            }
            foreach (var pair in atlas.world.sites)
            {
                var s = pair.Value;
                int x = Mathf.RoundToInt((s.x-Origin.x)/4);
                int z = Mathf.RoundToInt((s.z-Origin.z)/2.25f);
                Check(solid[z,x], "Missing land at " + pair.Key);
                if (s.layer == "ground")
                    Check(Mathf.Abs(heights[z,x]*Size.y-s.y) < 2f, "Check approach " + pair.Key);
            }
            Debug.Log($"RF-03 verified four SHA-256 values, {cells} solid cells and {(N-1)*(N-1)-cells} cutouts.");
        }

        static T Asset<T>(T value, string file) where T : Object
        {
            string path = WorldStudy.Output + "/" + file;
            AssetDatabase.CreateAsset(value, path);
            return value;
        }

        public void CheckSaved(TerrainData data)
        {
            var saved = data.GetHeights(0,0,N,N);
            var cells = data.GetHoles(0,0,N-1,N-1);
            for (int z = 0; z < N; z++)
            for (int x = 0; x < N; x++)
            {
                Check(Mathf.Abs(heights[z,x] - saved[z,x]) * Size.y < .055f, "Stale terrain height");
                if (x < N-1 && z < N-1) Check(cells[z,x] == solid[z,x], "Stale terrain mask");
            }
        }

        public Terrain Create()
        {
            var data = new TerrainData { heightmapResolution = N, size = Size, enableHolesTextureCompression = false };
            data.SetHeights(0, 0, heights);
            data.SetHoles(0, 0, solid);
            Asset(data, "Continent.asset");
            var mask = new Texture2D(N, N, TextureFormat.RGBA32, true, true) { wrapMode = TextureWrapMode.Clamp };
            var pixels = new Color32[N*N];
            var openings=new byte[N*N];
            var thickness=new ushort[N*N];
            // Terrain self-shadow from the west sun, plus local openness.
            // The packed map stays linear. Pad, drainage, bank, incident light.
            int[] offsets = { 1,2,3,5,8,12,18,27,40,60,90,130,190,275,400 };
            for(int z=0; z<N; ++z)
            for(int x=0; x<N; ++x)
            {
                int i = z*N+x;
                if (heights[z,x] <= 0) continue;
                // Signed water thickness with a 16 m dry margin, one unit per mm.
                float metres=(Height(water,i)-heights[z,x])*Size.y;
                thickness[i]=(ushort)Mathf.Clamp(Mathf.RoundToInt(16000+1000*metres),0,65535);
                float shadow = 1f;
                foreach (int k in offsets)
                {
                    int sx=x-k, sz=z+(int)(k*.378f+.5f);
                    if(sx<0 || sz>=N) break;
                    float obstruction = (heights[sz,sx]-heights[z,x])*1600f/(4.09f*k);
                    shadow = Mathf.Min(shadow,Mathf.Clamp01((.563f-obstruction)/.19f));
                }
                // Local concavity at two scales. Compare opposite samples to
                // avoid darkening a whole hillside solely because of its grade.
                float curvature=0;
                for(int reach=2;reach<=16;reach*=8)
                {
                    int north=Mathf.RoundToInt(reach*4/2.25f);
                    if(x<reach || x+reach>=N || z<north || z+north>=N)continue;
                    float mean=(heights[z,x-reach]+heights[z,x+reach]+heights[z-north,x]+heights[z+north,x])*.25f;
                    curvature+=(mean-heights[z,x])*400/reach;
                }
                openings[i]=(byte)(255*Mathf.Clamp01(.87f-.64f*curvature));
                pixels[i] = new Color32(ground[i*3],ground[i*3+1],ground[i*3+2],(byte)(255*shadow));
            }
            mask.SetPixels32(pixels);
            mask.Apply();
            Asset(mask,"Catchment.asset");
            var terrain = Terrain.CreateTerrainGameObject(data).GetComponent<Terrain>();
            terrain.name = "Refresh 1.2 • Terrain";
            terrain.transform.position = Origin;
            terrain.heightmapPixelError = 1;
            terrain.basemapDistance = 15000;
            terrain.drawInstanced = false;
            var stone = new Material(Shader.Find("Skykeeper/Bedrock"));
            // Distance to the actual exposed edges, carried onto the grass
            // lip independently of the water guide or a sector boundary.
            var margin=new byte[N*N];
            for(int z=1;z<N-1;z++)
            for(int x=1;x<N-1;x++)
            {
                if(!solid[z,x] || !solid[z-1,x] || !solid[z,x-1] || !solid[z-1,x-1])continue;
                int i=z*N+x;
                margin[i]=(byte)Mathf.Min(255,Mathf.Min(margin[i-1]+40,margin[i-N]+23));
            }
            for(int i=N*N-N-2;i>N;i--)
                margin[i]=(byte)Mathf.Min(margin[i],Mathf.Min(margin[i+1]+40,margin[i+N]+23));
            var lip=new Texture2D(N,N,TextureFormat.R8,false,true){wrapMode=TextureWrapMode.Clamp};
            lip.SetPixelData(margin,0);
            lip.Apply(false,true);
            stone.SetTexture("_Coast",Asset(lip,"Coast.asset"));
            var openness=new Texture2D(N,N,TextureFormat.R8,true,true){wrapMode=TextureWrapMode.Clamp};
            openness.SetPixelData(openings,0);
            openness.Apply();
            stone.SetTexture("_SkyView",Asset(openness,"SkyView.asset"));
            var bed=new Texture2D(N,N,TextureFormat.R16,false,true){wrapMode=TextureWrapMode.Clamp};
            bed.SetPixelData(thickness,0);
            bed.Apply(false,false);
            stone.SetTexture("_Bathymetry",Asset(bed,"Bathymetry.asset"));
            stone.SetTexture("_Catchment",mask);
            terrain.materialTemplate = Asset(stone, "Terrain.mat");
            CloudCliffs.Build(solid,data.GetHeights(0,0,N,N));
            CreateWater(mask);
            return terrain;
        }

        void CreateWater(Texture mask)
        {
            var vertices = new List<Vector3>();
            var indices = new List<int>();
            var depth = new List<Vector2>();
            var vertexIndex = new int[N*N];
            for (int i = 0; i < N*N; i++)
            {
                float level = Height(water, i);
                if (level == 0) continue;
                vertices.Add(Vertex(i%N, i/N, level*Size.y));
                depth.Add(new Vector2((level-heights[i/N,i%N])*Size.y, 0));
                vertexIndex[i] = vertices.Count;
            }
            // No triangles across a dry sample. This is a water-level guide.
            for (int z = 0; z < N-1; z++)
            for (int x = 0; x < N-1; x++)
            {
                int i = z*N+x;
                int a = vertexIndex[i]-1, b = vertexIndex[i+N]-1;
                int c = vertexIndex[i+1]-1, d = vertexIndex[i+N+1]-1;
                if (a < 0 || b < 0 || c < 0 || d < 0) continue;
                // Match the SW-NE diagonal of TerrainCollider on a sloping bed.
                indices.Add(a); indices.Add(b); indices.Add(d);
                indices.Add(a); indices.Add(d); indices.Add(c);
            }
            Check(indices.Count > 0, "Empty water guide");
            var mesh = new Mesh { indexFormat = IndexFormat.UInt32 };
            mesh.SetVertices(vertices);
            mesh.SetUVs(0,depth);
            mesh.SetTriangles(indices, 0);
            mesh.RecalculateNormals();
            var go = new GameObject("Water • level guide");
            go.AddComponent<MeshFilter>().sharedMesh = Asset(mesh, "Water.asset");
            var shader = Shader.Find("Skykeeper/Survey Water");
            Check(shader && shader.isSupported, "Survey water shader unavailable");
            var mat = new Material(shader);
            mat.SetTexture("_Catchment",mask);
            var banks=new Texture2D(N,N,TextureFormat.R16,false,true){wrapMode=TextureWrapMode.Clamp};
            banks.LoadRawTextureData(raw);
            banks.Apply(false,true);
            mat.SetTexture("_SurfaceHeight",Asset(banks,"BankHeight.asset"));
            go.AddComponent<MeshRenderer>().sharedMaterial = Asset(mat, "Water.mat");
            CreatePlume(mask);
            Debug.Log($"RF-03 water guide {indices.Count/3} triangles.");
        }

        // Horizontal launch from the last surveyed ledge. Strands share the
        // gravitational acceleration, with different initial speeds and drift.
        static void CreatePlume(Texture mask)
        {
            var v=new List<Vector3>();
            var uv=new List<Vector2>();
            var tri=new List<int>();
            var rng=new System.Random(217);
            float R(float a,float b)=>Mathf.Lerp(a,b,(float)rng.NextDouble());
            for(int i=0;i<42;i++)
            {
                float lane=R(-11,11),speed=R(5.85f,9.45f),width=R(.42f,2.4f);
                for(int j=0;j<=76;j++)
                {
                    float t=j*.1f;
                    int k=v.Count;
                    float dx=width*(1+.21f*t);
                    var p=new Vector3(1429+lane*(1+.005f*t*t),438-4.905f*t*t,-162-speed*t);
                    v.Add(p-Vector3.right*dx);
                    v.Add(p+Vector3.right*dx);
                    uv.Add(new Vector2(-1,t));uv.Add(new Vector2(1,t));
                    if(j==0) continue;
                    tri.Add(k-2);tri.Add(k);tri.Add(k+1);
                    tri.Add(k-2);tri.Add(k+1);tri.Add(k-1);
                }
            }
            // Camera-facing spray clusters are marked by a UV offset.
            for(int i=0;i<33;i++)
            {
                int k=v.Count;
                var pivot=new Vector3(1429+R(-19,19),R(157,188),-220+R(-18,12));
                for(int j=0;j<4;j++)
                {
                    v.Add(pivot);
                    uv.Add(new Vector2(4+j%2*2-1,j/2*2-1));
                }
                tri.Add(k);tri.Add(k+1);tri.Add(k+2);
                tri.Add(k+1);tri.Add(k+3);tri.Add(k+2);
            }
            var mesh=new Mesh();
            mesh.SetVertices(v);mesh.SetUVs(0,uv);mesh.SetTriangles(tri,0);
            var go=new GameObject("Wind and spray");
            go.AddComponent<MeshFilter>().sharedMesh=Asset(mesh,"Plume.asset");
            var mat=new Material(Shader.Find("Skykeeper/Plume"));
            mat.SetTexture("_Catchment",mask);
            go.AddComponent<MeshRenderer>().sharedMaterial=Asset(mat,"Plume.mat");
        }
    }
}
