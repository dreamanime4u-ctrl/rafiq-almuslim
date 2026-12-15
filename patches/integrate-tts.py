from pathlib import Path
import json
import sys

root = Path(sys.argv[1])
package = json.loads((root / "capacitor.config.json").read_text(encoding="utf-8"))["appId"]
java_dir = root / "android/app/src/main/java" / Path(*package.split("."))
java_dir.mkdir(parents=True, exist_ok=True)

source = Path(__file__).with_name("TextToSpeechPlugin.java")
data = source.read_text(encoding="utf-8").replace("__PKG__", package)
(java_dir / "TextToSpeechPlugin.java").write_text(data, encoding="utf-8")

main_activity = java_dir / "MainActivity.java"
main_text = main_activity.read_text(encoding="utf-8")
line = "    registerPlugin(AdhanPlugin.class);"
if main_text.count(line) != 1:
    raise SystemExit("MainActivity.java: Adhan plugin registration line not found exactly once")
main_text = main_text.replace(line, line + chr(10) + "    registerPlugin(TextToSpeechPlugin.class);", 1)
main_activity.write_text(main_text, encoding="utf-8")
print("Native Android text-to-speech plugin registered.")
