using UnityEngine;
using UnityEditor;

namespace Skykeeper.Editor
{
    internal static class Soils
    {
        public static Texture2D Map(string key, bool linear=false)
        {
            string path="Assets/Field/"+key+"_1k.jpg";
            var source=(TextureImporter)AssetImporter.GetAtPath(path);
            Atlas.Check(source!=null,"Missing "+path);
            if(source.sRGBTexture==linear || source.anisoLevel!=8)
            {
                source.sRGBTexture=!linear;
                source.anisoLevel=8;
                source.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }

        public static void Assign(Terrain terrain,SurveyCamera camera)
        {
            var mat=terrain.materialTemplate;
            void Layer(string prefix,string name)
            {
                mat.SetTexture(prefix, Map(name+"_diff"));
                mat.SetTexture(prefix+"N", Map(name+"_nor_gl",true));
                mat.SetTexture(prefix+"ARM", Map(name+"_arm",true));
            }
            Layer("_Meadow","forrest_ground_01");
            Layer("_Shale","cliff_side");
            Layer("_Track","grass_path_2");
            Layer("_Silt","stony_dirt_path");
            // Rounded distance to each trail segment on a two-metre grid.
            const int width=4096,rows=2304;
            var values=new byte[width*rows];
            System.Array.Fill(values,(byte)255);
            foreach(var trail in camera.trails)
            for(int i=1;i<trail.points.Length;i++)
            {
                Vector3 a=trail.points[i-1],delta=trail.points[i]-a;
                int x0=Mathf.FloorToInt((a.x+4096)/2);
                int z0=Mathf.FloorToInt((a.z+2304)/2);
                for(int row=z0-6;row<=z0+6;row++)
                for(int col=x0-6;col<=x0+6;col++)
                {
                    if(row<0 || row>=rows || col<0 || col>=width)continue;
                    var q=new Vector3(col*2+1-4096,0,row*2+1-2304)-a;
                    float u=Mathf.Clamp01(Vector3.Dot(q,delta)/delta.sqrMagnitude);
                    float d=(q-u*delta).magnitude;
                    int index=row*width+col;
                    values[index]=(byte)Mathf.Min(values[index],Mathf.RoundToInt(255*d/8));
                }
            }
            var path=new Texture2D(width,rows,TextureFormat.R8,true,true){wrapMode=TextureWrapMode.Clamp};
            path.SetPixelData(values,0);
            path.Apply();
            AssetDatabase.CreateAsset(path,WorldStudy.Output+"/PathDistance.asset");
            mat.SetTexture("_Walk",path);
            EditorUtility.SetDirty(mat);
        }
    }
}
