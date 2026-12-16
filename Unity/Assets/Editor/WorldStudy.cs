using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static Skykeeper.Editor.Atlas;

namespace Skykeeper.Editor
{
    public static class WorldStudy
    {
        public const string Output = "Assets/Generated/Watershed9";
        public const string ScenePath = Output + "/Refresh.unity";

        [MenuItem("Skykeeper/RF-03/Build or refresh terrain study")]
        public static void Build()
        {
            var atlas = Atlas.Read();
            var surface = new Surface(atlas);
            if (!Application.isBatchMode)
            {
                if (AssetDatabase.IsValidFolder(Output) && !EditorUtility.DisplayDialog("Refresh terrain study",
                    "Replace the generated study scene, terrain, tint and water guides? Save authored work separately.",
                    "Regenerate", "Cancel")) return;
                if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            }

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            if (!AssetDatabase.IsValidFolder("Assets/Generated")) AssetDatabase.CreateFolder("Assets", "Generated");
            if (!AssetDatabase.IsValidFolder(Output)) AssetDatabase.CreateFolder("Assets/Generated", "Watershed9");
            SetupPipeline();
            var terrain=surface.Create();
            Anchors(atlas);
            SetupCamera(atlas);
            Outcrops.Place(terrain,atlas);
            var sun = new GameObject("Afternoon").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.Euler(25,102,0);
            sun.color = new Color(1,.945f,.84f);
            sun.intensity = 1.29f;
            RenderSettings.sun = sun;
            var sky = new Material(Shader.Find("Skykeeper/Horizon"));
            AssetDatabase.CreateAsset(sky,Output+"/Horizon.mat");
            sky.SetTexture("_CloudNoise", CloudNoise());
            RenderSettings.skybox = sky;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(.65f,.76f,.89f);
            RenderSettings.ambientEquatorColor = new Color(.56f,.59f,.65f);
            RenderSettings.ambientGroundColor = new Color(.4f,.38f,.36f);
            AssetDatabase.SaveAssets();
            Check(EditorSceneManager.SaveScene(scene, ScenePath), "Could not save scene");
            var entries = EditorBuildSettings.scenes.Where(s => s.path != ScenePath).ToList();
            entries.Insert(0, new EditorBuildSettingsScene(ScenePath, true));
            EditorBuildSettings.scenes = entries.ToArray();
            Validate();
        }

        // Seamless noise lookup for the cloud bank. Trilinear interpolation
        // replaces repeated hash evaluations along the view and light rays.
        static Texture3D CloudNoise()
        {
            const int n=64;
            var tex=new Texture3D(n,n,n,TextureFormat.R8,false)
                {filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Repeat};
            var bytes=new byte[n*n*n];
            new System.Random(606).NextBytes(bytes);
            tex.SetPixelData(bytes,0);
            tex.Apply(false,true);
            AssetDatabase.CreateAsset(tex,Output+"/CloudNoise.asset");
            return tex;
        }

        static void SetupPipeline()
        {
            const string path = "Assets/RefreshPipeline.asset";
            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(path);
            if (!pipeline)
            {
                var renderer = ScriptableObject.CreateInstance<UniversalRendererData>();
                AssetDatabase.CreateAsset(renderer, "Assets/RefreshRenderer.asset");
                pipeline = UniversalRenderPipelineAsset.Create(renderer);
                AssetDatabase.CreateAsset(pipeline, path);
            }
            Check(pipeline.supportsTerrainHoles, "Enable URP terrain holes.");
            GraphicsSettings.defaultRenderPipeline = pipeline;
        }

        static Transform Point(string name, Vector3 position, Transform parent = null)
        {
            var t = new GameObject(name).transform;
            t.SetParent(parent, false);
            t.position = position;
            return t;
        }

        static void Anchors(Atlas a)
        {
            var sites = new Dictionary<string,Transform>();
            var root = Point("Sites", Vector3.zero);
            foreach (var r in a.world.regions)
            {
                var group = Point(r.name, Vector3.zero, root);
                foreach (var id in r.ids)
                {
                    var s = a.world.sites[id];
                    sites.Add(id, Point(id + " • " + s.name + " [" + s.layer + "]", s.Position, group));
                }
            }
            var guide = root.gameObject.AddComponent<RouteGuide>();
            guide.starts = a.world.legs.Select(l => sites[l.start]).ToArray();
            guide.ends = a.world.legs.Select(l => sites[l.end]).ToArray();
            guide.modes = a.world.legs.Select(l => l.mode).ToArray();
            foreach (var b in a.production.buildings)
            {
                var p = new Vector3(b.doorXZ[0], b.y, b.doorXZ[1]);
                Point(b.id, p, sites[b.site]).rotation = Quaternion.Euler(0,b.yawIn,0);
            }
        }

