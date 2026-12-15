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
