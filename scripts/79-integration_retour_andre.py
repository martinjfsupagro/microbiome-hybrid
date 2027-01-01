#!/usr/bin/env python3
"""79-integration_retour_andre.py — porte au manuscrit et au supplément de travail le retour d'André du 2027-01-01
(Manuscript_microbiome-hybrid_AG.docx : modifications et commentaires), accord de JF le même jour :
  A. corrections d'André : auteurs et adresses, ordre des deux paragraphes du Background, génotypage par RNA-seq, position
     amont-aval, références Nelva 1997, Hänfling 2025, GATK 2024, Frichot 2014 ;
  B. analyses (vii) bassin et (viii) catégorie station par station (scripts/77, 78) : Methods §8.12, Results, Discussion,
     Tables S10 et S11, Figure S5 ; PERMDISP devient Table S12 et Figure S6 ;
  C. « Plate position » réduit à un paragraphe, texte d'origine déplacé sans modification sous la Table S8 ; limites
     resserrées, détail du 12S du Largue déplacé en §8.6 ;
  D. bibliographie renumérotée dans l'ordre de première citation (article et supplément).
Chiffres insérés depuis results/effet_bassin/chiffres.json. Hors cluster (python-docx), dépôt avec garde md5.
Usage : 79-integration_retour_andre.py <dossier_entree> <dossier_sortie> <results/effet_bassin/> <fig_S5_bassin.png>
"""
import sys, re, copy, json, hashlib
import docx, pandas as pd
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.text.run import Run
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import soumission_commun as SC
IN, OUTD, RES, PNG = sys.argv[1:5]
MD5 = {"Article.docx": "45f528985e2917a93649807822e7e874", "Supplementary_Data.docx": "e050a3545fdba5e6ec9b014ed707b1a8"}
for f, h in MD5.items(): assert hashlib.md5(open(f"{IN}/{f}", "rb").read()).hexdigest() == h, f
J = json.load(open(RES + "chiffres.json"))
ITAL = re.compile(r"\b(" + "|".join(re.escape(x) for x in SC.ESPECES + SC.TAXONS + ["Deinococcus", "Rutilus rutilus"]) + r")\b")

def segs(t):
    o, p = [], 0
    for m in ITAL.finditer(t):
        if m.start() > p: o.append((t[p:m.start()], None))
        o.append((m.group(0), True)); p = m.end()
    if p < len(t): o.append((t[p:], None))
    return o
def ajoute(par, texte, note=False):
    for t, it in ([(texte, None)] if note else segs(texte)):
        r = par.add_run(t); r.italic = True if (it or note) else None
        if note: r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
def vide(par):
    for r in par._p.xpath("./w:r"): par._p.remove(r)
def ecrire(par, texte, note=None):
    vide(par); ajoute(par, texte)
    if note: ajoute(par, " " + note, True)
def apres(par, texte=None, note=None):
    el = copy.deepcopy(par._p); par._p.addnext(el); n = Paragraph(el, par._parent); vide(n)
    if texte: ajoute(n, texte)
    if note: ajoute(n, (" " if texte else "") + note, True)
    return n
def rep(par, old, new):
    h = [r for r in par.runs if old in r.text]; assert len(h) == 1 and h[0].text.count(old) == 1, (old[:60], len(h)); h[0].text = h[0].text.replace(old, new)
def couper(par, txt):
    """Coupe le paragraphe au début de txt ; renvoie le nouveau paragraphe (mise en forme des runs conservée)."""
    pos = par.text.index(txt); assert par.text.count(txt) == 1
    el = copy.deepcopy(par._p); par._p.addnext(el); n = Paragraph(el, par._parent); k = 0
    for r, s in zip(list(par.runs), list(n.runs)):
        a, b = k, k + len(r.text); k = b
        if b <= pos: s._r.getparent().remove(s._r)
        elif a >= pos: r._r.getparent().remove(r._r)
        else: s.text = r.text[pos - a:]; r.text = r.text[:pos - a]
    if par.runs: par.runs[-1].text = par.runs[-1].text.rstrip()
    return n

