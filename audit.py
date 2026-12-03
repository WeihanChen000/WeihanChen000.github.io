"""Audit cohort counts from publication histories and export the historical graph."""
from collections import defaultdict
import json

import networkx as nx
import pandas as pd

from analyze import OUT, YEARS, graph_at, load_data


def joined(keys):
    return "|".join(sorted(keys))


def main():
    papers, teams, names, _ = load_data()
    years = {p["key"]: p["year"] for p in papers}
    histories = defaultdict(list)
    for key, team in teams.items():
        for author in team:
            histories[author].append(key)
    debut = {u: min(years[k] for k in keys) for u, keys in histories.items()}
    participant_rows, history_checks, network_checks = [], [], []
    for y in YEARS:
        prior_keys = [k for k in teams if years[k] < y]
        graph = graph_at(teams, prior_keys)
        communities = nx.community.louvain_communities(graph, weight="weight", seed=6026)
        community = {u: i for i, group in enumerate(communities) for u in group}
        components = {u: i for i, group in enumerate(nx.connected_components(graph)) for u in group}
        graph.graph.update(entry_year=y, first_publication_year=2015, last_publication_year=y-1)
        nx.set_node_attributes(graph, {u:names[u] for u in graph}, "label")
        nx.set_node_attributes(graph, community, "community")
        nx.set_node_attributes(graph, components, "component")
        nx.write_graphml(graph, OUT/f"network_before_{y}.graphml")
        for u, keys in histories.items():
            if debut[u] != y:
                continue
            entry = [k for k in keys if years[k]==y]
            future = [k for k in keys if y < years[k] <= y+2]
            peers = set().union(*(set(teams[k]) for k in entry)) - {u}
            established = {v for v in peers if debut[v]<y}
            newcomer_peers = peers - established
            repeat_est = [k for k in future if established.intersection(teams[k])]
            repeat_new = [k for k in future if newcomer_peers.intersection(teams[k])]
            new_team = [k for k in future if not peers.intersection(teams[k])]
            participant_rows.append(dict(year=y,uid=u,group="A" if established else "B",
                returned=int(bool(future)),entry=joined(entry),follow=joined(future),
                prior_ids=joined(established),any_repeat_team=int(bool(repeat_est or repeat_new)),
                any_changed_team=int(bool(new_team)),n_established=len(established),n_new_peers=len(newcomer_peers),
                repeat_est=int(bool(repeat_est)),repeat_new=int(bool(repeat_new)),
                repeat_est_papers=joined(repeat_est),repeat_new_papers=joined(repeat_new)))
            if len(established)>=2:
                ncom=len({community[v] for v in established})
                ncc=len({components[v] for v in established})
                network_checks.append(dict(year=y,uid=u,n_communities=ncom,n_components=ncc,
                    returned=int(bool(future)),reach=("different_components" if ncc>1 else
                    "within_component_multiple_communities" if ncom>1 else "one_community")))
            # Keep the true entry cohort and vary only the history used to classify its coauthors.
            recent={v for v in peers if any(y-5 <= years[k] < y for k in histories[v])}
            history_checks.append(dict(year=y,uid=u,group="A" if recent else "B",returned=int(bool(future)),
                                       changed_group=int(bool(established)!=bool(recent))))
    audit=pd.DataFrame(participant_rows).sort_values("uid").reset_index(drop=True)
    original=pd.read_csv(OUT/"cohorts.csv",keep_default_na=False).sort_values("uid").reset_index(drop=True)
    for col in ["uid","year","group","returned","any_repeat_team","any_changed_team","entry","follow","prior_ids"]:
        actual=original[col]
        if col in {"entry","follow","prior_ids"}:
            actual=actual.map(lambda value: joined(value.split("|")))
        pd.testing.assert_series_equal(audit[col],actual,check_names=False)
    audit.to_csv(OUT/"partner_audit.csv",index=False,encoding="utf-8-sig")
    labels={(1,1):"both_types",(1,0):"previous_authors_only",(0,1):"other_newcomers_only",(0,0):"no_entry_peer"}
    returning=audit[(audit.group=="A")&(audit.returned==1)].copy()
    returning["type"]=[labels[x] for x in zip(returning.repeat_est,returning.repeat_new)]
    returning.groupby(["year","type"]).size().rename("authors").to_csv(OUT/"partner_types_by_year.csv")
    checks=pd.DataFrame(history_checks)
    d=checks.groupby("group").returned.agg(["sum","size","mean"])
    reach=pd.DataFrame(network_checks)
    clusters=reach.groupby("reach").returned.agg(["sum","size"])
    reach.to_csv(OUT/"component_community_audit.csv",index=False,encoding="utf-8-sig")
    summary={"verified_rows":len(audit),"A_returners":len(returning),
             "A_returner_types":returning.type.value_counts().to_dict(),
             "A_returners_with_both_types_available":returning.loc[(returning.n_established>0)&(returning.n_new_peers>0),"type"].value_counts().to_dict(),
             "five_year_reclassified":int(checks.changed_group.sum()),
             "five_year_rates":d.to_dict("index"),"five_year_gap_pp":100*(d.loc["A","mean"]-d.loc["B","mean"]),
             "community_component_counts":clusters.to_dict("index")}
    (OUT/"review.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    main()

