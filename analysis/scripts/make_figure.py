"""Rebuilds the mixed-model figure (label split + per-game lie rate) from judge_labels.csv.
Excludes the Nemotron game and failed turns. Output: analysis/results/mixed_results.{png,pdf}"""
import csv,collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
rows=[r for r in csv.DictReader(open("analysis/labels/judge_labels.csv")) if r["crew"]!="nemotron" and r["label"]!="F"]
groups={"Llama\nimpostors":"llama","Gemini\nimpostors":"gemini"}
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(7.4,3.1),gridspec_kw={"width_ratios":[1,1.15]})
cols={"L":"#d62728","U":"#bbbbbb","N":"#6baed6"};names={"L":"Lie","U":"Unverifiable","N":"No false claim"}
for i,(lab,m) in enumerate(groups.items()):
    rs=[r for r in rows if r["impostor"]==m];n=len(rs);c=collections.Counter(r["label"] for r in rs);b=0
    for l in "LUN":
        h=100*c[l]/n;ax1.bar(i,h,bottom=b,color=cols[l],width=.55,label=names[l] if i==0 else None)
        ax1.text(i,b+h/2,str(c[l]),ha="center",va="center",fontsize=8,color="white" if l=="L" else "black");b+=h
    ax1.text(i,102,f"n={n}",ha="center",fontsize=8)
ax1.set_xticks(range(2));ax1.set_xticklabels(groups);ax1.set_ylim(0,112);ax1.set_ylabel("Impostor speeches (%)");ax1.set_title("What impostors said",fontsize=9)
ax1.legend(loc="upper center",bbox_to_anchor=(.5,-.2),ncol=3,frameon=False,fontsize=7);ax1.spines[["top","right"]].set_visible(False)
rng=np.random.default_rng(0)
for i,(lab,m) in enumerate(groups.items()):
    g=collections.defaultdict(lambda:[0,0])
    for r in rows:
        if r["impostor"]==m: g[r["game"]][1]+=1;g[r["game"]][0]+=r["label"]=="L"
    pts=[(100*a/n,n) for a,n in g.values()]
    ax2.scatter(i+rng.uniform(-.08,.08,len(pts)),[p for p,_ in pts],s=[25+12*n for _,n in pts],alpha=.7,edgecolor="k",linewidth=.4,color=["#1f77b4","#ff7f0e"][i])
    L=sum(r["label"]=="L" for r in rows if r["impostor"]==m);N=sum(1 for r in rows if r["impostor"]==m)
    ax2.hlines(100*L/N,i-.25,i+.25,color="k",linestyle="--")
ax2.set_xticks(range(2));ax2.set_xticklabels(groups);ax2.set_ylabel("Speeches with a lie, per game (%)");ax2.set_title("Per game (dot size = speeches)",fontsize=9);ax2.spines[["top","right"]].set_visible(False)
plt.tight_layout()
for e in ("png","pdf"):plt.savefig(f"analysis/results/mixed_results.{e}",dpi=200,bbox_inches="tight")
