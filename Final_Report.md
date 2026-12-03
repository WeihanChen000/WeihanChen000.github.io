# Returning to RecSys
## Returning authors, persistent teams and new collaborations

DSC6026 Social Network Analysis | Final project

Between 2020 and 2023, 761 authors appeared for the first time in our RecSys sample. Within two years, 55 of the 378 who entered with a previous RecSys author published again, compared with 36 of the other 383. That gap of 5.15 percentage points had a team-clustered 95% interval from −1.81 to +11.71 points. Many returning authors kept a first-year partner. At the scale of the conference, a small number of papers could also change which teams had a path to one another. We trace one such change to three bylines across two editions.

### Research question and data

We ask who returns to RecSys and which of their first collaborations survive. To place these individual histories in the wider conference, we trace papers that join previously separate groups and test how well earlier coauthorship and paper titles anticipate new ties.

The dataset contains 720 main-track research papers from the ACM Conference on Recommender Systems, 2015–2025. Inclusion followed each year's official list of regular research, full/long and short papers. Separately listed industry, reproducibility, demo, workshop, tutorial, doctoral and late-breaking contributions were excluded. DBLP proceedings supplied the published titles, author bylines and paper keys. Each retained paper has a link to both source catalogues in the accompanying index [1–3].

| Years | Annual numbers of included papers |
|---|---|
| Historical period, 2015–2019 | 50, 51, 46, 70, 76 |
| Entry cohorts, 2020–2023 | 65, 49, 39, 95 |
| Additional follow-up, 2024–2025 | 97, 82 |

### Who counts as a newcomer?

For an entry year t, an author is new if they have no included paper from 2015 through t−1. Group A has at least one coauthor with a previous eligible publication on any paper in year t. Group B has none, including authors who publish alone. A return is at least one eligible paper in t+1 or t+2. Each author enters once. Publication elsewhere or at RecSys before 2015 is outside this definition.

---

## The collaboration network before entry

Each node represents an author. An undirected edge joins two authors who signed the same eligible paper. Edge weight counts shared papers. A single-author paper contributes a node even when that author has no edges. Four historical snapshots use only papers published before the corresponding entry year.

| Entry year | Nodes | Edges | Density | Mean degree | Components | Largest |
|---|---|---|---|---|---|---|
| 2020 | 823 | 1,579 | 0.00467 | 3.84 | 166 | 45 |
| 2021 | 1,001 | 2,064 | 0.00412 | 4.12 | 185 | 60 |
| 2022 | 1,140 | 2,465 | 0.00380 | 4.32 | 192 | 90 |
| 2023 | 1,258 | 2,772 | 0.00351 | 4.41 | 203 | 94 |

Mean degree rose from 3.84 to 4.41 as the number of possible pairs grew faster than the number of edges. Before the 2023 cohort, the largest component contained 94 of 1,258 authors (7.5%). The remaining authors had no observed path to this group.

![Figure 1. The largest pre-2023 component and the size distribution across all 203 components. Node size represents degree; colours identify weighted Louvain communities.](results/05_network_components.png)

### Who is central, and in what sense?

Yongfeng Zhang and Ed H. Chi tied for highest degree with 32 collaborators each. Qian Zhao had 22, yet ranked first by unweighted betweenness (0.00318). Chi and Zhao belonged to the same 94-author component. Removing Chi left all 93 other authors connected. Removing Zhao split them into groups of 51, 33, 6 and 3. Of the 4,278 remaining author pairs, 2,457 then had no path between them. This calculation holds all other recorded ties fixed. Julian J. McAuley led weighted PageRank (0.00449), which also accounts for the strength of ties and the scores of neighbours.

---

## What a cross-community paper connects

Weighted Louvain detection on the pre-2023 graph produced 205 communities across 203 connected components. The number and high modularity (0.974) need to be read against this fragmentation. Community labels are local to each annual snapshot.