        static Vector3 XYZ(float[] v) => new Vector3(v[0], v[1], v[2]);

        [System.Serializable] class TrailFile { public SurveyCamera.Trail[] trails = null; }
        static void SetupCamera(Atlas a)
        {
            var root = Point("Review poses", Vector3.zero);
            var overview = Point("Overview", new Vector3(-165,3560,-4760), root);
            overview.LookAt(Vector3.up*400);
            var fovs = new List<float> { 53 };
            foreach (var shot in a.world.cameras)
            {
                var pose = Point(shot.id + " • " + shot.anchor, XYZ(shot.lens), root);
                pose.LookAt(XYZ(shot.aim));
                fovs.Add(shot.verticalFov);
            }
            // Survey-only bookmarks. Preserve the original shot transforms for comparison.
            void View(string label, Vector3 eye, Vector3 target, float fov)
            {
                var pose = Point(label, eye, root);
                pose.LookAt(target);
                fovs.Add(fov);
            }
            View("Gorge • south rim", new Vector3(1255,535,-329), new Vector3(1450,331,-215), 61);
            View("Headwaters • east", new Vector3(2090,1530,600), new Vector3(2380,999,1440), 55);
            View("Orchard • river bend", new Vector3(-2980,610,-1180), new Vector3(-2220,300,-640), 49);
            View("Falls • inside gorge", new Vector3(1660,229,-300), new Vector3(1340,298,-198), 60);
            View("Crown • first terrace", new Vector3(410,720,324), new Vector3(1190,668,731), 46);
            AtEye("Crown • on foot",689,525,731,554,.079f,68);
            AtEye("Orchard • on foot",-2458,-600,-2414,-603,-.035f,64);
            View("Ridgeline • pass", new Vector3(-1260,881,880), new Vector3(640,840,1510), 49);
            View("Valley • approach", new Vector3(-3100,1120,-2170), new Vector3(-1040,478,-230), 51);
            View("Gorge • westward",new Vector3(1750,456,-281),new Vector3(1340,298,-198),60);
            View("Landform • plan",new Vector3(0,6900,-1),new Vector3(0,0,0),46);
            View("Headland • lighthouse",new Vector3(-3875,477,-1520),new Vector3(-3220,330,-905),56);
            // Use actual contact elevation for the bank checks on both sides.
            void AtEye(string label,float x,float z,float tx,float tz,float pitch,float fov=62)
            {
                var eye=new Vector3(x,0,z);
                eye.y=Terrain.activeTerrain.SampleHeight(eye)+1.65f;
                var direction=new Vector3(tx-x,0,tz-z).normalized;
                View(label,eye,eye+direction+Vector3.up*pitch,fov);
            }
            AtEye("Orchard • north bank",-2240,-810,-2180,-890,-.11f);
            AtEye("Orchard • south bank",-2250,-913,-2250,-823,-.12f);
            AtEye("Twin arches • village edge",-2424,-659,-2390,-716,-.09f);
            AtEye("Orchard • long bend",-2356,-918,-2080,-798,-.024f,65);
            View("Observatory • shore and uplands",new Vector3(732,823,-1813),new Vector3(1650,446,-1110),51);
            AtEye("Observatory • western strand",1200,-1120,2114,-1023,.026f);
            AtEye("Observatory • eastern strand",2092,-1140,1250,-1130,.014f);
            View("Harbour • basin",new Vector3(-3500,778,-208),new Vector3(-2630,391,397),53);
            AtEye("Harbour • working quay",-3028,260,-2260,405,.036f);
            View("Mill • valley",new Vector3(-1600,714,-270),new Vector3(-1020,418,175),52);
            AtEye("Mill • meadow",-943,217,-795,82,-.02f);
            View("Crown • river approaches",new Vector3(-165,877,-921),new Vector3(626,451,134),54);
            View("Ice • source bowl",new Vector3(2190,1340,1040),new Vector3(2480,1020,1656),57);
            AtEye("Observatory • upper path",1432,-914,1925,-1065,-.032f);
            // Repeatable review at pedestrian scale from mountain to street.
            AtEye("Ice • west shore",2410,1630,2578,1690,.13f);
            AtEye("Ice • outflow",2552,1650,2320,1532,.035f);
            AtEye("Crown • upper saddle",1548,948,2380,1450,.155f);
            AtEye("Sunspire • ridge walk",-1080,1486,-918,1592,.103f);
            AtEye("Crown • rising street",1338,846,1456,944,.12f);
            AtEye("Crown • departure",1640,904,1608,808,-.072f);
            AtEye("Bell • from the arcade",-3144,560,-2936,632,.024f);
            AtEye("Cloudwood • mill road",-950,320,-1016,424,.085f);
            AtEye("Orchard • square",-2552,-480,-2424,-600,-.04f);
            AtEye("Observatory • library street",1244,-778,1336,-808,-.048f);
            AtEye("Rift • aqueduct walk",506,228,672,256,.054f);
            View("The Divide • ice to orchard",new Vector3(-1010,7030,-9480),new Vector3(-215,443,-18),24.6f);
            View("Sunspire • high plateau",new Vector3(-2320,1000,640),new Vector3(-710,660,1510),44);
            View("Lantern • over the sea of clouds",new Vector3(-4250,616,-1754),new Vector3(-2250,392,-812),41);
            View("Crown • meltwater terraces",new Vector3(100,1020,-680),new Vector3(1595,633,754),47);
            View("Moonreach • southern divide",new Vector3(84,721,-2020),new Vector3(1486,522,-948),43);
            View("The Divide • looking upstream",new Vector3(-3602,1772,-3040),new Vector3(280,472,146),43);
            View("Lantern • branching inlet",new Vector3(-1918,302,-1620),new Vector3(-2058,144,-1481),49);
            View("Orchard • cut bank and bar",new Vector3(-2600,440,-910),new Vector3(-2438,302,-837),53);
            View("Lantern • rock steps",new Vector3(-1747,325,-1260),new Vector3(-1920,219,-976),54);
            View("Mill • confluence",new Vector3(-709,529,-483),new Vector3(-925,362,-238),52);
            View("Orchard • across the shallows",new Vector3(-2288,311,-909),new Vector3(-2254,293,-852),53);
            View("East shoulder • sector crossing",new Vector3(1868,625,-603),new Vector3(1940,571,-512),49);
            View("Mill • terrace behind the landing",new Vector3(-1078,466,7),new Vector3(-1150,425,60),50);
            View("Eastern spur • above the river",new Vector3(1540,570,85),new Vector3(1660,484,214),46);
            View("High ridge • ice divide",new Vector3(613,985,1200),new Vector3(706,894,1348),47);
            View("Fracture • south wall",new Vector3(1196,472,-107),new Vector3(1158,288,-235),56);
            View("West rim • over the cloud shelf",new Vector3(-3510,424,-1516),new Vector3(-3354,219,-1376),58);
            var camera = new GameObject("Review camera").AddComponent<Camera>();
            camera.tag = "MainCamera";
            camera.nearClipPlane = .1f;
            camera.farClipPlane = 19000;
            camera.clearFlags = CameraClearFlags.Skybox;
            camera.backgroundColor = new Color(.59f,.77f,.90f);
            camera.GetUniversalAdditionalCameraData().renderPostProcessing = false;
            var survey = camera.gameObject.AddComponent<SurveyCamera>();
            survey.views = root.Cast<Transform>().ToArray();
            survey.fieldsOfView = fovs.ToArray();
            string file = System.IO.Path.Combine(Application.dataPath,"../../terrain/trails.json");
            survey.trails=JsonUtility.FromJson<TrailFile>(System.IO.File.ReadAllText(file)).trails
                .OrderBy(t=>t.id.StartsWith("K")?0:1).ThenBy(t=>t.id).ToArray();
            survey.Jump(52);
            Soils.Assign(Terrain.activeTerrain,survey);
            ScaleStudy.Install(a,survey);
            survey.spray=GameObject.Find("Wind and spray").GetComponent<MeshRenderer>();
        }

