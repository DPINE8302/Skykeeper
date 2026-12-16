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
        public const string Output = "Assets/Generated";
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
            if (!AssetDatabase.IsValidFolder(Output)) AssetDatabase.CreateFolder("Assets", "Generated");
            SetupPipeline();
            surface.Create();
            Anchors(atlas);
            SetupCamera(atlas);
            var sun = new GameObject("Afternoon").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.Euler(39,-42,0);
            sun.color = new Color(1,.945f,.84f);
            sun.intensity = 1.29f;
            RenderSettings.sun = sun;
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

        static void SetupCamera(Atlas a)
        {
            var root = Point("Review poses", Vector3.zero);
            var overview = Point("Overview", new Vector3(0,4310,-3850), root);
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
            View("Gorge • south rim", new Vector3(1360,516,-396), new Vector3(1450,316,-184), 63);
            View("Headwaters • east", new Vector3(1710,1260,1090), new Vector3(2450,950,1580), 55);
            View("Orchard • river bend", new Vector3(-2980,610,-1180), new Vector3(-2220,300,-640), 49);
            View("Falls • inside gorge", new Vector3(1300,290,-249), new Vector3(1440,302,-180), 70);
            var camera = new GameObject("Review camera").AddComponent<Camera>();
            camera.tag = "MainCamera";
            camera.nearClipPlane = .1f;
            camera.farClipPlane = 16000;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(.59f,.77f,.90f);
            camera.GetUniversalAdditionalCameraData().renderPostProcessing = false;
            var survey = camera.gameObject.AddComponent<SurveyCamera>();
            survey.views = root.Cast<Transform>().ToArray();
            survey.fieldsOfView = fovs.ToArray();
            survey.Jump(0);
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
            Check(cam.views.Length == 19 && cam.views.All(v => v), "Missing views");
            Check(GameObject.Find("Sites").GetComponentsInChildren<Transform>().Length == 1+7+39+96, "Missing anchors");
            Check(EditorBuildSettings.scenes[0].path == ScenePath && EditorBuildSettings.scenes[0].enabled, "Scene disabled");
            Debug.Log("RF-03 PASS • saved study, terrain, collider, 39 sites, 96 door anchors, 14 atlas views and 4 survey views.");
        }
    }
}