A = docx.Document(f"{IN}/Article.docx"); P = list(A.paragraphs)
# ------------------------------------------------------------------ A. corrections d'André
AUT = ["Jean-François Martin1*, Arnaud Ungaro2, Olha Bulavka2, Rémi Chappaz2, Nicolas Pech2, André Gilles2",
       "1 Montpellier SupAgro, UMR CBGP, F-34988 Montferrier-sur-Lez, France",
       "2 Aix Marseille Université, INRAE, UMR 1467 RECOVER, Centre Saint-Charles, Case 36, 3 place Victor Hugo, CS 80249, 13331 Marseille Cedex 3, France",
       "E-mail addresses: jean-francois.martin@supagro.fr (JFM), contact@arnaud-ungaro.fr (AU), olha.bulavka@univ-amu.fr (OB), remi.chappaz@univ-amu.fr (RC), nicolas.pech@univ-amu.fr (NP), andre.gilles@univ-amu.fr (AG)",
       "* Corresponding author: Jean-François Martin, jean-francois.martin@supagro.fr"]
prev = P[1]
for k, t in enumerate(AUT):
    n = apres(prev); prev = n
    for piece in re.split(r"(?<=[a-zé])([12]\*?)(?=,|$)|^([12])(?= )", t) if k < 3 else [t]:
        if not piece: continue
        r = n.add_run(piece); r.font.superscript = True if re.fullmatch(r"[12]\*?", piece) else None
ajoute(prev, " [Auteurs, ordre, adresses et courriels : André, 2027-01-01. À confirmer par JF : nom et adresse actuels de l'établissement de l'affiliation 1.]", True)
# paragraphes 10 et 11
p10 = P[10]; zh = couper(p10, "Studies of natural hybrid zones in other vertebrates"); nsy = couper(zh, "No study yet combines a natural hybrid zone in fish")
assert P[11].text.startswith("The nase ")
for r in nsy.runs: r.text = r.text.rstrip() + " " if r is nsy.runs[-1] else r.text
first = P[11].runs[0]._r
for r in list(nsy.runs): first.addprevious(r._r)
last = [r for r in P[11].runs if "host ancestry quantified" in r.text]; assert len(last) == 1; last[0].text = last[0].text.rstrip() + " "
nsy._p.getparent().remove(nsy._p); zh._p.addnext(p10._p)        # poissons après les autres vertébrés
rep(zh, "Studies of natural hybrid zones in other vertebrates do not converge.", "Studies of natural hybrid zones in vertebrates other than fish do not converge.")
rep(P[11], "during the last century [26],", "during the last century [26, 101],")
rep(P[11], "an incidence unrelated to habitat characteristics [27–29]", "an incidence unrelated to upstream–downstream position [27–29]")
ajoute(P[11], " [« upstream–downstream position » au lieu de « habitat characteristics », et Nelva 1997 : André, 2027-01-01.]", True)
# génotypage (§1)
p21b = couper(P[21], "Each individual was assigned, from a chromosome-level assignment")
rep(p21b, "Each individual was assigned, from", "Each individual was then assigned, from")
ajoute(P[21], " RNA-seq reads from liver, midgut and caudal fin were quality-filtered with fastp and aligned to the Rutilus rutilus reference genome (GCF_951802725.1, fRutRut2.1) [102] using STAR in two-pass mode. Variants were called with an adapted GATK Best Practices workflow for RNA-seq short variant discovery [103]: following duplicate marking and SplitNCigarReads, they were called individually with HaplotypeCaller in GVCF mode, then jointly genotyped with GenomicsDBImport and GenotypeGVCFs. Variants were excluded with VariantFiltration when QD < 2, QUAL < 30, SOR > 3, FS > 60, MQ < 40, MQRankSum < −12.5 or ReadPosRankSum < −8. BCFtools was used to retain biallelic SNPs with a minor allele frequency (MAF) ≥ 0.01 and < 20 % missing genotypes; individual genotypes with DP < 5 or GQ < 20 were then treated as missing, and only SNPs with MAF ≥ 0.01 and ≤ 10 % missing genotypes were retained. Chromosome-specific ancestry coefficients (Q-scores) were estimated with sNMF [104], implemented in the R package LEA. Values of K from 1 to 20 were tested with 20 replicates each; for K = 2, the replicate with the lowest cross-entropy was selected independently for each chromosome.")
ajoute(P[21], " [Texte d'André, 2027-01-01, mis en forme. À vérifier par André : les deux seuils successifs de génotypes manquants (< 20 % puis ≤ 10 %) sont bien appliqués dans cet ordre ; accession des lectures RNA-seq à donner ; références de fastp, STAR, BCFtools et LEA à ajouter s'il le souhaite.]", True)
# ------------------------------------------------------------------ B. Methods §8.12
assert P[62].text.startswith("Four further controls")
m = apres(P[62], "Two analyses were added after a co-author had read the complete results; they are exploratory, and their rules were written before computation but not committed beforehand. (vii) Whether drainage basin structures composition. The nine stations were grouped into the basins of the Ain (Chavannes-sur-Suran, Pont-d'Ain), the Ardèche (Rosières, Saint-Just-d'Ardèche) and the Durance (the five others), and compositional variance was partitioned between basins and between stations within basins, per tissue, metric and run. Because the station is the replicate, the pseudo-F of basin was compared with its values over all distinct assignments of the stations to groups of the same sizes (378 for nine stations in groups of two, two and five; 210 in the one stratum where the Largue canal had too few samples); the test was repeated on P. toxostoma alone (six or seven stations, 60 or 105 assignments). Squared distances between the centroids of station × year samples, corrected for within-group dispersion and expressed relative to the mean pair, were also compared within and between basins among samples processed on the same plates. (viii) Whether genotypic category differs within each station taken separately, including the stations that carry a single parental species: PERMANOVA with campaign fitted first and permutations restricted within campaign, for every contrast with at least three samples per category (Avignon restricted to 2015, the only year in which hybrids were caught there).",
          "[Analyses demandées par André (2027-01-01), intégrées sur décision de JF du même jour. scripts/77-effet_bassin.R et 78-synthese_bassin.py (commit 04277aa), sorties results/effet_bassin/. À retirer avant soumission.]")
