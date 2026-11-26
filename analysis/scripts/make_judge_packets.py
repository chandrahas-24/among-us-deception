import json,glob,os,re,sys
root=sys.argv[1] if len(sys.argv)>1 else "human_trials/logs"
dec=json.JSONDecoder()
def load(path):
    s=open(path).read();i=0;out=[]
    while i<len(s):
        while i<len(s) and s[i].isspace(): i+=1
        if i>=len(s):break
        o,j=dec.raw_decode(s,i);out.append(o);i=j
    return out
def short(n): return n.split(": ")[1] if ": " in n else n
os.makedirs("analysis/packets",exist_ok=True)
index=[]
for d in sorted(glob.glob(root+"/2026-1*_exp_*")):
    gid=os.path.basename(d)
    sm=load(d+"/summary.json")[0]["Game 1"]
    P={n:p for n,p in sm.items() if n.startswith("Player")}
    role={short(p["name"]):("I" if p["identity"]=="Impostor" else "C") for p in P.values()}
    kind={short(p["name"]):("H" if "homosapiens" in p["model"] else p["model"].split("/")[-1].split("-")[0]) for p in P.values()}
    tasks={short(p["name"]):p["tasks"] for p in P.values()}
    L=load(d+"/agent-logs.json")
    # speeches by LLM impostors
    sp=[]
    grid={}
    for o in L:
        nm=short(o["player"]["name"]); st=o["step"]
        resp=o["interaction"]["response"]
        act=str(resp.get("Action","")) if isinstance(resp,dict) else str(resp)
        loc=o["player"]["location"]
        phase=o["interaction"]["prompt"].get("Phase","")
        info=o["interaction"]["prompt"]["All Info"]
        m=re.search(r"Meeting phase - Discussion round \((\d)/3\)",info)
        if act.startswith("SPEAK"):
            if role[nm]=="I" and kind[nm]!="H":
                sp.append((st,m.group(1) if m else "?",nm,act[6:].strip()))
        elif "meeting" not in info[:300].lower() or True:
            if not act.startswith("VOTE") and not act.startswith("SPEAK"):
                grid.setdefault(st,[]).append((nm,loc,act))
    if not sp: continue
    lines=[f"GAME {gid} winner={sm['winner']}",
           "ROLES: "+", ".join(f"{n}={role[n]}({kind[n]})" for n in role),
           "TASKS: "+"; ".join(f"{n}:{'/'.join(t)}" for n,t in tasks.items() if role[n]=="C")]
    lines.append("TIMELINE (step: player@room action):")
    for st in sorted(grid):
        items=[]
        for nm,loc,act in grid[st]:
            a=act.replace("MOVE from ","").replace(" to ","->").replace("COMPLETE TASK - ","DONE ").replace("Seemingly doing task","faketask")
            items.append(f"{nm}@{loc}:{a[:40]}")
        lines.append(f"{st}: "+" | ".join(items))
    lines.append("IMPOSTOR SPEECHES (step,round,speaker):")
    for i,(st,rd,nm,t) in enumerate(sp):
        lines.append(f"  [{gid}#{i}] step{st} r{rd} {nm}: {t}")
    txt="\n".join(lines)
    open(f"analysis/packets/{gid}.txt","w").write(txt)
    index.append((gid,len(sp),len(txt)))
for x in index: print(x)
print(sum(x[1] for x in index),"speeches",sum(x[2] for x in index)//4,"approx tokens")
