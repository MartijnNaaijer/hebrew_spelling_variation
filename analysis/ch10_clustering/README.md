# Chapter 10: documents by vowel-letter profile

Replaces the Python notebooks `notebooks/clustering_spelling.ipynb` and
`notebooks/clustering_spelling_for_book_summary.ipynb` (removed from the repository; they are in
the history up to release v1.2.0).

## Steps

Run from the repository root.

1. `Rscript analysis/ch10_clustering/export_cleaned_data.R` writes `data/cleaned_<dataset>.tsv` and
   `data/manifest.tsv` (not in the repository): the cleaned datasets of chapters 8 and 9 (six noun datasets,
   seven verb datasets). Nouns come from `read_nouns()` + `noun_dataset()`; each verb
   `analysis.R` is run only up to its section 2. Nothing is fitted. The counts equal
   Table 6.1 (51,310 noun forms since data release v1.4.0, 51,487 before; verbs 5,716 / 1,200 / 2,186 / 965 / 414 / 3,438 / 2,248; the hiphil 3,437 before data release v1.5.1, the III-he infinitive 963 before commit `4818251`).
2. `Rscript analysis/ch10_clustering/cluster_analysis.R` (with `CH10_GRID_ONLY=1` only the grid of settings, with the
   stored bootstrap support; no figures) runs the three analyses (nouns and adjectives with
   SP, verbs, combined), the bootstrap (`CH10_B` replicates, default 5,000 since 2026-12-04, 1,000 before; `CH10_B=20` for a quick test), the
   grid of settings and the direct group tests (`CH10_BT` permutations, default 10,000), and writes
   `results/` and `figures/` (the figures are not in the repository).

## Method (revision of 2026-11-13)

- Feature = dataset × suffix status (12 noun, 12 verb, 24 combined features). The suffix variable is the one
  of the chapter 8–9 models: `has_prs` for the ל״ה infinitive, no suffix split for the infinitive absolute and
  the triliteral infinitive construct, `has_suffix` otherwise.
- Main profile: percentage of full spelling per feature, shrunk toward the corpus share with 2 pseudo-forms;
  columns weighted by the square root of the feature's share of all forms (the same weights for every
  document). Two check profiles: counts (dataset × spelling × suffix, normalised within each document; the
  main profile of the earlier version) and lexeme-adjusted (each form compared with the spelling of its
  lexeme in the other documents, so that differences in vocabulary drop out).
- Lexeme cap per lexeme (within document and dataset), keeping its share of full spelling; main cut-off 4.
- Documents: at least 80 forms before capping, the same rule in all analyses; units as in the models
  (`scr_book2`, 1QIsaᵃ in two halves).
- Ward linkage on Euclidean distances (`hclust(..., 'ward.D2')`); a map of the first two principal
  components of the main profile next to each dendrogram.
- Bootstrap support: lexemes (all forms of a lexeme in a document and dataset) resampled within each
  document. Grid of 36 settings: cut-off 2, 4, 10, none × documents 50, 80, 120 × the three profiles.
- Rule fixed in advance: a cluster counts as an orthographic affinity only if its support with the main
  profile is at least 70 percent, it recurs in at least two-thirds of the settings that can be evaluated for it
  (24 if all 36 can), and it contains at most half of the documents (a larger cluster is the rest of a split).
  A setting in which fewer than two members of the cluster are included cannot be evaluated for it.
- Direct tests of groups named in advance: the mean distance within a group against 10,000 random sets of the
  same size from a reference pool (`group_tests.tsv`); two-group contrasts with a permutation F test
  (PERMANOVA): Trebolle's two series, with and without the Pentateuch, and SP against MT Pentateuch
  (`group_contrasts.tsv`).

## Output

- `results/clades_support.tsv`: every cluster of the main trees, with its support, its recurrence over the
  settings (`recur`, out of `evaluable`) and whether it meets the rule (`affinity`).
- `results/table_10_1_supported_clusters.tsv`: the clusters of Table 10.1.
- `results/settings_grid.tsv`: agreement of each setting with the main tree (adjusted Rand indices, unrounded).
- `results/ari_medians.tsv`: the medians of these indices at three to six clusters (§10.4.5), over all settings and
  over those with the main profile; `median_without_main` leaves out the main analysis itself (index 1).
