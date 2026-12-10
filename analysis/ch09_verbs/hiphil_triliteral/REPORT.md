# Hiphil of triliteral verbs — analysis report

*Rebuilt 2026-10-15; updated 2026-12-05 for data release v1.5.1. Script:
`hiphil_triliteral/analysis.R`. Figures and tables: `hiphil_triliteral/figures/`.
Model set approved by the author on 2026-10-15; final model **M7** (author,
2026-10-18). All models, k-folds, robustness and prior fits refitted on v1.5.1
(`hif_d5_*`, 2026-12-04/05, approved by the author). The report and tables of
the earlier fits are in the repository history (release v1.5.1 and before).*

Intervals: median with 95% quantile interval (66% in the figures), logit
scale unless an odds ratio (OR) is given; pd = probability of direction;
credible = pd ≥ 0.975. Reference levels: MT Pentateuch, imperfect, no suffix.

## Summary

- The triliteral hiphil (forms with hireq) is mostly full everywhere: 88% in
  the MT and 88–93% in the scrolls. In the basic form (imperfect without a
  suffix) the corpus groups do not differ credibly (93–99% predicted).
- The defective spellings that remain are concentrated in two places: the
  **wayyiqtol** and **forms with a suffix**. Both are much more defective in
  the MT Pentateuch and the MT Former Prophets than elsewhere.
- **Wayyiqtol.**
  - Observed: MT Pentateuch 35% full, Former Prophets 40%, against LBH 90%
    and QSP 9/9.
  - The wayyiqtol is credibly more defective than the imperfect in the MT
    Pentateuch, Former Prophets and other books (OR 1/16, 1/27, 1/7), but not
    in MT LBH, non-QSP or QSP.
  - In the wayyiqtol, MT LBH (OR 35) and QSP (OR 63) are credibly fuller
    than the MT Pentateuch.
- **Suffix.**
  - A suffix lowers fullness strongly in the MT Pentateuch, Former Prophets
    and LBH (OR 1/9, 1/13, 1/8), less in the MT other books (1/3), and not
    credibly in the scrolls. The QSP estimate is borderline (−1.29
    [−2.55, 0.01], pd 0.974; credible with prior sd 1.5 and 4).
  - With a suffix, MT other books and non-QSP are credibly fuller than the
    MT Pentateuch (OR about 5–6). The QSP difference (pd 0.96) rests partly
    on 1QIsaa.
- **Other tenses.** The perfect is fuller than the imperfect in all groups
  except QSP. The imperative and the inf. construct are fuller in some
  groups. The participle does not differ credibly from the imperfect.
- **The k-fold.** M7 is the best-predicting model. Tense (+123.5 elpd) and
  suffix (+42.2) carry most of the predictive information. The corpus groups
  clearly improve the prediction of new books over the book's model without
  them (+33.0, SE 11.2). The two interactions bring a small gain, within one
  SE (rule 4).
- The book's conclusion of **no document-group effect had to be revised**
  (done in the book; see the comparison with the book).

## Descriptive results

`table_hif_groups.csv`, `_tenses`, `_suffix`, `_suffix_types`, `_prefix`,
`_first_letter`, `_lexemes`, `_parallel_passages`:

| Corpus group | n | full | without / with suffix | wayyiqtol |
|---|---|---|---|---|
| MT Pentateuch | 585 | 86% | 92% / 69% | 19/54 (35%) |
| MT Former Prophets | 529 | 78% | 82% / 59% | 50/124 (40%) |
| MT LBH | 373 | 94% | 98% / 82% | 78/87 (90%) |
| MT other books | 1313 | 91% | 94% / 83% | 47/75 (63%) |
| Non-QSP | 317 | 88% | 88% / 87% | 17/23 (74%) |
| QSP | 321 | 93% | 95% / 89% | 9/9 |

- **Data.** 3438 forms with hireq (2800 MT, 317 non-QSP, 321 QSP), 397
  defective. The forms without a hireq (mostly wayyiqtol, imperative and
  imperfect with sere) are only tabulated. 4Q82 Amos 8:5 נשבים is excluded
  (a completely different reading; by passage since 2026-10-19).
