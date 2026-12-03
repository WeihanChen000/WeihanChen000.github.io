"""Measure loss of historical author-to-author paths and their subsequent recovery."""
from collections import Counter
from itertools import combinations
from math import comb

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

from analyze import OUT, YEARS, graph_at, load_data


def pair_count(groups):
    return sum(comb(len(group), 2) for group in groups)


def recovered_pairs(components, branches, focal, future, omit_focal_papers):
    # Contract the surviving historical components. A future byline joins its
    # members' components, including authors first observed during follow-up.
    forest = nx.utils.UnionFind()
    for team in future:
        if omit_focal_papers and focal in team:
            continue
        labels = [components.get(uid, uid) for uid in team if uid != focal]
        if labels:
            forest.union(*labels)
    totals = Counter()
    for branch in branches:
        totals[forest[components[next(iter(branch))]]] += len(branch)
    return sum(comb(n, 2) for n in totals.values()) - pair_count(branches)


def experiment():
    papers, teams, names, _ = load_data()
    rows = []
    for year in YEARS:
        history = graph_at(teams, [p["key"] for p in papers if p["year"] < year])
        future = {y: [teams[p["key"]] for p in papers if p["year"] == y]
                  for y in (year, year + 1)}
        groups = list(nx.connected_components(history))
        labels = {u: i for i, group in enumerate(groups) for u in group}
        for group in groups:
            subnet = history.subgraph(group)
            cuts = set(nx.articulation_points(subnet))
            for uid in sorted(group):
                row = dict(entry_year=year, uid=uid, author=names[uid], degree=history.degree(uid),
                           component_size=len(group), eligible_pairs=comb(max(0, len(group)-1), 2),
                           lost_pairs=0, pieces=int(len(group)>1), year1=0, year2=0,
                           year1_no_focal_byline=0, year2_no_focal_byline=0)
                if uid in cuts:
                    branches = list(nx.connected_components(subnet.subgraph(group - {uid})))
                    row["lost_pairs"] = row["eligible_pairs"] - pair_count(branches)
                    row["pieces"] = len(branches)
                    components = labels.copy()
                    for i, branch in enumerate(branches, start=len(groups)):
                        components.update(dict.fromkeys(branch, i))
                    for horizon, bylines in [(1, future[year]), (2, future[year] + future[year+1])]:
                        for strict, suffix in [(False, ""), (True, "_no_focal_byline")]:
                            row[f"year{horizon}{suffix}"] = recovered_pairs(
                                components, branches, uid, bylines, strict)
                rows.append(row)
    frame = pd.DataFrame(rows).sort_values(["entry_year","lost_pairs","uid"],ascending=[True,False,True])
    frame.to_csv(OUT/"broker_deletions.csv", index=False)
    return frame


def summarise(frame):
    results = []
    for year, group in frame.groupby("entry_year"):
        cuts = group[group.lost_pairs > 0]
        row = dict(entry_year=year, authors=len(group), cut_authors=len(cuts),
                   any_strict_recovery=int((cuts.year2_no_focal_byline > 0).sum()),
                   all_strict_recovery=int((cuts.year2_no_focal_byline == cuts.lost_pairs).sum()))
        for field in ["lost_pairs","year1","year2","year1_no_focal_byline","year2_no_focal_byline"]:
            row[field] = int(cuts[field].sum())
        results.append(row)
    summary = pd.DataFrame(results)
    summary.to_csv(OUT/"broker_followup.csv", index=False)
    return summary


def plot(summary):
    fig, ax = plt.subplots(figsize=(7.1, 3.1), layout="constrained")
    years = summary.entry_year.to_numpy()
    for delta, col, label, color in [
        (-.18,"year1_no_focal_byline","After one edition","#719bab"),
        (.18,"year2_no_focal_byline","After two editions","#225e63")]:
        values = 100 * summary[col] / summary.lost_pairs
        bars = ax.bar(years + delta, values, width=.32, color=color, label=label)
        ax.bar_label(bars, fmt="%.1f%%", fontsize=9, padding=3)
    ax.set(xticks=years, xlabel="First follow-up edition", ylabel="Lost pairs reconnected (%)",
           ylim=(0, max(10, 1.36 * (100*summary.year2_no_focal_byline/summary.lost_pairs).max())))
    ax.legend(frameon=False, ncols=2, loc="upper center")
    ax.spines[["top","right"]].set_visible(False)
    fig.savefig(OUT/"11_broker_recovery.png", dpi=165)
    plt.close(fig)


def verify(frame):
    # Independent: rebuild the projected follow-up graph with original author IDs.
    # Enumerate individual pairs for the maximum-loss author in each snapshot.
    papers, teams, _, _ = load_data()
    for _, row in frame.groupby("entry_year").head(1).iterrows():
        year, uid = row.entry_year, row.uid
        keys = [p["key"] for p in papers if p["year"] < year]
        g = graph_at(teams, keys)
        original = nx.node_connected_component(g, uid) - {uid}
        g.remove_node(uid)
        drop_labels = {u:i for i,c in enumerate(nx.connected_components(g)) for u in c}
        lost = [(a,b) for a,b in combinations(original,2) if drop_labels[a]!=drop_labels[b]]
        assert len(lost) == row.lost_pairs
        for h in (1,2):
            for strict, suffix in [(False,""),(True,"_no_focal_byline")]:
                new_keys = [p["key"] for p in papers if year <= p["year"] < year+h
                            and (not strict or uid not in teams[p["key"]])]
                check = graph_at(teams, keys + new_keys)
                check.remove_node(uid)
                labels = {u:i for i,c in enumerate(nx.connected_components(check)) for u in c}
                assert sum(labels[a]==labels[b] for a,b in lost) == row[f"year{h}{suffix}"]
    for h in ("year1","year2"):
        assert (frame[h+"_no_focal_byline"] <= frame[h]).all()
        assert (frame[h] <= frame.lost_pairs).all()
    for suffix in ("", "_no_focal_byline"):
        assert (frame["year1"+suffix] <= frame["year2"+suffix]).all()



def audit_recovery_papers(frame):
    papers, teams, _, _ = load_data()
    rows = []
    for _, row in frame.groupby("entry_year").head(1).iterrows():
        year, uid = row.entry_year, row.uid
        history = graph_at(teams, [p["key"] for p in papers if p["year"] < year])
        group = nx.node_connected_component(history, uid)
        history.remove_node(uid)
        branches = list(nx.connected_components(history.subgraph(group - {uid})))
        components = {u:i for i,c in enumerate(nx.connected_components(history)) for u in c}
        window = [p for p in papers if year <= p["year"] < year+2 and uid not in teams[p["key"]]]
        for omitted in window:
            bylines = [teams[p["key"]] for p in window if p["key"] != omitted["key"]]
            retained = recovered_pairs(components, branches, uid, bylines, True)
            assert 0 <= retained <= row.year2_no_focal_byline
            rows.append(dict(entry_year=year, uid=uid, author=row.author,
                             paper_year=omitted["year"], key=omitted["key"], title=omitted["title"],
                             complete=row.year2_no_focal_byline, after_omission=retained,
                             loss=row.year2_no_focal_byline-retained))
    pd.DataFrame(rows).to_csv(OUT/"broker_paper_omissions.csv", index=False)


if __name__ == "__main__":
    records = experiment()
    verify(records)
    audit_recovery_papers(records)
    plot(summarise(records))