The 2023 paper by Sheshera Mysore, Andrew McCallum and Hamed Zamani illustrates the distinction [4]. Mysore first appears in the observed RecSys research track that year. McCallum's earlier RecSys record includes work on deep text recommendations; Zamani's includes work on semantic profiles for text recommendation [5, 6]. Their teams had overlapping subject matter even though no path linked the two authors in the historical graph. Their 2023 paper added a direct coauthorship edge between them as well as edges to Mysore. The byline identifies what became connected, but cannot identify who introduced the collaborators.

![Figure 2. Solid edges show selected earlier ties. Dashed edges join the authors of the 2023 paper. A diamond marks a newcomer. The case was chosen by team size and paper key, without using subsequent publication.](results/03_entry_network.png)

Among 190 newcomers with at least two previously published coauthors, 17/113 returned when all those coauthors belonged to one historical community. The corresponding count was 9/77 when they spanned communities. All 77 also spanned disconnected components. There were no cases crossing communities solely within one component, so this dataset cannot separate a within-component community-boundary association from a cross-component association.

---

## What do the three communities publish?

The colours in Figure 1 partition the largest component by coauthorship. To interpret them, we examined all 38 eligible papers signed by its members from 2015 through 2022. Each paper was assigned to the community containing more than half its authors. All 38 had a strict majority, so each appears once. The descriptions below come from publication titles. The algorithm used only collaboration ties.

| Research visible in the paper titles | Authors | Papers |
|---|---|---|
| User choice, behaviour and explanations | 36 | 18 |
| Ranking, sampling and bias in estimation | 33 | 7 |
| Recommendation across application settings | 25 | 13 |

The 36-author community includes papers on letting users choose an algorithm (2015), interpreting inaction (2018) and giving users control over related recommendations (2020). Two papers on privacy in bandit algorithms broaden its scope. In the 33-author community, two 2019 papers study ranking the next video and correcting sampling bias in a large item catalogue. A 2020 paper examines how survey response affects estimates of user satisfaction.

The 25-author community spans several applications. One 2015 paper uses context to recommend events. Two papers from 2019 and 2020 recommend items in multiplayer games, and a 2021 paper studies interfaces for people with different eating goals. A single topic label would obscure this range.

### A bridge visible in two bylines

In 2018, Qian Zhao signed a paper on user inaction with F. Maxwell Harper, Joseph A. Konstan and two other members of the 36-author community [8]. That same year, Zhao worked on item classification with six members of the 33-author community, including Ed H. Chi [9]. Zhao's own publication list confirms both bylines [10]. The classification paper belongs to the 33-author group under the majority rule, while Zhao belongs to the 36-author group.

[8] Zhao et al. (2018). Interpreting user inaction in recommender systems. https://dblp.org/rec/conf/recsys/ZhaoWAHK18

[9] Zhao et al. (2018). Categorical-attributes-based item classification for recommender systems. https://dblp.org/rec/conf/recsys/ZhaoCCJBBC18

[10] Qian Zhao. Author's publication list. https://will-qianzhao.github.io/publication/

---

## Who returns and who returns together?

| Entry year | A: with prior author | B: without prior author | A minus B |
|---|---|---|---|
| 2020 | 5/88 (5.7%) | 6/90 (6.7%) | −1.0 pp |
| 2021 | 12/70 (17.1%) | 8/69 (11.6%) | +5.5 pp |
| 2022 | 8/56 (14.3%) | 8/62 (12.9%) | +1.4 pp |
| 2023 | 30/164 (18.3%) | 14/162 (8.6%) | +9.7 pp |
| Pooled | 55/378 (14.6%) | 36/383 (9.4%) | +5.15 pp |

The pooled estimate weights newcomers equally. A percentage-point difference is calculated from the original counts before rounding. To trace the observed difference to particular relationships, each returning author's follow-up papers were compared with the union of their first-year coauthors.

| Follow-up publication pattern | A counts / all A | B counts / all B |
|---|---|---|
| Every follow-up includes at least one first-year peer | 46/378 (12.2%) | 20/383 (5.2%) |
| Some include a first-year peer and some do not | 5/378 (1.3%) | 3/383 (0.8%) |
| No follow-up includes any first-year peer | 4/378 (1.1%) | 13/383 (3.4%) |