        // Read the independently sampled cross sections back on Unity's
        // actual colliders, including the two shores and off-centre pool.
        static void CheckRiver(FootSurvey walk)
        {
            var file=System.IO.Path.Combine(Application.dataPath,"../../terrain/river_sections.csv");
            int count=0;
            float worst=0,shore=0;
            foreach(string row in System.IO.File.ReadLines(file).Skip(1))
            {
                string[] v=row.Split(',');
                float F(int i)=>float.Parse(v[i],System.Globalization.CultureInfo.InvariantCulture);
                float x=F(4),z=F(5);
                float Depth(float lateral)
                {
                    var ray=new Ray(new Vector3(x-lateral*F(19),1800,z+lateral*F(18)),Vector3.down);
                    Check(walk.water.Raycast(ray,out var surface,2000) && surface.point.y>0,"Dry river section "+count);
                    Check(walk.land.Raycast(ray,out var ground,2000),"River hole "+count);
                    return surface.point.y-ground.point.y;
                }
                float centre=Depth(0);
                Check(centre>.35f,"Check river bed "+count);
                worst=Mathf.Max(worst,Mathf.Abs(centre-F(8)),Mathf.Abs(Depth(F(13))-F(12)));
                shore=Mathf.Max(shore,Mathf.Abs(Depth(F(9))),Mathf.Abs(Depth(-F(10))));
                Check(shore<.065f,"Review shore "+count);
                count++;
            }
            Debug.Log($"RF-03 river {count} sections, largest centre or pool depth error {worst:F3} m, bank error {shore:F3} m");
            Check(count==952 && worst<.065f,"Review river sections");
        }

