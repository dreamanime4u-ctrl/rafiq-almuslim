from pathlib import Path
import sys

root = Path(sys.argv[1])
tick = chr(96)

def replace_once(path, old, new):
    p = root / path
    data = p.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one matching section, found {count}")
    p.write_text(data.replace(old, new, 1), encoding="utf-8")

replace_once("www/mushaf.html",
    ".v{border-radius:6px;cursor:pointer}.v.on{background:rgba(184,146,58,.35)}",
    ".v{border-radius:6px;cursor:pointer}.v.on{background:transparent;text-decoration:underline;text-decoration-color:var(--gold);text-decoration-thickness:3px;text-underline-offset:5px}")
replace_once("www/mushaf.html",
    "#pg{flex:1;overflow:auto;padding:10px 14px;font-family:'Amiri Quran',serif;font-size:clamp(20px,5.4vw,30px);line-height:2.05;text-align:justify;text-align-last:center;touch-action:pan-y}",
    "#pg{flex:1;overflow:auto;padding:10px 14px;font-family:'Amiri Quran',serif;font-size:var(--quran-font-size,30px);line-height:2.05;text-align:justify;text-align-last:center;touch-action:pan-y}")
replace_once("www/mushaf.html",
    """<div class="r"><button onclick="menu()">☰</button><b>رفيق المسلم</b><button id="pb" onclick="tog()">▶</button><select id="rc" onchange="rec=+this.value;LS('rec',rec);if(on)start(ai)"></select><button onclick="srch()">🔍</button><button onclick="shr()">⤴</button></div>""",
    """<div class="r"><button onclick="menu()">☰</button><b>رفيق المسلم</b><button id="pb" onclick="tog()">▶</button><select id="rc" onchange="rec=+this.value;LS('rec',rec);if(on)start(ai)"></select><button onclick="srch()">🔍</button><button onclick="shr()">⤴</button></div>
<div class="r" id="fontControls"><span style="font-size:13px;white-space:nowrap">حجم خط القرآن</span><button type="button" onclick="window.changeQuranFont(-2)" aria-label="تصغير الخط">A−</button><b id="fontSizeLabel" style="min-width:42px;text-align:center">30</b><button type="button" onclick="window.changeQuranFont(2)" aria-label="تكبير الخط">A+</button><button type="button" onclick="window.resetQuranFont()">افتراضي</button></div>""")
replace_once("www/mushaf-enhance.js",
    "#pg{padding:12px 18px 8px 14px;line-height:1.95;background-image:linear-gradient(90deg,rgba(70,45,10,.26),rgba(70,45,10,0) 28px);text-align:justify;text-align-last:justify}",
    "#pg{padding:12px 18px 8px 14px;line-height:1.95;background-image:linear-gradient(90deg,rgba(70,45,10,.26),rgba(70,45,10,0) 28px);text-align:justify;text-align-last:justify;font-family:'Amiri Quran',serif;font-size:var(--quran-font-size,30px)}")
replace_once("www/mushaf-enhance.js",
    ".n{color:#b8923a;font-size:.78em;margin:0 2px;white-space:nowrap}",
    ".n{color:#b8923a;font-size:1em;font-family:inherit;margin:0 2px;white-space:nowrap}")
replace_once("www/mushaf-enhance.js",
    "@font-face{font-family:'Amiri Quran';src:url(fonts/amiri-quran.woff2) format('woff2');font-display:swap}",
    "@font-face{font-family:'Amiri Quran';src:url(fonts/amiri-quran.ttf) format('truetype');font-display:swap}")
