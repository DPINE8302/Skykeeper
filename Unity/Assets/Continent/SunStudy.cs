using UnityEngine;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        public enum SkyState { Sun, Overcast, Sunset, Night, Grazing }
        public SkyState weather {get; private set;}
        // Same sun and shadow map in free exploration and the inspection run.
        public void SetSky(SkyState sky) {
            weather=sky;
            night=sky==SkyState.Night;
            var key=sky switch {
                SkyState.Sunset => new Vector3(-.916f,.185f,.362f),
                SkyState.Grazing => new Vector3(-.48f,.115f,-.87f),
                SkyState.Night => new Vector3(-.58f,.39f,.77f),
                _ => new Vector3(-.420799f,1.10f,.941063f)
            };
            key.Normalize();
            RenderSettings.sun.transform.rotation=Quaternion.LookRotation(-key);
            Shader.SetGlobalVector("_WeatherSun",key);
            Shader.SetGlobalFloat("_CloudCover",sky==SkyState.Overcast?1:0);
            Shader.SetGlobalFloat("_Redirected",sky==SkyState.Sun||sky==SkyState.Overcast?0:1);
            Climate();
        }
        void OrchardLight(){
            var home=lots["L-02"];
            Vector3 o=home.entrance;
            o.y=321;
            Vector3 At(float x,float y,float z)=>o+home.Rotation*new Vector3(x,y,z);
            Shader.SetGlobalVector("_PierGlass",At(3.785f,2.485f,-10.076f));
        }
    }
}
