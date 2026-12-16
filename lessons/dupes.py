import json,re,sys,collections
lang=sys.argv[1] if len(sys.argv)>1 else 'en'
d=json.load(open(f'{lang}.json'))
def key(t):
    t=t.lower()
    t=re.sub(r"\(.*?\)","",t)
    for w in ["to ","a ","an ","the "]:
        if t.startswith(w): t=t[len(w):]
    t=re.sub(r"\b(something|someone's|someone|one's|oneself|one)\b","",t)
    return " ".join(t.split())
seen=collections.defaultdict(list)
for l in d:
    for v in l['v']: seen[key(v['t'])].append(l['n'])
for k,ns in seen.items():
    if len(ns)>1: print(ns,k)
# also loose: core word overlap of 2+ content words
items=[(key(v['t']),l['n']) for l in d for v in l['v']]
for i,(a,na) in enumerate(items):
    for b,nb in items[i+1:]:
        if a!=b and na!=nb and (re.search(r'\b'+re.escape(a)+r'\b',b) or re.search(r'\b'+re.escape(b)+r'\b',a)):
            print('~',na,a,'|',nb,b)