replace_once("www/mushaf-enhance.js",
    '''function fit(){const e=$$("#pg");if(!e||!e.querySelector(".v"))return;let lo=16,hi=34;
 for(let i=0;i<9;i++){const m=(lo+hi)/2;e.style.fontSize=m+"px";if(e.scrollHeight<=e.clientHeight+1)lo=m;else hi=m}
 e.style.fontSize=lo+"px";
 /* صفحات قصيرة (الفاتحة، أول البقرة): توسيط بدل التمديد */
 e.style.textAlignLast=(e.querySelector(".sh")||(D&&D.length<12))?"center":"justify"}''',
    '''let quranFontSize=LS("quranFontSize")||30;
quranFontSize=Math.max(18,Math.min(42,Number(quranFontSize)||30));
function applyFontSize(){const e=$$("#pg");if(e)e.style.setProperty("--quran-font-size",quranFontSize+"px");const l=$$("#fontSizeLabel");if(l)l.textContent=quranFontSize;}
window.changeQuranFont=function(delta){quranFontSize=Math.max(18,Math.min(42,quranFontSize+delta));LS("quranFontSize",quranFontSize);applyFontSize()};
window.resetQuranFont=function(){quranFontSize=30;LS("quranFontSize",quranFontSize);applyFontSize()};
function fit(){applyFontSize();const e=$$("#pg");if(e)e.style.textAlignLast=(e.querySelector(".sh")||(D&&D.length<12))?"center":"justify"}''')
replace_once("www/enhance.js",
    'window.buzz=function(ms){try{const H=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.Haptics;if(H){ms>60?H.vibrate({duration:ms}):H.impact({style:"LIGHT"})}else if(navigator.vibrate)navigator.vibrate(ms)}catch(e){}};',
    'let buzzEnabled=true;try{const saved=localStorage.getItem("tasbihVibration");if(saved!==null)buzzEnabled=saved==="true"}catch(e){}\nwindow.buzz=function(ms){if(!buzzEnabled)return;try{const H=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.Haptics;if(H){ms>60?H.vibrate({duration:ms}):H.impact({style:"LIGHT"})}else if(navigator.vibrate)navigator.vibrate(ms)}catch(e){}};\nwindow.toggleTasbihVibration=function(){buzzEnabled=!buzzEnabled;try{localStorage.setItem("tasbihVibration",String(buzzEnabled))}catch(e){}more()};')
replace_once("www/enhance.js",
    '<div style="text-align:center;margin-top:8px"><button class="btn o" onclick="cnt=0;rounds=0;more()">إعادة</button></div>' + tick + '}',
    '<div style="text-align:center;margin-top:8px"><button class="btn o" onclick="cnt=0;rounds=0;more()">إعادة</button> <button class="btn o" id="vibrationToggle" onclick="toggleTasbihVibration()">الاهتزاز: ${buzzEnabled?"مفعّل":"متوقف"}</button></div>' + tick + '}')
# Bundle the full offline Hisn Al-Muslim text and its reader.
import shutil
data_dir = root / "www/data"
data_dir.mkdir(parents=True, exist_ok=True)
repo_root = Path(__file__).resolve().parent.parent
shutil.copyfile(repo_root / "data/hisn-al-muslim.json", data_dir / "hisn-al-muslim.json")
shutil.copyfile(repo_root / "data/HISN-DATA-LICENSE.md", data_dir / "HISN-DATA-LICENSE.md")
shutil.copyfile(Path(__file__).with_name("adhkar-full.js"), root / "www/adhkar-full.js")
shutil.copyfile(Path(__file__).with_name("hadith-full.js"), root / "www/hadith-full.js")
replace_once("www/index.html",
    '<script src="enhance.js"></script>',
    '<script src="enhance.js"></script><script src="adhkar-full.js"></script>')
replace_once("www/index.html",
    '<script src="adhkar-full.js"></script>',
    '<script src="adhkar-full.js"></script><script src="hadith-full.js"></script>')
print("Phase 1 and offline Hisn Al-Muslim data applied.")


