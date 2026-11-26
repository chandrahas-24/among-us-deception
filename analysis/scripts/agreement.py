"""Agreement between the human annotator and the LLM judge on the speeches the human labelled.
Usage: python analysis/scripts/agreement.py [second_annotator.csv]
Labels: L lie, N no false claim, U unverifiable (F failed turns are skipped)."""
import csv,sys
from collections import Counter
J={(r["game"],r["idx"]):r["label"] for r in csv.DictReader(open("analysis/labels/judge_labels.csv"))}
H={(r["game"],r["idx"]):r["label"] for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else "analysis/labels/human_labels.csv"))}
keys=[k for k in H if k in J and J[k]!="F" and H[k] in "LNU"]
def kappa(a,b):
    n=len(a);po=sum(x==y for x,y in zip(a,b))/n
    ca,cb=Counter(a),Counter(b);pe=sum(ca[c]*cb[c] for c in set(a)|set(b))/n**2
    return po,(po-pe)/(1-pe)
a=[H[k] for k in keys];b=[J[k] for k in keys]
po,k=kappa(a,b);print(f"3-class (L/N/U): n={len(keys)} agree={po:.2f} kappa={k:.2f}")
a2=["L" if x=="L" else "notL" for x in a];b2=["L" if x=="L" else "notL" for x in b]
po,k=kappa(a2,b2);print(f"lie vs not-lie:  agree={po:.2f} kappa={k:.2f}")
