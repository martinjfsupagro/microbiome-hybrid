# A_FAIRE — passations par type de session

État au **2027-01-01**. Sections *Analyse* et *Rédaction* mises à jour après le retour d'André ; *Autre* inchangée depuis le 07/10, *Soumission de données* depuis le 06/10, *Bibliographie* depuis le 05/10.
Chaque section est réécrite par la session concernée à sa clôture (cf. `README.md` du dossier).

---

## Analyse

- **Fait le 2027-01-01** : effet du bassin, Avignon / Saint-Just, tests par station, alpha par bassin (R43–R46). Ouvert : origine du Deinococcus en caudale `[À CONFIRMER]`.
- **Fait le 06/10** : test R31 (contrôle v, R36 : dominance de *C. nasus* non attribuable à l'ordre ; ordre effectif sur l'alpha du hindgut) ; contrôle (vi) campagne de pêche (R39 : détections maintenues, 46 → 52 runs) ; composition en phylums (R37) ; ordination (R38) ; nageoire caudale du Largue (R40) ; taille par catégorie (R42). D2 tranchée (séjour en vivier, hypothèse non testable ici, R32). Abondance différentielle **abandonnée** (décision de JF).
- **Validé par JF le 07/10** : les choix techniques du 4H pris par l'agent le 03/10 (1 000 lectures au genre, N commun, 500 bootstraps ; Jaccard principal, Bray-Curtis en sensibilité). R33 inchangé.
- **Ouvert, facultatif** : identité de l'ASV0185 (phylum non assigné, 80 % du midgut de 2015_Caa_1003 ; BLAST non fait) ; part des Mycoplasmatales (comptées dans *Bacillota* par SILVA 138.2) ; mécanisme de l'excès de 12S en plaque 2, colonnes 06–08 `[À CONFIRMER]` ; mécanismes R22/R29/R30 `[À CONFIRMER]`.

**Passation.** Aucun calcul en attente, plus aucune validation attendue (4H validé le 07/10) : tout ce que l'article cite est calculé, contrôlé (script 40 95/95, script 30 44/44) et consigné (R36–R42). Les points ouverts sont facultatifs et ne bloquent pas la soumission. Lire d'abord R36–R42 dans `RESULTATS.md`.

## Rédaction

