using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.Serialization.Json;
using System.Security.Cryptography;
using UnityEngine;

namespace Skykeeper.Editor
{
    // Read the published contract directly. No second set of coordinates in Assets.
    public class Atlas
    {
        public class Region { public string key, name; public string[] ids; }
        public class Site
        {
            public string name, layer;
            public float x, y, z, surface;
            public Vector3 Position => new Vector3(x, y, z);
        }
        public class Shot { public string id, anchor; public float[] lens, aim; public float verticalFov; }
        public class Door { public string id, site, foundation; public float[] doorXZ, centre; public float y, yawIn, width, depth, wallHeight; }
        public class Leg { public string start, end, mode; public float speed; }
        public class World
        {
            public string version;
            public int[] grid, boundsXZ, sizeXYZ;
            public Dictionary<string,string> sha256;
            public Dictionary<string,Site> sites;
            public Region[] regions;
            public Shot[] cameras;
            public Leg[] legs;
        }
        public class Revision { public string version; public Dictionary<string,string> sha256; }
        public class Plan { public Door[] buildings; }
        public World world;
        public Revision revision;
        public Plan production;

        public const int N = 2049;
        public static readonly Vector3 Origin = new Vector3(-4096, 0, -2304);
        public static readonly Vector3 Size = new Vector3(8192, 1600, 4608);
        public static Vector3 Vertex(int x, int z, float elevation) =>
            Origin + new Vector3(x * 4f, elevation, z * 2.25f);

        public static void Check(bool valid, string message)
        {
            if (!valid) throw new InvalidDataException("RF-03: " + message);
        }

        static string PathFor(string name) => Path.GetFullPath(Path.Combine(Application.dataPath, "../../terrain", name));

        public static Atlas Read()
        {
            var settings = new DataContractJsonSerializerSettings { UseSimpleDictionaryFormat = true, MaxItemsInObjectGraph = 1000000 };
            var reader = new DataContractJsonSerializer(typeof(Atlas), settings);
            using var input = File.OpenRead(Path.GetFullPath(Path.Combine(Application.dataPath, "../../docs/data/blueprint.json")));
            var atlas = (Atlas)reader.ReadObject(input);
            using var revision = File.OpenRead(PathFor("revision.json"));
            atlas.revision = (Revision)new DataContractJsonSerializer(typeof(Revision), settings).ReadObject(revision);
            Check(atlas.revision.version == "RF-03 watershed 9", "Review terrain revision.");
            var w = atlas.world;
            Check(w.version == "Refresh · Watershed 9" && w.grid.SequenceEqual(new[] { N, N })
                && w.sha256.Count == atlas.revision.sha256.Count
                && atlas.revision.sha256.All(pair => w.sha256.TryGetValue(pair.Key, out var hash) && hash == pair.Value)
                && w.boundsXZ.SequenceEqual(new[] { -4096, -2304, 4096, 2304 })
                && w.sizeXYZ.SequenceEqual(new[] { 8192, 1600, 4608 }), "Review the new atlas dimensions or version.");
            var ids = w.regions.SelectMany(r => r.ids).ToArray();
            Check(w.regions.Length == 7 && ids.Length == 39 && ids.Distinct().Count() == 39
                && w.sites.Count == 39 && ids.All(w.sites.ContainsKey), "Unexpected site list.");
            var doors = atlas.production.buildings;
            Check(doors.Length == 96 && doors.Select(b => b.id).Distinct().Count() == 96
                && doors.All(b => w.sites.ContainsKey(b.site)), "Invalid door register.");
            Check(w.cameras.Length == 14 && w.cameras.All(c => w.sites.ContainsKey(c.anchor))
                && w.legs.Length == 40 && w.legs.All(l => w.sites.ContainsKey(l.start)
                && w.sites.ContainsKey(l.end) && l.speed > 0), "Unexpected shots or routes.");
            return atlas;
        }

        public byte[] Raster(string name, int stride)
        {
            var bytes = File.ReadAllBytes(PathFor(name));
            using var sha = SHA256.Create();
            var actual = BitConverter.ToString(sha.ComputeHash(bytes)).Replace("-", "").ToLowerInvariant();
            Check(bytes.Length == N * N * stride && actual == revision.sha256[name], name + " size or SHA-256 mismatch.");
            return bytes;
        }

        public static float Height(byte[] data, int index) =>
            (data[2 * index] | (data[2 * index + 1] << 8)) / 65535f;
    }
}