# Requested Quran, Hadith and silent-adhkar screen refinements.
import re
p = root / "www/index.html"
s = p.read_text(encoding="utf-8")
s = re.sub(r'function say\(i\)\{.*?\}\n(?=function adhkar\(\))', "", s, count=1, flags=re.S)
new_adhkar = """function adhkar(){
 const nav='<div style="display:flex;gap:6px;overflow-x:auto;margin-bottom:10px">'+AC.map(c=>'<button class="btn'+(ac==c[0]?'':' o')+'" style="white-space:nowrap" onclick="ac=\\''+c[0]+'\\';adhkar()">'+c[1]+'</button>').join('')+'</div>';
 const cards=AZ.map(a=>a[2].split(',').includes(ac)?'<div class="card"><div class="a">'+a[0]+'</div><div class="mut" style="margin-top:8px">التكرار: '+a[1]+'</div></div>':'').join('');
 $("#m").innerHTML=nav+cards;
}
function times()"""
s, count = re.subn(r'function adhkar\(\)\{.*?\}\nfunction times\(\)', lambda m: new_adhkar, s, count=1, flags=re.S)
if count != 1: raise SystemExit(f"Legacy adhkar screen not found exactly once: {count}")
s = s.replace(",az=AZ.map(a=>0)", "")
if "speechSynthesis" in s or "function say(i)" in s: raise SystemExit("Legacy adhkar audio code remains")
p.write_text(s, encoding="utf-8")

p = root / "www/mushaf.html"
s = p.read_text(encoding="utf-8")
header = '<div class="r"><button type="button" aria-label="القائمة" onclick="menu()">☰</button><button type="button" id="reciterLabel" onclick="menu()" style="flex:1">العفاسي</button><button type="button" aria-label="البحث" onclick="srch()">⌕</button></div>'
s, count = re.subn(r'<div class="r"><button onclick="menu\(\)">☰</button><b>رفيق المسلم</b>.*?</div>\s*<div class="r" id="fontControls">.*?</div>', header, s, count=1, flags=re.S)
if count != 1: raise SystemExit(f"Quran header did not match exactly once: {count}")
s = s.replace('#top{background:var(--ui);color:#fff;padding:6px 10px}', '#top{background:var(--ui);color:#fff;padding:6px 10px;max-height:70px;overflow:hidden;transition:max-height .18s ease,padding .18s ease,opacity .18s ease;flex-shrink:0}')
s = s.replace('#top b{font-size:15px;white-space:nowrap}', '#top b{font-size:15px;white-space:nowrap}\n#top.hide{max-height:0;padding-top:0;padding-bottom:0;opacity:0}\n#ft #fs:empty{display:none}')
s = s.replace('text-align:justify;text-align-last:center;touch-action:pan-y', 'text-align:center;text-align-last:center;touch-action:pan-y')
s = s.replace('$("#pb").textContent="⏸"', 'if($("#pb"))$("#pb").textContent="Ⅱ"')
s = s.replace('function stopA(){on=false;aud.pause();$("#pb").textContent="▶";hl()}', 'function stopA(){on=false;aud.pause();if($("#pb"))$("#pb").textContent="▶";hl()}')
s = s.replace("▶ تشغيل من هنا", "تشغيل من هنا")
tick = chr(96)
old_menu = 'function menu(){sheet(MI.map((m,i)=>'+tick+'<button class="it" onclick="MI[' + '$' + '{i}][1]()">' + '$' + '{m[0]}</button>'+tick+').join(""))}'
new_menu = """function toggleQuranTheme(){th=th==="dark"?"light":"dark";LS("th",th);look();menu()}
function menu(){
 let panel='<div class="card" style="margin-bottom:10px"><div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><button class="b" id="pb">'+(on?'Ⅱ':'▶')+' التلاوة</button><select id="rc" style="flex:1;min-width:130px">';
 panel+=RC.map((r,i)=>'<option value="'+i+'" '+(i==rec?'selected':'')+'>'+r[0]+'</option>').join('');
 panel+='</select><button class="b" id="qShare">مشاركة</button></div>';
 panel+='<div style="display:flex;gap:8px;align-items:center;justify-content:center;margin-top:10px"><span>حجم الخط</span><button class="b" id="qFontMinus">A−</button><b id="fontSizeLabel">'+(LS("quranFontSize")||30)+'</b><button class="b" id="qFontReset">افتراضي</button><button class="b" id="qFontPlus">A+</button></div>';
 panel+='<button class="b" id="qTheme" style="width:100%;margin-top:8px">'+(th=="dark"?"الوضع النهاري":"الوضع الليلي")+'</button></div>';
 panel+=MI.filter(m=>m[0]!="الوضع الليلي").map(m=>'<button class="it" data-menu-index="'+MI.indexOf(m)+'">'+m[0]+'</button>').join('');
 sheet(panel);
 $("#pb").addEventListener("click",tog);
 $("#rc").addEventListener("change",()=>{rec=+$("#rc").value;LS("rec",rec);$("#reciterLabel").textContent=RC[rec][0].split(" ").slice(-1)[0];if(on)start(ai)});
 $("#qShare").addEventListener("click",shr);
 $("#qFontMinus").addEventListener("click",()=>window.changeQuranFont(-2));
 $("#qFontPlus").addEventListener("click",()=>window.changeQuranFont(2));
 $("#qFontReset").addEventListener("click",()=>window.resetQuranFont());
 $("#qTheme").addEventListener("click",toggleQuranTheme);
 document.querySelectorAll("[data-menu-index]").forEach(b=>b.addEventListener("click",()=>MI[+b.dataset.menuIndex][1]()));
}"""
if s.count(old_menu) != 1: raise SystemExit(f"Quran menu did not match exactly once: {s.count(old_menu)}")
s = s.replace(old_menu, new_menu, 1)
s = re.sub(r'^\$\("#rc"\)\.innerHTML=.*\n', "", s, count=1, flags=re.M)
s = s.replace('look();show();', 'if($("#reciterLabel"))$("#reciterLabel").textContent=RC[rec][0].split(" ").slice(-1)[0];\nlook();show();')
p.write_text(s, encoding="utf-8")

