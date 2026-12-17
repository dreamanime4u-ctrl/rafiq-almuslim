from pathlib import Path
import json
import subprocess
import sys

root = Path(sys.argv[1])

def replace_once(path, old, new):
    p = root / path
    data = p.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one match, found {count}")
    p.write_text(data.replace(old, new, 1), encoding="utf-8")

# Register the native Capacitor adhan plugin and its Android service/receivers.
config = json.loads((root / "capacitor.config.json").read_text(encoding="utf-8"))
package = config["appId"]
java_dir = root / "android/app/src/main/java" / Path(*package.split("."))
java_dir.mkdir(parents=True, exist_ok=True)

service = (root / "native/AdhanService.java").read_text(encoding="utf-8")
old_fallback = '''      } else {
        mp.setDataSource(this, RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM));
      }'''
new_fallback = '''      } else {
        throw new IllegalStateException("Licensed adhan audio resource is missing: " + voice);
      }'''
if service.count(old_fallback) != 1:
    raise SystemExit("AdhanService.java: expected default-alarm fallback not found exactly once")
service = service.replace(old_fallback, new_fallback, 1)

for source in (root / "native").glob("*.java"):
    data = service if source.name == "AdhanService.java" else source.read_text(encoding="utf-8")
    data = data.replace("__PKG__", package)
    (java_dir / source.name).write_text(data, encoding="utf-8")

manifest = root / "android/app/src/main/AndroidManifest.xml"
subprocess.run([sys.executable, str(root / "native/patch_manifest.py"), str(manifest)], check=True)

# The build bundles one verified, freely redistributable CC0 adhan recording.
replace_once("www/adhan.js",
    'cfg=Object.assign({on:false,voice:"adhan1",p:{0:true,2:true,3:true,4:true,5:true}},cfg||{});',
    'cfg=Object.assign({on:false,voice:"adhan1",p:{0:true,2:true,3:true,4:true,5:true}},cfg||{});\nif(!["adhan1","adhan2","adhan3","adhan4"].includes(cfg.voice))cfg.voice="adhan1";')
# Keep both licensed Adhan recordings selectable; do not collapse the choices to one.
replace_once("www/adhan.js", '["adhan1","adhan2"]', '["adhan1","adhan2","adhan3","adhan4"]')
replace_once("www/enhance.js",
    'القرآن: نص المصحف عبر AlQuran Cloud (Islamic Network) · الصوت: Islamic Network CDN، وحقوق التسجيلات محفوظة للقرّاء.<br>',
    'القرآن: نص المصحف عبر AlQuran Cloud (Islamic Network) · الصوت: Islamic Network CDN، وحقوق التسجيلات محفوظة للقرّاء.<br>خط المصحف: Amiri Quran، The Amiri Project Authors، رخصة SIL OFL 1.1 (ملف الترخيص داخل التطبيق).<br>')
replace_once("www/enhance.js",
    'الأحاديث: مجموعة fawazahmed0/hadith-api (رخصة Unlicense) · المواقيت: حساب فلكي محلي (رابطة العالم الإسلامي).<br>',
    'الأحاديث: الموسوعة الحديثية HadeethEnc.com، الإصدار 1؛ النصوص معروضة كما وردت دون تعديل.<br>الأذكار: حصن المسلم، سعيد بن علي بن وهف القحطاني؛ بيانات Abdellah Sellam (MIT).<br>الأذان 1: Beautiful adhan، أداء Adam-synagda، Wikimedia Commons، ترخيص CC0 1.0.<br>الأذان 2: Adhan.ogg، أداء Aishatu98، Wikimedia Commons، ترخيص CC0 1.0.<br>الأذان 3: Muslim calling to prayer.ogg، أداء Aishatu98، Wikimedia Commons، ترخيص CC0 1.0.<br>الأذان 4: Adhan in Istanbul، أداء Viceskeeni2، Wikimedia Commons، ترخيص CC0 1.0.<br>المواقيت: حساب فلكي محلي (رابطة العالم الإسلامي).<br>')
credits = root / "adhan-audio/CREDITS.txt"
credits.write_text(
    "Beautiful adhan.ogg — recording by Adam-synagda, 29 April 2022. "
    "Source: https://commons.wikimedia.org/wiki/File:Beautiful_adhan.ogg "
    "Licence: Creative Commons CC0 1.0 Universal. "
    "Bundled unchanged as Android res/raw/adhan1.ogg.\\n"
    "Adhan.ogg — recording by Aishatu98. Source: https://commons.wikimedia.org/wiki/File:Adhan.ogg "
    "Licence: Creative Commons CC0 1.0 Universal. Bundled unchanged as Android res/raw/adhan2.ogg.\\n"
    "Muslim calling to prayer.ogg — recording by Aishatu98. Source: https://commons.wikimedia.org/wiki/File:Muslim_calling_to_prayer.ogg "
    "Licence: Creative Commons CC0 1.0 Universal. Bundled unchanged as Android res/raw/adhan3.ogg.\\n"
    "Adhan in Istanbul.webm — recording by Viceskeeni2. Source: https://commons.wikimedia.org/wiki/File:Adhan_in_Istanbul.webm "
    "Licence: Creative Commons CC0 1.0 Universal. Audio track extracted for Android res/raw/adhan4.ogg.\\n",
    encoding="utf-8"
)
print("Native Adhan plugin integrated; source and licence credit prepared.")
