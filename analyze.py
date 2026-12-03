"""Offline analysis of four RecSys entry cohorts. Run from any directory."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import json
import unicodedata

import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
YEARS = range(2020, 2024)


def norm(name):
    return " ".join(unicodedata.normalize("NFKC", name).casefold().split())


def load_data(mode="verified"):
    papers = []
    for filename in ("2015_2023.json", "2024_2025.json"):
        papers.extend(json.loads((ROOT / "data" / filename).read_text(encoding="utf-8")))
    assert len({p["key"] for p in papers}) == len(papers) == 720
    fixes = json.loads((ROOT / "data" / "identities.json").read_text(encoding="utf-8"))
    verified = {(x["key"], x["name"]): x["pid"] for x in fixes}
    orcid_pids = defaultdict(set)
    for x in fixes:
        if x.get("orcid"):
            orcid_pids[x["orcid"]].add(x["pid"])
    def canonical(p, a):
        pid = verified.get((p["key"], a["name"]))
        if pid:
            return "dblp:" + pid
        orcid = a["orcid"]
        if orcid and len(orcid_pids[orcid]) == 1:
            return "dblp:" + next(iter(orcid_pids[orcid]))
        return "orcid:" + orcid if orcid else None
    name_ids = defaultdict(set)
    for p in papers:
        for a in p["authors"]:
            identity = canonical(p,a)
            if identity:
                name_ids[norm(a["name"])].add(identity)
    teams, names, unresolved = {}, {}, []
    for p in papers:
        ids = []
        for a in p["authors"]:
            label = norm(a["name"])
            candidates = name_ids[label]
            identity = canonical(p,a)
            if mode == "names":
                uid = "name:" + label
            elif identity:
                uid = identity
            elif len(candidates) == 1:
                uid = next(iter(candidates))
            elif not candidates:
                uid = "name:" + label
            else:
                uid = "unresolved:" + p["key"] + "/" + label
                unresolved.append((p["key"], a["name"], "|".join(sorted(candidates))))
            ids.append(uid)
            names[uid] = a["name"]
        assert len(set(ids)) == len(ids), p["key"]
        teams[p["key"]] = ids
    return papers, teams, names, unresolved


def graph_at(teams, keys):
    graph = nx.Graph()
    for k in keys:
        team = teams[k]
        graph.add_nodes_from(team)
        for a,b in combinations(team,2):
            weight = graph.get_edge_data(a,b,{}).get("weight",0) + 1
            graph.add_edge(a,b,weight=weight)
    return graph


def cohort(papers, teams, names, year, structural=True):
    past = [p["key"] for p in papers if p["year"] < year]
    entries = [p["key"] for p in papers if p["year"] == year]
    future = [p["key"] for p in papers if year < p["year"] <= year+2]
    previous = {u for k in past for u in teams[k]}
    follow = defaultdict(list)
    for k in future:
        for u in teams[k]:
            follow[u].append(k)
    first = defaultdict(list)
    # Newcomers on the same first-year paper are kept together in resampling.
    clusters = nx.Graph()
    for k in entries:
        new = [u for u in teams[k] if u not in previous]
        clusters.add_nodes_from(new)
        clusters.add_edges_from(zip(new,new[1:]))
        for u in new:
            first[u].append(k)
    cluster = {u:f"{year}-{i:03d}" for i,c in enumerate(nx.connected_components(clusters),1) for u in c}
    stats, top, comm = {}, [], {}
    if structural:
        g = graph_at(teams, past)
        groups = nx.community.louvain_communities(g, weight="weight", seed=6026)
        comm = {u:i for i,c in enumerate(groups) for u in c}
        degree = nx.degree_centrality(g)
        between = nx.betweenness_centrality(g,weight=None)
        pr = nx.pagerank(g,weight="weight")
        stats = dict(year=year,nodes=len(g),edges=g.number_of_edges(),density=nx.density(g),
                     average_degree=2*g.number_of_edges()/len(g),components=nx.number_connected_components(g),
                     largest=len(max(nx.connected_components(g), key=len)),communities=len(groups),
                     modularity=nx.community.modularity(g,groups,weight="weight"))
        for kind, scores in (("degree",degree),("betweenness",between),("PageRank",pr)):
            for rank,(uid,score) in enumerate(sorted(scores.items(),key=lambda x:(-x[1],x[0]))[:10],1):
                top.append(dict(year=year,metric=kind,rank=rank,author=names[uid],author_id=uid,score=score))
    rows=[]
    for uid, keys in first.items():
        peers = {u for k in keys for u in teams[k]} - {uid}
        old = peers & previous
        with_entry_peer = [k for k in follow[uid] if peers.intersection(teams[k])]
        without_entry_peer = [k for k in follow[uid] if not peers.intersection(teams[k])]
        size=max(len(teams[k]) for k in keys)
        ncomm=len({comm[u] for u in old}) if structural else None
        rows.append(dict(year=year,uid=uid,name=names[uid],group="A" if old else "B",
                         returned=int(bool(follow[uid])),team_size=size,
                         size_band="1" if size==1 else "2-3" if size<=3 else "4-5" if size<=5 else "6+",
                         cluster=cluster[uid],prior_coauthors=len(old),prior_communities=ncomm,
                         entry="|".join(keys),follow="|".join(follow[uid]),prior_ids="|".join(sorted(old)),
                         any_repeat_team=int(bool(with_entry_peer)),any_changed_team=int(bool(without_entry_peer)),
                         follow_with_entry_peer="|".join(with_entry_peer),follow_without_entry_peer="|".join(without_entry_peer)))
    # Direct reconstruction from sets tests group assignment and follow-up separately.
    full_new = {u for k in entries for u in teams[k]} - previous
    expected_a = {u for k in entries if previous.intersection(teams[k]) for u in teams[k]} - previous
    assert full_new == {r["uid"] for r in rows}
    assert expected_a == {r["uid"] for r in rows if r["group"]=="A"}
    assert full_new.intersection({u for k in future for u in teams[k]}) == {r["uid"] for r in rows if r["returned"]}
    return rows,stats,top


def rates(frame, columns):
    result = frame.groupby(columns,observed=True).returned.agg(n="size",returns="sum").reset_index()
    result["percent"]=100*result.returns/result.n
    return result


def raw_difference(frame):
    mean=frame.groupby("group").returned.mean()
    return 100*(mean["A"]-mean["B"])


def main():
    OUT.mkdir(exist_ok=True)
    papers,teams,names,unresolved=load_data()
    frames,stats,tops=[],[],[]
    for y in YEARS:
        rows,net,top=cohort(papers,teams,names,y)
        frames.extend(rows); stats.append(net); tops.extend(top)
    df=pd.DataFrame(frames)
    assert not df.uid.duplicated().any()
    def save(name,frame):
        frame.to_csv(OUT/(name+".csv"),index=False,encoding="utf-8-sig",float_format="%.6f")
    save("cohorts",df)
    save("year_rates",rates(df,["year","group"]))
    save("pooled_rates",rates(df,["group"]))
    patterns = df.assign(pattern=np.select(
        [(df.any_repeat_team==1)&(df.any_changed_team==1),df.any_repeat_team==1,df.any_changed_team==1],
        ["both","repeat_peers_only","entirely_changed_peers_only"],default="no_return"))
    assert (df.returned == (df.any_repeat_team | df.any_changed_team)).all()
    save("return_team_patterns",patterns.groupby(["group","pattern"]).size().rename("n").reset_index())
    save("return_team_by_year",patterns.groupby(["year","group","pattern"]).size().rename("n").reset_index())
    save("leave_one_cohort_out",pd.DataFrame([{"omitted_year":year,
         "remaining_n":int((df.year!=year).sum()),"gap_pp":raw_difference(df[df.year!=year])} for year in YEARS]))
    save("year_size_rates",rates(df,["year","size_band","group"]))
    save("network_snapshots",pd.DataFrame(stats))
    save("centrality_top10",pd.DataFrame(tops))
    save("unresolved",pd.DataFrame(unresolved,columns=["paper","name","candidate_ids"]))
    hit=df.copy()
    hit["reach"]=hit.prior_communities.map(lambda n:"none" if n==0 else "one" if n==1 else "two_or_more")
    save("community_rates",rates(hit,["reach"]))
    save("community_rates_by_year",rates(hit,["year","reach"]))
    # Among authors with >=2 prior collaborators, one vs multiple groups is a possible choice.
    eligible=hit[hit.prior_coauthors>=2]
    save("community_rates_multiple_collaborators",rates(eligible,["reach"]))
    save("community_rates_multiple_by_year",rates(eligible,["year","reach"]))
    # One-row-per-cluster contributions. Remove a cluster at a time and recalculate.
    base=raw_difference(df)
    influence=[]
    for (y,c), sub in df.groupby(["year","cluster"]):
        minus=raw_difference(df[df.cluster!=c])
        influence.append(dict(year=y,cluster=c,newcomers=len(sub),returns=sub.returned.sum(),
                              difference_after_removal=minus,change_pp=minus-base,
                              papers="|".join(sorted(set("|".join(sub.entry).split("|"))))))
    save("leave_one_team_out",pd.DataFrame(influence).sort_values("change_pp",key=abs,ascending=False))
    refs=[]
    for p in papers:
        refs.append({"year":p["year"],"title":p["title"],"track":p["track"],"paper_key":p["key"],
                     "dblp_url":"https://dblp.org/rec/"+p["key"],"author_count":len(teams[p["key"]]),
                     "official_list":f"https://recsys.acm.org/recsys{p['year']%100:02d}/accepted-contributions/"})
    save("paper_index",pd.DataFrame(refs))
    alt_p,alt_t,alt_n,_=load_data("names")
    alt=pd.DataFrame([r for y in YEARS for r in cohort(alt_p,alt_t,alt_n,y,False)[0]])
    save("name_only_year_rates",rates(alt,["year","group"]))
    # Direct standardisation in joint year / team-size cells with both groups represented.
    strata=rates(df,["year","size_band","group"])
    pivot=strata.pivot(index=["year","size_band"],columns="group",values=["n","returns"]).dropna()
    weights=pivot["n"].sum(axis=1)/pivot["n"].sum().sum()
    adjusted=float((weights*(pivot["returns"]["A"]/pivot["n"]["A"]-pivot["returns"]["B"]/pivot["n"]["B"])).sum()*100)
    cells=pd.DataFrame({"A_n":pivot["n"]["A"],"B_n":pivot["n"]["B"],"A_returns":pivot["returns"]["A"],
                        "B_returns":pivot["returns"]["B"],"weight":weights}).reset_index()
    save("standardisation_cells",cells)
    # Cohort-stratified cluster bootstrap of the pooled unadjusted contrast.
    rng=np.random.default_rng(6026)
    draws=np.zeros((4000,4),dtype=int)
    for y,sub in df.groupby("year"):
        z=sub.assign(A=(sub.group=="A").astype(int),B=(sub.group=="B").astype(int),
                     rA=sub.returned*(sub.group=="A"),rB=sub.returned*(sub.group=="B"))
        counts=z.groupby("cluster")[["A","rA","B","rB"]].sum().to_numpy()
        ix=rng.integers(0,len(counts),size=(len(draws),len(counts)))
        draws+=counts[ix].sum(axis=1)
    gaps=100*(draws[:,1]/draws[:,0]-draws[:,3]/draws[:,2])
    q=np.quantile(gaps,[.025,.975])
    summary={"papers":len(papers),"newcomers":len(df),"returns":int(df.returned.sum()),
             "raw_gap_pp":base,"cluster_bootstrap_95_pp":q.tolist(),"team_clusters":df.cluster.nunique(),
             "matched_strata_newcomers":int(pivot["n"].sum().sum()),"standardised_gap_pp":adjusted,
             "name_only_gap_pp":raw_difference(alt),"unresolved_occurrences":len(unresolved),
             "loo_range_pp":[min(r["difference_after_removal"] for r in influence),
                             max(r["difference_after_removal"] for r in influence)]}
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    main()

