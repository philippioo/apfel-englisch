# Ergänzt Kana (k, ek, tk, ak) und Romaji (r, er, tr, ar) für japanische Lektionen.
# Eingabe: ja-raw/ja-NN.json  ->  Ausgabe: src/ja-NN.json
import json, re, sys, glob, os, cutlet, fugashi
tag = fugashi.Tagger()
cut = cutlet.Cutlet(); cut.use_foreign_spelling = False
KATA = re.compile(r'^[ァ-ヶー・]+$'); HAS_KANJI = re.compile(r'[一-龯々〆ヵヶ]')
FIX = {"わたくし": "わたし"}
def h(s): return ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)
def strip(s): return re.sub(r'\[\[|\]\]|\{\{|\}\}', '', s)
def kana(s, spaces=True):
    out = []
    words = list(tag(strip(s)))
    for i, w in enumerate(words):
        sf = w.surface
        if HAS_KANJI.search(sf):
            rd = w.feature.kana or sf
            r = h(rd); r = FIX.get(r, r) if sf == "私" else r
        elif KATA.match(sf): r = sf
        else: r = sf
        out.append(r)
        p = w.feature.pos1
        nxt = words[i + 1].feature.pos1 if i + 1 < len(words) else ''
        if spaces and p == '助詞' and nxt not in ('助詞', '補助記号', '助動詞'): out.append(' ')
        if spaces and p == '補助記号' and sf in '、。': out.append(' ')
    return kfix(re.sub(r'\s+', ' ', ''.join(out)).strip())
KFIX = [("にっぽん","にほん"),("にぽん","にほん"),("みもと","さんぼん"),("いちぽん","いっぽん"),("ひらいて い","あいて い"),("ひらいてい","あいてい")]
RFIX = [("Nippon","Nihon"),("nippon","nihon"),("Nipon","Nihon"),("nipon","nihon"),("Mimoto","sanbon"),("mimoto","sanbon"),("ichipon","ippon"),("hiraite i","aite i"),("Hiraite i","Aite i")]
def kfix(s):
    for a,b in KFIX: s = s.replace(a,b)
    return s
def roma(s):
    r = cut.romaji(strip(s))
    for a,b in RFIX: r = r.replace(a,b)
    r = re.sub(r"(\w) tari\b", r"\1tari", r)
    r = re.sub(r"(mashita|deshita|desu|masu|masen|nai|da|ta)(ga|kedo|kara|node)\b", r"\1 \2", r)
    r = r.replace("masendeshita","masen deshita")
    r = re.sub(r"\bno de\b(?=[ ,.])", "node", r)
    r = re.sub(r"([.!?]\s+)([a-z])", lambda m: m.group(1)+m.group(2).upper(), r)
    r = re.sub(r'\bwo\b', 'o', r).replace('watakushi', 'watashi').replace('Watakushi', 'Watashi')
    r = re.sub(r'([a-z])(\d)', r'\1 \2', r)
    return r
def fill(L):
    for v in L['v']:
        v.setdefault('k', kana(v['t'], False)); v.setdefault('r', (lambda x: x[:1].lower()+x[1:])(roma(v['t'])))
        if v.get('e'): v.setdefault('ek', kana(v['e'])); v.setdefault('er', roma(v['e']))
    L.setdefault('tk', kana(L['text'])); L.setdefault('tr', roma(L['text']))
    for t in L['tasks']:
        if t.get('q'):
            if t.get('n') and not t.get('x', '').startswith('Romaji'):
                t['x'] = 'Romaji: ' + roma(t['n']) + (' · ' + t['x'] if t.get('x') else '')
        else:
            t.setdefault('ak', [kana(a, False).replace(' ', '') for a in t['a']])
            t.setdefault('ar', [roma(a) for a in t['a']])
    return L
files = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'ja-raw', 'ja-*.json')))
for f in files:
    d = json.load(open(f, encoding='utf-8'))
    d = [fill(L) for L in d]
    out = os.path.join(os.path.dirname(os.path.abspath(f)), '..', 'src', os.path.basename(f))
    json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('ok', os.path.basename(f), len(d))
