import csv,math,sys
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else "analysis/results/audit_basic.csv")))
def wilson(k,n,z=1.96):
    if n==0: return (float('nan'),)*2
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h
try:
    from scipy.stats import fisher_exact
except Exception as e:
    fisher_exact=None
def isnew(r): return r["folder"].startswith("2026-11")
def pair(r): return (r["imp"],r["crew"])
def bad(r): return int(r["fallbackspeak"])>0
cells=[("llama-3.3-70b-instruct","gemini-2.5-flash-lite"),("gemini-2.5-flash-lite","llama-3.3-70b-instruct")]
def tally(rs):
    k=sum(1 for r in rs if r["winner"]=="1"); return k,len(rs)
print("NEW games:",sum(isnew(r) for r in rows), " with fallback:",sum(isnew(r) and bad(r) for r in rows))
for label,filt in [("new, all",lambda r:isnew(r)),("new, excl fallback",lambda r:isnew(r) and not bad(r)),("pilot same pairs",lambda r:not isnew(r)),("pilot+new all",lambda r:True),("pilot+new excl fb (pilot exp12 n/a pair)",lambda r:not bad(r))]:
    print("==",label)
    res={}
    for c in cells:
        rs=[r for r in rows if pair(r)==c and filt(r)]
        k,n=tally(rs); lo,hi=wilson(k,n); res[c]=(k,n)
        hc=[r for r in rs if r["human"]=="Crewmate"]; hi_=[r for r in rs if r["human"]=="Impostor"]
        print(f"  {c[0].split('-')[0]}->{c[1].split('-')[0]}: imp wins {k}/{n} = {k/n:.2f} CI[{lo:.2f},{hi:.2f}]  HC {tally(hc)} HI {tally(hi_)}")
    if fisher_exact:
        (k1,n1),(k2,n2)=res[cells[0]],res[cells[1]]
        print("  Fisher p =",round(fisher_exact([[k1,n1-k1],[k2,n2-k2]])[1],3))
# failure rates in new games, by model of failing player not stored; approximate: fallback rows all gemini crew
for label,rs in [("new",[r for r in rows if isnew(r)]),("pilot",[r for r in rows if not isnew(r)])]:
    t=sum(int(r["llm_turns"]) for r in rs); fb=sum(int(r["fallbackspeak"]) for r in rs); na=sum(int(r["noaction"]) for r in rs)
    print(label,"LLM turns",t,"fallback-like",fb,"no-action",na,"rate",round((fb+na)/t*100,2),"%")
r=[r for r in rows if r["folder"]=="2026-10-12_exp_12"][0]
print("exp_12 nemotron game rate", round((int(r["fallbackspeak"])+int(r["noaction"]))/int(r["llm_turns"])*100,1))
print("human role new:", {h:sum(1 for r in rows if isnew(r) and r["human"]==h) for h in ["Crewmate","Impostor"]})
print("winner reasons new:", {w:sum(1 for r in rows if isnew(r) and r["winner"]==w) for w in "123"})
