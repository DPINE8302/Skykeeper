using System;
using System.IO;
using UnityEngine;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        Texture2DArray stoneColours,stoneNormals;
        void OpenQuarry(){
            const TextureFormat format=TextureFormat.BC7;
            if(!SystemInfo.SupportsTextureFormat(format))throw new NotSupportedException("This build needs support for BC7 surfaces");
            using var file=new BinaryReader(File.OpenRead(Path.Combine(Art.Root,"surfaces.bc7")));
            if(file.ReadUInt32()!=0x31435453)throw new InvalidDataException("Wrong surface library");
            int dim=file.ReadInt32(),count=file.ReadInt32(),size=file.ReadInt32();
            if(dim!=2048||count!=18||size!=5592432)throw new InvalidDataException("Incomplete surface library "+size);
            Texture2DArray Sheets(string label)=>new(dim,dim,count,format,true,true){
                name=label,filterMode=FilterMode.Trilinear,anisoLevel=8,wrapMode=TextureWrapMode.Repeat
            };
            stoneColours=Sheets("Workshop • colour and roughness");
            stoneNormals=Sheets("Workshop • normal, occlusion or metal, relief");
            var data=new byte[size];
            void Slice(Texture2DArray maps,int k){
                int read=0;
                while(read<size){
                    int block=file.Read(data,read,size-read);
                    if(block==0)throw new EndOfStreamException();
                    read+=block;
                }
                for(int mip=0,n=dim,at=0;n>0;n>>=1,mip++){
                    maps.SetPixelData(data,mip,k,at);
                    at+=Math.Max(16,n*n);
                }
            }
            for(int i=0;i<count;i++){Slice(stoneColours,i);Slice(stoneNormals,i);}
            if(file.BaseStream.Position!=file.BaseStream.Length)throw new InvalidDataException("Trailing surface slice");
            stoneColours.Apply(false,true);stoneNormals.Apply(false,true);
            Shader.SetGlobalTexture("_QuarryDye",stoneColours);
            Shader.SetGlobalTexture("_QuarryGrain",stoneNormals);
        }
        void CloseQuarry(){
            if(stoneColours)Destroy(stoneColours);
            if(stoneNormals)Destroy(stoneNormals);
        }
    }
}