- `results/group_tests.tsv`, `results/group_contrasts.tsv`: the direct tests.
- `results/pca_loadings.tsv`: loadings of the principal components (second component oriented by `orient_pc2()`).
- `fig_pca_biplots.R` and `fig_pca_loadings.R` (run after `cluster_analysis.R`, no new analysis): the maps with the
  feature loadings as arrows (`figures/fig_ch10_<analysis>_biplot`) and the loadings of the first two components
  (`figures/fig_ch10_pca_loadings`, `results/pca_loadings_oriented.tsv`, first component oriented as on the maps).
- `results/profile_rates_<analysis>.tsv`, `results/percent_full_<analysis>.tsv`: the main profile and the
  percentages of full spelling shown in the heatmaps; `results/group_percent_full.tsv`: group means.
- `results/documents.tsv`: the documents of each analysis with their number of forms.
- `figures/fig_ch10_<analysis>_dendrogram|heatmap|map.png|pdf`.

## History

- 2026-11-03: first version (counts profile as the main profile, bootstrap of single forms).
- 2026-11-04: rerun on data release v1.2.0 (same documents; trees identical for the nouns and changed only in
  small, unsupported clusters for the verbs).
- 2026-11-13: the methodological revision described above (main profile, lexeme bootstrap, rule fixed in
  advance, direct tests, map). The earlier version is in the repository history. Results: only QSP clusters
  meet the rule (verbs 11Q5 + 1QIsaᵃ I + II, 97 percent, 36 of 36 settings; 11Q5 + 1QIsaᵃ II in the verb and
  combined analyses); MT Pentateuch and SP are cohesive in every profile; SP differs from MT Pentateuch
  (F = 8.9, p = 0.009); MT LBH is not cohesive (p ≥ 0.32); Trebolle's series do not differ.

- 2026-11-14, data release v1.4.0 (XLB=/ removed from the nouns, see `../ch08_nouns_adjectives`): 51,310 noun
  forms (51,487 before). The noun cluster 11Q5 + 1QIsaᵃ II + 4Q27 now meets the rule, narrowly (support 71
  percent, 27 of 36 settings; before 69 percent, 26). MT Kings + Samuel (combined) 61 percent (56). SP vs MT
  Pentateuch F = 8.8 (8.9), p = 0.009. No group test crosses 0.05; the verb results are unchanged.
- 2026-12-04, data release v1.5.1 (triliteral hiphil: the flags of reconstructed letters were misaligned with
  the stem; 25 scroll forms out, 26 in, 3,438 forms) and 5,000 bootstrap replicates instead of 1,000 (author).
  With 1,000 replicates two clusters moved around the 70 percent threshold by chance. With 5,000: combined
  11Q5 + 1QIsaᵃ II 71 percent (meets the rule); the noun cluster 11Q5 + 1QIsaᵃ II + 4Q27 69.6 percent (no
  longer meets it; not caused by the hiphil data); verbs 11Q5 + 1QIsaᵃ I + II 97 percent (36 settings).
  The sign of a principal component is arbitrary, and prcomp() reversed the second component of the verbs; it is
  now fixed by `orient_pc2()` (loadings sum to a positive value), which keeps the orientation of the printed maps.
- 2026-12-12, data of commit `4818251` (after v1.5.1): two III-he infinitives restored (965 forms; 4Q37 Deut.
  5.1, 4Q51 2 Sam. 24.17). 4Q37 enters no analysis and 4Q51 has too few verbal forms for the verb analysis, so
  the noun and verb results are identical; the combined analysis gains one 4Q51 form (256). Supports change
  by less than one percentage point, no cluster crosses the rule, no group test or contrast changes its
  conclusion (combined lexeme-adjusted MT LBH ratio 0.9450 -> 0.9448, printed 0.95 -> 0.94).
- 2026-12-19: a setting in which fewer than two members of a cluster are included was counted as a recurrence; it
  is now not evaluable, and the rule uses the evaluable settings. No cluster with at least 70 percent support is
  affected; the three clusters that meet the rule keep 36, 30 and 27 of 36. MT Micah + Mur88 Micah: 24 of 24 (before
  36 of 36). The medians of the adjusted Rand index are calculated from unrounded indices: verbs / nouns / combined
  0.51 / 0.34 / 0.31 for all settings, 0.78 / 0.37 / 0.38 for the main profile. Bootstrap, tests and figures unchanged.
