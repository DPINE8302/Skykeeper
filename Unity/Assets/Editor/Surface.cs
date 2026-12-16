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
        readonly byte[] water;

        public Surface(Atlas atlas)
        {
            var raw = atlas.Raster("Relief.raw", 2);
            var land = atlas.Raster("Land.u8", 1);
            water = atlas.Raster("Water.raw", 2);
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
                int x = Mathf.RoundToInt((s.x-Origin.x)/8);
                int z = Mathf.RoundToInt((s.z-Origin.z)/4.5f);
                Check(solid[z,x], "Missing land at " + pair.Key);
                if (s.layer == "ground")
                    Check(Mathf.Abs(heights[z,x]*Size.y-s.y) < 2f, "Check approach " + pair.Key);
            }
            Debug.Log($"RF-03 verified three SHA-256 values, {cells} solid cells and {(N-1)*(N-1)-cells} cutouts.");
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
            // A single survey tint texture in map coordinates. No production textures.
            var map = new Texture2D(N, N, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp };
            var colors = new Color32[N*N];
            for (int z = 0; z < N; z++)
            for (int x = 0; x < N; x++)
            {
                float m = heights[z,x]*Size.y;
                float dx = (heights[z,Mathf.Min(x+1,N-1)] - heights[z,Mathf.Max(x-1,0)])*Size.y/16;
                float dz = (heights[Mathf.Min(z+1,N-1),x] - heights[Mathf.Max(z-1,0),x])*Size.y/9;
                float east = x*8 - 4096, north = z*4.5f - 2304;
                float patch = Mathf.PerlinNoise(x*.031f,z*.021f)*.7f + Mathf.PerlinNoise(x*.13f,z*.088f)*.3f;
                float forest = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(.31f,.63f,patch));
                var c = Color.Lerp(new Color(.64f,.72f,.32f), new Color(.12f,.36f,.23f), forest);
                float orchard = Mathf.Clamp01((-east-1300)/950) * Mathf.Clamp01((-north+120)/600);
                c = Color.Lerp(c, new Color(.91f,.72f,.3f), orchard*(1-forest)*.95f);
                c = Color.Lerp(c, new Color(.81f,.65f,.38f), Mathf.InverseLerp(530,755,m));
                c = Color.Lerp(c, new Color(.48f,.44f,.4f), Mathf.InverseLerp(.31f,.94f,Mathf.Sqrt(dx*dx+dz*dz)));
                c = Color.Lerp(c, new Color(.94f,.97f,1), Mathf.InverseLerp(850+80*patch,1080,m));
                c *= .85f+.32f*patch;
                c.a = .08f; // URP reads terrain smoothness from diffuse alpha.
                colors[z*N+x] = c;
            }
            map.SetPixels32(colors);
            map.Apply();
            var layer = new TerrainLayer { diffuseTexture = Asset(map, "SurveyTint.asset"),
                tileSize = new Vector2(Size.x,Size.z), smoothness = 0 };
            data.terrainLayers = new[] { Asset(layer, "Survey.terrainlayer") };
            var weights = new float[32,32,1];
            data.alphamapResolution = 32;
            for (int z = 0; z < 32; z++)
            for (int x = 0; x < 32; x++) weights[z,x,0] = 1;
            data.SetAlphamaps(0,0,weights);
            EditorUtility.SetDirty(data);
            var terrain = Terrain.CreateTerrainGameObject(data).GetComponent<Terrain>();
            terrain.name = "Refresh 1.2 • Terrain";
            terrain.transform.position = Origin;
            terrain.heightmapPixelError = 1;
            terrain.basemapDistance = 15000;
            terrain.materialTemplate = Asset(new Material(Shader.Find("Universal Render Pipeline/Terrain/Lit")), "Terrain.mat");
            CreateWater();
            return terrain;
        }

        void CreateWater()
        {
            var vertices = new List<Vector3>();
            var indices = new List<int>();
            var vertexIndex = new int[N*N];
            for (int i = 0; i < N*N; i++)
            {
                float level = Height(water, i);
                if (level == 0) continue;
                vertices.Add(Vertex(i%N, i/N, level*Size.y));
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
                indices.Add(a); indices.Add(b); indices.Add(c);
                indices.Add(c); indices.Add(b); indices.Add(d);
            }
            Check(indices.Count > 0, "Empty water guide");
            var mesh = new Mesh { indexFormat = IndexFormat.UInt32 };
            mesh.SetVertices(vertices);
            mesh.SetTriangles(indices, 0);
            mesh.RecalculateNormals();
            var go = new GameObject("Water • level guide");
            go.AddComponent<MeshFilter>().sharedMesh = Asset(mesh, "Water.asset");
            var shader = Shader.Find("Skykeeper/Survey Water");
            Check(shader && shader.isSupported, "Survey water shader unavailable");
            var mat = new Material(shader);
            go.AddComponent<MeshRenderer>().sharedMaterial = Asset(mat, "Water.mat");
            Debug.Log($"RF-03 water guide {indices.Count/3} triangles.");
        }
    }
}
