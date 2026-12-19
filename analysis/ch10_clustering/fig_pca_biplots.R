################################################################################
# Chapter 10: biplots, i.e. the maps of the documents with the feature loadings as
# arrows (draft figures, 2026-11-20)
#
# Reads results/profile_rates_*.tsv and results/documents.tsv (written by
# cluster_analysis.R; no new analysis). The principal components are computed as
# in map_plot() (centred, not standardised); the first component is oriented with
# the QSP scrolls to the right, as on the maps; the second with orient_pc2(). Arrows: loadings multiplied by one
# factor per figure so that the longest arrow reaches 80 percent of the largest
# document score; only their direction and relative length are meaningful.
# Features with a loading vector shorter than ARROW_MIN are drawn without label.
#
# Output: figures/fig_ch10_{nouns,verbs,combined}_biplot.png|pdf
################################################################################

suppressMessages(source('analysis/ch10_clustering/cluster_analysis.R'))   # run from the repository root

ARROW_MIN <- 0.15
WAW <- '\u05d5'; YOD <- '\u05d9'
SHORT <- c(final_w = paste('final', WAW), final_y = paste('final', YOD),
           single_w = paste('monosyll.', WAW), single_y = paste('monosyll.', YOD),
           first_w = paste('first', WAW), first_y = paste('first', YOD),
           ptca_qal = 'act. ptc.', ptcp_qal = 'pass. ptc.', infc_qal_triliteral = 'inf. constr.',
           infc_qal_lamed_he = 'inf. constr. \u05dc\u05f4\u05d4', infa_qal = 'inf. abs.',
           hiphil_triliteral = 'hiphil', niph_hiph_pe_yod = '\u05e4\u05f4\u05d9 verbs')
short_label <- function(base) {
  m <- str_match(base, '^(.*?)(?:_s([01]))?$')
  paste0(SHORT[m[, 2]], if_else(!is.na(m[, 3]) & m[, 3] == '1', ', suff.', ''))
}

docs <- read_tsv(file.path(RES, 'documents.tsv'), show_col_types = FALSE)

biplot <- function(a) {
  x <- as.matrix(read_tsv(file.path(RES, paste0('profile_rates_', a, '.tsv')), show_col_types = FALSE) |>
                   column_to_rownames('doc'))
  pc <- orient_pc2(prcomp(x, center = TRUE, scale. = FALSE))   # second component as on the maps
  ve <- 100 * pc$sdev^2 / sum(pc$sdev^2)
  sc <- pc$x[, 1:2]; ld <- pc$rotation[, 1:2]
  dg <- docs |> filter(analysis == a)
  grp <- setNames(dg$group, dg$doc)
  if (mean(sc[names(grp)[grp == 'QSP'], 1]) < 0) { sc[, 1] <- -sc[, 1]; ld[, 1] <- -ld[, 1] }
  k <- 0.8 * max(abs(sc)) / max(sqrt(rowSums(ld^2)))
  arrows <- tibble(feature = rownames(ld), x = k * ld[, 1], y = k * ld[, 2],
                   len = sqrt(rowSums(ld^2)), label = short_label(rownames(ld))) |>
    mutate(show = len >= ARROW_MIN)
  pts <- tibble(doc = rownames(sc), x = sc[, 1], y = sc[, 2], group = grp[rownames(sc)],
                label = str_remove(doc_label(rownames(sc)), '^MT '))
  # one label layer for documents and arrows, so that the labels avoid one another;
  # an arrow label is anchored just beyond its arrow tip
  labs_df <- bind_rows(
    pts |> transmute(x, y, label, col = group, ff = 'plain', sz = 2),
    arrows |> filter(show) |> transmute(x = x * 1.06, y = y * 1.06, label, col = 'feature', ff = 'bold', sz = 2.15))
  ggplot() +
    geom_hline(yintercept = 0, colour = BOOK_GRID, linewidth = 0.3) +
    geom_vline(xintercept = 0, colour = BOOK_GRID, linewidth = 0.3) +
    geom_segment(data = arrows, aes(x = 0, y = 0, xend = x, yend = y, alpha = show),
                 colour = BOOK_INK_2, linewidth = 0.35,
                 arrow = arrow(length = unit(1.4, 'mm'), type = 'closed')) +
    geom_point(data = pts, aes(x, y, colour = group), size = 1.4) +
    geom_text_repel(data = labs_df, aes(x, y, label = label, colour = col, fontface = ff, size = sz),
                    family = BOOK_FONT, max.overlaps = Inf, seed = 1, segment.size = 0.15,
                    min.segment.length = 0.3, box.padding = 0.22, point.padding = 0.1, show.legend = FALSE) +
    scale_size_identity() +
    scale_alpha_manual(values = c(`TRUE` = 0.9, `FALSE` = 0.3), guide = 'none') +
    scale_colour_manual(values = c(GROUP_COLOURS, feature = 'black'), breaks = names(GROUP_COLOURS),
                        labels = group_label, name = NULL) +
    coord_equal() +
    labs(x = sprintf('First component (%.0f percent of the variance)', ve[1]),
         y = sprintf('Second component (%.0f percent)', ve[2]),
         caption = str_wrap(sprintf(paste('Arrows: loadings of the features, multiplied by %.2f to fit the map;',
                                          'pale arrows without label: loading vector shorter than %.2f.',
                                          'Suff.: with a suffix.'), k, ARROW_MIN), 115)) +
    theme_book() +
    theme(legend.position = 'bottom', legend.text = element_text(size = 7.5),
          plot.caption.position = 'plot', plot.caption = element_text(size = 7.5, colour = BOOK_INK_2, hjust = 0))
}

for (a in c('nouns', 'verbs', 'combined')) {
  save_fig(biplot(a), paste0('fig_ch10_', a, '_biplot'), 16, 16)
  message(a, ' done')
}
