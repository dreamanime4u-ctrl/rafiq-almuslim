from pathlib import Path
import re, sys
root = Path(sys.argv[1])

def replace_once(path, old, new):
    p = root / path
    s = p.read_text(encoding='utf-8')
    n = s.count(old)
    if n != 1:
        raise SystemExit(f'{path}: expected exactly one match, found {n}: {old[:100]!r}')
    p.write_text(s.replace(old, new, 1), encoding='utf-8')

# Hadith: stack both expanded sections vertically and give each the full width.
p = root / 'www/hadith-full.js'
s = p.read_text(encoding='utf-8')
old = '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">\n            <details style="flex:1;min-width:145px">'
new = '<div style="display:flex;flex-direction:column;gap:12px;margin-top:12px">\n            <details style="display:block;width:100%">'
if s.count(old) != 1: raise SystemExit('hadith details layout anchor not found exactly once')
s = s.replace(old, new, 1)
s = s.replace('<details style="flex:1;min-width:145px">', '<details style="display:block;width:100%">')
p.write_text(s, encoding='utf-8')

# Home navigation: keep one neutral label color and a restrained selected state.
replace_once('www/index.html',
    'nav button.on{color:var(--pri);font-weight:700}',
    'nav button.on{color:var(--pri);font-weight:700;background:rgba(11,107,80,.08)}')

# Adhan screen: remove the long instruction under the adhan controls entirely.
p = root / 'www/adhan.js'
s = p.read_text(encoding='utf-8')
pattern = r'\s*<div class="mut" style="margin-top:10px;line-height:1\.8">لإيقاف الأذان أثناء تشغيله اضغط زر خفض الصوت أو زيادته في جانب الهاتف، أو «إيقاف» في الإشعار\. إن لم يعمل في الخلفية، استثنِ التطبيق من توفير البطارية في إعدادات الهاتف\.</div>'
s, n = re.subn(pattern, '', s, count=1)
if n != 1:
    raise SystemExit(f'www/adhan.js: expected help sentence exactly once, found {n}')
p.write_text(s, encoding='utf-8')

# Quran: highlight the complete current ayah with a yellow background, not an underline.
p = root / 'www/mushaf.html'
s = p.read_text(encoding='utf-8')
old = '.v{border-radius:6px;cursor:pointer}.v.on{background:transparent;text-decoration:underline;text-decoration-color:var(--gold);text-decoration-thickness:3px;text-underline-offset:5px}'
new = '.v{border-radius:6px;cursor:pointer;transition:background-color .12s ease}.v.on{background:#F5DF91;color:#493A2D;box-shadow:0 0 0 2px rgba(245,223,145,.35);text-decoration:none}'
if s.count(old) != 1:
    raise SystemExit(f'www/mushaf.html: Quran active-ayah CSS anchor count {s.count(old)}')
