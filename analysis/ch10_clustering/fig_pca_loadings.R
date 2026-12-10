################################################################################
# Chapter 10: loadings of the first two principal components (draft figure, 2026-11-20)
#
# Reads results/pca_loadings.tsv and results/profile_rates_*.tsv (written by
# cluster_analysis.R; no new analysis). The first component is oriented as on the
# maps: fuller documents (the QSP scrolls) to the right, so a positive loading
# means that fuller spelling of the feature moves a document to the right. The
# second component is oriented in cluster_analysis.R (orient_pc2()), as on the maps.
#
# Output: figures/fig_ch10_pca_loadings.png|pdf, results/pca_loadings_oriented.tsv
################################################################################

suppressMessages(source('analysis/ch10_clustering/cluster_analysis.R'))   # run from the repository root
# (sourcing defines the helpers and labels; the main analysis block does not run)

ANALYSIS_LABEL <- c(nouns = 'Nouns and adjectives', verbs = 'Verbs', combined = 'Combined')

load <- read_tsv(file.path(RES, 'pca_loadings.tsv'), show_col_types = FALSE)
docs <- read_tsv(file.path(RES, 'documents.tsv'), show_col_types = FALSE)

# orientation of the first component, as in map_plot(): QSP scrolls positive
sign1 <- map_dbl(names(ANALYSIS_LABEL), function(a) {
  x <- as.matrix(read_tsv(file.path(RES, paste0('profile_rates_', a, '.tsv')), show_col_types = FALSE) |>
                   column_to_rownames('doc'))
  l <- load |> filter(analysis == a)
  sc <- scale(x, center = TRUE, scale = FALSE)[, l$feature] %*% l$loading_pc1
  qsp <- docs |> filter(analysis == a, group == 'QSP') |> pull(doc)
  if (mean(sc[qsp, 1]) < 0) -1 else 1
}) |> setNames(names(ANALYSIS_LABEL))

d <- load |>
  mutate(loading_pc1 = loading_pc1 * sign1[analysis]) |>
  group_by(analysis) |> mutate(order = rank(loading_pc1, ties.method = 'first')) |> ungroup() |>
  mutate(key = paste(analysis, feature, sep = '|'))
write_tsv(d |> select(analysis, feature, loading_pc1, loading_pc2, var_pc1, var_pc2),
          file.path(RES, 'pca_loadings_oriented.tsv'))

long <- d |>
  pivot_longer(c(loading_pc1, loading_pc2), names_to = 'component', values_to = 'loading') |>
  mutate(component = factor(if_else(component == 'loading_pc1', 'First component', 'Second component'),
                            levels = c('First component', 'Second component')),
         analysis = factor(ANALYSIS_LABEL[analysis], levels = ANALYSIS_LABEL),
         key = factor(key, levels = d$key[order(d$analysis, d$order)]),
         sign = if_else(loading >= 0, 'pos', 'neg'))
lab <- setNames(base_label(d$feature), d$key)

# share of the variance in each panel
var_lab <- d |> distinct(analysis, var_pc1, var_pc2) |>
  pivot_longer(c(var_pc1, var_pc2), names_to = 'component', values_to = 'v') |>
  mutate(component = factor(if_else(component == 'var_pc1', 'First component', 'Second component'),
                            levels = c('First component', 'Second component')),
         analysis = factor(ANALYSIS_LABEL[analysis], levels = ANALYSIS_LABEL),
         text = sprintf('%.0f percent', 100 * v))
var_lab$key <- vapply(seq_len(nrow(var_lab)), function(i) {
  a <- names(ANALYSIS_LABEL)[ANALYSIS_LABEL == as.character(var_lab$analysis[i])]
  dd <- d[d$analysis == a, ]; dd$key[which.min(dd$order)]   # bottom row of the panel
}, '')
var_lab$key <- factor(var_lab$key, levels = levels(long$key))

p <- ggplot(long, aes(x = loading, y = key, fill = sign)) +
  geom_vline(xintercept = 0, colour = BOOK_INK_2, linewidth = 0.3) +
  geom_col(width = 0.7) +
  geom_text(data = var_lab, aes(x = 0.74, y = key, label = text), inherit.aes = FALSE,
            hjust = 1, vjust = 0.5, size = 2.4, family = BOOK_FONT, colour = BOOK_INK_2) +
  scale_fill_manual(values = c(pos = BOOK_BLUE, neg = '#9a9a9a'), guide = 'none') +
  scale_y_discrete(labels = lab) +
  scale_x_continuous(limits = c(-0.75, 0.75), breaks = seq(-0.6, 0.6, 0.3)) +
  facet_grid(analysis ~ component, scales = 'free_y', space = 'free_y') +
  labs(x = 'Loading', y = NULL, tag = NULL,
       caption = str_wrap(paste('First component oriented as on the maps: a positive loading means that fuller',
                                'spelling of the feature moves a document towards the QSP scrolls.',
                                'Percentages: share of the variance between the documents.'), 110)) +
  theme_book() +
  theme(axis.text.y.left = ggtext::element_markdown(size = 7, colour = BOOK_INK_2),
        axis.text.x = element_text(size = 7),
        strip.text.y = element_text(angle = 270, size = 8),
        strip.text.x = element_text(size = 8.5),
        panel.grid.major.y = element_blank(), panel.grid.minor = element_blank(),
        panel.spacing.y = unit(0.4, 'cm'),
        plot.caption.position = 'plot', plot.caption = element_text(size = 7.5, colour = BOOK_INK_2, hjust = 0))

save_fig(p, 'fig_ch10_pca_loadings', 16, 20)
message('signs of the first component: ', paste(names(sign1), sign1, collapse = ', '))