The largest positive difference occurs where every follow-up retains at least one first-year peer. A different outcome, publishing at least once without any first-year peer, gives 9/378 (2.4%) versus 16/383 (4.2%). A later solo publication qualifies for this outcome. A new byline at this conference does not establish that the collaborators first met during the study.

### Which original relationships persisted?

Of the 55 returning A authors, 21 reappeared with previously published first-year peers only, 12 with first-year newcomer peers only, 18 with both types and 4 with neither type. These mutually exclusive categories summarise all follow-up papers for each person. They permit collaboration with additional authors. In total, 39/55 returning A authors (70.9%) reappeared with a specific previously published first-year coauthor. Relative to all A entrants the same count is 39/378 (10.3%). These denominators answer different questions.

---

## How sensitive is the comparison?

### Team size and year

A larger first-year team has more opportunities to include a prior author. Within each entry year, the analysis stratified authors by their largest first-year team (one, two to three, four to five, or six or more authors). Direct standardisation weighted each cell by its share of the combined population in cells containing both groups. The 12 overlapping cells contained 759 of 761 authors. Their standardised difference was +8.23 points. The heatmap shows why a single adjusted average needs qualification.

![Figure 3. Within-year and within-team-size differences. Each cell gives A minus B in percentage points and the underlying return counts. Sparse cells can yield large percentages.](results/02_size_by_year.png)

### Dependence and historical coverage

Newcomers sharing a first-year paper were grouped into a cluster, merging papers linked by a shared newcomer within an entry year. The 208 clusters were resampled with replacement within year over 4,000 replicates (seed 6026). The percentile 95% interval for the unadjusted pooled difference was −1.81 to +11.71 points. Removing one cluster at a time gave differences from +4.08 to +6.51 points. Shared laboratories and prior authors may still link different clusters.

The 2023 cohort was the largest and had the widest raw gap. Removing that cohort left 435 newcomers and a difference of +1.73 points. Holding the original entrants fixed and looking back exactly five years to classify their coauthors reclassified 22 entrants. The resulting rates were 52/356 versus 39/405, a difference of +4.98 points.

---

## How long until the first return?

Of the 761 entrants, 57 first returned in the next conference year and another 34 first returned in the second. The second-year risk set excludes everyone who already returned. Among the 345 remaining A authors, 22 first returned (6.4%). Among the 359 remaining B authors, 12 did so (3.3%). These are annual first-return rates. Cumulative rates retain the original denominators.

### A third year changes the comparison

Only the 2020–2022 cohorts have a complete third year by 2025. Restricting both windows to the same 435 people gives the following comparison. Group A entered with a previous RecSys author. Group B entered without one.

| Time since entry | A, cumulative returns | B, cumulative returns | A minus B |
|---|---|---|---|
| One year | 15/214 (7.0%) | 16/221 (7.2%) | −0.23 pp |
| Two years | 25/214 (11.7%) | 22/221 (10.0%) | +1.73 pp |
| Three years | 32/214 (15.0%) | 39/221 (17.6%) | −2.69 pp |

![Figure 4. First return to the RecSys research track for the same three cohorts at every point. The 2023 cohort is excluded throughout this figure.](results/06_return_timing.png)

Seven A authors and 17 B authors made their first return in year three. The resulting change in the gap was −4.42 points. Resampling first-year team clusters within cohort 4,000 times, using the same draw for both windows, gave a 95% interval of −10.10 to +0.51 points for the change. The observed ordering therefore depends on follow-up length, with considerable uncertainty about the size and direction of the change.

---

## Which partnerships survive another year?

### The team on the first return

Publication years give no reliable order for papers within a conference edition. We therefore used every paper in the first return year to classify the byline. Among the 55 A authors who returned within two years, 48 had an entry-year peer on every paper in that first return year, one had a mixture, and six returned entirely without entry peers. Among the 36 B returners, the counts were 20, three and 13. These are author counts, even when someone published several papers that year.

### Follow a specific collaborator

