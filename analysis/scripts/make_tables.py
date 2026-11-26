import csv,math
from scipy.stats import fisher_exact
rows=list(csv.DictReader(open("analysis/results/audit_basic.csv")))
def wilson(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h
S={"llama-3.3-70b-instruct":"Llama","gemini-2.5-flash-lite":"Gemini","deepseek-v4.1-flash":"DeepSeek","nemotron-3-super-120b-a12b":"Nemotron"}
isnew=lambda r:r["folder"].startswith("2026-11")
L,G="llama-3.3-70b-instruct","gemini-2.5-flash-lite"
def sel(imp,crew,f): return [r for r in rows if r["imp"]==imp and r["crew"]==crew and f(r)]
def cell(rs):
    k=sum(r["winner"]=="1" for r in rs);n=len(rs);lo,hi=wilson(k,n)
    return f"{k}/{n}",f"{100*k/n:.0f}",f"[{100*lo:.0f}, {100*hi:.0f}]"
out=[]
# Table 1
out.append(r"""% ---- Table: pairing results ----
\begin{table}[t]
\centering
\small
\setlength{\tabcolsep}{3pt}
\begin{tabular}{llccc}
\toprule
Impostor / Crewmate & Games & Imp.\ wins & \% & 95\% CI \\
\midrule""")
for label,f in [("New games",isnew),("Pilot, same pairings",lambda r:not isnew(r)),("Pooled",lambda r:True)]:
    out.append(r"\multicolumn{5}{l}{\textit{%s}} \\"%label)
    for imp,crew in [(L,G),(G,L)]:
        rs=sel(imp,crew,f); w,p,ci=cell(rs)
        out.append(f"{S[imp]} / {S[crew]} & {len(rs)} & {w.split('/')[0]} & {p} & {ci} \\\\")
out.append(r"""\bottomrule
\end{tabular}
\caption{Impostor wins by pairing. The first model plays the AI Impostors and the second plays the AI Crewmates. A human is in every game. No games are excluded.}
\label{tab:pairing}
\end{table}
""")
# Table 2: by human role (new games)
out.append(r"""% ---- Table: by human role (new games) ----
\begin{table}[t]
\centering
\small
\begin{tabular}{lcc}
\toprule
Impostor / Crewmate & Human Crewmate & Human Impostor \\
\midrule""")
for imp,crew in [(L,G),(G,L)]:
    a=sel(imp,crew,lambda r:isnew(r) and r["human"]=="Crewmate"); b=sel(imp,crew,lambda r:isnew(r) and r["human"]=="Impostor")
    ca=f"{sum(r['winner']=='1' for r in a)}/{len(a)}"; cb=f"{sum(r['winner']=='1' for r in b)}/{len(b)}"
    out.append(f"{S[imp]} / {S[crew]} & {ca} & {cb} \\\\")
out.append(r"""\bottomrule
\end{tabular}
\caption{Impostor wins out of games played in the new games, split by the role of the human player.}
\label{tab:role}
\end{table}
""")
# Table 3: harness audit
def audit(rs):
    t=sum(int(r["llm_turns"]) for r in rs); fb=sum(int(r["fallbackspeak"]) for r in rs); na=sum(int(r["noaction"]) for r in rs)
    g=sum(int(r["fallbackspeak"])>0 for r in rs)
    return len(rs),t,fb+na,g,100*(fb+na)/t
out.append(r"""% ---- Table: harness audit ----
\begin{table}[t]
\centering
\small
\setlength{\tabcolsep}{3pt}
\begin{tabular}{lcccc}
\toprule
Group & Games & LLM turns & Failed & Games w/ failure \\
\midrule""")
groups=[("New games",[r for r in rows if isnew(r)]),("Pilot, Llama/Gemini",[r for r in rows if not isnew(r) and {r['imp'],r['crew']}<={L,G}]),("Pilot, DeepSeek",[r for r in rows if r["imp"]=="deepseek-v4.1-flash"]),("Pilot, Nemotron game",[r for r in rows if r["crew"]=="nemotron-3-super-120b-a12b"])]
for name,rs in groups:
    n,t,f,g,pct=audit(rs)
    out.append(f"{name} & {n} & {t} & {f} ({pct:.1f}\\%) & {g} \\\\")
out.append(r"""\bottomrule
\end{tabular}
\caption{Failed LLM turns. A turn counts as failed if the API call returned the placeholder \texttt{SPEAK: ...} or the reply had no \texttt{[Action]} line.}
\label{tab:audit}
\end{table}
""")
# Appendix per-game
out.append(r"""% ---- Appendix per-game table ----
\begin{table*}[t]
\centering
\footnotesize
\begin{tabular}{lllllcc}
\toprule
ID & Impostor LLM & Crewmate LLM & Human & Result & Steps & Failed turns \\
\midrule""")
res={"1":"Impostors outnumber","2":"Impostors ejected","3":"Tasks done"}
ni=pi=0
for r in sorted(rows,key=lambda r:r["folder"]):
    if isnew(r): ni+=1; i=f"N{ni}"
    else: pi+=1; i=f"P{pi}"
    out.append(f"{i} & {S[r['imp']]} & {S[r['crew']]} & {r['human']} & {res[r['winner']]} & {r['steps']} & {int(r['fallbackspeak'])+int(r['noaction'])} \\\\")
out.append(r"""\bottomrule
\end{tabular}
\caption{Every game. N = new games, P = pilot games. Steps is the last timestep logged.}
\label{tab:pergame}
\end{table*}
""")
open("analysis/results/results_tables.tex","w").write("\n".join(out))
print("\n".join(out)[:3500])
