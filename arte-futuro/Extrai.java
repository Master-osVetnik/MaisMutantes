import java.lang.reflect.*; import java.util.*; import java.io.*;
import net.minecraft.client.model.geom.*; import net.minecraft.client.model.geom.builders.*;
public class Extrai {
  static Field f(Class<?> c, Class<?> t, int n){ int i=0; for(Field x:c.getDeclaredFields()) if(x.getType()==t && !Modifier.isStatic(x.getModifiers()) && i++==n){ x.setAccessible(true); return x;} throw new RuntimeException(c+" "+t); }
  static Object g(Object o,String n)throws Exception{ Field x=o.getClass().getDeclaredField(n); x.setAccessible(true); return x.get(o); }
  static void parte(ModelPart p,StringBuilder s)throws Exception{
    s.append("{\"p\":["+p.x+","+p.y+","+p.z+"],\"r\":["+Math.toDegrees(p.xRot)+","+Math.toDegrees(p.yRot)+","+Math.toDegrees(p.zRot)+"],\"q\":[");
    boolean v=true; for(Object c:(List<?>)g(p,"cubes")) for(Object q:(Object[])g(c,"polygons")){ if(q==null)continue; s.append(v?"[":",["); v=false; boolean w=true;
      for(Object x:(Object[])g(q,"vertices")){ Object o=g(x,"pos"); s.append(w?"[":",["); w=false; s.append(o.getClass().getMethod("x").invoke(o)+","+o.getClass().getMethod("y").invoke(o)+","+o.getClass().getMethod("z").invoke(o)+","+g(x,"u")+","+g(x,"v")+"]"); } s.append("]"); }
    s.append("],\"f\":{"); v=true; for(Map.Entry<?,?> e:((Map<?,?>)g(p,"children")).entrySet()){ s.append((v?"":",")+"\""+e.getKey()+"\":"); v=false; parte((ModelPart)e.getValue(),s);} s.append("}}"); }
  public static void main(String[] a)throws Exception{
    net.minecraft.SharedConstants.tryDetectVersion(); try{net.minecraft.server.Bootstrap.bootStrap();}catch(Throwable t){}
    Map<ModelLayerLocation,LayerDefinition> m=LayerDefinitions.createRoots(); StringBuilder s=new StringBuilder("{"); boolean v=true;
    for(var e:m.entrySet()){ String n=e.getKey().getModel().getPath()+"#"+e.getKey().getLayer(); if(n.contains("boat")||n.contains("sign")||n.contains("skull"))continue; s.append((v?"":",")+"\n\""+n+"\":"); v=false; parte(e.getValue().bakeRoot(),s);} 
    try(var w=new FileWriter(a[0])){w.write(s.append("}").toString());} System.out.println(m.size()); System.exit(0); } }
