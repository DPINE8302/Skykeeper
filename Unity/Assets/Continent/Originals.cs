using System;
using System.IO;
using UnityEngine;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        Texture2DArray lowland, lowlandNormals, botanical;
        static Texture2DArray Sheets(string name,int dimension,int count,bool linear){
            return new Texture2DArray(dimension,dimension,count,TextureFormat.BC7,true,linear){
                name=name,filterMode=FilterMode.Trilinear,anisoLevel=6,wrapMode=TextureWrapMode.Repeat
            };
        }
        // BC7 encodes a complete block on each axis even at 1×1. The botanical
        // maps include non-power-of-two levels (10×10, 5×5), so round up both.
        static int SheetBytes(int n){
            int bytes=0;
            for(;n!=0;n>>=1){int blocks=(n+3)>>2;bytes+=blocks*blocks*16;}
            return bytes;
        }
        static void UploadSheet(Stream input,byte[] buffer,Texture2DArray maps,int layer){
            int read=0;
            while(read<buffer.Length){
                int n=input.Read(buffer,read,buffer.Length-read);
                if(n==0)throw new EndOfStreamException(maps.name);
                read+=n;
            }
            int at=0;
            for(int mip=0,n=maps.width;n>0;n>>=1,mip++){
                maps.SetPixelData(buffer,mip,layer,at);
                int blocks=(n+3)>>2;at+=blocks*blocks*16;
            }
            if(at!=buffer.Length)throw new InvalidDataException(maps.name);
        }
        void Meadow(){
            lowland=Sheets("First Light • meadow to glacier",1024,4,false);
            lowlandNormals=Sheets("First Light • surface normals",1024,4,true);
            var buffer=new byte[SheetBytes(1024)];
            using var input=File.OpenRead(Path.Combine(Art.Root,"Meadow.bc7"));
            for(int i=0;i<4;i++){
                UploadSheet(input,buffer,lowland,i);UploadSheet(input,buffer,lowlandNormals,i);
            }
            if(input.Position!=input.Length)throw new InvalidDataException("Unexpected terrain slice");
            lowland.Apply(false,true);lowlandNormals.Apply(false,true);
            Shader.SetGlobalTexture("_FirstColour",lowland);
            Shader.SetGlobalTexture("_FirstNormal",lowlandNormals);
        }
        void BotanicalSheets(){
            using var input=File.OpenRead(Path.Combine(Art.Root,"Herbarium.bc7"));
            var buffer=new byte[SheetBytes(640)];
            if(input.Length!=100*buffer.Length)throw new InvalidDataException("Herbarium length");
            botanical=Sheets("First Light • herbarium",640,100,false);
            for(int i=0;i<100;++i)UploadSheet(input,buffer,botanical,i);
            botanical.Apply(false,true);
            Shader.SetGlobalTexture("_Herbarium",botanical);
        }
        void CloseMeadow(){
            if(lowland)Destroy(lowland);
            if(lowlandNormals)Destroy(lowlandNormals);
            if(botanical)Destroy(botanical);
        }
    }
}
