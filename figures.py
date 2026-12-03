"""Build the report figures. Run analyze.py first."""
import json
from itertools import combinations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import networkx as nx
import numpy as np
import pandas as pd
from analyze import OUT, graph_at, load_data

C = {"A":"#176b73","B":"#98523f"}
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.titlelocation":"left","savefig.facecolor":"white","figure.facecolor":"white"})
def first_plot():
    rates=pd.read_csv(OUT/"year_rates.csv")
    fig,ax=plt.subplots(figsize=(8.1,4.7),layout="constrained")
    for group,offset,label in [("A",-.16,"With a prior RecSys coauthor"),("B",.16,"Without a prior RecSys coauthor")]:
        rows=rates[rates.group==group]
        x=rows.year.to_numpy()+offset
        ax.bar(x,rows.percent,width=.28,color=C[group],label=label)
        for xx,row in zip(x,rows.itertuples()):
            ax.text(xx,row.percent+.55,f"{row.returns}/{row.n}",ha="center",fontsize=9)
    ax.set(xticks=sorted(rates.year.unique()),ylabel="Published again within two years (%)",
           xlabel="First observed RecSys research-paper year",ylim=(0,max(rates.percent)*1.38))
    ax.set_title("Repeat publication by entry cohort")
    ax.legend(loc="upper left",frameon=False,ncol=2,fontsize=9)
    fig.savefig(OUT/"01_cohort_rates.png",dpi=190)
    plt.close(fig)

def second_plot():
    cells=pd.read_csv(OUT/"standardisation_cells.csv")
    mat=cells.assign(gap=100*(cells.A_returns/cells.A_n-cells.B_returns/cells.B_n)).pivot(index="size_band",columns="year",values="gap").reindex(["2-3","4-5","6+"])
    fig,ax=plt.subplots(figsize=(7,3.7),layout="constrained")
    limit=max(abs(mat.min().min()),abs(mat.max().max())) or 1
    im=ax.imshow(mat,cmap="BrBG",vmin=-limit,vmax=limit,aspect="auto")
    for i,band in enumerate(mat.index):
        for j,year in enumerate(mat.columns):
            val=mat.loc[band,year]
            if not np.isnan(val):
                row=cells[(cells.year==year)&(cells.size_band==band)].iloc[0]
                ax.text(j,i,f"{val:+.1f} pp\n{int(row.A_returns)}/{int(row.A_n)} vs {int(row.B_returns)}/{int(row.B_n)}",
                        ha="center",va="center",color="white" if abs(val)>.59*limit else "#13202a",fontsize=9)
    ax.set(xticks=range(len(mat.columns)),xticklabels=mat.columns,yticks=range(3),
           yticklabels=["2–3 authors","4–5 authors","6+ authors"],xlabel="Entry year")
    ax.set_title("Within-team-size differences in repeat publication")
    fig.colorbar(im,ax=ax,shrink=.8,label="A minus B (percentage points)")
    fig.savefig(OUT/"02_size_by_year.png",dpi=190)
    plt.close(fig)

