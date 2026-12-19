using System;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Skykeeper.Voyage.Editor
{
    public static partial class Launch
    {
        static bool wire;
        static string Lens(Voyage v,string job){
            int dash=job.IndexOf("--",StringComparison.Ordinal);
            string setting=dash<0?"Sun":job.Substring(0,dash);
            if(!Enum.TryParse<Voyage.SkyState>(setting,out var light))light=Voyage.SkyState.Sun;
            int mode=setting switch {
                "Albedo"=>1,"Normals"=>2,"Values"=>3,_=>0
            };
            wire=setting=="Wire";
            if(dash>=0 && mode==0 && !wire && !Enum.IsDefined(typeof(Voyage.SkyState),setting))
                throw new ArgumentException("Unknown surface inspection "+setting);
            v.SetSky(light);
            Shader.SetGlobalFloat("_Inspection",mode);
            v.eye.GetUniversalAdditionalCameraData().renderPostProcessing=mode==0 && !wire;
            return dash<0?job:job.Substring(dash+2);
        }
    }
}