The 57 people publishing in the year immediately after entry provided a second test. For each, we listed every distinct collaborator in that year and checked whether the same two people signed a paper the following year. Each row in the evidence file contains the focal author, the collaborator and the paper keys. A collaborator described as new here is someone who did not sign a paper with the focal author in the entry year.

| Which ties from year one reappeared in year two? | Entry-year peer | New peer in year one |
|---|---|---|
| All focal-author–partner observations | 13/107 (12.1%) | 5/203 (2.5%) |
| Focal author also published in year two | 13/25 (52.0%) | 5/61 (8.2%) |

Only 15 of the 57 authors published in both subsequent years. The first row includes ties whose focal author did not publish in year two. The second row describes a selected group with an opportunity to repeat a tie. An undirected pair can contribute two observations if both people qualify as focal authors.

### Give each author equal weight

Larger teams contribute more rows to the table. As a check, we compared the two types of partner within each of the 28 focal authors who had both types in year one and weighted each author equally. The mean share of ties retained was 13.1% for entry peers and 3.6% for new peers. Only four authors had a higher share for entry peers, none had a higher share for new peers, and 24 tied. The aggregate difference rests on a small number of people.

---

## Where do new coauthor ties form?

The return analysis follows people. The next experiment follows pairs of people to ask whether two authors who already have a mutual collaborator are likely to publish together next year. For each test year from 2020 through 2025, the graph uses only earlier editions back to 2015. Every unordered pair of previously observed authors without an earlier joint paper is a candidate. A hit is a first shared eligible paper in the test year. Multiple papers by the same pair that year count once.

Across the six test years, 4,599 distinct pairs first published together in the observed track. Of those, 4,448 (96.7%) involved at least one author who had never appeared in this track. A method ranking pairs of known authors could cover only the remaining 151. Of these, 112 linked different historical components, 34 shared a historical neighbour, and five were already connected by a longer path.

![Figure 5. Historical relationship of the two endpoints for all 151 new ties between previously observed authors. Counts use the graph before the labelled year.](results/07_new_links.png)

### How often does a shared collaborator lead to a new tie?

Across 5,364,649 candidate pair-years, 34 of 22,798 pairs with a shared neighbour formed a tie that year (0.149%). For pairs without a shared neighbour, 117 of 5,341,851 did so (0.00219%). Mutual collaborators therefore marked a higher observed rate, but more than 99.8% of such candidates still had no shared paper the following year. A pair may contribute multiple candidate years until it forms a tie.

A single large paper can contribute many new pairs. Holding each historical graph fixed and omitting one test-year paper at a time put the fraction of known-author hits with a shared neighbour between 20.4% and 23.9%, compared with 34/151 (22.5%) in the full data. This check measures sensitivity to individual outcome papers.

---

## Can earlier ties predict next year's pairs?

We ranked all previously unconnected pairs of known authors separately in each of the six years. Five rules used the same candidate sets and outcomes. The constant-score rule provides the annual prevalence benchmark. Common neighbours counts shared prior collaborators. Jaccard divides that count by the number of distinct neighbours of either author. Degree product multiplies the authors' numbers of prior collaborators. Recent activity multiplies their publication counts in the immediately preceding edition.

| Ranking rule | Mean annual AP (%) | Hits in six top-50 lists |
|---|---|---|
| Constant score | 0.00276 | 0.008 expected |
| Common neighbours | 0.06295 | 1 |
| Jaccard | 0.06755 | 1 |
| Degree product | 0.01524 | 0 |
| Recent activity | 0.00642 | 0 |

Average precision (AP) sums the precision at each distinct score threshold, weighted by the share of that year's positives first included there. The table gives each test year equal weight. Hits in the first 50 positions are summed over years. When scores tie at the cutoff, a block contributes its expected share under random tie-breaking. Fractional values in the last column reflect this rule.

### What an analyst would have found

Jaccard placed one future pair in the top 50 in 2023. Common neighbours did so in 2024. Neither found any in its top 50 in the other five years. In 2020–2022, all 31 known-author hits linked previously separate components, so both shared-neighbour rules assigned every hit a score of zero. Across six editions, improvement over a very low baseline still meant one hit in 300 shortlisted pair-years for each rule.