def network_plot():
    papers,teams,names,_=load_data()
    old_keys=[p["key"] for p in papers if p["year"]<2023]
    old=graph_at(teams,old_keys)
    parts=nx.community.louvain_communities(old,weight="weight",seed=6026)
    labels={u:i for i,c in enumerate(parts) for u in c}
    # Pick by network structure only; do not use later returns in case selection.
    candidates=[]
    for p in papers:
        if p["year"]!=2023: continue
        current=teams[p["key"]]
        prior=[u for u in current if u in old]
        if len(current)<=6 and len(set(labels[u] for u in prior))==2 and set(current)-set(prior):
            candidates.append((len(current),p["key"],p,prior))
    _,key,paper,prior=min(candidates,key=lambda r:(r[0],r[1]))
    members=set(teams[key])
    kept=members.copy()
    for u in prior:
        n=sorted(old.neighbors(u),key=lambda v:(-old[u][v]["weight"],v))
        kept.update([v for v in n if v not in members][:2])
    g=nx.Graph()
    g.add_nodes_from(sorted(kept))
    for u,v in combinations(sorted(kept),2):
        if old.has_edge(u,v):
            g.add_edge(u,v,weight=old[u][v]["weight"])
    edges=list(combinations(teams[key],2))
    layout_graph=g.copy()
    layout_graph.add_edges_from(edges)
    pos=nx.spring_layout(layout_graph,seed=6026,iterations=140,weight=None)
    fig,ax=plt.subplots(figsize=(8.8,5.6),layout="constrained")
    nx.draw_networkx_edges(g,pos,ax=ax,edge_color="#889096",width=1.6)
    nx.draw_networkx_edges(layout_graph,pos,edgelist=edges,edge_color="#a25836",style="dashed",width=1.5,ax=ax)
    groups=sorted(set(labels[u] for u in kept if u in old))
    palette=plt.get_cmap("tab10")
    for i,c in enumerate(groups):
        nodes=sorted(u for u in kept if u in old and labels[u]==c)
        nx.draw_networkx_nodes(g,pos,nodelist=nodes,node_color=[palette(i%10)],node_size=260,ax=ax)
    new=sorted(members-set(prior))
    nx.draw_networkx_nodes(g,pos,nodelist=new,node_shape="D",node_color="#5a4959",node_size=235,ax=ax)
    up={u:(x,y+.075) for u,(x,y) in pos.items()}
    nx.draw_networkx_labels(g,up,{u:names[u] for u in sorted(kept)},font_size=8,ax=ax,
                            bbox={"facecolor":"white","edgecolor":"none","alpha":.78,"pad":.2})
    ax.set_title("One 2023 paper joins two earlier coauthor communities")
    ax.legend(handles=[Line2D([],[],color="#889096",label="Earlier coauthorship"),
                       Line2D([],[],color="#a25836",ls="--",label="2023 paper"),
                       Line2D([],[],marker="D",ls="",color="#5a4959",label="Newcomer")],
              loc="lower center",ncol=3,frameon=False,fontsize=9)
    ax.margins(.26);ax.set_axis_off()
    fig.savefig(OUT/"03_entry_network.png",dpi=190)
    plt.close(fig)
    focus=[{"author":names[u],"role":"new" if u in new else "returning coauthor",
            "community_id":None if u in new else labels[u]} for u in teams[key]]
    (OUT/"network_case.json").write_text(json.dumps({"key":key,"title":paper["title"],"members":focus,
        "plot_selection":"Smallest qualifying 2023 team, tie broken by paper key. Up to two historical neighbors per prior coauthor."},ensure_ascii=False,indent=2),encoding="utf-8")

def return_partners_plot():
    counts=pd.read_csv(OUT/"return_team_patterns.csv").pivot(index="group",columns="pattern",values="n").fillna(0)
    totals=counts.sum(axis=1)
    fig,ax=plt.subplots(figsize=(8.8,3.8),layout="constrained")
    labels=["Every paper includes an entry-year peer","Some papers include an entry-year peer","No paper includes an entry-year peer"]
    styles=["#276971","#c79c51","#635b7e"]
    positions=np.arange(3)
    for group,offset in [("A",-.17),("B",.17)]:
        for j,pattern in enumerate(["repeat_peers_only","both","entirely_changed_peers_only"]):
            n=int(counts.loc[group,pattern]); pct=100*n/totals[group]
            ax.barh(positions[j]+offset,pct,height=.31,color=styles[j],alpha=1 if group=="A" else .5)
            ax.text(pct+.13,positions[j]+offset,f"{group}  {n}/{int(totals[group])}",va="center",fontsize=9)
    ax.set(yticks=positions,yticklabels=labels,xlim=(0,16),xlabel="Percentage of all newcomers in the group")
    ax.invert_yaxis()
    ax.set_title("Who published together again within two years?")
    fig.savefig(OUT/"04_return_partners.png",dpi=190)
    plt.close(fig)

