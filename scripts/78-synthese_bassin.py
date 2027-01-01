#!/usr/bin/env python3
"""78-synthese_bassin.py — synthèse de scripts/77 pour l'article (retour d'André du 2027-01-01) :
  - table_S10.tsv (effet du bassin) et table_S11.tsv (catégorie station par station), mises en forme pour le supplément ;
  - alpha_bassin.tsv : contraste externe / interne par bassin et par station, définition de scripts/29 (moyenne des runs
    par individu x tissu, moyenne arithmétique des tissus d'un compartiment, puis log) ; témoin : la ligne « tous »
    redonne les rapports de l'article ;
  - paires_plaque.tsv : distances entre station x année, intra et inter-bassin, à plaque égale ou non ;
  - avignon.tsv : station la plus proche d'Avignon par strate ; deinococcus.tsv : ASV de Deinococcota en caudale ;
  - chiffres.json : toutes les valeurs citées dans le texte.
Python système. Lancer depuis la racine du dépôt."""
import json, math
import numpy as np, pandas as pd
from scipy import stats
O = "results/effet_bassin/"
A, B, C, DI = [pd.read_csv(O + f + ".tsv", sep="\t") for f in ("bassin", "distances_stations", "categorie_par_station", "dispersion_par_station")]
TIS = ["caudale", "branchie", "midgut", "hindgut"]; TEN = {"caudale": "caudal fin", "branchie": "gill", "midgut": "midgut", "hindgut": "hindgut"}
MET = {"bray": "Bray–Curtis", "jaccard": "Jaccard", "unifrac_unweighted": "Unweighted UniFrac", "unifrac_weighted": "Weighted UniFrac"}
BAS = dict(Chavannes="Ain", PontdAin="Ain", Rosieres="Ardèche", SaintJust="Ardèche", Avignon="Durance", Largue="Durance", Buech="Durance", Manosque="Durance", Pertuis="Durance")
NOM = dict(Chavannes="Chavannes-sur-Suran", PontdAin="Pont-d'Ain", Rosieres="Rosières", SaintJust="Saint-Just-d'Ardèche", Avignon="Avignon", Largue="Canal (usine du Largue)", Buech="Confluence Buëch-Méouge", Manosque="Manosque-Oraison", Pertuis="Pertuis")
J = {}
# ---- table S10
A3 = A[A.groupe == "3 bassins"]; rows = []
for ens, lab in (("tous", "all fish"), ("Pt", "P. toxostoma only")):
    for m in MET:
        for t in TIS:
            g = A3[(A3.ens == ens) & (A3.metrique == m) & (A3.tissu == t)]; assert len(g) == 3
            rows.append([lab, MET[m], TEN[t], f"{g.n.min()}–{g.n.max()}" if g.n.min() != g.n.max() else str(g.n.min()), f"{g.n_st.min()}–{g.n_st.max()}" if g.n_st.min() != g.n_st.max() else str(g.n_st.min()),
                         f"{100*g.R2_bassin.median():.1f}", f"{100*g.R2_attendu.median():.1f}", f"{100*g.R2_station_dans_bassin.median():.1f}",
                         f"{(g.p_F < .05).sum()}/3", f"{g.p_F.max():.3f}"])
pd.DataFrame(rows, columns=["Fish", "Metric", "Tissue", "n", "Stations", "Basin R² (%)", "Basin R² expected (%)", "Station within basin R² (%)", "Runs with p < 0.05", "Max p"]).to_csv(O + "table_S10.tsv", sep="\t", index=False)
for ens in ("tous", "Pt"):
    for t in TIS:
        g = A3[(A3.ens == ens) & (A3.tissu == t)]
        J[f"bassin_{ens}_{t}"] = dict(R2=100*g.R2_bassin.median(), att=100*g.R2_attendu.median(), st=100*g.R2_station_dans_bassin.median(), sig=int((g.p_F < .05).sum()), n=len(g))
