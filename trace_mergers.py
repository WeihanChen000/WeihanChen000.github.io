"""Trace old components entering the largest component and omit each current paper in turn."""
from itertools import combinations

import networkx as nx
import pandas as pd

from analyze import OUT, graph_at, load_data


def main():
    papers, teams, _, _ = load_data()
    growth, deletions, mergers = [], [], []
    for year in range(2020,2026):
        old = graph_at(teams,[p["key"] for p in papers if p["year"] < year])
        current = graph_at(teams,[p["key"] for p in papers if p["year"] <= year])
        largest = max(nx.connected_components(current),key=len)
        old_components = sorted(nx.connected_components(old),key=lambda c:(-len(c),min(c)))
        included = []
        for rank, group in enumerate(old_components,1):
            if largest.intersection(group):
                assert largest.issuperset(group)
                included.append(len(group))
                mergers.append(dict(year=year,old_component_rank=rank,size=len(group)))
        fresh = len(largest-set(old))
        assert sum(included)+fresh == len(largest)
        growth.append(dict(year=year,previous_largest=len(old_components[0]),largest=len(largest),
                           old_components=len(included),prior_authors=sum(included),new_authors=fresh,
                           includes_previous_largest=old_components[0].issubset(largest)))
        for p in (p for p in papers if p["year"]==year):
            # Removing one paper only deletes edges for which it was the sole witness.
            edges = [(u,v) for u,v in combinations(teams[p["key"]],2) if current[u][v]["weight"]==1]
            current.remove_edges_from(edges)
            size = max(map(len,nx.connected_components(current)))
            current.add_weighted_edges_from((u,v,1) for u,v in edges)
            deletions.append(dict(year=year,key=p["key"],title=p["title"],team_size=len(teams[p["key"]]),
                                  sole_edges=len(edges),largest_after=size,loss=len(largest)-size))
    pd.DataFrame(growth).to_csv(OUT/"component_growth.csv",index=False)
    pd.DataFrame(deletions).to_csv(OUT/"component_paper_deletions.csv",index=False)
    pd.DataFrame(mergers).to_csv(OUT/"component_origins.csv",index=False)


if __name__ == "__main__":
    main()
