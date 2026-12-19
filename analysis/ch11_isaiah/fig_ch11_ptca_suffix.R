################################################################################
# Figure 11.11: qal active participles with and without a suffix in 1Q8 and MT
# Isaiah (two panels, saved separately). Made 2026-12-15 in the book style; it
# replaces the base-R mosaic plots of an earlier script (not in the repository).
#
# Mosaic: bar width = share of forms with / without suffix, height = share of
# full and defective spelling; the numbers are the forms. Data: the cleaned
# chapter 9 dataset (../ch10_clustering/data, written by export_cleaned_data.R).
# has_suffix = pronominal suffix or nominal ending, as in chapter 9.
#
# Run from the repository root: Rscript analysis/ch11_isaiah/fig_ch11_ptca_suffix.R
#
# Output: figures/fig_ch11_ptca_suffix_1q8, figures/fig_ch11_ptca_suffix_mt
#         (7.6 cm wide, as printed side by side), results/ptca_suffix_counts.tsv
################################################################################

suppressMessages(library(tidyverse))
source('analysis/paths.R')
source(file.path(SHARED_DIR, 'functions.R'))   # theme_book, BOOK_*, save_book_figure
IMAGE_FOLDER <- file.path(CH11_DIR, 'figures')
dir.create(IMAGE_FOLDER, showWarnings = FALSE)

counts <- read_tsv(file.path(CLEANED_DATA_DIR, 'cleaned_ptca_qal.tsv'),
                   col_types = cols(.default = 'c'), progress = FALSE) |>
  filter(book2 == 'Isaiah', scroll %in% c('1Q8', 'MT')) |>
  mutate(suffix = factor(if_else(has_suffix == '1', 'With suffix', 'Without suffix'),
                         levels = c('With suffix', 'Without suffix')),
         spelling = factor(if_else(has_vowel_letter == '1', 'Full', 'Defective'),
                           levels = c('Full', 'Defective'))) |>
  count(scroll, suffix, spelling, .drop = FALSE)
print(counts)
write_tsv(counts, file.path(CH11_DIR, 'results/ptca_suffix_counts.tsv'))

GAP <- 0.03
panel <- function(s, title) {
  d <- counts |> filter(scroll == s) |>
    group_by(suffix) |>
    mutate(total = sum(n), ymax = cumsum(n) / total, ymin = ymax - n / total) |>
    ungroup() |>
    mutate(w = total / sum(n),
           xmin = if_else(suffix == 'With suffix', 0, 1 - w + GAP), xmax = xmin + w)
  bars <- distinct(d, suffix, xmin, xmax)
  ggplot(d) +
    geom_rect(aes(xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax, fill = spelling),
              colour = 'white', linewidth = 0.8) +
    geom_text(aes(x = (xmin + xmax) / 2, y = (ymin + ymax) / 2, label = n,
                  colour = spelling), family = BOOK_FONT, size = 3.2, show.legend = FALSE) +
    scale_fill_manual(values = c(Full = BOOK_BLUE, Defective = '#c9dcf3')) +
    scale_colour_manual(values = c(Full = 'white', Defective = BOOK_INK)) +
    scale_x_continuous(breaks = (bars$xmin + bars$xmax) / 2, labels = bars$suffix,
                       expand = expansion(add = 0.02)) +
    scale_y_continuous(breaks = seq(0, 1, 0.25), labels = scales::percent,
                       expand = expansion(add = 0.02)) +
    labs(title = title, x = NULL, y = NULL) +
    theme_book(base_size = 10) +
    theme(panel.grid = element_blank(), plot.title.position = 'panel',
          legend.key.size = unit(0.35, 'cm'))
}
save_book_figure(panel('1Q8', '1Q8'), 'fig_ch11_ptca_suffix_1q8', width = 7.6, height = 7.5)
save_book_figure(panel('MT', 'MT Isaiah'), 'fig_ch11_ptca_suffix_mt', width = 7.6, height = 7.5)