s = s.replace(old, new, 1)
# Use a preloaded next ayah audio element so the next stream is ready before the current one ends.
old_start = '''async function start(i){if(!D[i])return;ai=i;on=true;if($("#pb"))$("#pb").textContent="Ⅱ";hl();try{const u=await getUrls();if(!on||ai!=i)return;aud.src=u[i];aud.play().catch(()=>{})}catch(e){aud.onerror()}}
function stopA(){on=false;aud.pause();if($("#pb"))$("#pb").textContent="▶";hl()}
const tog=()=>on?stopA():start(0);
function hl(){const v=document.querySelectorAll(".v");v.forEach((e,i)=>e.classList.toggle("on",on&&i==ai));if(on&&v[ai])v[ai].scrollIntoView({block:"center",behavior:"smooth"})}
aud.onended=async()=>{if(ai<D.length-1)start(ai+1);else if(pg<604){pg++;LS("last",pg);await show();start(0)}else stopA()};
aud.onerror=()=>{if(on){stopA();sheet("تعذّر تحميل الصوت (المعاينة قد تمنع الاتصال). يعمل عند فتح الملف في المتصفح أو في تطبيق Flutter.")}};'''
new_start = '''let nextAudio=null,pageUrls=[],playToken=0;
function prepareNext(index,token){
 if(!on||token!==playToken||index>=D.length||!pageUrls[index]){nextAudio=null;return}
 const a=new Audio();a.preload="auto";a.src=pageUrls[index];a.load();nextAudio={index,a,token};
}
async function start(i){
 if(!D[i])return;
 const token=++playToken;ai=i;on=true;nextAudio=null;pageUrls=[];
 if($("#pb"))$("#pb").textContent="Ⅱ";hl();
 try{
  const urls=await getUrls();if(!on||token!==playToken||ai!==i)return;
  pageUrls=urls;aud.pause();aud=new Audio();aud.preload="auto";aud.src=urls[i];
  aud.onended=playNext;aud.onerror=()=>{if(on&&token===playToken)stopA()};
  prepareNext(i+1,token);
  await aud.play();
 }catch(e){if(on&&token===playToken){stopA();sheet("تعذّر تحميل صوت التلاوة. تحقق من الاتصال بالإنترنت ثم أعد المحاولة.")}}
}
function playNext(){
 if(!on)return;
 const next=ai+1;
 if(next<D.length){
  ai=next;
  if(nextAudio&&nextAudio.index===next&&nextAudio.token===playToken)aud=nextAudio.a;
  else {aud=new Audio();aud.preload="auto";aud.src=pageUrls[next]||""}
  nextAudio=null;aud.onended=playNext;aud.onerror=()=>{if(on)stopA()};hl();
  aud.play().catch(()=>{if(on)stopA()});prepareNext(ai+1,playToken);
 }else if(pg<604){
  const token=playToken;pg++;LS("last",pg);
  show().then(()=>{if(on&&token===playToken)start(0)});
 }else stopA();
}
function stopA(){playToken++;on=false;aud.pause();if(nextAudio&&nextAudio.a)nextAudio.a.pause();nextAudio=null;if($("#pb"))$("#pb").textContent="▶";hl()}
const tog=()=>on?stopA():start(0);
function hl(){const v=document.querySelectorAll(".v");v.forEach((e,i)=>e.classList.toggle("on",on&&i==ai));if(on&&v[ai])v[ai].scrollIntoView({block:"center",behavior:"smooth"})}'''
if s.count(old_start) != 1:
    raise SystemExit(f'www/mushaf.html: playback block count {s.count(old_start)}')
s = s.replace(old_start, new_start, 1)
p.write_text(s, encoding='utf-8')

# Quran reading mode: clean page by default; tap to show controls briefly, then auto-hide.
p = root / 'www/mushaf-enhance.js'
s = p.read_text(encoding='utf-8')
old_scroll = '''let lastScroll=0;
const pgScroll=$$("#pg");
pgScroll.addEventListener("scroll",()=>{
 const now=pgScroll.scrollTop,diff=now-lastScroll;
 if(Math.abs(diff)>7){
  if(diff>0&&now>18) $$("#top").classList.add("hide");
  else if(diff<0) $$("#top").classList.remove("hide");
 }
 lastScroll=now;updateSurahFooter();
},{passive:true});'''
new_scroll = '''let controlsTimer=0;
function hideReadingControls(){
 if($$("#sheet")&&$$("#sheet").style.display==="flex")return;
 $$("#top").classList.add("hide");$$("#ft").classList.add("hide");
}
function showReadingControls(){
 $$("#top").classList.remove("hide");$$("#ft").classList.remove("hide");
 clearTimeout(controlsTimer);controlsTimer=setTimeout(hideReadingControls,4500);
}
const pgScroll=$$("#pg");
pgScroll.addEventListener("click",e=>{
 if(e.target.closest&&e.target.closest(".v")){showReadingControls();return;}
 if($$("#top").classList.contains("hide"))showReadingControls();else hideReadingControls();
});
pgScroll.addEventListener("scroll",()=>{updateSurahFooter();},{passive:true});
window.__quranShowControls=showReadingControls;'''
if s.count(old_scroll) != 1:
    raise SystemExit(f'www/mushaf-enhance.js: old scroll behavior count {s.count(old_scroll)}')
s = s.replace(old_scroll, new_scroll, 1)
s = s.replace('#top.hide{max-height:0;padding-top:0;padding-bottom:0;opacity:0}', '#top.hide{max-height:0;padding-top:0;padding-bottom:0;opacity:0}\n#ft.hide{display:none}')
s = s.replace('$$("#top").classList.remove("hide");updateSurahFooter();', 'hideReadingControls();updateSurahFooter();')
s = s.replace('مرّر للأسفل لإخفاء الترويسة وللأعلى لإظهارها، واضغط مطوّلاً على آية للتفسير', 'المصحف يظهر وحده. المس الصفحة لإظهار أدوات التحكم مؤقتاً، واضغط مطوّلاً على آية للتفسير')
p.write_text(s, encoding='utf-8')
print('Applied final Quran, home, and Adhan refinements.')