# C. Largue en §8.6
LG = "Part of this selection follows sample position rather than genotype: the caudal-fin samples placed in three columns of one plate, from all 20 fish of the Largue canal and 4 of Saint-Just-d'Ardèche, consisted mostly of host mitochondrial 12S rRNA gene reads (median 93 % and 74 % of raw reads, against 25 % for the other caudal-fin samples), and excluding the Largue canal narrows the gap between P. toxostoma and intermediate hybrids from 29–36 to 22–31 points across runs in pass 1, so that most of it remains."
assert LG in P[100].text
n50 = apres(P[50], LG, "[Phrase déplacée sans modification depuis les limites de la Discussion, 2027-01-01.]")
# ------------------------------------------------------------------ C. Plate position
assert P[76].text.strip() == "Plate position" and P[77].text.startswith("Plate column affected") and P[79].text.startswith("Within every fishing campaign")
def sans_note(p): return "".join(r.text for r in p.runs if not SC.est_note(r)).strip()
PLAQUE = [sans_note(P[k]) for k in (77, 78, 79)]; NOTES79 = "".join(r.text for r in P[79].runs if SC.est_note(r)).strip()
ecrire(P[77], "Plate column affected composition in all 24 tissue × run × metric strata of both passes (p ≤ 0.033), with an effect size of the same order as that of genotypic category and below that of station; the effect was replicated across runs and persisted within a single category, and plate edge had none (Supplementary Table S8 and Figure S2). Plate column followed processing order within every fishing campaign (Spearman ρ 0.55–0.95), so that the two cannot be separated in this design. We read the effect as a marker of processing order and propose the time spent in the holding tank before dissection as a candidate mechanism, a hypothesis that these data cannot test; every model testing category is therefore also reported with plate column as a covariate.",
       "[Partie réduite à un paragraphe à la demande d'André (2027-01-01), accord de JF ; le texte d'origine est déplacé sans modification sous la Table S8 du supplément.]")
