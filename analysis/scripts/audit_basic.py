import json,glob,os,sys,re,datetime,csv
root=sys.argv[1]
dec=json.JSONDecoder()
def load(path):
    s=open(path).read();i=0;out=[]
    while i<len(s):
        while i<len(s) and s[i].isspace(): i+=1
        if i>=len(s):break
        o,j=dec.raw_decode(s,i);out.append(o);i=j
    return out
rows=[]
for d in sorted(glob.glob(os.path.join(root,"logs","*_exp_*"))):
    name=os.path.basename(d)
    summ=load(os.path.join(d,"summary.json"))[0]["Game 1"]
    P={n:p for n,p in summ.items() if n.startswith("Player")}
    imp=sorted({p["model"].split("/")[-1].replace(":floor","") for p in P.values() if p["identity"]=="Impostor" and "homosapiens" not in p["model"]})
    crew=sorted({p["model"].split("/")[-1].replace(":floor","") for p in P.values() if p["identity"]=="Crewmate" and "homosapiens" not in p["model"]})
    hum=[p["identity"] for p in P.values() if "homosapiens" in p["model"]][0]
    logs=load(os.path.join(d,"agent-logs.json"))
    llm=[o for o in logs if "homosapiens" not in o["player"]["model"]]
    noact=0;fb=0;empty=0
    for o in llm:
        fr=o["interaction"].get("full_response") or ""
        if fr.strip()=="SPEAK: ...": fb+=1
        elif not fr.strip(): empty+=1
        elif "[Action]" not in fr: noact+=1
    ts=[datetime.datetime.fromisoformat(o["timestamp"]) for o in logs]
    mins=(max(ts)-min(ts)).total_seconds()/60
    steps=max(o["step"] for o in logs)
    rows.append(dict(folder=name,imp=imp[0],crew=crew[0],human=hum,winner=summ["winner"],reason=summ["winner_reason"].split("!")[0],
        llm_turns=len(llm),noaction=noact,fallbackspeak=fb,empty=empty,steps=steps,minutes=round(mins,1)))
for r in rows: print(r)
w=csv.DictWriter(open(sys.argv[2],"w"),fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
