import json, numpy as np
W=json.load(open('words_kk.json')); T=json.load(open('text.json'))
assert len(W)==len(T), (len(W),len(T))
phrases=[]
for seg,txt in zip(W,T):
    ww=[w for w in seg['words'] if w[0]]
    # whisper char axis
    cs=[];pos=0
    for w,s,e in ww:
        L=max(1,len(w)); cs.append((pos,pos+L,s,e)); pos+=L+1
    tot=pos-1
    def t_at(f):  # f in [0,1] fraction of chars -> time
        c=f*tot
        for a,b,s,e in cs:
            if c<=b: return s+(e-s)*max(0,(c-a))/max(1,(b-a))
        return cs[-1][3]
    groups=[g.split() for g in txt.split('|')]
    mine=[x for g in groups for x in g]
    L2=sum(len(x.strip('*')) for x in mine)+len(mine)-1
    p=0;k=0;out=[]
    for g in groups:
        ph=[]
        for x in g:
            key=x.startswith('*'); x=x.lstrip('*'); n=len(x)
            s=t_at(p/L2); e=t_at((p+n)/L2); p+=n+1
            ph.append({"w":x,"s":round(s,3),"e":round(e,3),"key":key})
        out.append(ph)
    # fix 'million ǵa' -> 'millionǵa' glue
    for ph in out:
        for i in range(len(ph)-1,0,-1):
            if ph[i]['w']=='ǵa':
                ph[i-1]['w']+='ǵa'; ph[i-1]['e']=ph[i]['e']; del ph[i]
    phrases+=out
for ph in phrases:
    print(f"{ph[0]['s']:6.2f}-{ph[-1]['e']:6.2f}  "+"  ".join(("*" if w['key'] else "")+w['w']+f"@{w['s']:.2f}" for w in ph))
json.dump(phrases,open('phrases.json','w'),ensure_ascii=False,indent=0)