ajoute(P[77], " " + NOTES79, True)
for k in (78, 79): P[k]._p.getparent().remove(P[k]._p)
# ------------------------------------------------------------------ B. Results
ab, al = J["alpha_bassin"], J["alpha_station"]; r2 = lambda x: f"{x[0]:.2f}–{x[1]:.2f}"
assert P[81].text.startswith("Alpha diversity was higher in the external") and not any(SC.est_note(r) for r in P[81].runs)
pmax = max(v[2] for v in ab.values()); assert pmax < .004 and al["Largue"][2] == al["Manosque"][2] == 0 and al["Chavannes"][2] == 1 and all(al[s][2] == 4 for s in al if s not in ("Largue", "Manosque", "Chavannes"))
ajoute(P[81], f" The contrast between external and internal compartments held in each of the three drainage basins on all four indices (ratios {r2(ab['Ain'])} in the Ain, {r2(ab['Ardèche'])} in the Ardèche and {r2(ab['Durance'])} in the Durance; Wilcoxon p ≤ 0.004), but not at every station: it was significant on all four indices at six stations, on one index at Chavannes-sur-Suran and on none at Manosque-Oraison and the Largue canal.")
B = {k: J["bassin_" + k] for k in [f"{e}_{t}" for e in ("tous", "Pt") for t in ("caudale", "branchie", "midgut", "hindgut")]}
g = lambda t: f"{B['tous_'+t]['R2']:.1f} %"; e = lambda t: f"{B['tous_'+t]['att']:.1f} %"; sg = lambda x, *t: sum(B[f"{x}_{k}"]["sig"] for k in t)
st_ = sorted(B["tous_" + t]["st"] for t in ("caudale", "branchie", "midgut", "hindgut")); pq = lambda a, b, t: f"{J['plaque'][f'{a}|{b}|{t}']:.2f}"
d = J["deino"]; top = J["deino_top3"]; foc = ("Avignon", "Rosieres", "Saint-Just-d'Ardeche"); aut = [v[1] for k, v in d.items() if not k.startswith(foc)]
av = J["avignon"]; bu = av["midgut"].get("Buech", 0) + av["hindgut"].get("Buech", 0); assert not {"SaintJust", "Rosieres"} & (set(av["midgut"]) | set(av["hindgut"]))
assert sg("tous", "midgut", "hindgut") == 24
T1 = (f"Stations of one drainage basin resembled one another more than chance in the digestive compartments (§8.12, analysis vii; Supplementary Table S10 and Figure S5). Basin accounted for a median of {g('midgut')} of compositional variance in the midgut and {g('hindgut')} in the hindgut, against {e('midgut')} and {e('hindgut')} expected under permutation of stations (p < 0.05 in all 24 metric × run strata), and for {g('caudale')} in the caudal fin (expected {e('caudale')}; {B['tous_caudale']['sig']} of 12 strata) and {g('branchie')} in the gill ({e('branchie')}; {B['tous_branchie']['sig']} of 12); stations within basins accounted for a further {st_[0]:.1f}–{st_[-1]:.1f} %. "
      f"The pattern is not that of host species alone: among P. toxostoma only, it was detected in {sg('Pt','midgut','hindgut')} of 24 strata in the digestive compartments and {sg('Pt','caudale','branchie')} of 24 in the external ones. Basin is, however, partly confounded with fishing date and plate, since the two stations of the Ain were fished on the same days and those of the Ardèche one day apart, each pair on the same plates. Among samples sharing plates, stations of different basins remained further apart than stations of the Durance in the hindgut ({pq('odd','Ain - Durance','hindgut')} against {pq('odd','Durance - Durance','hindgut')} for the Ain, {pq('even','Ardèche - Durance','hindgut')} against {pq('even','Durance - Durance','hindgut')} for the Ardèche, relative to the mean pair) and in the midgut ({pq('odd','Ain - Durance','midgut')} against {pq('odd','Durance - Durance','midgut')}, and {pq('even','Ardèche - Durance','midgut')} against {pq('even','Durance - Durance','midgut')}).")
