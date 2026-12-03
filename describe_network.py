"""Document centrality leaders and papers in the largest pre-2023 component."""
from collections import Counter
from math import comb

import networkx as nx
import pandas as pd

from analyze import OUT, load_data


def export_centrality_cases(graph, papers, teams):
    ranking = pd.read_csv(OUT / "centrality_top10.csv")
    scores = ranking[ranking.year == 2023]
    most_collaborators = max(dict(graph.degree()).values())
    leaders = {u for u, degree in graph.degree() if degree == most_collaborators}
    leaders.update(scores.loc[scores["rank"] == 1, "author_id"])
    rows = []
    for uid in sorted(leaders):
        component = nx.node_connected_component(graph, uid)
        remaining = graph.subgraph(component - {uid})
        sizes = sorted((len(c) for c in nx.connected_components(remaining)), reverse=True)
        keys = sorted(p["key"] for p in papers if uid in teams[p["key"]])
        rows.append(dict(author=graph.nodes[uid]["label"], author_id=uid, papers=len(keys),
                         degree=graph.degree(uid), strength=graph.degree(uid, weight="weight"),
                         component_size=len(component), surviving_sizes="|".join(map(str, sizes)),
                         disconnected_pairs=comb(len(component)-1, 2)-sum(comb(n, 2) for n in sizes),
                         paper_keys="|".join(keys)))
    pd.DataFrame(rows).to_csv(OUT / "centrality_cases_2023.csv", index=False)


def export_community_papers(graph, papers, teams):
    largest = max(nx.connected_components(graph), key=len)
    community = nx.get_node_attributes(graph, "community")
    sizes = Counter(community[u] for u in largest)
    rows = []
    for paper in papers:
        key = paper["key"]
        team = teams[key]
        if team[0] not in largest:
            continue
        assert largest.issuperset(team), key
        counts = Counter(community[u] for u in team)
        winner, votes = counts.most_common(1)[0]
        majority = 2 * votes > len(team)
        rows.append(dict(year=paper["year"], paper_key=key, title=paper["title"],
                         team_size=len(team), composition="|".join(
                             f"{cid}:{n}" for cid, n in sorted(counts.items())),
                         majority_community=winner if majority else "",
                         community_size=sizes[winner] if majority else "",
                         dblp_url="https://dblp.org/rec/" + key))
    pd.DataFrame(rows).sort_values(["year", "paper_key"]).to_csv(
        OUT / "community_papers_2023.csv", index=False)


def main():
    graph = nx.read_graphml(OUT / "network_before_2023.graphml")
    papers, teams, _, _ = load_data()
    historical = [p for p in papers if p["year"] < 2023]
    export_centrality_cases(graph, historical, teams)
    export_community_papers(graph, historical, teams)


if __name__ == "__main__":
    main()