- **Data release v1.5.1.** The flags of reconstructed letters were misaligned
  with the stem in the pipeline, so some scroll forms were wrongly excluded as
  reconstructed and others wrongly kept: 25 scroll forms left the data and 26
  entered (MT unchanged). Three manuscripts enter the hiphil data (1Q12, 4Q19,
  4Q69).
- **Suffix types.**
  - MT pronominal suffix 78% full (553 forms), masc. pl. -JM 51% (57,
    participles), paragogic nun 59% (22). The other nominal endings are
    nearly always full.
  - Paragogic nun: 35 forms, 22 MT and 13 in the scrolls (8 of 13 full).
    In the scroll data the paragogic nun has `has_prs = 1`.
  - `has_suffix` includes the paragogic nun, as in the book.
- **Prefix.** Outside the wayyiqtol there is no difference in the MT and
  non-QSP. QSP is lower with a prefix (87% vs 96%), mainly W + imperfect
  (18/24); 11 of the 13 defective forms are from 1QIsaa. The MT W + imperfect
  is also lower (78%), probably short (jussive) forms. Not modelled: the
  prefix is a proxy for the wayyiqtol (rule 3(ii)).
- **First letter.** MT imperfect J- 85% vs T- 91%. Not modelled (proxy for
  person and tense).
- **Verb classes.** I-nun 90% vs 87% for the others (MT). There are no
  ayin-ayin or III-he verbs, and I-yod is one lexeme. Not modelled.
- **Parallel passages.** Paired by `mt_match`, the MT form matched in the
  preprocessing (`parallel_forms_matched()`). The scrolls are not fuller than
  the MT: non-QSP 20 MT-fuller vs 18 scroll-fuller (261 both full, 18 both
  defective; 317 in all); QSP 13 vs 13 (287 both full, 8 both defective; 321).