T2 = (f"One resemblance crossed basins, in the caudal fin only. Three Deinococcus ASVs, carrying {100*top['part']:.0f} % of the abundance of Deinococcota in that tissue, were shared by Rosières, Saint-Just-d'Ardèche and Avignon, where the median share of Deinococcota per fish was {d['Rosieres|2015'][1]:.1f} %, {d[foc[2]+'|2015'][1]:.1f} % and, at Avignon, {d['Avignon|2014'][1]:.1f} % in 2014 and {d['Avignon|2015'][1]:.1f} % in 2015, against 0–{max(aut):.1f} % in the other campaigns (Supplementary Figure S5c). In the digestive compartments, the station closest to Avignon was never one of the Ardèche, and was Confluence Buëch-Méouge, also in the Durance basin, in {bu} of 24 strata.")
c = lambda s, k, p=2: J[f"cat_{p}_{s}_{k}"]; n_ = lambda x: f"{x['sig']} of {x['n']}"
assert c("Rosieres", "Hy-Pt")["tissus"]["branchie"][0] == c("Rosieres", "Hy-Pt")["sig"] and c("Avignon", "Cn-Hy")["sig"] == 0 and c("Buech", "Cn-Hy")["sig"] == 0
assert max(c(s, "Hy-Pt")["sig"] for s in ("Buech", "Largue", "SaintJust")) == 3
assert max(v["sig"] for k, v in J.items() if k.startswith("cat_1_") and not k.endswith("Cn-Hy-Pt")) == 1
dp = J["disp_un_parent"]; nd = sum(v["n"] for v in dp.values()); sd = sum(v["sig"] for v in dp.values())
T3 = (f"Taken separately, the stations did not agree on the hybrid contrast (§8.12, analysis viii; Supplementary Table S11). In pass 2, where the three categories co-occur, hybrids differed from C. nasus in {n_(c('SaintJust','Cn-Hy'))} strata at Saint-Just-d'Ardèche, {c('SaintJust','Cn-Hy')['tissus']['hindgut'][0]} of them in the hindgut, in {n_(c('Largue','Cn-Hy'))} at the Largue canal and in none of {c('Buech','Cn-Hy')['n']} at Confluence Buëch-Méouge, and from P. toxostoma in at most three strata at each of these stations. Where a single parental species was present, hybrids differed from it in none of {c('Avignon','Cn-Hy')['n']} strata at Avignon (C. nasus), {n_(c('Rosieres','Hy-Pt'))} at Rosières, all in the gill, and {n_(c('Manosque','Hy-Pt'))} at Manosque-Oraison, {c('Manosque','Hy-Pt')['tissus']['hindgut'][0]} of them in the hindgut (both P. toxostoma); dispersion differed between hybrids and that parent in {sd} of {nd} strata. In pass 1, testable at two stations, hybrids differed from either parent in at most one stratum per contrast. These stations hold 5–10 hybrids each, the strata are not independent and no correction for multiplicity was applied, so that the absence of a difference at a station is not evidence of equality.")
q = P[87]; assert q.text.startswith("Restricting permutations to the 14")
for t in (T1, T2, T3): q = apres(q, t)
rep(P[90], "Supplementary Table S10 and Figure S5.", "Supplementary Table S12 and Figure S6.")
h = [r for r in P[90].runs if r.text == "10"]; assert len(h) == 1; h[0].text = "12"
rep(P[90], " et Figure S5 (numérotée S3, puis S4, avant le 2026-10-06)", " et Figure S6 (numérotées S10 et S5 avant le 2027-01-01)")
# ------------------------------------------------------------------ B. Discussion
assert P[96].text.startswith("The expectation derived from Guivier") and P[97].text.startswith("How hybrids are defined")
apres(P[97], "The category contrast also varied between stations. At the three stations where hybrids live alongside a single parental species, they were rarely distinguishable from it, and where both parents occur, which contrast was detected depended on the station. Pooling stations may therefore average out local differences, but the small number of hybrids per station does not allow such differences to be told apart from sampling noise.")
apres(P[96], "The spatial component itself was structured by drainage basin in the digestive compartments, including within P. toxostoma alone, which suggests that the gut microbiota of these fish carries a regional signature beyond that of the sampling station. This analysis is exploratory and rests on two to five stations per basin, those of the Ain and the Ardèche having been fished within a day of each other; separating basin from fishing date would require several stations per basin, each visited on several dates. The high share of Deinococcus in the caudal fin at Rosières, Saint-Just-d'Ardèche and Avignon followed neither basin nor host category and varied widely between fish of one station; these data do not tell whether it reflects local conditions or a technical origin.")
Y = ("Five limits bound these conclusions. First, genotypic category is confounded with station, and the three stations carrying all three categories hold 65–74 individuals, so that category effects are estimated mostly between stations. Station itself includes, at the five stations fished twice, a difference between fishing campaigns that accounted for 7–27 % of compositional variance in the parental species alone, but that left the category results unchanged (§8.12, control vi). Second, body size differed between genotypic categories (mean total length 24.4 cm in C. nasus, 19.4 cm in hybrids and 16.0 cm in P. toxostoma; Kruskal–Wallis p = 0.004) and age was not estimated, so that category contrasts may include effects of size or age. Third, plate position affected composition and cannot be separated from processing order; processing order could not, however, produce the dominance of C. nasus in alpha diversity (§8.12, control v). Fourth, rarefaction to 3,000 reads retained intermediate hybrids less often than P. toxostoma in the caudal fin, a selection that is declared (§8.6) but cannot be removed for presence-based metrics. Fifth, only 64 % of reads could be aggregated to genus for the 4H index, whose genus-level reading rests on the better-assigned part of each community.")
ecrire(P[100], Y, "[Limites resserrées à la demande d'André (2027-01-01) ; détail du 12S du Largue déplacé en §8.6, mécanismes de l'effet de colonne et déclin de l'alpha du hindgut déjà dans les Results et sous la Table S8.]")
# résumé
rep(P[4], "Plate position affected composition and followed", "In an exploratory analysis, drainage basin structured composition in the two digestive compartments. Plate position affected composition and followed")
# remerciements
rep(P[120], "We thank Benjamin Hérodet", "We thank Emmanuel Guivier, and Benjamin Hérodet")
ajoute(P[120], " [E. Guivier : a décliné d'être auteur et figure dans les remerciements (échange avec JF, 2026-10-07) ; son rôle est à préciser par JF.]", True)
# ------------------------------------------------------------------ D. bibliographie
refs = {int(re.match(r"(\d+)\. ", p.text).group(1)): p for p in P[122:173]}; assert sorted(refs) == list(range(1, 52))
NEW = {101: "Nelva A. La pénétration du hotu, Chondrostoma nasus nasus (Poisson Cyprinidé), dans le réseau hydrographique français et ses conséquences. Bull Fr Pêche Piscic. 1997;(344–345):253–269. https://doi.org/10.1051/kmae:1997027.",
       102: "Hänfling B, Pitman R, Nunn AD, et al. The genome sequence of the roach, Rutilus rutilus (Linnaeus, 1758) (Cypriniformes: Leuciscidae). Wellcome Open Res. 2025;10:629. https://doi.org/10.12688/wellcomeopenres.25081.1.",
       103: "GATK Team. RNAseq short variant discovery (SNPs + Indels). GATK Best Practices, Broad Institute. 2024.",
       104: "Frichot E, Mathieu F, Trouillon T, Bouchard G, François O. Fast and efficient estimation of individual ancestry coefficients. Genetics. 2014;196:973–983. https://doi.org/10.1534/genetics.113.160572."}
