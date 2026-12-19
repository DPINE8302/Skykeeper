using System;
using System.IO;
using UnityEngine;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        Texture3D visibility, bounceDye, incoming;
        void ReadDaylight(){
            using var file=new BinaryReader(File.OpenRead(Path.Combine(Art.Root,"Orchard.light")));
            int nx=file.ReadInt32(),ny=file.ReadInt32(),nz=file.ReadInt32();
            Vector3 Row()=>new(file.ReadSingle(),file.ReadSingle(),file.ReadSingle());
            var lo=Row();var size=Row();float heading=file.ReadSingle();
            var b=lots["L-02"];
            if(Mathf.Abs(Mathf.DeltaAngle(b.yaw,heading))>.001f || nx<=0 || ny<=0 || nz<=0)
                throw new InvalidDataException("Orchard moved. Recompute daylight.");
            int bytes=checked(nx*ny*nz*4);
            if(file.BaseStream.Length!=40+3*bytes)throw new InvalidDataException("Incomplete light volume");
            var block=new byte[bytes];
            Texture3D Field(string label){
                var t=new Texture3D(nx,ny,nz,TextureFormat.RGBA32,false){
                    name=label,wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
                int at=0;
                while(at<bytes){
                    int got=file.Read(block,at,bytes-at);
                    if(got==0)throw new EndOfStreamException(label);
                    at+=got;
                }
                t.SetPixelData(block,0);t.Apply(false,true);
                Shader.SetGlobalTexture(label,t);return t;
            }
            visibility=Field("_SkyOpening");
            bounceDye=Field("_ReturnedLight");
            incoming=Field("_LampDirection");
            // All coordinates are relative to the foundation survey. Subtract
            // before rotating to keep fine detail on the far side of the map.
            Shader.SetGlobalVector("_Foundation",b.entrance-Vector3.up*.12f);
            Shader.SetGlobalMatrix("_FromSurvey",Matrix4x4.Rotate(Quaternion.Inverse(b.Rotation)));
            Shader.SetGlobalVector("_HouseMin",lo);
            Shader.SetGlobalVector("_HouseSize",size);
            Shader.SetGlobalFloat("_HouseCell",size.x/nx);
        }
        void CloseDaylight(){
            if(visibility)Destroy(visibility);
            if(bounceDye)Destroy(bounceDye);
            if(incoming)Destroy(incoming);
            Shader.SetGlobalFloat("_HouseCell",0);
        }
    }
}
