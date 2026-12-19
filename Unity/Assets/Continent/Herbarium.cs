using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Skykeeper.Voyage
{
    // Instances stay in cells, geometry is shared by all cells. Use the
    // artist's screen-height thresholds per species rather than one global
    // distance for everything from thyme to a redwood.
    public partial class Voyage
    {
        public Material blossoms;
        struct Specimen
        {
            public int type;
            public Matrix4x4 world;
            public float height;
            public int lod;
        }
        sealed class Bank
        {
            public Bounds box;
            public float reach;
            public Specimen[] plants;
        }
        sealed class Strain
        {
            public Vector3 thresholds;
            public readonly Tier[] levels=new Tier[3];
        }
        sealed class Tier
        {
            public Art plant;
            public readonly Matrix4x4[] buffer=new Matrix4x4[256];
            public int count;
            public void Submit(RenderParams rp){
                if(count==0)return;
                Graphics.RenderMeshInstanced(rp,plant.mesh,0,buffer,count);
                count=0;
            }
        }
        Strain[] herbarium;
        Bank[] beds;
        void PlantBeds(){
            using var input=new BinaryReader(File.OpenRead(Path.Combine(Art.Root,"Beds.instances")));
            Vector3 Row()=>new(input.ReadSingle(),input.ReadSingle(),input.ReadSingle());
            int signature=input.ReadInt32(),strains=input.ReadInt32(),cells=input.ReadInt32();
            if(signature!=0x31444542 || strains>100 || strains<0 || cells<0 || cells>250000)
                throw new InvalidDataException("Wrong field inventory");
            if(strains>0)BotanicalSheets();
            herbarium=new Strain[100];
            beds=new Bank[cells];
            for(int i=0;i<strains;i++){
                int species=input.ReadInt32();
                var s=new Strain{thresholds=Row()};
                for(int j=0;j<3;j++){
                    string id="FL"+(species+1).ToString("D3")+"-"+j;
                    var src=File.ReadAllBytes(Path.Combine(Art.Root,id+".meshdata"));
                    s.levels[j]=new Tier{plant=new Art(src,id,blossoms,glass)};
                }
                herbarium[species]=s;
            }
            for(int i=0;i<cells;i++){
                Vector3 min=Row(),max=Row();
                Bank patch=beds[i]=new Bank{box=new Bounds((min+max)*.5f,max-min)};
                int total=input.ReadInt32();
                if(total<1 || total>65535)throw new InvalidDataException("Invalid bed density");
                patch.plants=new Specimen[total];
                for(int j=0;j<total;j++){
                    int type=input.ReadInt32();
                    var pos=Row();
                    float turn=input.ReadSingle();
                    var scale=Row();
                    float h=input.ReadSingle(),trunk=input.ReadSingle();
                    var world=Matrix4x4.TRS(pos,Quaternion.Euler(0,turn,0),scale);
                    patch.plants[j]=new Specimen{type=type,world=world,height=h,lod=-1};
                    patch.reach=Mathf.Max(patch.reach,h/herbarium[type].thresholds.z);
                    if(trunk>0)RegisterTrunk(new Dressing{p=pos,bole=trunk,rise=Mathf.Min(5,h*.66f)});
                }
            }
            if(input.BaseStream.Position!=input.BaseStream.Length)throw new InvalidDataException("Unread plants");
        }
        void Blossom(){
            if(beds==null)return;
            var rp=new RenderParams(blossoms){shadowCastingMode=ShadowCastingMode.On,receiveShadows=true,layer=0};
            float focal=.5f/Mathf.Tan(eye.fieldOfView*(.5f*Mathf.Deg2Rad));
            Vector3 eyePos=At;
            foreach(Bank patch in beds){
                float d=patch.box.SqrDistance(eyePos);
                float range=focal*patch.reach;
                if(d>range*range*1.21f)continue;
                if(d>1600 && !GeometryUtility.TestPlanesAABB(frustum,patch.box))continue;
                for(int i=0;i<patch.plants.Length;i++){
                    ref var p=ref patch.plants[i];
                    var s=herbarium[p.type];
                    var t=s.thresholds;
                    Vector3 centre=(Vector3)p.world.GetColumn(3)+Vector3.up*(.5f*p.height);
                    float projected=p.height*focal/Mathf.Max(.03f,Vector3.Distance(eyePos,centre));
                    // Hysteresis avoids shimmer on the boundary of a bed.
                    int level=projected>=t.x*(p.lod==0?.90f:1)?0:
                        projected>=t.y*(p.lod==1?.90f:1)?1:
                        projected>=t.z*(p.lod==2?.90f:1)?2:3;
                    p.lod=level;
                    if(level>=3)continue;
                    var tier=s.levels[level];
                    tier.buffer[tier.count++]=p.world;
                    if(tier.count==tier.buffer.Length)tier.Submit(rp);
                }
            }
            foreach(var s in herbarium){
                if(s==null)continue;
                foreach(var l in s.levels)l.Submit(rp);
            }
        }
        void Harvest(){
            if(herbarium==null)return;
            foreach(var plant in herbarium)if(plant!=null)
                foreach(var level in plant.levels)level.plant.Dispose();
        }
    }
}