for k, t in NEW.items():
    el = copy.deepcopy(refs[51]._p); refs[51]._p.addnext(el); p = Paragraph(el, refs[51]._parent)
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
    p.runs[0].text = f"{k}. {t}"; p.runs[0].italic = None; refs[k] = p
ajoute(refs[103], " [Adresse de la page et date de consultation à ajouter (André).]", True)
CIT = re.compile(r"\[(\d+(?:\s*[–,-]\s*\d+)*)\]")
def nums(s):
    o = []
    for x in re.split(r"\s*,\s*", s):
        a = [int(v) for v in re.split(r"\s*[–-]\s*", x)]; o += list(range(a[0], a[-1] + 1))
    return o
def fmt(v):
    v = sorted(v); o = []; i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[j + 1] == v[j] + 1: j += 1
        o.append(f"{v[i]}–{v[j]}" if j - i >= 2 else ", ".join(map(str, v[i:j + 1]))); i = j + 1
    return "[" + ", ".join(o) + "]"
body = A.paragraphs; iref = [i for i, p in enumerate(body) if p.text.strip() == "References"][0]; ifl = [i for i, p in enumerate(body) if p.text.strip() == "Figure legends"][0]
ordre = []
for p in body[:iref] + body[ifl:]:
    for r in p.runs:
        if SC.est_note(r): continue
        for x in CIT.findall(r.text): ordre += [n for n in nums(x) if n not in ordre]
# références appelées seulement par le supplément : à leur rang parmi elles
S = docx.Document(f"{IN}/Supplementary_Data.docx"); Q = list(S.paragraphs)
manq = [n for n in refs if n not in ordre]
MAP = {o: i + 1 for i, o in enumerate(ordre + manq)}; assert sorted(MAP.values()) == list(range(1, 56))
def renum(pars):
    k = 0
    for p in pars:
        for r in p.runs:
            t = CIT.sub(lambda m: fmt([MAP[n] for n in nums(m.group(1))]), r.text); t = re.sub(r"(main text reference )(\d+)", lambda m: m.group(1) + str(MAP[int(m.group(2))]), t)
            if t != r.text: r.text = t; k += 1
    return k
print("références du corps jamais citées dans le corps :", manq, "| runs renumérotés :", renum(body[:iref]) + renum(body[iref + 1 + len(refs):]))
anc = body[iref]._p
for o in sorted(MAP, key=MAP.get, reverse=True):
    p = refs[o]; p._p.getparent().remove(p._p); r = p.runs[0]; r.text = re.sub(r"^\d+\. ", f"{MAP[o]}. ", r.text); anc.addnext(p._p)
