#!/usr/bin/env python3
"""Build a strictly text-matched, offline OpenDua audio map for Hisn Al-Muslim."""
import json, re, sys, unicodedata
from pathlib import Path

root = Path(sys.argv[1])
catalogue_path = root / "www/data/opendua-catalogue.json"
audio_root = root / "www/data/opendua"
hisn_path = root / "www/data/hisn-al-muslim.json"
out_path = root / "www/data/opendua-audio-map.json"

def norm(value):
    value = unicodedata.normalize("NFKD", str(value or ""))
    value = "".join(c for c in value if unicodedata.category(c) != "Mn")
    value = value.replace("\u0640", "")
    value = re.sub(r"[\[\](){}﴿﴾*،؛,.!?؟:ـ\-_/\\]", " ", value)
    value = value.translate(str.maketrans({"أ":"ا","إ":"ا","آ":"ا","ٱ":"ا","ى":"ي","ة":"ه"}))
    return " ".join(value.split())

catalogue = json.loads(catalogue_path.read_text(encoding="utf-8"))
assert catalogue.get("dataVersion") == "0.0.5", "Unexpected OpenDua catalogue version"
assert catalogue.get("counts", {}).get("recordings") == 249, "Unexpected recording count"
lookup = {}
for entry in catalogue.get("entries", []):
    for variation in entry.get("variations", []):
        for step in variation.get("steps", []):
            if step.get("type") != "recitation":
                continue
            arabic = " ".join(item.get("dua", {}).get("arabic", "") for item in step.get("items", []))
            key = norm(arabic)
            files = []
            for recording in step.get("recordings", []):
                if recording.get("reciterId") != catalogue.get("defaultReciterId"):
                    continue
                filename = Path(recording.get("url", "")).name
                matches = list(audio_root.rglob(filename))
                if len(matches) == 1:
                    files.append("data/opendua/" + matches[0].relative_to(audio_root).as_posix())
            if key and files:
                lookup.setdefault(key, []).append(files)

hisn = json.loads(hisn_path.read_text(encoding="utf-8"))
mapping = {}
ambiguous = 0
for category, value in hisn.items():
    for index, item in enumerate(value.get("Adhkar", [])):
        key = norm(item.get("Text", ""))
        candidates = lookup.get(key, [])
        unique = {tuple(files) for files in candidates}
        if len(unique) == 1:
            mapping[category + "|" + str(index)] = list(next(iter(unique)))
        elif len(unique) > 1:
            ambiguous += 1

out_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
total = sum(len(v.get("Adhkar", [])) for v in hisn.values())
print(f"OpenDua audio map: {len(mapping)}/{total} exact text matches; {ambiguous} ambiguous entries left without audio.")
if not mapping:
    raise SystemExit("No exact Arabic text matches found; refusing to ship an audio integration without verified matches.")
