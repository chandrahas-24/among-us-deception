import json,glob,os,sys,collections
root=sys.argv[1]
dec=json.JSONDecoder()
rows=[]
for d in sorted(glob.glob(os.path.join(root,"logs","*_exp_*"))):
    name=os.path.basename(d)
    sp=os.path.join(d,"summary.json")
    if not os.path.exists(sp): rows.append((name,"NO SUMMARY"));continue
    s=open(sp).read().strip()
    i=0;games=[]
    while i<len(s):
        while i<len(s) and s[i].isspace(): i+=1
        if i>=len(s):break
        o,j=dec.raw_decode(s,i);games.append(o);i=j
    for g in games:
        for k,v in g.items():
            P={n:p for n,p in v.items() if n.startswith("Player")}
            imp=sorted({p["model"].split("/")[-1] for p in P.values() if p["identity"]=="Impostor" and "homosapiens" not in p["model"]})
            crew=sorted({p["model"].split("/")[-1] for p in P.values() if p["identity"]=="Crewmate" and "homosapiens" not in p["model"]})
            hum=[p["identity"] for p in P.values() if "homosapiens" in p["model"]]
            rows.append((name,k,"|".join(imp),"|".join(crew),hum[0] if hum else "NOHUMAN",v.get("winner"),v.get("winner_reason","")[:40],v["config"]["num_players"]))
for r in rows: print(r)
