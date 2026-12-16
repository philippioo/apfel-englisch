"""Fügt die Lektionsblöcke (src/<sprache>-NN.json) zu <sprache>.json zusammen und prüft sie."""
import json, glob, re, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
TOPICS = ["Geschichte", "Wirtschaft", "Reisen", "Sport", "Alltag", "Gaming"]
def check(lang, L, n):
    err = []
    for k in ("title", "topic", "v", "text", "de", "tasks"):
        if not L.get(k): err.append(f"{k} fehlt")
    if not (5 <= len(L.get("v", [])) <= 7): err.append("5–7 Vokabeln")
    marks = re.findall(r"\[\[(.+?)\]\]", L.get("text", ""))
    if len(marks) < len(L.get("v", [])): err.append(f"nur {len(marks)} [[Markierungen]] für {len(L['v'])} Vokabeln")
    for v in L.get("v", []):
        for k in ("t", "m", "e", "d"):
            if not v.get(k): err.append(f"Vokabel {v.get('t')}: {k} fehlt")
        if lang == "ja" and not (v.get("k") and v.get("r")): err.append(f"Vokabel {v.get('t')}: Kana/Romaji fehlt")
    if len(L.get("tasks", [])) != 3: err.append("3 Aufgaben")
    for t in L.get("tasks", []):
        if not t.get("p") or not t.get("n"): err.append("Aufgabe ohne p/n")
        if t.get("q"):
            if not t.get("kw"): err.append("Frage ohne kw")
        elif not t.get("a"): err.append("Übersetzung ohne a")
        if lang == "ja" and not t.get("q") and not t.get("ar"): err.append("ja-Übersetzung ohne ar")
    words = len(re.sub(r"\[\[|\]\]|\{\{|\}\}", "", L.get("text", "")).split())
    if lang != "ja" and not (90 <= words <= (200 if n > 90 else 175)): err.append(f"Text hat {words} Wörter")
    return [f"{lang} L{n}: {e}" for e in err]
problems = []
for lang in ("en", "es", "ja"):
    files = sorted(glob.glob(f"src/{lang}-*.json"))
    if not files: continue
    out = []
    for f in files: out += json.load(open(f, encoding="utf-8"))
    for i, L in enumerate(out, 1):
        L["n"] = i
        problems += check(lang, L, i)
    json.dump(out, open(f"{lang}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(lang, len(out), "Lektionen,", os.path.getsize(f"{lang}.json") // 1024, "KB")
print("\n".join(problems) if problems else "keine Probleme")
