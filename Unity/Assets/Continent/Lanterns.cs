using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        VolumeProfile response;
        void Exposure(){
            eye.allowHDR=true;
            var data=eye.GetUniversalAdditionalCameraData();
            data.renderPostProcessing=true;
            data.antialiasing=AntialiasingMode.FastApproximateAntialiasing;
            var vol=gameObject.AddComponent<Volume>();vol.isGlobal=true;vol.priority=3;
            response=ScriptableObject.CreateInstance<VolumeProfile>();response.name="Through the salt air";vol.sharedProfile=response;
            var glow=response.Add<Bloom>();
            glow.threshold.Override(.994f);
            glow.scatter.Override(.607f);
            glow.intensity.Override(.218f);
            var iris=response.Add<Vignette>();
            iris.intensity.Override(.158f);iris.smoothness.Override(.324f);
            iris.color.Override(new Color(.16f,.093f,.19f));
            var grade=response.Add<ColorAdjustments>();
            grade.contrast.Override(6.25f);grade.saturation.Override(8.1f);
            grade.postExposure.Override(-.049f);
        }
        void ShutdownOptics(){
            if(!response)return;
            foreach(var c in response.components)Destroy(c);
            Destroy(response);
        }
    }
}
