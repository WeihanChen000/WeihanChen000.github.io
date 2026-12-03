"""Stress-test three bylines whose DBLP profile is now confirmed."""
from itertools import product
import pandas as pd
from analyze import YEARS, OUT, cohort, load_data, norm, raw_difference

papers,teams,names,_=load_data()
choices=[]
confirmed="dblp:54/4089-7"
for suffix in ("SeoHYL17","ChenLWY21","ChenLZHYZY22"):
    key="conf/recsys/"+suffix
    assert confirmed in teams[key]
    local="unresolved:"+key+"/hao yang"
    choices.append((key,confirmed,[local,confirmed,"dblp:54/4089-45","other:hao yang"]))
results=[]
for assignment in product(*(options for _,_,options in choices)):
    copied=dict(teams)
    overrides=dict(names)
    for (key,local,_),new in zip(choices,assignment):
        copied[key]=[new if uid==local else uid for uid in copied[key]]
        overrides[new]=names[local]
    rows=pd.DataFrame([r for year in YEARS for r in cohort(papers,copied,overrides,year,False)[0]])
    results.append({"scenario":len(results)+1,"assignment":"|".join(assignment),"newcomers":len(rows),
                    "returning":int(rows.returned.sum()),"raw_gap_pp":raw_difference(rows)})
pd.DataFrame(results).to_csv(OUT/"identity_scenarios.csv",index=False,encoding="utf-8-sig")
print(pd.DataFrame(results)[["newcomers","returning","raw_gap_pp"]].agg(["min","max"]).to_string())