def component_overview():
    papers,teams,_,_=load_data()
    old=graph_at(teams,[p["key"] for p in papers if p["year"]<2023])
    components=sorted(nx.connected_components(old),key=lambda c:(-len(c),min(c)))
    largest=nx.Graph()
    largest.add_nodes_from(sorted(components[0]))
    for u in largest:
        for v in sorted(old[u]):
            if u<v:
                largest.add_edge(u,v,weight=old[u][v]["weight"])
    groups=nx.community.louvain_communities(old,seed=6026,weight="weight")
    ordered=sorted((g for g in groups if g & components[0]),key=lambda g:(-len(g),min(g)))
    colours=plt.get_cmap("tab10").colors
    palette={u:colours[i] for i,g in enumerate(ordered) for u in g}
    fig,(left,right)=plt.subplots(1,2,figsize=(10,4.3),layout="constrained")
    pos=nx.spring_layout(largest,seed=6026,iterations=170)
    nodes=list(largest)
    nx.draw_networkx_edges(largest,pos,ax=left,alpha=.43,width=.7,edge_color="#78898d")
    nx.draw_networkx_nodes(largest,pos,nodelist=nodes,node_size=[13+4*largest.degree[u] for u in nodes],
                           node_color=[palette[u] for u in nodes],ax=left)
    left.legend(handles=[Line2D([],[],ls="",marker="o",color=colours[i],
                                label=f"{len(g)} authors") for i,g in enumerate(ordered)],
                loc="upper center",bbox_to_anchor=(.5,.01),ncol=len(ordered),
                frameon=False,fontsize=8,columnspacing=.9,handletextpad=.2)
    left.set_title(f"Largest component: {len(largest)} authors")
    left.set_axis_off()
    right.step(range(1,len(components)+1),[len(c) for c in components],where="mid",color=C["A"],lw=2)
    right.set(title=f"All {len(components)} connected components",xlabel="Component rank (largest first)",
              ylabel="Number of authors",yscale="log",ylim=(.9,len(largest)*1.2))
    right.set_yticks([1,3,10,30,90],labels=["1","3","10","30","90"])
    fig.savefig(OUT/"05_network_components.png",dpi=190)
    plt.close(fig)

def longitudinal_plots():
    risk = pd.read_csv(OUT / "return_timing.csv")
    fig, ax = plt.subplots(figsize=(7.2, 3.4), layout="constrained")
    for group, rows in risk[risk.horizon == 3].groupby("group"):
        pct = 100 * rows.cumulative_returns / rows.entrants
        ax.plot([0,*rows.lag], [0,*pct], color=C[group], marker="o",
                ls="-" if group=="A" else "--", label=f"{group} (n = {rows.entrants.iloc[0]})")
        ax.annotate(f"{pct.iloc[-1]:.1f}%", (3,pct.iloc[-1]), xytext=(7,0),
                    textcoords="offset points", color=C[group], va="center")
    ax.set(xlabel="Years since entry", ylabel="Cumulative first returns (%)",
           xticks=[0,1,2,3], xlim=(-.06,3.35), ylim=(-.5,20))
    ax.legend(frameon=False, loc="upper left")
    fig.savefig(OUT / "06_return_timing.png", dpi=190)
    plt.close(fig)

    data = pd.read_csv(OUT / "link_opportunities.csv")
    fig, ax = plt.subplots(figsize=(7.4,3.3), layout="constrained")
    same_distant = data.old_old_targets - data.cross_component - data.has_shared_neighbor
    left = np.zeros(len(data), dtype=int)
    for counts, label, colour in [(data.cross_component,"Different components","#356f77"),
                                  (same_distant,"Same component, no shared neighbour","#cda668"),
                                  (data.has_shared_neighbor,"Shared neighbour","#63567d")]:
        ax.barh(data.year, counts, left=left, color=colour, label=label,height=.62)
        for y,start,count in zip(data.year,left,counts):
            if count:
                ax.text(start+count/2,y,str(count),ha="center",va="center",
                        color="#232323" if colour=="#cda668" else "white",fontsize=9)
        left += counts.to_numpy()
    ax.set(xlabel="New coauthor pairs with both authors previously observed",yticks=data.year)
    ax.invert_yaxis()
    ax.legend(frameon=False,loc="upper left",fontsize=8,bbox_to_anchor=(0,-.19),ncol=2)
    fig.savefig(OUT / "07_new_links.png", dpi=190)
    plt.close(fig)


