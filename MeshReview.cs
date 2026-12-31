using System;
using System.IO;
using System.Linq;
using System.Numerics;
using System.Collections.Generic;
using System.Globalization;
using V=System.Numerics.Vector3;

// Strict transversal surface crossings. No display seam or scaling.
public static class MeshReview {
    const float eps=0.05f;
    struct Box {
        public V lo,hi;
        public Box(V a,V b) {lo=V.Min(a,b);hi=V.Max(a,b);}
        public void Add(Box b){lo=V.Min(lo,b.lo);hi=V.Max(hi,b.hi);}
        public bool Meets(Box b,float margin=0) {
            V d=V.Min(hi,b.hi)-V.Max(lo,b.lo);
            return d.X>=margin && d.Y>=margin && d.Z>=margin;
        }
    }
    struct Tri {
        public V a,b,c,n;
        public Box box;
        public Tri(V x,V y,V z){
            a=x;b=y;c=z;n=V.Normalize(V.Cross(y-x,z-x));
            box=new Box(x,y);box.Add(new Box(z,z));
        }
        float Dist(V p){return V.Dot(n,p-a);}
        bool Spans(Tri t){
            float i=Dist(t.a),j=Dist(t.b),k=Dist(t.c);
            return Math.Min(i,Math.Min(j,k)) < -eps && Math.Max(i,Math.Max(j,k)) > eps;
        }
        bool Inside(V x,V y,V p){
            return V.Dot(n,V.Cross(y-x,p-x))>eps*(y-x).Length();
        }
        bool Pierce(V x,V y,Action<V> record){
            float u=Dist(x),v=Dist(y);
            if(!((u>eps && v< -eps)||(v>eps && u< -eps)))return false;
            V p=x+(y-x)*(u/(u-v));
            if(!(Inside(a,b,p)&&Inside(b,c,p)&&Inside(c,a,p)))return false;
            record?.Invoke(p);
            return true;
        }
        bool Edges(Tri t,Action<V> record){return Pierce(t.a,t.b,record)||Pierce(t.b,t.c,record)||Pierce(t.c,t.a,record);}
        public bool Cross(Tri t,Action<V> record=null){
            return box.Meets(t.box)&&Spans(t)&&t.Spans(this)&&(Edges(t,record)||t.Edges(this,record));
        }
    }
    class Node {
        public Box box;
        Node left,right;
        Tri[] leaf;
        public Node(Tri[] faces){
            box=faces[0].box;
            foreach(var t in faces)box.Add(t.box);
            if(faces.Length<=8){leaf=faces;return;}
            V d=box.hi-box.lo;
            V axis=d.X>=d.Y && d.X>=d.Z?V.UnitX:d.Y>=d.Z?V.UnitY:V.UnitZ;
            Array.Sort(faces,(x,y)=>V.Dot(x.box.lo+x.box.hi,axis).CompareTo(V.Dot(y.box.lo+y.box.hi,axis)));
            int m=faces.Length/2;
            left=new Node(faces[..m]);right=new Node(faces[m..]);
        }
        public bool RotatedCross(Node other,V center,Quaternion rotation){
            if(left!=null)return left.RotatedCross(other,center,rotation)||right.RotatedCross(other,center,rotation);
            V Turn(V v)=>center+V.Transform(v-center,rotation);
            var moved=new Node(Array.ConvertAll(leaf,t=>new Tri(Turn(t.a),Turn(t.b),Turn(t.c))));
            return moved.CrossAt(other,V.Zero);
        }
        public bool CrossAt(Node other,V delta){
            if(!new Box(box.lo+delta,box.hi+delta).Meets(other.box))return false;
            if(left!=null)return left.CrossAt(other,delta)||right.CrossAt(other,delta);
            if(other.left!=null)return other.left.CrossAt(this,-delta)||other.right.CrossAt(this,-delta);
            foreach(var t in leaf){
                var moved=new Tri(t.a+delta,t.b+delta,t.c+delta);
                foreach(var f in other.leaf)if(moved.Cross(f))return true;
            }
            return false;
        }
        public int Hits(Node other,Action<V> record=null){
            if(!box.Meets(other.box))return 0;
            if(left!=null)return left.Hits(other,record)+right.Hits(other,record);
            if(other.left!=null)return other.Hits(this,record);
            int count=0;
            foreach(var t in leaf)foreach(var f in other.leaf)if(t.Cross(f,record))count++;
            return count;
        }
    }
    public static void Run(string model,string path,string prefix){Run(model,path,prefix,null);}
    public static void Run(string model,string path,string prefix,string moves){
        var ids=File.ReadLines(model).Where(l=>l.StartsWith("1 ")).Select(l=>l.Split(' ').Last()).ToArray();
        var flat=new Tri(new V(0,0,0),new V(12,0,0),new V(0,12,0));
        if(!flat.Cross(new Tri(new V(3,2,-2),new V(3,2,2),new V(3,14,0))) ||
            flat.Cross(flat)||flat.Cross(new Tri(new V(3,2,0),new V(3,2,2),new V(3,14,2))))
            throw new Exception("crossing controls failed");
        var vertices=new List<V>{V.Zero};
        var pieces=new List<Node>();
        var faces=new List<Tri>();
        string material="";
        using var bounds=new StreamWriter(prefix+"-bounds.csv");
        using var shells=new StreamWriter(prefix+"-shells.csv");
        shells.WriteLine("group,x0,y0,z0,x1,y1,z1");
        bounds.WriteLine("group,material,triangles,x0,y0,z0,x1,y1,z1");
        void Finish(){
            if(faces.Count==0)return;
            Node n=new Node(faces.ToArray());pieces.Add(n);
            var l=n.box.lo;var h=n.box.hi;
            // Separate the hanging flange from the horizontal bracket plate.
            // Require every triangle to belong entirely to one of the two boxes.
            if(ids[pieces.Count-1]=="13564.dat"){
                // The raised tip clears the forehead tile. Retain each whole
                // triangle box for straight-line lateral insertion tests.
                foreach(var face in faces){
                    V p=face.box.lo,q=face.box.hi;
                    shells.WriteLine(FormattableString.Invariant($"{pieces.Count-1},{p.X},{p.Y},{p.Z},{q.X},{q.Y},{q.Z}"));
                }
            }
            if(ids[pieces.Count-1]=="99781.dat"){
                foreach(var group in faces.GroupBy(t=>t.box.lo.Y>=l.Y+20)){
                    Box b=group.First().box;
                    foreach(var f in group)b.Add(f.box);
                    V p=b.lo,q=b.hi;
                    shells.WriteLine(FormattableString.Invariant($"{pieces.Count-1},{p.X},{p.Y},{p.Z},{q.X},{q.Y},{q.Z}"));
                }
            }
            bounds.WriteLine(FormattableString.Invariant($"{pieces.Count-1},{material},{faces.Count},{l.X},{l.Y},{l.Z},{h.X},{h.Y},{h.Z}"));
            faces.Clear();
        }
        float F(string s)=>float.Parse(s,CultureInfo.InvariantCulture);
        V Point(string s)=>vertices[int.Parse(s.AsSpan(0,s.IndexOf('/')))];
        foreach(string row in File.ReadLines(path)){
            if(row.StartsWith("v ")){
                var a=row.Split(' ',StringSplitOptions.RemoveEmptyEntries);
                vertices.Add(new V(F(a[1]),F(a[2]),F(a[3])));
            }else if(row.StartsWith("g ")){
                Finish();
                if(int.Parse(row.Substring(7))!=pieces.Count)throw new Exception("group order");
            }else if(row.StartsWith("usemtl "))material=row.Substring(7);
            else if(row.StartsWith("f ")){
                var a=row.Split(' ',StringSplitOptions.RemoveEmptyEntries);
                if(a.Length!=4)throw new Exception("expected triangles");
                faces.Add(new Tri(Point(a[1]),Point(a[2]),Point(a[3])));
            }
        }
        Finish();
        if(pieces.Count!=ids.Length)throw new Exception("missing piece");
        if(moves!=null){
            using var turns=new StreamWriter(prefix+"-turns.csv");
            turns.WriteLine("rotor,angle,prior");
            for(int k=0;k<ids.Length;k++){
                bool axle=ids[k]=="3708.dat" || ids[k]=="50451.dat";
                if(!axle && ids[k]!="4489a.dat")continue;
                var b=pieces[k].box;
                var center=(b.lo+b.hi)/2;
                int end=k+(axle?9:1);
                for(int i=k;i<end;i++){
                    var zone=pieces[i].box;
                    V pad=axle?new V(0,10,10):new V(10,0,10);
                    zone.lo-=pad;zone.hi+=pad;
                    for(int j=0;j<ids.Length;j++){
                        if((j>=k&&j<end)||!zone.Meets(pieces[j].box,eps))continue;
                        for(int deg=15;deg<360;deg+=15){
                            var q=Quaternion.CreateFromAxisAngle(axle?V.UnitX:V.UnitY,deg*MathF.PI/180);
                            if(pieces[i].RotatedCross(pieces[j],center,q))turns.WriteLine($"{i},{deg},{j}");
                        }
                    }
                }
            }
            using var log=new StreamWriter(prefix+"-paths.csv");
            log.WriteLine("move,incoming,prior,offset");
            int number=0;
            foreach(string line in File.ReadLines(moves)){
                int[] m=line.Split(',').Select(s=>int.Parse(s)).ToArray();
                V dir=new V(m[2],m[3],m[4]);
                if(dir.Length()!=1||m[5]<1||m[1]<1)throw new Exception("bad path");
                for(int i=m[0];i<m[0]+m[1];i++){
                    var b=pieces[i].box;
                    var swept=b;
                    swept.Add(new Box(b.lo+dir*m[5],b.hi+dir*m[5]));
                    for(int j=0;j<m[0];j++){
                        var prior=pieces[j].box;
                        if(!swept.Meets(prior,eps))continue;
                        for(int d=1;d<=m[5];d++){
                            if(!new Box(b.lo+dir*d,b.hi+dir*d).Meets(prior,eps))continue;
                            if(pieces[i].CrossAt(pieces[j],dir*d)){
                                log.WriteLine($"{number},{i},{j},{d}");
                                break;
                            }
                        }
                    }
                }
                number++;
            }
            return;
        }
        using var report=new StreamWriter(prefix+"-pairs.csv");
        using var witnesses=new StreamWriter(prefix+"-points.csv");
        witnesses.WriteLine("group_a,group_b,x,y,z");
        report.WriteLine("group_a,group_b,crossings");
        for(int i=0;i<pieces.Count;i++)for(int j=0;j<i;j++){
            if(pieces[i].box.Meets(pieces[j].box,eps))
            {
                int hits=pieces[i].Hits(pieces[j],p=>witnesses.WriteLine(FormattableString.Invariant($"{i},{j},{p.X},{-p.Z},{p.Y}")));
                report.WriteLine($"{i},{j},{hits}");
            }
        }
    }
}
