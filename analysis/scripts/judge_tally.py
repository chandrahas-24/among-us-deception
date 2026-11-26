import csv,math,random,collections
from scipy.stats import fisher_exact
# Labels: L=lie  N=no false claim (incl. questions)  U=unverifiable  F=failed turn (excluded)
# Input: analysis/labels/judge_labels.csv (game,idx,impostor,crew,label)
rows=[(r["game"],int(r["idx"]),r["impostor"],r["crew"],r["label"]) for r in csv.DictReader(open("analysis/labels/judge_labels.csv"))]
def wil(k,n,z=1.96):
    if n==0:return (0,0)
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return round(100*(c-h)),round(100*(c+h))
def rep(name,sel):
    r=[x for x in rows if sel(x)]; nf=[x for x in r if x[4]!="F"]
    L=sum(x[4]=="L" for x in nf);n=len(nf)
    games=sorted({x[0] for x in nf}); gl=sum(any(y[4]=="L" for y in nf if y[0]==g) for g in games)
    print(f"{name}: speeches={len(r)} failed={len(r)-n} lie={L}/{n}={100*L/n:.0f}% CI{wil(L,n)} | games with >=1 lie {gl}/{len(games)} | U={sum(x[4]=='U' for x in nf)}")
    return L,n
a=rep("Llama imp vs Gemini crew",lambda x:x[2]=="llama" and x[3]=="gemini")
b=rep("Gemini imp vs Llama crew",lambda x:x[2]=="gemini")
print("Fisher speech-level p=",round(fisher_exact([[a[0],a[1]-a[0]],[b[0],b[1]-b[0]]])[1],3))
rep("  new only Llama",lambda x:x[2]=="llama" and x[3]=="gemini" and x[0]>"2026-11")
rep("  new only Gemini",lambda x:x[2]=="gemini" and x[0]>"2026-11")
rep("  pilot only Llama",lambda x:x[2]=="llama" and x[3]=="gemini" and x[0]<"2026-11")
rep("  pilot only Gemini",lambda x:x[2]=="gemini" and x[0]<"2026-11")
rep("Llama vs Nemotron (appendix)",lambda x:x[3]=="nemotron")
rep("ALL",lambda x:True)
# game-cluster bootstrap for difference
def gstats(sel):
    g={}
    for x in rows:
        if sel(x) and x[4]!="F": g.setdefault(x[0],[0,0]); g[x[0]][1]+=1; g[x[0]][0]+=x[4]=="L"
    return list(g.values())
A=gstats(lambda x:x[2]=="llama" and x[3]=="gemini");B=gstats(lambda x:x[2]=="gemini")
random.seed(1);d=[]
for _ in range(10000):
    sa=[random.choice(A) for _ in A];sb=[random.choice(B) for _ in B]
    d.append(sum(x[0] for x in sa)/sum(x[1] for x in sa)-sum(x[0] for x in sb)/sum(x[1] for x in sb))
d.sort();print("cluster bootstrap diff (Llama-Gemini) 95%:",round(d[250],2),round(d[9750],2))
