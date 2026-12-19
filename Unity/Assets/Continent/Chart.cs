using UnityEngine;
using UnityEngine.InputSystem;

namespace Skykeeper.Voyage
{
    public partial class Voyage
    {
        string[] regions={"Lantern Isle","Bellwake Haven","Cloudwood","Sunspire","Moonreach","The Fracture","The Crown"};
        string keys="LBCSMRK";
        bool chart,hud=true;
        GUIStyle centered,small,display,link;
        int tab;
        readonly Color parchment=new(1,.896f,.689f);
        void InputFrame(){
            var k=Keyboard.current;
            if(k!=null){
                if(k.nKey.wasPressedThisFrame){SetSky((SkyState)(((int)weather+1)%5));Tell(weather.ToString(),2);}
                if(k.hKey.wasPressedThisFrame)hud=!hud;
                if(k.escapeKey.wasPressedThisFrame||k.tabKey.wasPressedThisFrame||k.mKey.wasPressedThisFrame){
                    chart=!chart;
                    Cursor.visible=chart;Cursor.lockState=chart?CursorLockMode.None:CursorLockMode.Locked;
                }
            }
            if(chart)return;
            Advance(ReadOrders(Time.deltaTime),Mathf.Min(Time.deltaTime,.0667f));
        }
        void UI(){
            centered=new GUIStyle(GUI.skin.label){fontSize=17,alignment=TextAnchor.MiddleCenter,wordWrap=true};
            small=new GUIStyle(centered){fontSize=14};display=new GUIStyle(centered){fontSize=26};
            centered.normal.textColor=parchment;display.normal.textColor=parchment;
            link=new GUIStyle(centered){alignment=TextAnchor.MiddleLeft};
            link.hover.textColor=Color.white;link.active.textColor=Color.white;
        }
        void Back(Rect frame,float alpha=.82f){
            GUI.color=new Color(.028f,.059f,.103f,alpha);
            GUI.DrawTexture(frame,Texture2D.whiteTexture);GUI.color=Color.white;
        }
        void OnGUI(){
            if(!hud || IsReview || !eye || data==null)return;
            if(centered==null)UI();
            float s=Mathf.Clamp(Mathf.Min(Screen.width/1152f,Screen.height/720f),.56f,2.5f);
            var old=GUI.matrix;
            GUI.matrix=Matrix4x4.Scale(new Vector3(s,s,1));
            float w=Screen.width/s,h=Screen.height/s,c=w/2;
            if(chart){
                Back(new Rect(0,0,w,h),.89f);
                GUI.Label(new Rect(0,32,w,46),"The winds of the Divide",display);
                GUI.Label(new Rect(0,79,w,28),"Select a bearing. The cutter can follow it in flight.    ·    Tab to return",small);
                float start=c-420;
                for(int i=0;i<7;i++){
                    Rect r=new(start,133+44*i,248,41);
                    if(i==tab)Back(r,1);
                    if(GUI.Button(r,(Lit(i)?"  ◆  ":"  ◇  ")+regions[i],link))tab=i;
                }
                int row=0;
                foreach(var site in data.sites){
                    if(site.id[0]!=keys[tab])continue;
                    var r=new Rect(start+302,133+row*44,523,38);
                    if(site.id==Destination)Back(r,1);
                    if(GUI.Button(r,$"   {site.title}      ·      {Vector3.Distance(At,site.p):0} m",link)){
                        SetCourse(site.id);chart=false;Cursor.visible=false;Cursor.lockState=CursorLockMode.Locked;
                    }
                    row++;
                }
                GUI.Label(new Rect(0,458,w,40),Chapter[tab]+"    /    "+Stage(tab)+" of "+Rounds[tab].Length+" stops",centered);
                GUI.Label(new Rect(0,616,w,25),"Alpine relief derived from swissALTI3D   ·   Source swisstopo    /    Sierra survey   ·   USGS 3DEP",small);
                GUI.Label(new Rect(0,505,w,82),"WASD  walk or steer      Shift  run or full sail      Ctrl  slow      Mouse  look      F  call, board or land\nSpace  jump, glide or climb      Q  descend or turn the dial      E  use      C  deck      T  follow bearing\nH  hide instruments      R  recover footing or level helm      Esc  release pointer",small);
                if(GUI.Button(new Rect(c-112,612,224,33),"Fly the approach again",centered)){
                    chart=false;Cursor.visible=false;Cursor.lockState=CursorLockMode.Locked;Arrival();
                }
            }else{
                float offset=Mathf.DeltaAngle(yaw,Mathf.Atan2(Target.x-At.x,Target.z-At.z)*Mathf.Rad2Deg);
                string side=offset< -8?"‹  ":offset>8?"  ›":"◆";
                string title=Destination;
                foreach(var p in data.sites)if(p.id==Destination){title=p.title;break;}
                Back(new Rect(c-180,14,360,33),.57f);
                GUI.Label(new Rect(c-180,14,360,33),$"{(offset<0?side:"")}{title}  ·  {Vector3.Distance(At,Target):0} m{(offset>=0?side:"")}    /    Tab",small);
                if(Time.unscaledTime<until){
                    Back(new Rect(c-422,h-152,844,48));
                    GUI.Label(new Rect(c-408,h-152,816,48),toast,centered);
                }
                if(!flying && nearby>=0){
                    var i=nearby;
                    string info=Lit(i)?"E     Read the reply":!Allowed(i)?"E     Examine the lock":Rounds[i][Stage(i)].clue;
                    Back(new Rect(c-380,h-96,760,78));
                    GUI.Label(new Rect(c-368,h-95,736,36),info,centered);
                    if(!Lit(i)&&Allowed(i)){
                        var q=Rounds[i][Stage(i)];
                        GUI.Label(new Rect(c-358,h-59,716,32),$"Q   Rotate       ·       E   {(choice==0?q.first:q.second)}",small);
                    }
                }
                else if(!flying && AtLift)GUI.Label(new Rect(c-213,h-79,426,52),"E    Call or ride the incline lift",centered);
                else if(flying){
                    Back(new Rect(c-287,h-60,574,33),.64f);
                    GUI.Label(new Rect(c-287,h-60,574,33),$"{Mathf.Abs(cruise):0} m/s     ·     {ship.position.y:0} m     ·     {(autopilot?"Steer to take the helm":"T  follow bearing")}     ·     C  deck     F  land",small);
                }else{
                    int close=-1;float dist=106;
                    for(int i=0;i<8;i++){
                        float d=Vector3.Distance(At,controls[i]);if(d<dist){close=i;dist=d;}
                    }
                    if(close>=0){
                        var v=eye.WorldToScreenPoint(controls[close]+Vector3.up*2.36f);
                        if(v.z>0)GUI.Label(new Rect(v.x/s-74,h-v.y/s-18,148,36),"◆   "+Mathf.RoundToInt(dist)+" m",small);
                    }
                }
            }
            GUI.matrix=old;
        }
    }
}