        [MenuItem("Skykeeper/RF-03/Validate saved study")]
        public static void Validate()
        {
            if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var atlas = Atlas.Read();
            EditorSceneManager.OpenScene(ScenePath);
            var expected = new Surface(atlas);
            var t = Terrain.activeTerrain;
            Check(t && t.transform.position == Origin && t.terrainData.size == Size && t.terrainData.heightmapResolution == N, "Terrain transform");
            expected.CheckSaved(t.terrainData);
            GroundAudit.Rim(t.terrainData);
            var collider = t.GetComponent<TerrainCollider>();
            Check(collider && collider.terrainData == t.terrainData, "Missing terrain collider");
            Physics.SyncTransforms();
            foreach (var pair in atlas.world.sites)
            {
                var s = pair.Value;
                var ray = new Ray(new Vector3(s.x,1800,s.z),Vector3.down);
                Check(collider.Raycast(ray, out var hit, 2000), "No ground at " + pair.Key);
                float y = t.SampleHeight(s.Position);
                Check(Mathf.Abs(y-hit.point.y) < .4f, "Collider mismatch at " + pair.Key);
                if (pair.Key.StartsWith("R") || pair.Key.StartsWith("L") || pair.Key == "S4")
                    Debug.Log($"RF-03 {pair.Key}: atlas {s.y} m, collision {hit.point.y:F2} m.");
            }
            Check(!collider.Raycast(new Ray(Origin+new Vector3(12,1800,12),Vector3.down),out _,2000), "Collision outside land.");
            var guide = GameObject.Find("Sites").GetComponent<RouteGuide>();
            Check(guide && guide.starts.Length == atlas.world.legs.Length, "Missing route guide");
            RouteSurvey.Measure(guide, collider, atlas);
            var cam = Camera.main.GetComponent<SurveyCamera>();
            CheckRiver(cam.walk);
            Check(cam.trails.Length==25 && cam.trails.Select(path=>path.id).Distinct().Count()==25 &&
                new[]{"Lake circuit","West approach","Dome approach"}.All(id=>cam.trails.Any(t=>t.id==id)), "Review changed trail coverage");
            var surveyRows = new List<string>{"leg,metres,peak_degrees,seconds_at_1_5mps"};
            foreach(var path in cam.trails)
            {
                float length=0, peak=0;
                Vector3 last=path.points[0];
                last.y=t.SampleHeight(last);
                for(int j=1;j<path.points.Length;j++)
                {
                    Vector3 a=path.points[j-1],b=path.points[j];
                    int samples=Mathf.CeilToInt(Vector3.Distance(a,b)*2);
                    Check(samples>0 && samples<20,"Invalid path sample in "+path.id);
                    for(int k=1;k<=samples;k++)
                    {
                        Vector3 p=Vector3.Lerp(a,b,k/(float)samples);
                        var ray=new Ray(new Vector3(p.x,1800,p.z),Vector3.down);
                        Check(collider.Raycast(ray,out var hit,2000),"Trail hole "+path.id);
                        float planar=Vector3.Distance(a,b)/samples;
                        float angle=Mathf.Atan2(Mathf.Abs(last.y-hit.point.y),planar)*Mathf.Rad2Deg;
                        length+=Vector3.Distance(last,hit.point);
                        peak=Mathf.Max(peak,angle);
                        last=hit.point;
                    }
                }
                Check(peak<13.5f,"Review slope on "+path.id);
                Debug.Log($"RF-03 walk {path.id}: {length:F1} m / {peak:F1} degrees");
                surveyRows.Add(System.FormattableString.Invariant($"{path.id},{length:F1},{peak:F1},{length/1.5f:F1}"));
            }
            System.IO.File.WriteAllLines("Library/WalkSurvey.csv",surveyRows);
            Check(cam.views.Length == 69 && cam.views.All(v => v), "Missing views");
            Check(GameObject.Find("Sites").GetComponentsInChildren<Transform>().Length == 1+7+39+96, "Missing anchors");
            Check(EditorBuildSettings.scenes[0].path == ScenePath && EditorBuildSettings.scenes[0].enabled, "Scene disabled");
            Debug.Log("RF-03 PASS • saved study, terrain, collider, 39 sites, 96 door anchors, 14 atlas views and 54 survey views.");
        }
    }
}
