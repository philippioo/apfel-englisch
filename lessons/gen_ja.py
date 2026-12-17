# Ergänzt Kana (k, ek, tk, ak) und Romaji (r, er, tr, ar) für japanische Lektionen.
# Eingabe: ja-raw/ja-NN.json  ->  Ausgabe: src/ja-NN.json
import json, re, sys, glob, os, cutlet, fugashi
tag = fugashi.Tagger()
cut = cutlet.Cutlet(); cut.use_foreign_spelling = False
KATA = re.compile(r'^[ァ-ヶー・]+$'); HAS_KANJI = re.compile(r'[一-龯々〆ヵヶ]')
FIX = {"わたくし": "わたし"}
def h(s): return ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)
PRE = {"曜日":("ようび","youbi"),"日本":("にほん","Nihon"),"二本":("にほん","nihon"),"一本":("いっぽん","ippon"),"三本":("さんぼん","sanbon"),"四時":("よじ","yoji"),"七時":("しちじ","shichiji"),"九時":("くじ","kuji"),"四月":("しがつ","shigatsu"),"七月":("しちがつ","shichigatsu"),"九月":("くがつ","kugatsu"),"八月六日":("はちがつむいか","hachigatsu muika"),"六日":("むいか","muika"),"八日":("ようか","youka"),"二十日":("はつか","hatsuka"),"私":("わたし","watashi"),"開いています":("あいています","aite imasu"),"開いている":("あいている","aite iru"),"富士山":("ふじさん","Fujisan"),"山小屋":("やまごや","yamagoya"),"飛行機":("ひこうき","hikouki"),"東大寺":("とうだいじ","Toudaiji"),"宝物":("たからもの","takaramono"),"堂安":("どうあん","Doan"),"三回薬":("さんかい くすり","sankai kusuri"),"出島に入れる":("でじまに はいれる","Dejima ni haireru"),"鬼滅の刃":("きめつのやいば","Kimetsu no Yaiba"),"梅原大吾":("うめはらだいご","Umehara Daigo"),"浅野内匠頭":("あさのたくみのかみ","Asano Takuminokami"),"忠臣蔵":("ちゅうしんぐら","Chuushingura"),"忠義":("ちゅうぎ","chuugi"),"南アフリカ":("みなみアフリカ","Minami Afurika"),"屋久島":("やくしま","Yakushima"),"三十五日雨":("さんじゅうごにち あめ","sanjuugo nichi ame"),"羽生結弦":("はにゅうゆづる","Hanyuu Yuzuru"),"平昌":("ピョンチャン","Pyeongchang"),"白川郷":("しらかわごう","Shirakawagou"),"東レ":("トーレ","Tooree"),"一杯":("いっぱい","ippai"),"物価高":("ぶっかだか","bukkadaka"),"三対二":("さんたいに","san tai ni"),"二対一":("にたいいち","ni tai ichi"),"一対〇":("いちたいゼロ","ichi tai zero"),"日本国憲法":("にほんこくけんぽう","Nihonkoku kenpou"),"近藤麻理恵":("こんどうまりえ","Kondou Marie"),"断捨離":("だんしゃり","danshari"),"先見の明":("せんけんのめい","senken no mei"),"瀬戸内国際":("せとうちこくさい","Setouchi kokusai"),"高野山":("こうやさん","Kouyasan"),"奥之院":("おくのいん","Okunoin"),"お札":("おさつ","osatsu"),"井上尚弥":("いのうえなおや","Inoue Naoya"),"津田梅子":("つだうめこ","Tsuda Umeko"),"津田塾":("つだじゅく","Tsudajuku"),"女子英学塾":("じょしえいがくじゅく","Joshi Eigakujuku"),"空海":("くうかい","Kuukai"),"谷中":("やなか","Yanaka"),"柴又":("しばまた","Shibamata"),"浅草":("あさくさ","Asakusa"),"一日に":("いちにちに","ichinichi ni"),"四つ":("よっつ","yottsu"),"一度":("いちど","ichido"),"金剛組":("こんごうぐみ","Kongougumi"),"熊野詣":("くまのもうで","Kumano moude"),"参詣道":("さんけいみち","sankeimichi"),"一歩一歩":("いっぽいっぽ","ippo ippo"),"一歩":("いっぽ","ippo"),"山道":("やまみち","yamamichi"),"十月十日":("じゅうがつとおか","juugatsu tooka"),"約百":("やくひゃく","yaku hyaku"),"一期一会":("いちごいちえ","ichigo ichie"),"百代":("はくたい","hakutai"),"兵ども":("つわものども","tsuwamonodomo"),"夏草や":("なつくさや","natsukusa ya")}
PRE_RE = re.compile("(" + "|".join(sorted(map(re.escape, PRE), key=len, reverse=True)) + ")")
def segs(s): return [x for x in PRE_RE.split(s) if x]
KD = "〇一二三四五六七八九"
def kanjinum(n):
    out = ""
    for val, ch in ((1000, "千"), (100, "百"), (10, "十")):
        q, n = divmod(n, val)
        if q: out += ("" if q == 1 else KD[q]) + ch
    return out + (KD[n] if n else "")