J["stations_par_strate"] = {f"{e}|{t}": sorted(set(int(v) for v in A3[(A3.ens == e) & (A3.tissu == t)].n_st)) for e in ("tous", "Pt") for t in TIS}
J["attributions_detail"] = {e: {str(int(a)): int(b) for a, b in A3[A3.ens == e].drop_duplicates("n_st").set_index("n_st").n_attr.items()} for e in ("tous", "Pt")}
J["attributions"] = {e: int(A3[A3.ens == e].n_attr.max()) for e in ("tous", "Pt")}
# ---- table S11
C["sig"] = C.p < .05; rows = []
for (p, s, c), g in C.groupby(["passe", "station", "contraste"]):
    r = [p, NOM[s], c.replace("-", " vs "), " / ".join(str(max(int(x.split("/")[k]) for x in g.n)) for k in range(len(c.split("-")))), f"{100*g.R2.median():.1f}"]
    for t in TIS:
        q = g[g.tissu == t]; r.append(f"{int(q.sig.sum())}/{len(q)}" if len(q) else "n.t.")
    rows.append(r + [f"{int(g.sig.sum())}/{len(g)}"]); J[f"cat_{p}_{s}_{c}"] = dict(sig=int(g.sig.sum()), n=len(g), tissus={t: [int(g[g.tissu == t].sig.sum()), int((g.tissu == t).sum())] for t in TIS})
pd.DataFrame(rows, columns=["Pass", "Station", "Contrast", "Fish per category (max)", "Median R² (%)"] + [TEN[t].capitalize() for t in TIS] + ["All tissues"]).to_csv(O + "table_S11.tsv", sep="\t", index=False)
U = DI[DI.passe == 2]; U = U[U.station.isin(["Avignon", "Manosque", "Rosieres"])].copy(); U["par"] = U.Cn.fillna(U.Pt)
J["disp_un_parent"] = {s: dict(hy_plus=int((g.Hy > g.par).sum()), n=len(g), sig=int((g.p < .05).sum())) for s, g in U.groupby("station")}
# ---- alpha (définition de scripts/29)
md = pd.read_csv("metadata/analysis_metadata.csv").set_index("dada2_id"); al = pd.read_csv("results/phylo_diversity/alpha_phylo_mean.tsv", sep="\t"); al = al[al["sample"].isin(md.index)]
al = al.join(md[["individual_id", "tissue", "station"]], on="sample")
inv = {"Canal (usine du Largue)": "Largue", "Confluence Buech-Meouge": "Buech", "Manosque-Oraison": "Manosque", "Pont-d'Ain": "PontdAin", "Saint-Just-d'Ardeche": "SaintJust", "Chavannes-sur-Suran": "Chavannes"}
al["st"] = al.station.replace(inv); assert set(al.st) == set(BAS)
al["cp"] = np.where(al.tissue.isin(["caudale", "branchie"]), "ext", "int"); rows = []
for ix in ("shannon_mean", "invsimpson_mean", "richness_mean", "faith_pd_mean"):
    v = al[al[ix] > 0].groupby(["individual_id", "st", "cp", "tissue"])[ix].mean().groupby(["individual_id", "st", "cp"]).mean().unstack("cp").dropna()
    d = np.log(v["ext"]) - np.log(v["int"]); st = d.index.get_level_values("st"); ba = st.map(BAS)
    for niv, lab, k in [("tous", "tous", np.ones(len(d), bool))] + [("bassin", b, ba == b) for b in ("Ain", "Ardèche", "Durance")] + [("station", s, st == s) for s in BAS]:
        x = d[k].values; h = 1.96 * x.std(ddof=1) / math.sqrt(len(x))
        rows.append([ix[:-5], niv, lab, len(x), np.exp(x.mean()), np.exp(x.mean() - h), np.exp(x.mean() + h), stats.wilcoxon(x).pvalue])
E = pd.DataFrame(rows, columns=["indice", "niveau", "groupe", "n", "ratio", "ic_bas", "ic_haut", "p_wilcoxon"]); E.to_csv(O + "alpha_bassin.tsv", sep="\t", index=False, float_format="%.5g")
T = E[E.niveau == "tous"].set_index("indice").ratio.round(2).to_dict(); assert T == dict(shannon=1.51, invsimpson=3.0, richness=1.93, faith_pd=1.62), T
b = E[E.niveau == "bassin"]; J["alpha_bassin"] = {k: [g.ratio.min(), g.ratio.max(), g.p_wilcoxon.max(), g.ic_bas.min()] for k, g in b.groupby("groupe")}
s = E[E.niveau == "station"]; J["alpha_station"] = {k: [g.ratio.min(), g.ratio.max(), int((g.p_wilcoxon < .05).sum()), int(g.n.iloc[0])] for k, g in s.groupby("groupe")}
# ---- paires station x année, à plaque égale
S = B[(B.ens == "tous") & (B.niveau == "sty")].copy()
for i in "12":
    x = S["g" + i].str.split("_"); S["s" + i] = x.str[0]; S["b" + i] = S["s" + i].map(BAS); S["pl" + i] = np.where((x.str[1] == "2014") | (S["b" + i] == "Ain"), "odd", "even")