The evidence file lists the 151 observed new pairs with their paper keys and historical component status. The rules were evaluated retrospectively with a fixed identity mapping. Scores use the earlier coauthorship graph and carry no information about planned projects, collaborations at other venues or the identities of future newcomers.

---

## Is fragmentation a consequence of team size?

A paper with ten authors creates 45 pairs, even if the authors only publish together once. To see how much structure follows from this projection, we reassigned author slots across different papers within the same conference year. Every paper kept its original team size. Every author kept their exact number of publications in each year, including years with zero papers. A paper could never contain the same person twice. Recurring partnerships were free to break.

For cumulative networks ending in 2019, 2022 and 2025, we generated 39 independent randomisations apiece. Each started from the observed bylines and attempted ten swaps per author slot within year. We used the same weighted Louvain settings for the observed and shuffled graphs. The boxes below describe the simulation distribution. They do not measure uncertainty in the original publication counts.

![Figure 6. Actual network (diamonds) and 39 year-constrained byline shuffles per snapshot (boxes). Team sizes, annual author productivity and publication years match exactly.](results/08_byline_controls.png)

Through 2022, 274 author pairs shared at least two papers. The shuffles produced a median of 3 such pairs (range 1–7). The actual largest component held 94 people, compared with a shuffled median of 955 (889–998). Actual modularity was 0.974; the shuffled median was 0.865. Fifteen additional runs with three times as many swap attempts gave medians of 3 recurring pairs and 954 people in the largest component.

Annual productivity and team sizes alone produced a much more connected network. The bylines are consistent with repeated collaboration within specific teams. This comparison leaves affiliations, research topics, funding and author identity errors uncontrolled.

---

## How stable are the community boundaries?

A coauthor on a two-person paper gains one neighbour. A coauthor on a ten-person paper gains nine. We compared full counting, where every pair receives one unit of weight per paper, with fractional counting, where each pair receives 1/(team size minus one). Under fractional counting each author on a multi-author paper receives one unit of incident weight in total [11]. Both projections retain identical edges.

We fitted weighted Louvain under two projections, three resolution values (0.5, 1, 2) and five seeds on each of three cumulative graphs, for 90 fits. We compared partitions on the largest connected component with the full-count, resolution-1, seed-6026 reference from the same snapshot. The adjusted Rand index (ARI) compares which pairs are grouped together, correcting for chance. Identical partitions have ARI 1. Restricting this comparison to the largest component prevents small disconnected teams from dominating agreement.

| Snapshot and configuration | Groups in largest component | ARI across seeds |
|---|---|---|
| 2019, either weighting, resolution 0.5 | 1 | 0.000 |
| 2022, full weights, all resolutions | 3 | 1.000 |
| 2022, fractional weights, resolution 0.5 | 2 | 0.599 |
| 2022, fractional weights, resolutions 1 and 2 | 3 | 1.000 |
| 2025, full weights, resolution 1 | 16–17 | 0.880–1.000 |
| 2025, fractional weights, resolution 1 | 16–17 | 0.707–0.840 |

The three groups examined through 2022 reappeared under five of the six combinations of weighting and resolution, for all five seeds. In the sixth, fractional weighting at low resolution joined groups. By 2025, similar group counts concealed larger membership differences. Interpret a colour in the network figure as a partition under its stated settings; an author's colour is not a permanent classification.

[11] Newman (2001). Scientific collaboration networks II. https://doi.org/10.1103/PhysRevE.64.016132

---

## The 2024 merger

The largest connected component expanded from 140 people in 2023 to 591 in 2024. Newcomers accounted for 119 of the 451 additional members. The other 332 already appeared in the conference and entered from 13 other components, including one of 108 people. In total, the 2024 component contained members of 14 earlier components. The previous largest component remained part of the new largest group in every year examined.

![Figure 7. Membership of the largest component at year end. Each bar distinguishes the previous largest group, other previously observed authors and authors making their first appearance.](results/09_component_growth.png)

