from pathlib import Path
import json,sys
root=Path(sys.argv[1]); pkg=json.loads((root/"capacitor.config.json").read_text())["appId"]
java=root/"android/app/src/main/java"/Path(*pkg.split(".")); java.mkdir(parents=True,exist_ok=True)
plugin="""package __PKG__;
import android.content.Context; import android.hardware.*; import android.hardware.GeomagneticField; import android.view.*; import com.getcapacitor.*; import com.getcapacitor.annotation.CapacitorPlugin;
@CapacitorPlugin(name="QiblaSensor")
public class QiblaSensorPlugin extends Plugin implements SensorEventListener {
 private SensorManager sm; private Sensor sensor; private double lat,lon,alt; private boolean located=false; private long last=0;
 @Override public void load(){sm=(SensorManager)getContext().getSystemService(Context.SENSOR_SERVICE);sensor=sm==null?null:sm.getDefaultSensor(Sensor.TYPE_ROTATION_VECTOR);}
 @PluginMethod public void start(PluginCall c){if(sensor==null||sm==null){c.reject("Rotation-vector sensor unavailable");return;} if(c.getData().has("latitude")&&c.getData().has("longitude")){lat=c.getDouble("latitude");lon=c.getDouble("longitude");alt=c.getDouble("altitude",0.0);located=true;} sm.unregisterListener(this);if(!sm.registerListener(this,sensor,SensorManager.SENSOR_DELAY_GAME)){c.reject("Unable to start compass");return;}c.resolve();}
 @PluginMethod public void stop(PluginCall c){if(sm!=null)sm.unregisterListener(this);c.resolve();}
 @Override public void onSensorChanged(SensorEvent e){if(e.sensor.getType()!=Sensor.TYPE_ROTATION_VECTOR)return;long now=System.currentTimeMillis();if(now-last<45)return;last=now;float[] r=new float[9],a=new float[9],o=new float[3];SensorManager.getRotationMatrixFromVector(r,e.values);int x=SensorManager.AXIS_X,y=SensorManager.AXIS_Y;WindowManager w=(WindowManager)getContext().getSystemService(Context.WINDOW_SERVICE);Display d=w==null?null:w.getDefaultDisplay();int rot=d==null?Surface.ROTATION_0:d.getRotation();if(rot==Surface.ROTATION_90){x=SensorManager.AXIS_Y;y=SensorManager.AXIS_MINUS_X;}else if(rot==Surface.ROTATION_180){x=SensorManager.AXIS_MINUS_X;y=SensorManager.AXIS_MINUS_Y;}else if(rot==Surface.ROTATION_270){x=SensorManager.AXIS_MINUS_Y;y=SensorManager.AXIS_X;}SensorManager.remapCoordinateSystem(r,x,y,a);SensorManager.getOrientation(a,o);double magnetic=(Math.toDegrees(o[0])+360)%360,dec=0;if(located)dec=new GeomagneticField((float)lat,(float)lon,(float)alt,now).getDeclination();JSObject v=new JSObject();v.put("heading",(magnetic+dec+360)%360);v.put("accuracy",e.accuracy);v.put("declination",dec);notifyListeners("heading",v);}
 @Override public void onAccuracyChanged(Sensor s,int accuracy){JSObject v=new JSObject();v.put("accuracy",accuracy);notifyListeners("accuracy",v);}
}""".replace("__PKG__",pkg)
(java/"QiblaSensorPlugin.java").write_text(plugin)
main=java/"MainActivity.java"; s=main.read_text(); anchor="registerPlugin(AdhanPlugin.class);"
if s.count(anchor)!=1: raise SystemExit("Adhan plugin registration anchor missing")
main.write_text(s.replace(anchor,anchor+"\n    registerPlugin(QiblaSensorPlugin.class);",1))
p=root/"www/enhance.js"; s=p.read_text(); start=s.index("window.qcomp=function(){"); end=s.index("/* ---------- السبحة ---------- */",start)
new="""window.qcomp=async function(){
 const status=document.getElementById("cm");if(!status)return;
 const plugin=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.QiblaSensor;
 if(!plugin){status.textContent="حساس البوصلة الأصلي غير متاح في هذا الإصدار.";return}
 try{
  if(window._qiblaHandle){await plugin.stop().catch(()=>{});window._qiblaHandle.remove()}
  window._qiblaHandle=await plugin.addListener("heading",ev=>{
   const hh=Number(ev.heading);if(!Number.isFinite(hh))return;
   const d=document.getElementById("qd");if(!d)return;d.setAttribute("transform","rotate("+(-hh)+")");
   const diff=Math.abs(((qdeg-hh+540)%360)-180),names={3:"ممتاز",2:"جيد",1:"ضعيف",0:"غير محدد"};
   status.textContent="اتجاه الشمال الحقيقي: "+Math.round(hh)+"° · دقة الحساس: "+(names[ev.accuracy]||"غير محدد")+(diff<4?" · ✓ أنت باتجاه القبلة":" · أدر الهاتف حتى يتجه السهم نحو الأعلى");
   const ring=document.getElementById("qr");if(ring)ring.setAttribute("stroke",diff<4?"#16a34a":"#B8923A");
  });
  await plugin.start({latitude:Number(loc.la),longitude:Number(loc.lo),altitude:0});
  status.textContent="تم تشغيل البوصلة. أبعد الهاتف عن المعادن والمغناطيس وحرّكه بشكل رقم 8 عند عدم استقرار القراءة.";
 }catch(e){status.textContent="تعذر تشغيل حساس البوصلة: "+(e&&e.message?e.message:"تحقق من الحساسات");}
};
"""
p.write_text(s[:start]+new+s[end:])
print("Native compass integrated")
