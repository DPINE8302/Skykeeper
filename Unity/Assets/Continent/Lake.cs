using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        Camera mirror;
        UniversalAdditionalCameraData mirrorData;
        RenderTexture specular;
        readonly UniversalRenderPipeline.SingleCameraRequest request=new();
        static readonly int Tint=Shader.PropertyToID("_ShoreReflection");
        static readonly int Depth=Shader.PropertyToID("_ShoreDepth");
        static readonly int Plane=Shader.PropertyToID("_MirrorLevel");
        static readonly int VP=Shader.PropertyToID("_ShoreVP");
        static readonly int Inv=Shader.PropertyToID("_ShoreInverse");
        const float Bellwake=363.994f,Moonreach=402.008f;
        static float Swell(Vector3 p,float time){
            return .049f*Mathf.Sin(p.x*.52f+p.z*.22f+time*1.29f)+.022f*Mathf.Sin(p.x*.29f-p.z*.78f+time*1.9f)
                +.021f*Mathf.Sin(p.z*.43f-time*.88f);
        }
        void DredgedBasin(){
            const int nx=152,nz=184;
            var verts=new Vector3[nx*nz];
            var uv=new Vector2[nx*nz];var tri=new int[(nx-1)*(nz-1)*6];
            for(int j=0;j<nz;j++)
            for(int i=0;i<nx;i++){
                int k=i+j*nx;
                var p=new Vector3(-3068+i*1.67f,Bellwake+.042f,269+j*1.64f);
                verts[k]=p;uv[k]=new Vector2(Mathf.Max(.16f,p.y-land.SampleHeight(p)),0);
                if(i==0||j==0)continue;
                int t=((j-1)*(nx-1)+i-1)*6;
                tri[t]=k-1-nx;tri[t+1]=k-1;tri[t+2]=k;
                tri[t+3]=k;tri[t+4]=k-nx;tri[t+5]=k-1-nx;
            }
            var mesh=new Mesh{name="Bellwake • upper dock"};
            mesh.vertices=verts;mesh.uv=uv;mesh.triangles=tri;
            mesh.RecalculateNormals();mesh.RecalculateBounds();rivers.Add(mesh);
            var go=new GameObject("Bellwake • sheltered water"){layer=4};
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=water.GetComponent<MeshRenderer>().sharedMaterial;
            r.shadowCastingMode=ShadowCastingMode.Off;
            go.AddComponent<MeshCollider>().sharedMesh=mesh;
        }
        void SetMirror(){
            mirror=new GameObject("Reflections of the Divide").AddComponent<Camera>();
            mirror.enabled=false;
            mirrorData=mirror.GetUniversalAdditionalCameraData();
            mirrorData.renderShadows=false;
            mirrorData.requiresColorTexture=false;mirrorData.requiresDepthTexture=false;
            mirrorData.renderPostProcessing=false;mirrorData.renderType=CameraRenderType.Base;
            specular=new RenderTexture(848,480,24,RenderTextureFormat.ARGBHalf){
                name="Harbour and lake",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp
            };
            specular.Create();
            request.destination=specular;
        }
        void ClearMirror(){
            if(specular){specular.Release();Destroy(specular);}
            if(mirror)Destroy(mirror.gameObject);
            Shader.SetGlobalFloat(Plane,0);
            Shader.SetGlobalTexture(Tint,null);Shader.SetGlobalTexture(Depth,null);
        }
        void ReflectBank(){
            float h=At.x< -1850 && At.x> -3350 && At.z> -510 && At.z<715 ? Bellwake :
                At.x>640 && At.x<2450 && At.z< -582 && At.z> -1790?Moonreach:0;
            if(h==0 || At.y<=h+.04f || At.y>h+225 || Aim.y>.67f){
                Shader.SetGlobalFloat(Plane,0);
                return;
            }
            if(!mirror)SetMirror();
            mirror.CopyFrom(eye);mirror.enabled=false;
            mirror.cullingMask=eye.cullingMask & ~(1<<4);
            mirror.allowMSAA=false;
            mirror.targetTexture=specular;
            mirror.aspect=eye.aspect;
            mirror.farClipPlane=4800;
            var reflect=Matrix4x4.identity;reflect.m11=-1;reflect.m13=2*h;
            var pos=reflect.MultiplyPoint3x4(At);
            mirror.transform.SetPositionAndRotation(pos,Quaternion.LookRotation(Vector3.Reflect(Aim,Vector3.up),Vector3.Reflect(eye.transform.up,Vector3.up)));
            var view=eye.worldToCameraMatrix*reflect;
            mirror.worldToCameraMatrix=view;
            var surface=view.MultiplyPoint3x4(new Vector3(At.x,h-.064f,At.z));
            var n=view.MultiplyVector(Vector3.up);
            mirror.ResetProjectionMatrix();
            var proj=mirror.CalculateObliqueMatrix(new Vector4(n.x,n.y,n.z,-Vector3.Dot(n,surface)));
            mirror.projectionMatrix=proj;
            var matrix=GL.GetGPUProjectionMatrix(proj,false)*view;
            var was=GL.invertCulling;
            try {
                GL.invertCulling=!was;
                Shader.SetGlobalFloat(Plane,0);
                RenderPipeline.SubmitRenderRequest(mirror,request);
            }finally{GL.invertCulling=was;}
            Shader.SetGlobalTexture(Tint,specular);
            Shader.SetGlobalTexture(Depth,specular,RenderTextureSubElement.Depth);
            Shader.SetGlobalFloat(Plane,h);
            Shader.SetGlobalMatrix(VP,matrix);
            Shader.SetGlobalMatrix(Inv,matrix.inverse);
        }
    }
}