def years(s):
    return re.sub(r"[〇一二三四五六七八九]{3,4}", lambda m: kanjinum(int("".join(str(KD.index(c)) for c in m.group()))) if "〇" in m.group() or len(m.group()) == 4 else m.group(), s)
def strip(s): return years(re.sub(r'\[\[|\]\]|\{\{|\}\}', '', s))
def kana(s, spaces=True):
    out = []
    words = []  # (surface, kana, pos1) oder fertige Kana-Strings
    for sg in segs(strip(s)):
        if sg in PRE: words.append(PRE[sg][0])
        else: words.extend((w.surface, w.feature.kana, w.feature.pos1) for w in tag(sg))
    for i, w in enumerate(words):
        if isinstance(w, str):
            out.append(w)
            if spaces: out.append(' ')
            continue
        sf, kn, p = w
        if HAS_KANJI.search(sf): r = h(kn or sf)
        else: r = sf
        out.append(r)
        nxt = words[i + 1][2] if i + 1 < len(words) and not isinstance(words[i + 1], str) else ''
        if spaces and p == '助詞' and nxt not in ('助詞', '補助記号', '助動詞'): out.append(' ')
        if spaces and p == '補助記号' and sf in '、。': out.append(' ')
    k = re.sub(r'\s+', ' ', ''.join(out)).strip()
    k = re.sub(r' +([、。」』）])', r'\1', k); k = re.sub(r'([「『（]) +', r'\1', k)
    return kfix(k)
KFIX = [("にっぽん","にほん"),("にぽん","にほん"),("みもと","さんぼん"),("いちぽん","いっぽん"),("ひらいて い","あいて い"),("ひらいてい","あいてい")]
RFIX = [("Nippon","Nihon"),("nippon","nihon"),("Nipon","Nihon"),("nipon","nihon"),("Mimoto","sanbon"),("mimoto","sanbon"),("ichipon","ippon"),("hiraite i","aite i"),("Hiraite i","Aite i"),("te iruto","te iru to"),("de iruto","de iru to"),("hairuto","hairu to"),("sugiruto","sugiru to")]
def kfix(s):
    for a,b in KFIX: s = s.replace(a,b)
    return s
def roma(s):
    parts = []
    for j, sg in enumerate(segs(strip(s))):
        x = PRE[sg][1] if sg in PRE else cut.romaji(sg)
        if j and x and sg not in PRE: x = x[:1].lower() + x[1:]
        parts.append(x)
    r = ' '.join(parts)
    r = re.sub(r' +([,.!?])', r'\1', r)
    r = re.sub(r'"\s+([^"]*?)\s+"', r'"\1"', r)
    for a,b in RFIX: r = r.replace(a,b)
    r = re.sub(r"(\w) tari\b", r"\1tari", r)
    r = re.sub(r"(mashita|deshita|desu|masu|masen|nai|da|ta)(ga|kedo|kara|node)\b", r"\1 \2", r)
    r = r.replace("masendeshita","masen deshita").replace("/", " ")
    r = re.sub(r"\bno de\b(?=[ ,.])", "node", r)
    r = re.sub(r"([.!?]\s+)([a-z])", lambda m: m.group(1)+m.group(2).upper(), r)
    r = re.sub(r'\bwo\b', 'o', r).replace('watakushi', 'watashi').replace('Watakushi', 'Watashi')
    r = re.sub(r'([a-z])(\d)', r'\1 \2', r)
    return r
def spaced_pair(s):
    """Oberfläche und Kana mit gleichen Bausteinen (für den Lernen-Tab)."""
    so, ko = [], []
    words = []
    for sg in segs(strip(s)):
        if sg in PRE: words.append((sg, PRE[sg][0]))
        else: words.extend((w.surface, w.feature.kana, w.feature.pos1) for w in tag(sg))
    for i, w in enumerate(words):
        if len(w) == 2:
            so.append(w[0]); ko.append(w[1].replace(' ', '')); so.append(' '); ko.append(' '); continue
        sf, kn, p = w
        so.append(sf); ko.append(h(kn or sf) if HAS_KANJI.search(sf) else sf)
        nxt = words[i + 1][2] if i + 1 < len(words) and len(words[i + 1]) == 3 else ''
        sp = (p == '助詞' and nxt not in ('助詞', '補助記号', '助動詞')) or (p == '補助記号' and sf in '、。')
        if sp: so.append(' '); ko.append(' ')
    def norm(x):
        x = re.sub(r'\s+', ' ', ''.join(x)).strip()
        x = re.sub(r' +([、。」』）])', r'\1', x); return re.sub(r'([「『（]) +', r'\1', x)
    return norm(so), kfix(norm(ko))
def fill(L):
    for v in L['v']:
        v.setdefault('k', kana(v['t'], False)); v.setdefault('r', (lambda x: x[:1].lower()+x[1:])(roma(v['t'])))
        if v.get('e'):
            et, ek2 = spaced_pair(v['e']); v.setdefault('et', et); v['ek2'] = ek2
            v.setdefault('ek', kana(v['e'])); v.setdefault('er', roma(v['e']))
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
