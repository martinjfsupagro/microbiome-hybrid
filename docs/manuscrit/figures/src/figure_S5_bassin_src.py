"""figure_S5_bassin_src.py — Figure S5 du supplément : effet du bassin versant (scripts/77 et 78, retour d'André du 2027-01-01).
Usage : figure_S5_bassin_src.py <dossier results/effet_bassin/> <sortie sans extension>   -> .pdf et .png (400 dpi)
"""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

SRC, OUT = sys.argv[1], sys.argv[2]
plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "pdf.fonttype": 42, "savefig.dpi": 400, "axes.titlelocation": "left"})
A = pd.read_csv(SRC + "bassin.tsv", sep="\t"); A = A[(A.ens == "tous") & (A.groupe == "3 bassins")]
PP = pd.read_csv(SRC + "paires_plaque.tsv", sep="\t"); D = pd.read_csv(SRC + "deinococcus.tsv", sep="\t")
TIS = ["caudale", "branchie", "hindgut", "midgut"]; TN = ["caudal fin", "gill", "hindgut", "midgut"]
BLUE, GREY, RED = "#1F5FA8", "#8C8C8C", "#C0392B"
fig = plt.figure(figsize=(7.0, 6.3), layout="constrained"); gs = fig.add_gridspec(2, 2)
ax = fig.add_subplot(gs[0, 0])
for i, t in enumerate(TIS):
    g = A[A.tissu == t]; assert len(g) == 12
    for c, dx, mk, co in (("R2_bassin", -.2, "o", BLUE), ("R2_station_dans_bassin", .2, "s", GREY)):
        ax.scatter(i + dx + np.linspace(-.11, .11, 12), 100 * np.sort(g[c]), s=9, color=co, marker=mk, lw=0)
        ax.hlines(100 * g[c].median(), i + dx - .15, i + dx + .15, color="k", lw=1.5, zorder=3)
    ax.hlines(100 * g.R2_attendu.median(), i - .36, i - .04, color=RED, lw=1.3, ls=(0, (3, 1.5)))
ax.set_xticks(range(4), TN); ax.set_ylim(0, 33); ax.set_ylabel("Variance explained ($R^2$, %)")
ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=4, color=BLUE, label="between basins"), Line2D([], [], marker="s", ls="", ms=4, color=GREY, label="between stations of a basin"),
                   Line2D([], [], color=RED, lw=1.3, ls=(0, (3, 1.5)), label="basin, expected under permutation"), Line2D([], [], color="k", lw=1.5, label="median of 12 strata")], loc="upper left")
ax2 = fig.add_subplot(gs[0, 1])
SER = [("odd", "Durance - Durance", "within Durance, plates of 2014 and Ain", BLUE, "o", "-"), ("odd", "Ain - Durance", "Ain vs Durance, same plates", RED, "o", "-"),
       ("even", "Durance - Durance", "within Durance, other plates", BLUE, "^", "--"), ("even", "Ardèche - Durance", "Ardèche vs Durance, same plates", RED, "^", "--")]
for pl, pa, lab, co, mk, ls in SER:
    v = PP[(PP.plaque == pl) & (PP.paire == pa)].set_index("tissu").loc[TIS].d
    ax2.plot(range(4), v, color=co, marker=mk, ls=ls, ms=5, mfc=co if mk == "o" else "w", lw=1.1, label=lab)
ax2.axhline(1, color="0.75", lw=.8, zorder=0); ax2.set_xticks(range(4), TN); ax2.set_xlim(-.3, 3.3); ax2.set_ylim(0, 2.0)
ax2.set_ylabel("Centroid distance (1 = mean station pair)"); ax2.legend(loc="upper left")
ax3 = fig.add_subplot(gs[1, :])
NM = {"Chavannes-sur-Suran": "Chavan.", "Pont-d'Ain": "Pt-d'Ain", "Rosieres": "Rosières", "Saint-Just-d'Ardeche": "St-Just", "Confluence Buech-Meouge": "Buëch", "Manosque-Oraison": "Manosque",
      "Canal (usine du Largue)": "Largue", "Pertuis": "Pertuis", "Avignon": "Avignon"}
k = 0; tk = []; lim = []
for s, n in NM.items():
    for a in sorted(D[D.station == s].annee.unique()):
        v = np.sort(D[(D.station == s) & (D.annee == a)].tot); f = s in ("Rosieres", "Saint-Just-d'Ardeche", "Avignon")
        ax3.scatter(k + np.linspace(-.28, .28, len(v)), v, s=11, color="#B8479B" if f else GREY, marker="o" if f else "s", lw=0)
        ax3.hlines(np.median(v), k - .33, k + .33, color="k", lw=1.5, zorder=3); tk.append(f"{n}\n{a}\nn = {len(v)}"); lim.append(s); k += 1
ax3.set_xticks(range(k), tk, fontsize=7); ax3.set_xlim(-.6, k - .4); ax3.set_ylim(-3, 110); ax3.set_yticks(range(0, 101, 25)); ax3.set_ylabel("Deinococcota, caudal fin (%)")
for x0, x1, b in ((0, 3, "Ain"), (4, 5, "Ardèche"), (6, 12, "Durance")):
    ax3.plot([x0 - .4, x1 + .4], [101, 101], color="k", lw=.8); ax3.text((x0 + x1) / 2, 103, b, ha="center", va="bottom", fontsize=8)
for a, l, dx in ((ax, "a", -.16), (ax2, "b", -.16), (ax3, "c", -.07)): a.text(dx, 1.03, l, transform=a.transAxes, fontweight="bold", fontsize=10)
fig.savefig(OUT + ".pdf"); fig.savefig(OUT + ".png")
