using UnityEngine;
using UnityEngine.InputSystem;

namespace Skykeeper
{
    [RequireComponent(typeof(Camera))]
    public sealed class SurveyCamera : MonoBehaviour
    {
        public FootSurvey walk;
        public Transform[] views;
        public float[] fieldsOfView;
        [System.Serializable] public class Trail
        {
            public string id;
            public Vector3[] points;
        }
        public Trail[] trails;
        int selected=-1;
        float travelled;
        float[] cumulative;
        int current;

        public void Follow(int index)
        {
            if(walk) walk.Leave();
            selected=(index+trails.Length)%trails.Length;
            var pts=trails[selected].points;
            cumulative=new float[pts.Length];
            for (int j=1;j<pts.Length;j++) cumulative[j]=cumulative[j-1]+Vector3.Distance(pts[j],pts[j-1]);
            GetComponent<Camera>().fieldOfView=58;
            travelled=0;
            Along(0,true);
            Debug.Log("RF-03 trail "+trails[selected].id);
        }

        Vector3 At(float d)
        {
            var pts=trails[selected].points;
            int i=System.Array.BinarySearch(cumulative,d);
            if(i<0)i=~i;
            i=Mathf.Clamp(i,1,pts.Length-1);
            var p=Vector3.Lerp(pts[i-1],pts[i],Mathf.InverseLerp(cumulative[i-1],cumulative[i],d));
            p.y=Terrain.activeTerrain.SampleHeight(p)+1.65f;
            return p;
        }

        public void Along(float metres,bool snap=false)
        {
            travelled=Mathf.Clamp(travelled+metres,0,cumulative[cumulative.Length-1]);
            transform.position=At(travelled);
            var forward=At(travelled+16)-At(travelled-4);
            if (forward.sqrMagnitude<.01f) return;
            var target=Quaternion.LookRotation(forward);
            transform.rotation=snap?target:Quaternion.Slerp(transform.rotation,target,1-Mathf.Exp(-4*Time.unscaledDeltaTime));
        }

        int mode;
        public GameObject plots, trees;
        public FieldDetail field;
        bool grid;
        GUIStyle readout;

        public static string Sector(Vector3 point)
        {
            int column=Mathf.FloorToInt((point.x+4096)/512);
            int row=Mathf.FloorToInt((point.z+2304)/512);
            if(column<0 || column>=16 || row<0 || row>=9) return "Outside";
            return "Tile "+(char)('A'+column)+(9-row);
        }

        public void Grid(bool visible)
        {
            grid=visible;
            Shader.SetGlobalFloat("_SurveyGrid",visible?1:0);
        }

        public Renderer spray;
        bool exposed;
        public void ExposeBed(bool show)
        {
            if(!walk || !walk.water)return;
            exposed=show;
            walk.water.GetComponent<MeshRenderer>().enabled=!show;
            if(spray) spray.enabled=!show;
            Shader.SetGlobalFloat("_ExposeBed",show?1:0);
        }

        void OnDisable()
        {
            ExposeBed(false);
            Shader.SetGlobalFloat("_ExposeBed",0);
            Grid(false);
            Shader.SetGlobalFloat("_SurveyMode",0);
        }

        void OnGUI()
        {
            if(!grid || !walk || !walk.land || Event.current.type!=EventType.Repaint)return;
            var cam=GetComponent<Camera>();
            var cursor=Mouse.current!=null ? Mouse.current.position.ReadValue() :
                new Vector2(Screen.width*.5f,Screen.height*.5f);
            if(!walk.land.Raycast(cam.ScreenPointToRay(cursor),out var hit,21000))return;
            var p=hit.point;
            float grade=Vector3.Angle(Vector3.up,hit.normal);
            if(readout==null)
            {
                readout=new GUIStyle(GUI.skin.box) {alignment=TextAnchor.MiddleLeft,fontSize=14};
                readout.normal.textColor=Color.white;
                readout.padding=new RectOffset(12,12,6,6);
            }
            string water="";
            var ray=new Ray(new Vector3(p.x,1800,p.z),Vector3.down);
            if(walk.water && walk.water.Raycast(ray,out var surface,2000) && surface.point.y>p.y)
                water=$"    Depth {surface.point.y-p.y:F2} m";
            GUI.Box(new Rect(16,Screen.height-58,Mathf.Min(615,Screen.width-32),40),
                $"{Sector(p)}     X {p.x:F1}    Z {p.z:F1}    Elev. {p.y:F1} m    {grade:F1}°{water}",readout);
        }
        public void SetMode(int value)
        {
            mode = value;
            if (plots) plots.SetActive(mode == 2);
            if (trees) trees.SetActive(mode == 0);
            Shader.SetGlobalFloat("_SurveyMode", mode);
        }

        public void Jump(int index)
        {
            if(walk) walk.Leave();
            selected=-1;
            current = (index + views.Length) % views.Length;
            var view = views[current];
            transform.SetPositionAndRotation(view.position, view.rotation);
            GetComponent<Camera>().fieldOfView = fieldsOfView[current];
            Debug.Log("RF-03 • " + view.name);
        }