S = S[S.s1 != S.s2]; S["d"] = S.d2 / S.groupby(["metrique", "run", "tissu"]).d2.transform("mean"); S["paire"] = [" - ".join(sorted(x)) for x in zip(S.b1, S.b2)]
S["plaque"] = np.where(S.pl1 == S.pl2, S.pl1, "different")
PP = S.groupby(["plaque", "paire", "tissu"]).agg(paires=("g1", lambda x: len(set(zip(x, S.loc[x.index, "g2"])))), d=("d", "mean")).reset_index(); PP.to_csv(O + "paires_plaque.tsv", sep="\t", index=False, float_format="%.4g")
J["plaque"] = {f"{r.plaque}|{r.paire}|{r.tissu}": r.d for r in PP.itertuples()}
# contrôle de l'affectation des plaques
pl = md.groupby(["station", "annee"]).plate.agg(lambda x: set(int(v) % 2 for v in x)); assert pl.map(len).eq(1).all()
for (stn, an), v in pl.items(): assert (v == {1}) == (an == 2014 or BAS[inv.get(stn, stn)] == "Ain"), (stn, an, v)
# ---- voisins d'Avignon
H = B[(B.ens == "tous") & (B.niveau == "st") & ((B.g1 == "Avignon") | (B.g2 == "Avignon"))].copy(); H["v"] = np.where(H.g1 == "Avignon", H.g2, H.g1)
V = H.loc[H.groupby(["metrique", "run", "tissu"]).d2.idxmin(), ["metrique", "run", "tissu", "v"]]; V.to_csv(O + "avignon.tsv", sep="\t", index=False)
J["avignon"] = {t: V[V.tissu == t].v.value_counts().to_dict() for t in TIS}
# ---- Deinococcota, caudale
tax = pd.read_csv("results/dada2_final/taxonomy.tsv", sep="\t", dtype=str).set_index("ASV"); want = set(tax.index[tax.Phylum == "Deinococcota"]); X = {}
with open("results/decontam/asv_table_clean.tsv") as fh:
    hdr = fh.readline().rstrip("\n").split("\t")[1:]; dep = np.zeros(len(hdr))
    for l in fh:
        a, _, v = l.partition("\t"); x = np.array([float(z) if z else 0. for z in v.rstrip("\n").split("\t")]); dep += x
        if a in want: X[a] = x
X = pd.DataFrame(X, index=hdr); dep = pd.Series(dep, hdr); k = [i for i in hdr if dep[i] >= 3000 and md.tissue[i] == "caudale"]
I = X.loc[k].div(dep[k], axis=0).groupby(md.individual_id[k]).mean(); m = md.loc[k].groupby("individual_id")[["station", "annee"]].first()
m["tot"] = 100 * I.sum(axis=1); order = I.mean().sort_values(ascending=False); top = list(order.index[:3]); assert set(tax.Genus[top]) == {"Deinococcus"}
m[top] = 100 * I[top]; m.reset_index().to_csv(O + "deinococcus.tsv", sep="\t", index=False, float_format="%.5g")
g = m.groupby(["station", "annee"]).tot.agg(["size", "median", "mean"]); J["deino"] = {f"{a}|{b}": [int(r["size"]), r["median"], r["mean"]] for (a, b), r in g.iterrows()}
J["deino_top3"] = dict(asv=top, part=float(order[:3].sum() / order.sum()))
json.dump(J, open(O + "chiffres.json", "w"), ensure_ascii=False, indent=1, default=float)
print(json.dumps(J, ensure_ascii=False, indent=0, default=float))