# Remove the legacy repeat label too; the full reader is copied from patches/adhkar-full.js.
p = root / 'www/index.html'
s = p.read_text(encoding='utf-8')
old = """'<div class=\"card\"><div class=\"a\">'+a[0]+'</div><div class=\"mut\" style=\"margin-top:8px\">التكرار: '+a[1]+'</div></div>'"""
new = """'<div class=\"card\"><div class=\"a\">'+a[0]+'</div></div>'"""
if old in s:
    s = s.replace(old, new, 1)
elif 'التكرار:' in s:
    raise SystemExit('Legacy adhkar repeat label exists but its exact template changed')
p.write_text(s, encoding='utf-8')

# Make closing the ayah/options sheet restore the temporary reading controls.
p = root / 'www/mushaf.html'
s = p.read_text(encoding='utf-8')
s = s.replace('const close=()=>$("#sheet").style.display="none";', 'const close=()=>{$("#sheet").style.display="none";if(window.__quranShowControls)window.__quranShowControls()};')
s = s.replace('<div id="sheet" onclick="if(event.target==this)this.style.display=\'none\'">', '<div id="sheet" onclick="if(event.target==this){this.style.display=\'none\';if(window.__quranShowControls)window.__quranShowControls()}">')
p.write_text(s, encoding='utf-8')

