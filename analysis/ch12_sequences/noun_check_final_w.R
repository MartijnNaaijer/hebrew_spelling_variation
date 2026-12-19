################################################################################
# Chapter 12, section 12.3.1: check on nouns and adjectives (2026-12-19)
#
# Nouns and adjectives with optional waw in the final syllable are not one of the
# features of chapter 12 (author, 2026-11-13), but section 12.3.1 quotes the result
# for all MT books together. This script repeats that check with the functions and
# settings of sequence_analysis.R (shuffling within lexeme x suffix status); the
# result is that of the version of 2026-11-03/04, in which the feature was included.
# strat_p_block is one-sided (as few changes or fewer than observed).
#
# Data: cleaned_final_w.tsv, written by ../ch10_clustering/export_cleaned_data.R.
# Run from the repository root:
#   Rscript analysis/ch12_sequences/noun_check_final_w.R     (about 2 minutes; B from CH12_B, default 10000)
# Output: results/check_final_w_overall.tsv, results/check_final_w_units.tsv
################################################################################

source('analysis/ch12_sequences/sequence_analysis.R')   # functions only

r <- analyse_feature('final_w')
write_tsv(r$overall, file.path(RES, 'check_final_w_overall.tsv'))
write_tsv(r$units, file.path(RES, 'check_final_w_units.tsv'))
with(r$overall, message(sprintf('final_w: %d MT books, %d changes, %.1f expected, z = %.2f, one-sided p = %.4f (B = %d)',
                                books, changes, strat_expected, strat_z, strat_p_block, B)))
