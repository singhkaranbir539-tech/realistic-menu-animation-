import json, re
HL={"fifth","dimension","dimensions","zero","line","square","depth","three-dimensional","einstein","time","four-dimensional","spacetime","gravity","kaluza","klein","electromagnetism","curled","cable","ant","surface","additional","direction","extra","particle","collisions","experiments","confirmed","bigger","perceive"}
BUDGET=9.7
out=[]; timing=[]
for i in range(6):
    d=json.load(open(f"vo{i+1}.json")); al=d["align"]
    chars=al["characters"]; st=al["character_start_times_seconds"]; en=al["character_end_times_seconds"]
    end=en[-1]; f=max(1.0,end/BUDGET); off=i*10+(0.05 if i==0 else 0.12)
    timing.append({"i":i+1,"tempo":f,"offset":off,"dur":end/f})
    # words in tts text
    words=[]; cur=""; s0=None
    for c,a,b in zip(chars,st,en):
        if c==" ":
            if cur: words.append((cur,s0,pe)); cur=""
            continue
        if not cur: s0=a
        cur+=c; pe=b
    if cur: words.append((cur,s0,pe))
    disp=d["display"].split()
    assert len(disp)==len(words),(disp,words)
    W=[(dw, off+w[1]/f, off+w[2]/f) for dw,w in zip(disp,words)]
    sents=[]; cur=[]
    for w in W:
        cur.append(w)
        if w[0][-1] in ".?": sents.append(cur); cur=[]
    if cur: sents.append(cur)
    MX=9
    def split(se):
        n=len(se)
        if n<=MX: return [se]
        cands=[k+1 for k in range(n-1) if se[k][0][-1]==',']
        if cands:
            k=min(cands,key=lambda k:abs(k-n/2)); return split(se[:k])+split(se[k:])
        hint={"to","with","into","could","when","through","producing"}
        hc=[k for k in range(3,n-2) if se[k][0].lower() in hint and k<=7 and n-k<=MX]
        if hc:
            k=min(hc,key=lambda k:abs(k-n/2)); return split(se[:k])+split(se[k:])
        m=-(-n//7); size=-(-n//m)
        return [se[j:j+size] for j in range(0,n,size)]
    for se in sents: out.extend(split(se))
res=[]
for k,ph in enumerate(out):
    s=ph[0][1]-0.08; e=ph[-1][2]+0.35
    res.append({"s":s,"e":e,"w":[[w[0], re.sub(r"[^a-z\-]","",w[0].lower()) in HL] for w in ph]})
for k in range(len(res)-1):
    res[k]["e"]=min(res[k]["e"],res[k+1]["s"]-0.02)
json.dump(res,open("subs.json","w"),indent=0)
json.dump(timing,open("timing.json","w"),indent=1)
for r in res: print(round(r["s"],2),round(r["e"],2)," ".join(w for w,_ in r["w"]))
print(timing)