# Replace the old browser-only compass fallback with a location-aware, native sensor flow.
p = root / 'www/enhance.js'
s = p.read_text(encoding='utf-8')
start = s.index('let qh=null,qal=false,qdeg=0;')
end = s.index('/* ---------- السبحة ---------- */', start)
qibla = r'''let qh=null,qal=false,qdeg=0;
function calculateQibla(){
 const ka=21.4225*R,ko=39.8262*R,la=Number(loc.la)*R,dl=(39.8262-Number(loc.lo))*R;
 const y=Math.sin(dl),x=Math.cos(la)*Math.tan(ka)-Math.sin(la)*Math.cos(dl);
 qdeg=(Math.atan2(y,x)/R+360)%360;
 return qdeg;
}
function qiblaUI(b){
 calculateQibla();
 let ticks="";for(let i=0;i<72;i++){const major=i%6===0;ticks+=`<line x1="0" y1="-132" x2="0" y2="${major?-114:-122}" stroke="${major?"#B8923A":"#7d958b"}" stroke-width="${major?2.6:1.2}" transform="rotate(${i*5})"/>`}
 const labels=[["N",0],["E",90],["S",180],["W",270]].map(x=>`<g transform="rotate(${x[1]})"><text y="-92" text-anchor="middle" font-size="16" font-weight="700" fill="${x[0]==="N"?"#d33":"currentColor"}">${x[0]}</text></g>`).join("");
 b.innerHTML=`<div class="card" style="text-align:center">
  <div class="mut">اتجاه القبلة من ${loc.nm||"الموقع المحدد"}</div><div class="big" id="qiblaBearing">${Math.round(qdeg)}°</div>
  <svg viewBox="-160 -176 320 332" style="width:min(86vw,330px);max-width:100%;color:var(--tx)">
   <circle r="146" fill="var(--card)" stroke="#B8923A" stroke-width="5" id="qr"/>
   <g id="qd">${ticks}${labels}<line x1="0" y1="0" x2="0" y2="-96" stroke="#B8923A" stroke-width="3" stroke-dasharray="4 4" transform="rotate(${qdeg})"/><g transform="rotate(${qdeg})"><path d="M0 -124 L-13 -99 L0 -106 L13 -99 Z" fill="#0B6B50" stroke="#B8923A" stroke-width="2"/></g></g>
   <circle r="7" fill="#B8923A"/>
  </svg>
  <div id="cm" class="mut" style="min-height:48px;line-height:1.8">احصل أولاً على موقعك الحالي، ثم فعّل البوصلة. أبعد الهاتف عن المعادن والمغناطيس.</div>
  <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap">
   <button class="btn" type="button" onclick="qiblaUseLocation()">تحديد موقعي بدقة</button>
   <button class="btn o" type="button" id="qiblaCompassButton" onclick="qcomp()">تشغيل البوصلة</button>
  </div>
 </div>`;
}
window.qiblaUseLocation=async function(){
 const status=document.getElementById("cm");if(status)status.textContent="جارٍ تحديد موقعك بدقة…";
 try{
  let pos;const cap=window.Capacitor&&window.Capacitor.Plugins&&window.Capacitor.Plugins.Geolocation;
  if(cap)pos=await cap.getCurrentPosition({enableHighAccuracy:true,timeout:20000,maximumAge:0});
  else pos=await new Promise((resolve,reject)=>navigator.geolocation.getCurrentPosition(resolve,reject,{enableHighAccuracy:true,timeout:20000,maximumAge:0}));
  if(!pos||!pos.coords)throw new Error("لم تصل إحداثيات الموقع");
  loc={la:pos.coords.latitude,lo:pos.coords.longitude,nm:"موقعي الحالي",altitude:pos.coords.altitude||0};
  const host=document.getElementById("sb");if(host)qiblaUI(host);
  await window.qcomp();
 }catch(e){const el=document.getElementById("cm");if(el)el.textContent="تعذّر تحديد الموقع. اسمح بإذن الموقع وشغّل GPS، ثم حاول مجدداً. "+(e&&e.message?e.message:"");}
};
window.qcomp=async function(){
 const status=document.getElementById("cm"),button=document.getElementById("qiblaCompassButton");if(!status)return;
 const plugin=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.QiblaSensor;
 if(!plugin){status.textContent="حساس اتجاه الهاتف غير متاح. تأكد من تثبيت نسخة التطبيق المحدّثة.";return}
 if(window._qiblaHandle){try{await plugin.stop();window._qiblaHandle.remove()}catch(e){}window._qiblaHandle=null;if(button)button.textContent="تشغيل البوصلة";status.textContent="تم إيقاف البوصلة.";return}
 try{
  window._qiblaHandle=await plugin.addListener("heading",ev=>{
   const heading=Number(ev.heading);if(!Number.isFinite(heading))return;
   const relative=((qdeg-heading+540)%360)-180,off=Math.abs(relative);
   const card=document.getElementById("qd");if(card)card.setAttribute("transform","rotate("+(-heading)+")");
   const ring=document.getElementById("qr");if(ring)ring.setAttribute("stroke",off<4?"#16a34a":"#B8923A");
   const accuracy={3:"مرتفعة",2:"متوسطة",1:"منخفضة",0:"غير موثوقة"}[Number(ev.accuracy)]||"غير محددة";
   status.textContent=(off<4?"✓ الهاتف باتجاه القبلة تقريباً":"حرّك الهاتف حتى يصبح سهم القبلة أعلى البوصلة")+" · الانحراف "+Math.round(off)+"° · دقة الحساس: "+accuracy;
  });
  await plugin.start({latitude:Number(loc.la),longitude:Number(loc.lo),altitude:Number(loc.altitude||0)});
  if(button)button.textContent="إيقاف البوصلة";
  status.textContent="تم تشغيل البوصلة. أمسك الهاتف أفقياً، وأبعده عن المغناطيس والمعادن. إذا تذبذب الاتجاه حرّكه بشكل رقم 8.";
 }catch(e){if(window._qiblaHandle){try{window._qiblaHandle.remove()}catch(z){}window._qiblaHandle=null}status.textContent="تعذّر تشغيل البوصلة: "+(e&&e.message?e.message:"تحقق من حساس الاتجاه");}
};
'''
s = s[:start] + qibla + s[end:]
# Stop sensor listeners when navigating away from the qibla section.
s = s.replace('more=function(){_more();const b=document.getElementById("sb");', 'more=function(){if(sub!=="b"&&window._qiblaHandle){try{window._qiblaHandle.remove()}catch(e){}window._qiblaHandle=null;const q=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.QiblaSensor;if(q)q.stop().catch(()=>{})}_more();const b=document.getElementById("sb");')
p.write_text(s, encoding='utf-8')
print('Applied location-aware native Qibla compass refinements.')


# Quran screen: hide the app header and bottom navigation while the full mushaf is open.
p = root / "www/index.html"
s = p.read_text(encoding="utf-8")
full_screen_css = """
body.quran-fullscreen>header,body.quran-fullscreen>nav{display:none!important}
body.quran-fullscreen>main#m{padding:0;overflow:hidden;position:relative}
body.quran-fullscreen>main#m>iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
"""
if "body.quran-fullscreen>header" not in s:
    if "</style>" not in s: raise SystemExit("index.html style closing tag missing")
    s = s.replace("</style>", full_screen_css + "\\n</style>", 1)
old_go = 'function go(i){tab=i;[...$("#n").children].forEach((b,j)=>b.className=j==i?"on":"");[home,quran,adhkar,times,more][i]()}'
new_go = 'function go(i){tab=i;document.body.classList.toggle("quran-fullscreen",i===1);[...$("#n").children].forEach((b,j)=>b.className=j==i?"on":"");[home,quran,adhkar,times,more][i]()}'
if old_go in s:
    s = s.replace(old_go, new_go, 1)
elif new_go not in s:
    raise SystemExit("Could not locate app tab navigation function")
p.write_text(s, encoding="utf-8")

# Trigger rebuild with the final workflow step enabled.