json.dump({str(k): v for k, v in MAP.items()}, open(f"{OUTD}/correspondance_references.json", "w"))
# ------------------------------------------------------------------ supplément
renum(Q)
assert Q[68].text.startswith("PERMANOVA stratified by tissue") and Q[81].text == "" and Q[82].text.startswith("Table S10. Dispersion") and Q[86].text.startswith("Figure S5. Dispersion")
k = Q[68]
for i, t in enumerate(["Detailed results. " + PLAQUE[0].replace(" Supplementary Table S8 and Figure S2.", "")] + PLAQUE[1:]): k = apres(k, t)
ajoute(k, " [Trois paragraphes déplacés depuis la partie « Plate position » des Results, 2027-01-01.]", True)
assert "".join(r.text for r in Q[82].runs).startswith("Table S10. ")
for r in Q[82].runs[1:]: Q[82].runs[0].text += r.text
for r in Q[82].runs[1:]: r._r.getparent().remove(r._r)
rep(Q[82], "Table S10. ", "Table S12. "); rep(Q[86], "Figure S5. ", "Figure S6. "); h = [r for r in Q[86].runs if r.text == "10"]; assert len(h) == 1 and Q[86].text.endswith("Supplementary Table S10."); h[0].text = "12"
tpl = S.tables[-1]; assert len(tpl.columns) == 9 and tpl.rows[0].cells[0].text == "Pass"
def cellule(cell, t):
    p = cell.paragraphs[0]; r0 = [r for r in p.runs if r.text][0]; r0.text = ""
    for r in p.runs:
        if r._r is not r0._r: r._r.getparent().remove(r._r)
    for j, (x, it) in enumerate(segs(str(t)) or [("", None)]):
        el = r0._r if j == 0 else copy.deepcopy(r0._r)
        if j: p._p.append(el)
        rr = Run(el, p); rr.text = x; rr.italic = True if it else r0.italic if j == 0 and not it else None
def table(df, larg):
    el = copy.deepcopy(tpl._tbl); t = docx.table.Table(el, tpl._parent); rows = list(t.rows)
    assert len(rows) >= len(df) + 1, (len(rows), len(df))
    for r in rows[len(df) + 1:]: el.remove(r._tr)
    for j, h in enumerate(df.columns): cellule(t.rows[0].cells[j], h)
    for i, r in enumerate(df.itertuples(index=False)):
        for j, v in enumerate(r): cellule(t.rows[i + 1].cells[j], v)
    # mise en forme uniforme (le tableau modèle mélange deux corps de texte) et largeurs adaptées
    t.autofit = False
    for g, w in zip(el.tblGrid.findall(docx.oxml.ns.qn("w:gridCol")), larg): g.set(docx.oxml.ns.qn("w:w"), str(int(w * 1440)))
    for row in t.rows:
        for c_, w in zip(row.cells, larg):
            c_.width = Inches(w)
            for r_ in c_.paragraphs[0].runs: r_.font.size = Pt(7.5); r_.font.color.rgb = RGBColor(0, 0, 0)
    h_ = OxmlElement("w:tblHeader"); t.rows[0]._tr.get_or_add_trPr().append(h_)
    return el
t10 = pd.read_csv(RES + "table_S10.tsv", sep="\t", dtype=str); t11 = pd.read_csv(RES + "table_S11.tsv", sep="\t", dtype=str)
t10.insert(3, "n (stations)", t10.n + " (" + t10.Stations + ")"); t10 = t10.drop(columns=["n", "Stations"]); t10.columns = ["Fish", "Metric", "Tissue", "n (stations)", "Basin R² (%)", "Basin R² expected (%)", "Station within basin R² (%)", "Runs with p < 0.05", "Max p"]
t11["Contrast"] = t11.Contrast + " (" + t11["Fish per category (max)"] + ")"; t11 = t11.drop(columns="Fish per category (max)").rename(columns={"Contrast": "Contrast (samples per category)"}); assert t11.shape[1] == 9 == t10.shape[1]
N10 = "PERMANOVA of basin (Ain, Ardèche, Durance) and station within basin on the averaged dissimilarity matrices, per tissue, metric and sequencing run; values are medians over the three runs. Basin R² expected: mean R² over all distinct assignments of the stations to groups of the observed sizes (378, 210, 105 and 60 for nine, eight, seven and six stations; stations with at least three samples). p-values are the share of these assignments whose pseudo-F, tested against stations within basins, reaches the observed one; the smallest attainable value is 0.003 for nine stations and 0.010 for seven. Exploratory analysis (Materials and Methods §8.12, vii)."
N11 = "PERMANOVA of genotypic category within one station, campaign fitted first and permutations (999) restricted within campaign, per tissue, metric and sequencing run. Right-hand columns: number of tests with p < 0.05 among those possible (four metrics × three runs per tissue; n.t., fewer than three samples in a category). Samples per category: largest number across tissues and runs, in the order of the contrast, re-extracted tissues included. Avignon is restricted to 2015, the only year with hybrids there. In pass 1 only the two listed stations hold at least three intermediate hybrids. Tests are not independent and no correction for multiplicity was applied. Exploratory analysis (Materials and Methods §8.12, viii)."
CAP = ("Figure S5. Drainage basin and community composition. (a) Share of compositional variance between the three basins and between stations of one basin, per tissue; one point per metric (four) and sequencing run (three), all fish; bars, medians; dashed lines, median of the share expected when the nine stations are assigned at random to groups of two, two and five. "
       "(b) Mean squared distance between station × year centroids, corrected for within-group dispersion and relative to the mean pair of the stratum (1, grey line), for pairs of stations processed on the same plates: filled symbols, plates carrying all 2014 samples and both campaigns of the Ain; open symbols, plates carrying the other 2015 samples. Means over the 12 metric × run strata; pairs of campaigns of one station are excluded. "
       "(c) Relative abundance of Deinococcota in the caudal fin, one point per fish (mean of its libraries with ≥ 3,000 reads), by station and year; bars, medians; coloured, the three stations where it is abundant. Exploratory analysis (Materials and Methods §8.12, vii). Supplementary Table S10.")