- **Fait le 2027-01-01** : retour d'André intégré (`scripts/79`, `docs/reponses_andre_2027-01-01.md`), paquet régénéré (21 Additional files, 4 marqueurs).
- **Attendu de JF** : (1) DOI Zenodo ; (2) rôle des financeurs ; (3) rôle d'E. Guivier et autres remerciements ; (4) titre définitif ; (5) nom et adresse actuels de l'affiliation 1 ; (6) lettre d'accompagnement, relecteurs suggérés ; (7) références : règle de l'année du volume imprimé, notice Sinama 2013, pertinence de Wang 2015 et Sevellec 2014, défauts de forme (`docs/points_a_regler_2026-10-07.docx` : **numéros d'avant la renumérotation**, table `docs/biblio/correspondance_references_2027-01-01.json`).
- **Attendu d'André** : contributions des auteurs ; accession des lectures RNA-seq ; ordre des deux seuils de génotypes manquants (< 20 % puis ≤ 10 %) ; adresse de la page GATK ; relecture de la version intégrée.
- **À vérifier** : Russell et al. 2026 [20] — le texte dit qu'un effet de l'ascendance sur la composition « was not supported », alors que le titre de l'article annonce l'inverse (« while ancestry influences community composition »).
- **Règle** : toute correction se fait dans `MS` / `MS-SUP`, puis le paquet est **régénéré** par les scripts 72, 73 et 75 (`docs/soumission/LISEZMOI.md`) ; mettre à jour les md5 attendus en tête du script 72. Contributions, financeurs, DOI et remerciements restent des marqueurs insérés par le script 72.

**Passation.** Article et supplément à jour du retour d'André, contrôles passés. Restent les informations ci-dessus. Lire d'abord `docs/reponses_andre_2027-01-01.md`.

## Bibliographie

- **Prêt à consommer** : `docs/biblio/microbiome_hybrid_all_refs.bib` — 223 notices, champs
  `author` reconstruits le 25/09 et validés contre Crossref sur 40 DOI. C'est le fichier qui
  fait foi ; les autres `.bib` du dossier sont thématiques (`hybrid_microbiome_refs`,
  `fish_microbiome_key_refs`, `batch_effect_sota`, `rarefaction_sota`).
- **Réglé le 05/10** : les trois références sans DOI (thèses de Kiel et de Washington University, notice MPDL de Wang & Baines 2014) n'ont pas de version publiée dans Crossref ; aucune n'est citée dans l'article. Small 2019 et Sevellec 2019 propagés dans la `.bib` (script 46).
- **Ouvert** : texte intégral du cadre 4H (DOI `10.1111/2041-210x.14279`) **relu le 05/10** (artefact du projet, PDF non déposé sur le dépôt public) : valeurs de la Discussion conformes à leur Table 3 ; leurs **tables supplémentaires** (`CAMPER-SI`, fournies par JF le 05/10) confirment l'exclusion de ρ ≥ 0,8 et donnent 0,066 (et non 0,067) pour la variation de l'axe parental entre 1 000 et 10 000 lectures ; `docs/note_sensibilite_4H.md` attribuait au lézard un « 0,013 » qui est la valeur du maïs (Table S.4.1).
- **Attendu de la Rédaction** : rien en attente ; la biblio suit la rédaction.

## Soumission de données

- **État** : PRJEB124417 corrigé le 06/10 (44 dates de Pertuis, 727 `host subject id` préfixés) et vérifié par JF à 15:02 : 5 339/5 339 (R41) ; en ligne, **non public**.
- **Défaut résiduel** (trouvé le 06/10 au soir) : TITLE de ERS31168490 (`15Per2015Ch03A`, pêché le 2014-08-20) = « … Per 2015, individual 2015 », attendu « … Per 2014, individual 2015 ». La vérification l'a déclaré conforme parce que sa valeur de référence portait la même erreur.
- **À faire, par un humain** (identifiants Webin au clavier) : (1) MODIFY de ce seul TITLE, construit **depuis l'état déposé** (méthode de `scripts/53`, jamais depuis le XML d'août), test puis production ; corriger aussi la valeur de référence avant de revérifier par `7_verifier_exhaustif.sh` ; (2) ouverture publique **à la soumission de l'article** (décision du 03/10).
- **Recettes à ne pas re-découvrir** : `build_ena_modify.py` depuis le XML d'origine ramène les 4 612 champs corrigés à leur valeur d'août (incident du 06/10) ; `6_etat_du_depot.sh` est périmé (garde `FORCER_ETAT_AOUT=1`) ; un reçu vide ou `success=false` sans accession n'altère pas l'état : vérifier avant toute relance ; FTP Webin inutilisable, `webin-cli -ascp` via le conteneur.
- **Leçon du 30/09, toujours valable** : ne jamais écrire dans `docs/manuscrit/` depuis une session Soumission.

**Passation.** Un seul champ à corriger (TITLE de ERS31168490), puis l'ouverture publique au moment de la soumission. Lire `ena_deposit/MEMO_corrections_restantes.md` (procédure du 06/10) et R41.

## Autre (données d'André, hygiène du dépôt)

- **André** : réponses du 06/10 consignées (`ANDRE-1006`) et portées au manuscrit ; B. Hérodet placé en remerciements (JF, 07/10) ; reste sa part des contributions (voir Rédaction).
- **Dépôt GitHub** : **public** (vérifié le 07/10) et synchronisé le 07/10 sur le commit qui porte cette mise à jour (décision de JF : historique complet, `_etat/` et `MS` annoté compris ; ils étaient déjà publics dans l'état du 05/10, `7c55973`). Pousser à nouveau après chaque session, par bundle (README, « Pushing from meso ») et sans `--force`. Restent l'archive Zenodo et le DOI (marqueur de la section Availability).
- **Hygiène, sans urgence** : `CLAUDE.md` périmé ; 33 fichiers en doublon à la racine ; 0,97 Go de tables ASV redondantes ; `results/fastqc_durance*` et `ena_deposit/webin_out_*` archivables ; `scripts/41` écrit encore `fig_S3_permdisp.png` (nom historique de la Figure S5) ; `metadata/analysis_metadata.csv` porte des dates de collecte par station (listes du type « 2014-07-17;2015-07-10 »), l'ENA par échantillon (alignement facultatif) ; `IDX-HYB` non utilisé.
- **Attention** : dépôt modifié en parallèle par d'autres sessions ; `git status` et relecture avant toute écriture dans `_etat/`.

**Passation.** Miroir GitHub public, à jour au 07/10 : le resynchroniser après chaque session qui commite. Restent l'archive Zenodo (DOI) et l'hygiène, sans urgence. Lire cette section puis `docs/soumission/LISEZMOI.md`.