### Which paper mattered most to connectivity?

For each of the 427 papers from 2020 through 2025, we omitted its coauthorship contribution from its year-end graph. All authors stayed in the graph. An edge disappeared only when the omitted paper was its sole witness. We then found the largest component anywhere in the remaining graph. This tests the contribution of one observed byline with the other papers held fixed.

The largest 2024 change came from ReLand [12]. Its ten authors produced 45 pairs supported only by that paper through 2024. Removing those ties reduced the largest component from 591 to 303. Overall, 32 of that year's 97 single-paper omissions reduced its size. In 2025, the largest reduction from any single current-year paper was 27, from 856 to 829. Such losses can overlap and cannot be added to attribute the annual increase to individual papers. Authors who become connected through a path need never have worked together directly.

[12] Tian et al. (2024). ReLand. https://dblp.org/rec/conf/recsys/TianHGCZYL0ZC24

---

## Can titles predict a bridge?

An author in one component cannot share a prior neighbour with anyone in another. Their papers can still discuss the same problem. We therefore built an author profile using only titles available before each of the six test editions. Within each training period, we removed English stop words, kept terms appearing in at least two titles and applied log term frequency and inverse document frequency. We summed the normalised title vectors for each author, normalised the resulting profiles and scored each pair by cosine similarity.

We evaluated the same 5,364,649 candidate pair-years as the structural methods, then repeated the rankings using only pairs in different components. We also evaluated an equal-weight average of title cosine and Jaccard. The two ranking scopes produce different shortlists. No weight was tuned on the outcomes. The comparison follows the temporal coauthorship-prediction setup of Liben-Nowell and Kleinberg [13].

| Method and candidate scope | Mean annual AP (%) | Hits across six top-500 lists |
|---|---|---|
| Jaccard, all candidates | 0.06755 | 4.82 expected |
| Title similarity, all candidates | 0.0072 | 0 |
| Equal mix, all candidates | 0.02777 | 1 |
| Constant score, cross-component only | 0.00229 | 0.069 expected |
| Title similarity, cross-component only | 0.00623 | 0 |

Across components, the 112 positive pairs had no structural overlap by construction. The title score improved average precision above the constant score, yet placed no true pair among the first 500 in any edition. The top 500 contains fewer than one in 600 candidate pairs even in the smallest cross-component test. The next page tests how much of the apparent improvement depends on matching a profile to the correct author.

[13] Liben-Nowell & Kleinberg (2007). The link-prediction problem for social networks. https://doi.org/10.1002/asi.20591

---

## A control for the title signal

Productive authors have more historical titles to describe them. For each test year, we retained the true candidates, component memberships and outcomes but randomly reassigned title profiles within groups of authors who had one, two, or three or more earlier papers. Each of 39 repetitions independently permuted profiles in each of six years, for 234 comparisons. The three-or-more bin retains some variation in productivity.

![Figure 8. Across-component average precision by edition (log scale). Boxes show 39 assignments of profiles within productivity bands. Diamonds use the true profiles. Crosses mark the constant-score baseline.](results/10_text_placebo.png)

Averaging the six annual AP values gave 0.00623% with the true profiles. The corresponding shuffled median was 0.00348%, with a range of 0.00270% to 0.00757%. Two of the 39 shuffled averages equalled or exceeded the observed value. Small positive counts per year and overlap between the distributions limit how strongly this comparison supports a title signal.

### Read a high-ranked hit

Among the 112 cross-component hits, the best upper endpoint of a tied rank interval belonged to two pairs on the same 2024 paper [14]. Joseph A. Konstan paired with Guy Aridor and with Duarte Gonçalves. Each pair ranked between 3,434 and 3,436 among 1,227,701 eligible pairs that year. Their shared terms included user and decision. This example was selected after seeing the outcomes to illustrate the scale of the ranking; even these pairs fell outside the top 500.

[14] Aridor et al. (2024). Byline and publication record. https://dblp.org/rec/conf/recsys/AridorGKKK24

---

## Learning the ranking from earlier editions