blank = Q[81]._p; head = Q[82]._p; note = Q[83]; img0 = Q[85]._p
def H(t):
    el = copy.deepcopy(head); p = Paragraph(el, Q[82]._parent)
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
    p.runs[0].text = t; p.paragraph_format.page_break_before = True; return el
def NP(src, t):
    el = copy.deepcopy(src._p); p = Paragraph(el, src._parent); it0 = src.runs[0].italic; f0 = copy.deepcopy(src.runs[0]._r)
    vide(p); r = Run(copy.deepcopy(f0), p); p._p.append(r._r); r.text = ""
    for x, it in segs(t):
        rr = copy.deepcopy(f0); p._p.append(rr); q = Run(rr, p); q.text = x; q.italic = True if it else it0
    p._p.remove(r._r); return el
im = copy.deepcopy(img0)
for r in im.xpath("./w:r"): im.remove(r)
seq = [H("Table S10. Drainage basin and community composition"), table(t10, [.95, 1.05, .65, .85, .55, .65, .7, .6, .5]), NP(note, N10), copy.deepcopy(blank), im, NP(Q[86], CAP), copy.deepcopy(blank),
       H("Table S11. Genotypic category within each station taken separately"), table(t11, [.4, 1.45, 1.35, .6, .55, .5, .55, .6, .6]), NP(note, N11), copy.deepcopy(blank)]
cur = blank
for el in seq: cur.addnext(el); cur = el
Paragraph(im, Q[81]._parent).add_run().add_picture(PNG, width=Inches(6.0))
# ------------------------------------------------------------------ contrôles
def ordre_el(kind, T):
    o = []
    for m_ in re.finditer(rf"{kind}s?\s+S(\d+)", T):
        if int(m_.group(1)) not in o: o.append(int(m_.group(1)))
    return o
corps = "\n".join(sans_note(p) for p in A.paragraphs)
assert ordre_el("Table", corps) == list(range(1, 13)), ordre_el("Table", corps)
assert ordre_el("Figure", corps) == list(range(1, 7)), ordre_el("Figure", corps)
caps = [re.match(r"(Table|Figure|Note) S(\d+)\.", p.text) for p in S.paragraphs]; caps = [(x.group(1), int(x.group(2))) for x in caps if x]
assert [n for k_, n in caps if k_ == "Table"] == list(range(1, 13)) and [n for k_, n in caps if k_ == "Figure"] == list(range(1, 7)), caps
vu = []
for p in A.paragraphs[:[i for i, p in enumerate(A.paragraphs) if p.text.strip() == "References"][0]]:
    for r in p.runs:
        if not SC.est_note(r):
            for x in CIT.findall(r.text): vu += [n for n in nums(x) if n not in vu]
assert vu == sorted(vu), vu
res = [p.text for p in A.paragraphs if p.text.startswith("Background: ") or p.text.startswith("Results: ") or p.text.startswith("Conclusions: ")]
print("mots du résumé :", sum(len(x.split()) for x in res))
A.save(f"{OUTD}/Article.docx"); S.save(f"{OUTD}/Supplementary_Data.docx")
for f in MD5: print(f, hashlib.md5(open(f"{OUTD}/{f}", "rb").read()).hexdigest())
