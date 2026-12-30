// Small local renderer for LeoCAD triangle exports. All world units are LDU.
using System;
using System.IO;
using System.Collections.Generic;
using System.Threading.Tasks;
using System.Globalization;
using V=System.Numerics.Vector3;
using static System.Numerics.Vector3;
using static System.MathF;

public class StudioView {
    struct Tri { public V A,B,C,Mid; public int M; }
    struct Node { public V Lo,Hi; public int First,End,R; }
    Tri[] tris;
    Node[] nodes;
    int used;
    V[] paint={new V(.125f,.17f,.195f),new V(.5f,.57f,.59f),new V(.23f,.68f,.85f),
        new V(.15f,.25f,.33f),new V(.022f,.031f,.04f),new V(.024f,.085f,.17f),new V(.43f,.49f,.5f),new V(.84f,.83f,.78f),new V(.71f,.48f,.235f),new V(.375f,.273f,.15f),new V(.255f,.095f,.043f),new V(.067f,.093f,.105f)};
    [ThreadStatic] static uint seed;
    static float Rand(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return (seed>>8)/16777216f;}
    static V Ball(){float z=2*Rand()-1,a=6.283185f*Rand(),r=Sqrt(1-z*z);return new V(Cos(a)*r,Sin(a)*r,z);}
    static int Id(string s)=>int.Parse(s.AsSpan(0,s.IndexOf('/')));
    void Load(string path){
        var names=new[]{"Dark_Bluish_Grey","Light_Bluish_Grey","Trans_Light_Blue","Sand_Blue","Black","Dark_Blue","Flat_Silver","White","Tan","Dark_Tan","Reddish_Brown","Trans_Brown"};
        var pts=new List<V>{Zero};
        var faces=new List<Tri>();
        int m=-1,first=0;
        V lo=new V(1e8f),hi=-lo;
        void Finish(){
            // Small visual joint between nominally flush parts, without moving centers.
            var mid=(hi+lo)/2;
            var scale=One-new V(.36f)/V.Max(hi-lo,new V(8));
            for(int j=first;j<faces.Count;j++){
                var t=faces[j];
                t.A=mid+(t.A-mid)*scale;t.B=mid+(t.B-mid)*scale;t.C=mid+(t.C-mid)*scale;
                t.Mid=(t.A+t.B+t.C)/3;faces[j]=t;
            }
            first=faces.Count;lo=new V(1e8f);hi=-lo;
        }
        foreach(var s in File.ReadLines(path)){
            if(s.Length<2)continue;
            if(s[0]=='v'&&s[1]==' '){
                var a=s.Split(' ');
                pts.Add(new V(float.Parse(a[1],CultureInfo.InvariantCulture),float.Parse(a[2],CultureInfo.InvariantCulture),float.Parse(a[3],CultureInfo.InvariantCulture)));
            } else if(s[0]=='g')Finish();
            else if(s[0]=='u'){
                m=Array.IndexOf(names,s.Substring(7));if(m<0)throw new Exception(s);
            } else if(s[0]=='f'){
                var a=s.Split(' ');
                var t=new Tri{A=pts[Id(a[1])],B=pts[Id(a[2])],C=pts[Id(a[3])],M=m};
                lo=V.Min(lo,V.Min(t.A,V.Min(t.B,t.C)));hi=V.Max(hi,V.Max(t.A,V.Max(t.B,t.C)));
                faces.Add(t);
            }
        }
        Finish();tris=faces.ToArray();nodes=new Node[tris.Length*2];Build(0,tris.Length);
    }
    int Build(int a,int b){
        int id=used++;
        V lo=new V(1e8f),hi=-lo;
        for(int i=a;i<b;i++){
            ref var t=ref tris[i];lo=V.Min(lo,V.Min(t.A,V.Min(t.B,t.C)));hi=V.Max(hi,V.Max(t.A,V.Max(t.B,t.C)));
        }
        var d=hi-lo;
        nodes[id]=new Node{Lo=lo-new V(.002f),Hi=hi+new V(.002f),First=a,End=b};
        if(b-a>7){
            int axis=d.X>d.Y?(d.X>d.Z?0:2):(d.Y>d.Z?1:2);
            float pivot=(hi[axis]+lo[axis])/2;
            int k=a;
            for(int i=a;i<b;i++)if(tris[i].Mid[axis]<pivot){(tris[k],tris[i])=(tris[i],tris[k]);k++;}
            if(k==a||k==b)k=(a+b)/2;
            Build(a,k);nodes[id].R=Build(k,b);
        }
        return id;
    }
    int Hit(V o,V d,ref float max,bool any=false){
        V inv=One/d;
        Span<int> stack=stackalloc int[96];int count=1,hit=-1;stack[0]=0;
        while(count>0){
            int index=stack[--count];
            ref var n=ref nodes[index];
            V a=(n.Lo-o)*inv,b=(n.Hi-o)*inv,l=V.Min(a,b),h=V.Max(a,b);
            if(MathF.Max(0,MathF.Max(l.X,MathF.Max(l.Y,l.Z)))>MathF.Min(max,MathF.Min(h.X,MathF.Min(h.Y,h.Z))))continue;
            if(n.R!=0){
                if(Dot(nodes[n.R].Lo-nodes[index+1].Lo,d)>0){stack[count++]=n.R;stack[count++]=index+1;}
                else{stack[count++]=index+1;stack[count++]=n.R;}continue;
            }
            for(int j=n.First;j<n.End;j++){
                ref var t=ref tris[j];
                var e=t.B-t.A;var f=t.C-t.A;var p=Cross(d,f);float den=Dot(e,p);
                if(Abs(den)<.00001f)continue;
                var s=o-t.A;float u=Dot(s,p)/den;if(u<0||u>1)continue;
                var q=Cross(s,e);float v=Dot(d,q)/den;if(v<0||v+u>1)continue;
                float dist=Dot(f,q)/den;
                if(dist>.012f&&dist<max){hit=j;max=dist;if(any)return hit;}
            }
        }
        return hit;
    }
    V Shade(V eye,V ray,int depth=0){
        float dist=9999;
        int id=Hit(eye,ray,ref dist);
        V up=UnitZ,baseColor;
        int m=-1;
        if(id<0){
            if(ray.Z>=0)return new V(.76f,.86f,.96f);
            dist=-eye.Z/ray.Z;baseColor=new V(.59f,.554f,.49f);
        }else{
            ref var t=ref tris[id];
            up=Normalize(Cross(t.B-t.A,t.C-t.A));if(Dot(up,ray)>0)up=-up;
            m=t.M;baseColor=paint[m];
        }
        V point=eye+ray*dist+up*.025f;
        V key=Normalize(new V(1.15f,.46f,1.15f)+.23f*Ball());
        float length=2500;
        float lit=MathF.Max(0,Dot(up,key));
        if(lit>0&&Hit(point,key,ref length,true)>=0)lit=0;
        float radius=86;
        if(Hit(point,Normalize(up+Ball()),ref radius)<0)radius=86;
        float ao=.18f+.82f*Sqrt(radius/86);
        var fill=new V(.74f,.91f,1.07f)*(.32f+.22f*up.Z+.03f*up.Y)*ao;
        V rgb=baseColor*(fill+new V(.84f,.78f,.70f)*lit);
        if(m>=0){
            var refl=Reflect(ray,up);
            float shine=.03f+.3f*Pow(1-Abs(Dot(ray,up)),4);
            rgb+=new V(.83f,.95f,1.05f)*ao*shine*(.3f+1.7f*Pow(Abs(refl.X),10)+.7f*Pow(Abs(refl.Z),6));
            rgb+=new V(lit*Pow(MathF.Max(0,Dot(refl,key)),42)*(m==6?1.8f:.68f));
            if(m==2 && depth<2)rgb=Lerp(rgb,Shade(eye+ray*(dist+.04f),ray,depth+1)*new V(.6f,.92f,1),.65f);
        }
        return rgb;
    }
    public static void Draw(string path,string output,int width,int samples){
        Draw(path,output,width,samples,false);
    }
    public static void Draw(string path,string output,int width,int samples,bool refinery){Draw(path,output,width,samples,refinery,false);}
    public static void Draw(string path,string output,int width,int samples,bool refinery,bool house){
        var scene=new StudioView();scene.Load(path);
        int height=width*3/4;
        V dir=Normalize(house?new V(-.29f,1,.28f):refinery?new V(-.83f,1,.47f):new V(-.405f,1,.386f)),right=Normalize(Cross(-dir,UnitZ)),vertical=Cross(dir,right);
        float distance=house?3400:refinery?2450:2030,frame=house?1390:refinery?1240:1135;
        V eye=(house?new V(0,60,207):refinery?new V(0,0,124):new V(-400,415,92))+dir*distance;
        byte[] pixels=new byte[width*height*3];
        Parallel.For(0,height,y=>{
            seed=(uint)(153721+y*3307);
            for(int x=0;x<width;x++){
                V rgb=Zero;
                for(int i=0;i<samples;i++){
                    V ray=Normalize(-dir*distance+((x+Rand()-width*.5f)*right+(height*.5f-y-Rand())*vertical)*(frame/width));
                    rgb+=scene.Shade(eye,ray);
                }
                for(int j=0;j<3;j++)pixels[(y*width+x)*3+j]=(byte)(255*Pow(Clamp01(rgb[j]/samples),.45455f));
            }
        });
        File.WriteAllBytes(output,pixels);
    }
    static float Clamp01(float x)=>MathF.Min(1,MathF.Max(0,x));
}