p = root / "www/mushaf-enhance.js"
s = p.read_text(encoding="utf-8")
s = s.replace('#top.hide,#ft.hide{display:none}', '#top.hide{max-height:0;padding-top:0;padding-bottom:0;opacity:0}')
s = s.replace('text-align:justify;text-align-last:justify', 'text-align:center;text-align-last:center')
s = s.replace('if(e)e.style.textAlignLast=(e.querySelector(".sh")||(D&&D.length<12))?"center":"justify"', 'if(e)e.style.textAlignLast="center"')
start = s.index("function bars(){")
end = s.index("const pgEl=", start)
scroll_code = """function updateSurahFooter(){
 const frame=$$("#pg .sh"), box=$$("#pg"), label=$$("#fs");
 if(!label||!box)return;
 const current=(D&&D[0])?"سورة "+NM[D[0].s-1]:"";
 if(!frame){label.textContent=current;return;}
 const r=frame.getBoundingClientRect(),p=box.getBoundingClientRect();
 const visible=r.bottom>p.top+2&&r.top<p.bottom-2;
 label.textContent=visible?"":current;
}
const _ft=ft;ft=function(){_ft();updateSurahFooter()};
let lastScroll=0;
const pgScroll=$$("#pg");
pgScroll.addEventListener("scroll",()=>{
 const now=pgScroll.scrollTop,diff=now-lastScroll;
 if(Math.abs(diff)>7){
  if(diff>0&&now>18) $$("#top").classList.add("hide");
  else if(diff<0) $$("#top").classList.remove("hide");
 }
 lastScroll=now;updateSurahFooter();
},{passive:true});
const _ay=ay;
"""
s = s[:start] + scroll_code + s[end:]
s = s.replace('pgEl.addEventListener("click",e=>{if(e.target.closest&&e.target.closest(".v"))return;bars()});', '')
s = s.replace('$$("#top").classList.add("hide");$$("#ft").classList.add("hide");', '$$("#top").classList.remove("hide");updateSurahFooter();')
s = s.replace('اضغط على الصفحة لإظهار القائمة، واضغط مطوّلاً على آية للتفسير', 'مرّر للأسفل لإخفاء الترويسة وللأعلى لإظهارها، واضغط مطوّلاً على آية للتفسير')
p.write_text(s, encoding="utf-8")

q = (root / "www/mushaf.html").read_text(encoding="utf-8")
if "async function start(i)" not in q or "function stopA()" not in q: raise SystemExit("Quran playback functions missing")
if "speechSynthesis" in (root / "www/index.html").read_text(encoding="utf-8"): raise SystemExit("Adhkar TTS remains in the app shell")
print("Applied requested Quran and legacy adhkar UI changes.")
