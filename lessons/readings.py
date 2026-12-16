import json,sys,os,re,fugashi
t=fugashi.Tagger(); HK=re.compile(r'[一-龯々]')
def h(s): return ''.join(chr(ord(c)-0x60) if 'ァ'<=c<='ヶ' else c for c in s)
ap='ja-raw/approved.json'; A=set(json.load(open(ap))) if os.path.exists(ap) else set()
new=[]
for f in sys.argv[1:]:
    for L in json.load(open(f)):
        strs=[L['text']]+[v['t'] for v in L['v']]+[v.get('e','') for v in L['v']]+[a for x in L['tasks'] for a in x.get('a',[])]
        for s in strs:
            for w in t(re.sub(r'\[\[|\]\]|\{\{|\}\}','',s)):
                if HK.search(w.surface):
                    k=w.surface+'='+h(w.feature.kana or '?')
                    if k not in A: A.add(k); new.append(k)
print(' '.join(new))
json.dump(sorted(A),open(ap,'w'),ensure_ascii=False)
