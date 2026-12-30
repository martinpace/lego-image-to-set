// Rasterize projected triangles, retaining in-frame coverage before occlusion.
using System;
using System.IO;

public static class PhotoDepth {
    public static void Run(string input, string output) {
        using var f=new BinaryReader(File.OpenRead(input));
        int w=f.ReadInt32(),h=f.ReadInt32(),n=w*h;
        var rgb=new byte[n*3];
        var ids=new int[n];
        var part=new int[n];
        var depth=new float[n];
        var cover=new int[n];
        while(f.BaseStream.Position<f.BaseStream.Length){
            int instance=f.ReadInt32(),tag=instance&31,color=f.ReadInt32();
            float x=f.ReadSingle(),y=f.ReadSingle(),z=f.ReadSingle();
            float a=f.ReadSingle()-x,b=f.ReadSingle()-y,c=f.ReadSingle()-z;
            float d=f.ReadSingle()-x,e=f.ReadSingle()-y,g=f.ReadSingle()-z;
            float det=a*e-b*d;
            if(Math.Abs(det)<1e-6f)continue;
            int x0=Math.Max(0,(int)Math.Ceiling(x+Math.Min(0,Math.Min(a,d))));
            int x1=Math.Min(w-1,(int)(x+Math.Max(0,Math.Max(a,d))));
            int y0=Math.Max(0,(int)Math.Ceiling(y+Math.Min(0,Math.Min(b,e))));
            int y1=Math.Min(h-1,(int)(y+Math.Max(0,Math.Max(b,e))));
            for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
                float u=((i-x)*e-(j-y)*d)/det,v=((j-y)*a-(i-x)*b)/det;
                if(u<0||v<0||u+v>1)continue;
                int k=j*w+i;
                cover[k]|=1<<tag;
                float p=z+u*c+v*g;
                if(p<=depth[k])continue;
                depth[k]=p; ids[k]=tag; part[k]=instance;
                for(int l=0;l<3;l++)rgb[3*k+l]=(byte)(color>>(8*l));
            }
        }
        using var file=File.Create(output);
        file.Write(rgb);
        file.Write(System.Runtime.InteropServices.MemoryMarshal.AsBytes(ids.AsSpan()));
        file.Write(System.Runtime.InteropServices.MemoryMarshal.AsBytes(cover.AsSpan()));
        file.Write(System.Runtime.InteropServices.MemoryMarshal.AsBytes(part.AsSpan()));
    }
}