        void Update()
        {
            var k = Keyboard.current;
            if (k == null) return;
            if (k.homeKey.wasPressedThisFrame || k.digit0Key.wasPressedThisFrame) Jump(0);
            if (k.digit1Key.wasPressedThisFrame) Jump(15);
            if (k.digit2Key.wasPressedThisFrame) Jump(16);
            if (k.digit3Key.wasPressedThisFrame) Jump(17);
            if (k.digit4Key.wasPressedThisFrame) Jump(18);
            if (k.digit5Key.wasPressedThisFrame) Jump(19);
            if (k.digit6Key.wasPressedThisFrame) Jump(20);
            if (k.digit7Key.wasPressedThisFrame) Jump(21);
            if (k.digit8Key.wasPressedThisFrame) Jump(22);
            if (k.digit9Key.wasPressedThisFrame) Jump(23);
            if (k.mKey.wasPressedThisFrame) Jump(25);
            if (k.hKey.wasPressedThisFrame) Jump(26);
            if (k.rKey.wasPressedThisFrame) Jump(current==27?28:current==28?29:current==29?30:27);
            if (k.lKey.wasPressedThisFrame && views.Length>=41) Jump(current>=31 && current<40?current+1:31);
            if (k.vKey.wasPressedThisFrame && views.Length>=58) Jump(current>=52 && current<57?current+1:52);
            if (k.nKey.wasPressedThisFrame && views.Length>=52) Jump(current>=41 && current<44?current+1:41);
            if (k.tKey.wasPressedThisFrame && views.Length>=52) Jump(current>=45 && current<51?current+1:45);
            if (k.iKey.wasPressedThisFrame && views.Length>=69) Jump(current>=63 && current<68?current+1:63);
            if (k.jKey.wasPressedThisFrame && views.Length>=63) Jump(current>=58 && current<62?current+1:58);
            if (k.uKey.wasPressedThisFrame) ExposeBed(!exposed);
            if (k.gKey.wasPressedThisFrame) Jump(24);
            if (k.yKey.wasPressedThisFrame) Grid(!grid);
            if (k.tabKey.wasPressedThisFrame) SetMode((mode+1)%3);
            if (k.rightArrowKey.wasPressedThisFrame) Jump(current + 1);
            if (k.leftArrowKey.wasPressedThisFrame) Jump(current - 1);
            if (trails!=null && trails.Length>0)
            {
                if(k.oKey.wasPressedThisFrame)
                {
                    int lake=System.Array.FindIndex(trails,t=>t.id=="Lake circuit");
                    if(lake>=0) Follow(lake);
                }
                if (k.pKey.wasPressedThisFrame) { if(selected<0) Follow(0); else selected=-1; }
                if (k.rightBracketKey.wasPressedThisFrame) Follow(selected+1);
                if (k.leftBracketKey.wasPressedThisFrame) Follow(selected<0 ? -1 : selected-1);
            }
            if(walk && k.bKey.wasPressedThisFrame && !walk.Active) walk.ToggleVolumes();
            if(walk && k.fKey.wasPressedThisFrame)
            {
                if(walk.Active) walk.Leave();
                else
                {
                    selected=-1;
                    if(!walk.Enter(transform.position))
                    {
                        Jump(21);
                        walk.Enter(transform.position);
                    }
                    GetComponent<Camera>().fieldOfView=62;
                    var e=transform.eulerAngles;
                    transform.rotation=Quaternion.Euler(Mathf.Clamp(Mathf.DeltaAngle(0,e.x),-18,18),e.y,0);
                }
            }
            var mouse = Mouse.current;
            if (mouse != null && mouse.rightButton.isPressed)
            {
                Vector2 delta = mouse.delta.ReadValue() * .13f;
                Vector3 e = transform.eulerAngles;
                transform.rotation = Quaternion.Euler(Mathf.Clamp(Mathf.DeltaAngle(0, e.x) - delta.y, -89, 89), e.y + delta.x, 0);
            }
            int Axis(Key positive, Key negative) => (k[positive].isPressed ? 1 : 0) - (k[negative].isPressed ? 1 : 0);
            if(walk && walk.Active)
            {
                var input=new Vector3(Axis(Key.D,Key.A),0,Axis(Key.W,Key.S));
                var direction=Quaternion.Euler(0,transform.eulerAngles.y,0)*input.normalized;
                walk.Move(direction*((k.shiftKey.isPressed?3f:1.5f)*Mathf.Min(Time.unscaledDeltaTime,.12f)));
                return;
            }
            if (selected>=0)
            {
                int move=Axis(Key.W,Key.S);
                if (move!=0) Along(move*(k.shiftKey.isPressed?8:1.5f)*Time.unscaledDeltaTime);
                return;
            }
            var movement = transform.forward * Axis(Key.W, Key.S) + transform.right * Axis(Key.D, Key.A)
                + Vector3.up * Axis(Key.E, Key.Q);
            float speed = k.shiftKey.isPressed ? 420 : k.ctrlKey.isPressed ? 3.6f : 48;
            transform.position += movement.normalized * (speed * Time.unscaledDeltaTime);
        }
    }
}