def control_plots():
    runs = pd.read_csv(OUT/"byline_null_runs.csv")
    years = sorted(runs.through.unique())
    fig, axes = plt.subplots(1,2,figsize=(8.8,3.3),layout="constrained")
    for ax, key, title in zip(axes,["largest","repeat_edges"],
                              ["Authors in the largest component","Pairs with repeated papers"]):
        simulated = [runs[(runs.through==y)&(runs.sweeps==10)][key] for y in years]
        ax.boxplot(simulated,showfliers=True,widths=.42,tick_labels=years)
        observed = runs[runs.sweeps==0].sort_values("through")
        ax.scatter(range(1,4),observed[key],color=C["B"],marker="D",s=32,zorder=3,label="Observed")
        ax.set(title=title,xlabel="Last year included",ylabel="Count")
        ax.legend(frameon=False,loc="upper left",fontsize=8)
    fig.savefig(OUT/"08_byline_controls.png",dpi=190)
    plt.close(fig)

    growth = pd.read_csv(OUT/"component_growth.csv")
    fig,ax = plt.subplots(figsize=(7.5,3.4),layout="constrained")
    bases = np.zeros(len(growth))
    for vals,label,colour in [(growth.previous_largest,"Previous largest component","#225e68"),
                              (growth.prior_authors-growth.previous_largest,"Other earlier components","#799e99"),
                              (growth.new_authors,"First observed this year","#ce9c62")]:
        ax.bar(growth.year,vals,bottom=bases,color=colour,label=label,width=.67)
        bases += vals.to_numpy()
    for y,n in zip(growth.year,bases):
        ax.text(y,n+12,str(int(n)),ha="center",fontsize=9)
    ax.set(ylabel="Authors in the largest component",ylim=(0,max(bases)*1.12),xticks=growth.year)
    ax.legend(frameon=False,loc="upper left",fontsize=8)
    fig.savefig(OUT/"09_component_growth.png",dpi=190)
    plt.close(fig)

    d = pd.read_csv(OUT/"title_forecast_scores.csv").query("scope=='cross_component'")
    p = pd.read_csv(OUT/"title_placebos.csv")
    fig,ax = plt.subplots(figsize=(8.0,3.4),layout="constrained")
    years = sorted(p.year.unique())
    ax.boxplot([100*p.loc[p.year==y,"average_precision"] for y in years],
               positions=years,widths=.44,showfliers=True,
               flierprops=dict(marker=".",markersize=3))
    for method,marker,colour,label in [("title_cosine","D",C["A"],"Actual title profiles"),
                                      ("constant","x",C["B"],"Constant-score baseline")]:
        part=d[d.method==method]
        ax.scatter(part.year,100*part.average_precision,marker=marker,color=colour,label=label,zorder=4)
    ax.set(ylabel="Average precision (%)",xlabel="Test year",yscale="log",xticks=years)
    ax.legend(frameon=False,fontsize=8,loc="upper right")
    fig.savefig(OUT/"10_text_placebo.png",dpi=190)
    plt.close(fig)


if __name__=="__main__":
    first_plot()
    second_plot()
    network_plot()
    return_partners_plot()
    component_overview()
    longitudinal_plots()
    control_plots()