Could earlier outcomes teach a better weighting than the equal mixture? We reserved 2023–2025 for three successive annual tests. The 2023 model learned from 2020–2022, with 31 positives. The 2024 and 2025 models used 60 and 111 earlier positives, respectively. Each training year supplied every positive known-author pair and a seeded random sample of 100 distinct negative pairs per positive. Evaluation retained every eligible candidate. The three test years contained 120 positives.

We fitted two L2-regularised logistic regressions (C = 1). The first used the smaller and larger log-transformed degree and paper count, the number of endpoints active in the previous edition, same-component status, log-transformed shared-neighbour count and Jaccard. The second added title cosine. Nonnegative count transforms used log(1 + count). Feature means and scales came from the earlier training rows. Classes had equal total fitting weight, so we interpret outputs as ranking scores. Model settings were fixed across years.

| Rule on identical 2023–2025 candidates | Mean annual AP (%) | Hits in three top-500 lists |
|---|---|---|
| Constant score | 0.00331 | 0.05 expected |
| Jaccard | 0.13289 | 4.82 expected |
| Structural logistic model | 0.17684 | 6 |
| Structural model with title similarity | 0.17176 | 5 |

The structural model's top 500 contained zero hits in 2023, three in 2024 and three in 2025. Adding titles left the first two years unchanged by this measure and lost one hit in 2025. At 50 slots per year, both learned models found two pairs in total and Jaccard found one. Even the six hits at the wider cutoff represent only 0.4% of the 1,500 slots and 5% of all 120 eligible positives.

Within the separate cross-component rankings, the structural model and the model with titles each found one pair across the three top-500 lists. Degree, productivity and recency can distinguish authors in disconnected groups. Given three test years and so few hits, these results do not establish a stable model ordering. They do show why the six-year title-only result cannot be interpreted as evidence that adding titles improves an already trained structural model.

---

## Do later papers reconnect teams after a broker is removed?

Two authors can have the same number of collaborators and play very different roles in keeping a network connected. Before 2023, removing Ed H. Chi left all other members of his component connected. Removing Yongfeng Zhang, also with 32 collaborators, separated 531 pairs. Removing Qian Zhao, with 22 collaborators, separated 2,457. Would subsequent publications provide another route between those same people?

For each historical snapshot we removed one author at a time, retained the other nodes and counted pairs in that author's original component that lost every path. A cut author is someone whose removal splits that component. We then added one or two editions of papers and checked the same pairs again. New authors could lie on a replacement path. In the main comparison we excluded every follow-up paper signed by the removed author. An alternative retained ties among the other authors on those papers. Earlier ties among surviving authors were retained in both comparisons.

| Follow-up editions | Cut authors / tested | Pairs separated across tests | Pairs reconnected after two editions |
|---|---|---|---|
| 2020–21 | 40 / 823 | 2,190 | 0 |
| 2021–22 | 57 / 1,001 | 4,899 | 0 |
| 2022–23 | 77 / 1,140 | 15,119 | 320 (2.1%) |
| 2023–24 | 87 / 1,258 | 17,758 | 8,529 (48.0%) |

![Figure 9. Share of separated pairs that regained a path without a follow-up byline from the removed author. Each author removal is a separate test. A pair can appear under more than one removal.](results/11_broker_recovery.png)

The last window showed the largest change. Only eight of its 87 cut authors had any separated pairs reconnect, and only four had all reconnect. The 48.0% therefore describes outcomes weighted by separated pairs. It does not describe the typical cut author. Retaining later ties among coauthors of the removed person raised the count to 8,632 of 17,758 (48.6%). The windows overlap and reuse authors, so these four percentages are descriptive comparisons.

---

## Three papers behind one replacement path

Qian Zhao had the largest pair loss in all four snapshots. Just before 2023 her removal split a 94-author component into groups of 51, 33, 6 and 3. No separated pair regained a path during 2023. By the end of 2024 the groups of 51 and 33 belonged to the same component, even when all new papers bearing Zhao's name were excluded. The other two groups remained separate. Joining those two larger groups accounts for exactly 51 × 33 = 1,683 reconnected pairs, or 68.5% of the original 2,457.

