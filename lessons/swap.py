import json,sys
# usage in python: swap(lesson, old_t, new_vocab, old_mark, review_mark, new_text_old, new_text_new)
def swap(l, old_t, nv, old_mark, rev_mark, find, repl):
    for i,v in enumerate(l['v']):
        if v['t']==old_t: l['v'][i]=nv; break
    else: raise SystemExit('vocab not found '+old_t)
    assert old_mark in l['text'], old_mark
    l['text']=l['text'].replace(old_mark,rev_mark,1)
    assert find in l['text'], find
    l['text']=l['text'].replace(find,repl,1)
