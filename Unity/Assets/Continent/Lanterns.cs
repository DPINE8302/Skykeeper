using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        VolumeProfile response;
        UniversalRenderPipelineAsset activePipeline;
        int previousAtlas;
        float previousDistance;
        Vector3 previousSplits;
        void Exposure(){
            eye.allowHDR=true;
            activePipeline=UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            if(activePipeline){
                previousAtlas=activePipeline.mainLightShadowmapResolution;
                previousSplits=activePipeline.cascade4Split;
                previousDistance=activePipeline.shadowDistance;
                activePipeline.mainLightShadowmapResolution=4096;
                activePipeline.shadowDistance=320;
                activePipeline.cascade4Split=new Vector3(.038f,.14f,.39f);
            }
            var data=eye.GetUniversalAdditionalCameraData();
            data.renderPostProcessing=true;
            data.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            data.antialiasingQuality=AntialiasingQuality.High;
            var vol=gameObject.AddComponent<Volume>();vol.isGlobal=true;vol.priority=3;
            response=ScriptableObject.CreateInstance<VolumeProfile>();response.name="Through the salt air";vol.sharedProfile=response;
            var glow=response.Add<Bloom>();
            glow.threshold.Override(.994f);
            glow.scatter.Override(.607f);
            glow.intensity.Override(.106f);
            var iris=response.Add<Vignette>();
            iris.intensity.Override(.074f);iris.smoothness.Override(.324f);
            iris.color.Override(new Color(.16f,.093f,.19f));
            var grade=response.Add<ColorAdjustments>();
            grade.contrast.Override(2.2f);grade.saturation.Override(4.8f);
            grade.postExposure.Override(-.049f);
        }
        void ShutdownOptics(){
            if(activePipeline){
                activePipeline.mainLightShadowmapResolution=previousAtlas;
                activePipeline.cascade4Split=previousSplits;
                activePipeline.shadowDistance=previousDistance;
            }
            if(!response)return;
            foreach(var c in response.components)Destroy(c);
            Destroy(response);
        }
    }
}
