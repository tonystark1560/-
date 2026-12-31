"""Stress marks for Russian narration: SCRIPT.md -> stress.json ({line: text with + before the stressed vowel}).

usage: stress_ru.py <project_dir>...   an existing stress.json is kept
voice_cb.py speaks stress.json. Direct it there by hand: "..." for a pause, "!" "?!" for a push, "@0.85 " in front for more emotion in a line
"""
import json, os, re, sys

from ruaccent import RUAccent

FIX = {"само+ё": "с+амое", "эйпиай": "эйпи+ай", "биэнби": "биэнб+и", "сизи": "сиз+и", "сафу": "саф+у", "бинанс": "бин+анс", "чейн": "чейн",
       "вс+ё эйпи+ай ключ+и": "вс+е эйпи+ай ключ+и", "всё эйпи+ай ключ+и": "все эйпи+ай ключ+и", "чжао": "чж+ао", "чанпэн": "чанп+эн"}
plain = lambda s: s.replace("+", "")
acc = RUAccent()
acc.load(omograph_model_size="turbo3.1", use_dictionary=True, tiny_mode=False)
for prj in sys.argv[1:]:
    if os.path.exists(f"{prj}/stress.json"):
        continue
    names, out = json.load(open(f"{prj}/tts_map.json")), {}
    for n, t in re.findall(r"## Line (\d+) .*?\n\n    (.+)", open(f"{prj}/SCRIPT.md").read()):
        for a, b in names.items():
            t = re.sub(rf"(?<![\w-]){re.escape(a)}(?![\w-])", b, t)
        t = acc.process_all(t)
        for a, b in FIX.items():
            pat = re.escape(a) if "+" in a else r"\+?".join(map(re.escape, a))
            t = re.sub(rf"(?<![\w+])\+?{pat}(?!\w)", lambda m: b[0].upper() + b[1:] if plain(m.group())[0].isupper() else b, t, flags=re.I)
        out[n] = re.sub(r"(^|[.?!] )(\+?[а-яё])", lambda m: m[1] + m[2].upper(), t)
    json.dump(out, open(f"{prj}/stress.json", "w"), ensure_ascii=False, indent=1)