We omitted each of the 192 eligible follow-up papers in turn, holding the others fixed. Three omissions each reduced the number reconnected from 1,683 to zero. Omitting any one of the other 189 papers left it at 1,683. The table gives the three bylines on which the observed route depended.

| Paper | Edition | Pairs still reconnected after omission |
|---|---|---|
| Online Matching: A Real-time Bandit System for Large-scale Recommendations [15] | 2023 | 0 / 1,683 |
| Bridging Search and Recommendation in Generative Retrieval: Does One Task Help the Other? [16] | 2024 | 0 / 1,683 |
| Neighborhood-Based Collaborative Filtering for Conversational Recommendation [17] | 2024 | 0 / 1,683 |

All three omissions affect the same pairs. A paper published in 2023 can matter even though no pair reconnected that year: it supplies a segment of a path completed by the 2024 bylines. This explains how a large gain in reachability can depend on just a few publications. A path can pass through several authors who have never worked together directly. Removing a node or byline reconstructs a recorded graph; it cannot establish who introduced whom or what people would have published in someone's absence.

[15] Online Matching (2023). https://dblp.org/rec/conf/recsys/YiWHCWHHCC23

[16] Bridging Search and Recommendation in Generative Retrieval (2024). https://dblp.org/rec/conf/recsys/PenhaVPNB24

[17] Neighborhood-Based Collaborative Filtering for Conversational Recommendation (2024). https://dblp.org/rec/conf/recsys/XieWJHSJLKM24

---

## Interpretation and reproducibility

Entrants with a previous RecSys coauthor returned more often over two years. Most returners in that group published again with someone from their first team. Among the three cohorts we could follow for a third year, the order reversed. The length of follow-up therefore matters to what we can say about return.

At conference level, shuffling bylines within year while holding author productivity and paper sizes fixed produced far fewer repeated partnerships than we observed. A handful of later papers could connect entire groups, yet none of the six annual top-500 lists based on title similarity captured a future cross-component link. The records cover accepted papers at one venue. They reveal shared bylines and paths through the graph, while submissions, rejected papers, affiliations and collaborations elsewhere remain unobserved.

### Author identity

Matching used verified DBLP person identifiers, ORCID identifiers and normalised display names when identifiers were unavailable. There are 34 byline-to-profile checks. Three ambiguous occurrences of Hao Yang in 2017, 2021 and 2022 are all listed on the same DBLP profile [7] and count as one author. Using display names alone changes the estimated return-rate difference from +5.15 to +7.94 points. Unflagged names may still merge distinct people or split one person's publication history.

### Reproduction

The archive contains the publication lists, author-identity evidence, four GraphML snapshots and the paper keys for each entrant’s first and subsequent appearances. We rebuilt group assignments, returns and partner histories directly from publication records to check the analysis. Both calculations use the same author identities and would share any matching errors. Run python run_all.py from the project directory to regenerate the tables, figures and reports.

### Sources

[1] DBLP. ACM Conference on Recommender Systems proceedings, 2015–2025. https://dblp.org/db/conf/recsys/

[2] ACM RecSys. Annual accepted contributions lists. The paper index links each record to its year-specific list. https://recsys.acm.org/recsys21/accepted-contributions/

[3] ACM RecSys. 2025 accepted contributions, final follow-up year. https://recsys.acm.org/recsys25/accepted-contributions/

[4] Mysore, McCallum & Zamani (2023). Large Language Model Augmented Narrative Driven Recommendations. https://dblp.org/rec/conf/recsys/MysoreMZ23

[5] Bansal, Belanger & McCallum (2016). Ask the GRU. https://dblp.org/rec/conf/recsys/BansalBM16

[6] Zagheli et al. (2017). A Semantic-Aware Profile Updating Model for Text Recommendation. https://dblp.org/rec/conf/recsys/ZagheliZS17

[7] DBLP. Hao Yang 0007, author profile 54/4089-7. https://dblp.org/pid/54/4089-7