- **Lexemes.** No single lexeme dominates: NGD[ 281, NYL[ 194, QRB[ 162
  forms, all 90–95% full.

## Method

- Bernoulli (logit) models in brms with nested random intercepts
  `(1 | scr_book2/lex)`.
- `corpus_group`: MT Pentateuch (reference), MT Former Prophets, MT LBH, MT
  other books, non-QSP, QSP.
- `vt` has the imperfect as reference. `has_suffix` follows the book
  (pronominal suffix, nominal ending, paragogic nun).
- Priors: normal(0, 2.5) on the intercept and coefficients, exponential(1)
  on the SDs. The prior predictive check (`check_hif_prior_predictive`)
  covers the whole range.
- Sampler: 4 chains, adapt_delta 0.99. The model set uses warmup 2000 / 6000
  iterations (16000 draws); the robustness, drop-one and prior fits 1000 /
  3000 (8000 draws), as in the earlier fits.
- Grouped 5-fold k-fold: every scroll-book is left out as a whole. No Bayes
  factors.
- Final model chosen by the credible-effects rules (`analysis/README.md`).

## Model comparison

`table_hif_kfold.csv`. All formulas include `(1 | scr_book2/lex)`.

| Model | Fixed part | elpd diff | SE |
|---|---|---|---|
| **M7** | corpus_group × vt + corpus_group × has_suffix | 0 | – |
| M5 | M4 + corpus_group × has_suffix | −2.6 | 6.7 |
| M6 | M4 + corpus_group × vt | −3.8 | 4.5 |
| M4 | corpus_group + vt + has_suffix | −9.5 | 8.1 |
| n9v2 | vt + has_suffix (the book's model) | −33.0 | 11.2 |
| M7_no_suffix | corpus_group × vt | −42.2 | 10.2 |
| M3 | corpus_group + vt | −48.2 | 11.8 |
| M7_no_vt | corpus_group × has_suffix | −123.5 | 16.7 |
| M2 | corpus_group | −173.8 | 19.0 |
| M1 | corpus (MT / non-QSP / QSP) | −196.6 | 21.9 |
| M0 | null | −201.5 | 21.9 |

- All 15 fits converged: max Rhat ≤ 1.006, min bulk ESS 1050, no divergent
  transitions.
- Most of the gain comes from the tense (M2 → M3, +125.6) and the suffix
  (M3 → M4, +38.7).
- The corpus groups clearly improve on the book's n9v2 (M7 +33.0, SE 11.2;
  M4 +23.5). The three-level corpus (M1) gives none: the MT groups differ
  more from each other than the scrolls differ from the MT.
- The interactions bring a small gain: M7 is ahead of M4 by 9.5 (SE 8.1),
  and M5 and M6 are within one SE of M7.
- Before v1.5.1, M4 was ahead (M7 −1.7, SE 7.9; n9v2 −13.7, SE 9.7); with the
  corrected data M7, the retained model, also predicts best.

### Drop-one comparison for M7 (rule 4)

`table_hif_kfold_drop_one.csv` (reduced model minus M7):

| Effect dropped | Model | elpd diff | SE |
|---|---|---|---|
| corpus group × suffix | M6 | −3.8 | 4.5 |
| corpus group × tense | M5 | −2.6 | 6.7 |
| corpus group (with its interactions) | n9v2 | −33.0 | 11.2 |
| tense (with corpus group × tense) | M7_no_vt | −123.5 | 16.7 |
| suffix (with corpus group × suffix) | M7_no_suffix | −42.2 | 10.2 |

Tense, suffix and corpus group are clearly needed (corpus group about 3
SE). Each interaction gives a gain of less than one SE (see rule 4 below).

## Final model M7

`has_vowel_letter ~ corpus_group * vt + corpus_group * has_suffix + (1 | scr_book2/lex)`

Figures and tables: `fig_hif_effects` / `table_hif_effects.csv` (total
effects per corpus group), `fig_hif_predicted` / `table_hif_predicted.csv`,
`table_hif_fixed_effects.csv` (coefficients).

**Why this model (rules 1–3).**

- Both interactions have credible levels in M7: MT other books × suffix
  +1.11 [0.20, 2.05], non-QSP × suffix +2.11 [0.86, 3.42], QSP × wayyiqtol
  +3.68 [0.81, 7.00] and, new on v1.5.1, non-QSP × wayyiqtol +1.79 [0.07,
  3.57] (the wayyiqtol effect is weaker in non-QSP than in the MT
  Pentateuch; the total effects in non-QSP are not credible, see below).
- The credible total effects survive without 1QIsaa, without NGD[ and with
  prior sd 1.5 and 4 (see Robustness), so they are not lexeme effects (rule
  3(i)).
- They are not proxies for another variable in the model (rule 3(ii)).
- M5 would leave out the tense interaction and M6 the suffix interaction; M4
  would leave out both. All of them drop robust credible effects, and all
  predict slightly worse.

**Total effects in M7** (main effect + interaction; logit [95%], pd for
non-credible values; credible values in bold):

| Effect | MT Pent. | MT Former Pr. | MT LBH | MT other | Non-QSP | QSP |
|---|---|---|---|---|---|---|
| Group vs MT Pent., imperfect, no suffix | – | 0.17 [−1.29, 1.69] | 1.64 [−0.23, 3.68] .955 | 0.46 [−0.68, 1.67] | −0.32 [−1.51, 0.94] | 0.54 [−0.95, 2.02] |
| Group vs MT Pent., with suffix | – | −0.16 [−1.85, 1.52] | 1.83 [−0.22, 4.04] .959 | **1.58 [0.31, 2.94]** | **1.78 [0.33, 3.31]** | 1.50 [−0.18, 3.22] .960 |
| Group vs MT Pent., wayyiqtol | – | −0.37 [−1.99, 1.18] | **3.55 [1.70, 5.48]** | 1.32 [−0.13, 2.83] .964 | 1.46 [−0.31, 3.35] .947 | **4.14 [1.20, 7.75]** |
| Suffix within group | **−2.24** | **−2.58** | **−2.05** | **−1.14** | −0.14 .61 | −1.29 .974 |
| Wayyiqtol vs imperfect | **−2.76** | **−3.31** | −0.85 .83 | **−1.92** | −0.99 .89 | 0.83 .71 |
| Perfect vs imperfect | **1.62** | **1.57** | **3.35** | **2.07** | **2.09** | 0.77 .84 |
| Imperative vs imperfect | 1.41 .968 | 0.82 .85 | 0.14 .54 | **1.74** | 0.26 .61 | 1.83 .961 |
| Inf. constr. vs imperfect | 0.82 .93 | **1.54** | **3.03** | 0.83 .96 | 0.13 .57 | −0.86 .84 |
| Participle vs imperfect | 0.33 .73 | 0.02 .52 | −1.02 .87 | 0.70 .96 | 0.49 .76 | 1.04 .89 |

**Predicted probability of full spelling** (typical book and lexeme,
`re_formula = NA`; median [95%]):

| Group | impf | impf + suffix | wayq | wayq + suffix |
|---|---|---|---|---|
| MT Pentateuch | 95% [88, 98] | 68% [43, 86] | 56% [29, 80] | 12% [4, 31] |
| MT Former Prophets | 96% [88, 99] | 64% [32, 87] | 46% [22, 73] | 6% [2, 20] |
| MT LBH | 99% [95, 100] | 93% [67, 99] | 98% [91, 100] | 85% [56, 96] |
| MT other books | 97% [94, 99] | 91% [82, 96] | 82% [65, 93] | 60% [37, 81] |
| Non-QSP | 93% [86, 97] | 93% [81, 98] | 84% [56, 96] | 82% [51, 96] |
| QSP | 97% [91, 99] | 90% [71, 98] | 99% [83, 100] | 96% [60, 100] |

- **Corpus groups.**
  - In the imperfect without a suffix, no group differs credibly from the MT
    Pentateuch. MT LBH is the largest difference (+1.64, pd 0.955).
  - The differences lie in the wayyiqtol (MT LBH and QSP credible; MT other
    books and non-QSP pd 0.95–0.96) and in forms with a suffix (MT other
    books and non-QSP credible; QSP and MT LBH pd 0.96).
  - MT Former Prophets does not differ from the Pentateuch anywhere.
- **Wayyiqtol.** Strongly more defective than the imperfect in the older MT
  books and the other books. Predicted wayyiqtol without a suffix: 56% in
  the Pentateuch and 46% in the Former Prophets, against 98% in LBH and 99%
  in QSP.
- **Suffix.** Predicted imperfect with a suffix: 68% in the Pentateuch and
  64% in the Former Prophets, against 90–93% elsewhere. In the QSP scrolls
  the suffix effect is borderline (pd 0.974).
- **Other tenses.** The perfect is fuller than the imperfect in every group
  except QSP (+1.6 to +3.4). The inf. construct is credibly fuller in the MT
  Former Prophets and LBH, the imperative in the MT other books. The MT LBH
  perfect and inf. construct cells are (nearly) 100% full, so their
  interaction terms rest partly on the prior.

**The QSP wayyiqtol cell is small:** 9 forms, all full, from 6 lexemes
(<MD[ 3, NGD[ 2) and 6 scroll-books; 5 are left without 1QIsaa. The
interval is wide, so the size of the effect rests on the prior (see
Robustness). Its direction does not: it is not one lexeme or one scroll. The
MT LBH wayyiqtol (87 forms, 78 full, 37 lexemes, 5 books) is the
better-supported part of the same pattern.

### Credible but small gain in the k-fold (rule 4)

M7 predicts new books best, but its lead over the additive M4 is about one
SE (9.5, SE 8.1), and dropping either interaction costs less than one SE
(−3.8 and −2.6). Corpus group as a whole brings +33.0 (SE 11.2). Reasons why
the interactions add little:

- **Few forms behind the group-specific terms.** QSP has 9 wayyiqtol forms
  and non-QSP 23. The suffixed forms in the scrolls (95 + 73) are 87–89%
  full, so a QSP or non-QSP form is already well predicted by its group's
  intercept.
- **Whole books are left out.** The MT LBH wayyiqtol comes from 5 books.
  When one is left out, the group-specific term rests on the other four.
- **Large variation between lexemes within books** (SD 1.67, against 0.90
  between books): much of what a new book does is not predictable from the
  fixed effects.

What this means for the conclusion: the interactions describe where the
corpora differ. The older MT books (Pentateuch, Former Prophets) keep
defective spellings in the wayyiqtol and in suffixed forms, while LBH and
the scrolls write the yod there as well. These are real differences in the
data; the main effects (tense, suffix, corpus group) carry most of the
predictive information.

## Effects not in the final model

- All modelled effects are in M7. Levels without a credible effect are
  shown with their intervals in `fig_hif_effects` (rule 2), so no
  `fig_hif_effects_not_in_final_model` is made.
- Not modelled (descriptive only): the prefix (proxy for the wayyiqtol,
  rule 3(ii)), the first letter, the verb classes and the suffix types.
- **QSP × suffix** is not credible in M7 (+0.96 [−0.47, 2.40], pd 0.91).
  With a suffix, QSP vs MT Pentateuch is +1.50 (pd 0.960) in M7 and credible
  in M5 (+1.85, pd 0.988), but without 1QIsaa it drops to +1.32 (pd 0.877):
  it rests largely on 1QIsaa. Of the 73 QSP suffixed forms, 56 are from
  1QIsaa (51 full).

## Robustness

`fig_hif_robustness`, `table_hif_robustness.csv`: M7, M5, M7 without
1QIsaa, M7 without NGD[, and M7 with prior sd 1.5 and 4. Total effects
(logit, pd):

| Effect | M7 | M5 | no 1QIsaa | no NGD[ | sd 1.5 | sd 4 |
|---|---|---|---|---|---|---|
| MT other books vs Pent., with suffix | 1.58 .992 | 1.82 .998 | 1.55 .989 | 1.56 .992 | 1.29 .988 | 1.70 .993 |
| Non-QSP vs Pent., with suffix | 1.78 .991 | 1.97 .999 | 1.73 .989 | 1.76 .991 | 1.48 .989 | 1.93 .993 |
| QSP vs Pent., with suffix | 1.50 .960 | 1.85 .988 | 1.32 .877 | 1.45 .959 | 1.30 .958 | 1.53 .955 |
| MT LBH vs Pent., wayyiqtol | 3.55 1.000 | (2.43)* | 3.51 1.000 | 3.60 1.000 | 2.98 1.000 | 3.83 1.000 |
| QSP vs Pent., wayyiqtol | 4.14 .998 | (0.42)* | 4.09 .985 | 3.99 .995 | 2.68 .990 | 5.68 1.000 |
| Suffix in MT other books | −1.14 1.000 | −1.11 1.000 | −1.14 1.000 | −1.03 1.000 | −1.13 1.000 | −1.13 1.000 |
| Suffix in QSP | −1.29 .974 | −0.80 .895 | −1.63 .911 | −1.17 .965 | −1.18 .977 | −1.35 .979 |
| Wayyiqtol in MT Pentateuch | −2.76 1.000 | – | −2.74 1.000 | −2.64 1.000 | −2.42 1.000 | −2.97 1.000 |

\* M5 has no corpus group × tense term; its value is the corpus effect
without a suffix.

- **Without 1QIsaa** (252 of the 321 QSP forms left out): the MT other
  books and non-QSP suffix effects are unchanged. QSP in the wayyiqtol (5
  forms left) is still credible. The QSP difference with a suffix weakens.
- **Without NGD[** (281 forms): all credible effects stay.
- **Prior sensitivity.** Every credible effect stays credible with sd 1.5
  and 4. The QSP suffix effect, borderline with sd 2.5 (pd 0.974), is just
  credible with sd 1.5 (0.977) and 4 (0.979). The sizes of the effects in
  thin or all-full cells depend on the prior: QSP in the wayyiqtol is +2.7
  with sd 1.5 and +5.7 with sd 4 (OR 15 to 290). The suffix effects in MT
  other books and non-QSP move little (1.3–1.9).
- **Reference level.** Unlike in infc_qal_triliteral, the MT Pentateuch is
  not nearly all defective here (86% full), so the prior on the contrasts
  does not shrink large effects in the basic form.

## Model checks

- **Convergence.** M7: max Rhat 1.002, min bulk ESS/draws 0.173, no
  divergent transitions (`check_hif_trace`, `check_hif_dens`). All other fits:
  max Rhat ≤ 1.006, no divergences.
- **Posterior predictive checks** (`check_hif_ppcheck_bars`, `_mean`):
  fine.
- **Groups** (`check_hif_ppc_groups`, `_tenses`, `_lexemes`): the observed
  share lies inside the 95% predictive interval in every corpus group ×
  suffix cell (e.g. MT Pentateuch with suffix 69% observed, 70% predicted),
  in every corpus group × tense cell, including the wayyiqtol gradient and
  the all-full cells, and for the largest lexemes (NBV[ 100% observed, 96%
  [91, 100] predicted).
- **Bayes R2** 0.42 [0.36, 0.47].
- **LOO** (for completeness; the k-fold is used for comparison): elpd
  −924.7 (SE 37.2), 3 observations with Pareto k > 0.7 (0.1%).
- **In-sample classification** (full = positive class): accuracy 0.929,
  sensitivity 0.991, specificity 0.448. Defective forms are hard to predict
  because they are rare (12%).
- Book random intercepts: `check_hif_random_books`.

## Comparison with the book

The book's section 9.7 was first written with the fits on the data before
v1.5.1; it and the related passages of chapters 6, 10, 11 and 14 were then
brought in line with these results (2026-12-05). Main points:

- **Table 9.57 (9v2: vt + has_suffix).** The refitted n9v2
  (`table_hif_n9v2_fixed_effects.csv`) gives nearly the same values as the
  book's: intercept 3.36 (book 3.53), imperative 1.19 (1.42), inf.
  construct 0.86 (0.96), perfect 1.75 (1.82), participle 0.28 (0.31),
  wayyiqtol −2.14 (−2.20), suffix −1.49 (−1.58).
- **Document groups.** Already revised in the book (they differ in the
  wayyiqtol and with a suffix, not in the basic imperfect). New on v1.5.1:
  they now also clearly improve the prediction of new documents (+33.0, SE
  11.2, against +12.0, SE 13.0 before).
- **No credibility changes** among the total effects (Table 9.61). Table 9.61
  printed posterior means for the intercept and SDs; the new values are
  medians, as its title says.
- **The wayyiqtol "archaism".** The book's interpretation (Andersen and
  Forbes: the defective hiphil as an archaism, kept longest in the
  wayyiqtol) is supported: the wayyiqtol is defective in the MT Pentateuch,
  Former Prophets and other books, but not in LBH or the QSP scrolls.
- **Counts and parallels.** 3438 forms (317 non-QSP, 321 QSP); paragogic nun
  35; parallels non-QSP 261 / 18 / 20 / 18, QSP 287 / 8 / 13 / 13 (both full /
  both defective / MT fuller / scroll fuller).

## Points for the author

1. **QSP in the wayyiqtol** (9 forms, all full) is credible in every
   variant, but its size depends on the prior (OR 15–290). Report the
   direction, not the size.
2. **QSP suffix effect** is borderline (pd 0.974); the book now says so in
   §9.7 and in the chapter 9 and 14 summaries.
3. **QSP with a suffix vs MT Pentateuch** rests largely on 1QIsaa; report it
   as a 1QIsaa effect.
4. **Mixed sampler settings:** the model set uses 2000/6000, the later
   fits 1000/3000 (acceptable under TODO 13.10).
5. **Still open from TODO section 11:** check the exploratory book figures.
