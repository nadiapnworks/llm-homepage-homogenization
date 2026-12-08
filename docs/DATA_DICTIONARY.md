# Data dictionary

Several result tables were written by the notebook with Indonesian column names. This file gives their meaning. Distances are mean pairwise distances within a group; higher values mean more diverse. Intervals in square brackets are 95% bootstrap intervals (1,000 resamples). p values come from two-sided permutation tests with 2,000 permutations, so the smallest possible raw p is 0.0005.

Group names: `human` = 2022 WebUI homepages, `claude` = Claude Sonnet 5.5, `gemini` = Gemini 3.6 Flash.
Dimension names: `tampilan (DINO, layar pertama)` = appearance, DINOv3 cosine distance on the first screen; `layout (grid 12x8)` = layout grid distance; `warna (EMD CIELAB)` = color, earth mover's distance in CIELAB.

## results/A_keragaman_utama.csv (Table II, main tests)
| Column | Meaning |
| --- | --- |
| dimensi | dimension |
| human, claude, gemini | diversity [95% interval] |
| manusia - claude, manusia - gemini | human minus model |
| p claude, p gemini | raw permutation p |
| p Holm claude, p Holm gemini | Holm-adjusted p over the six pre-specified tests |

## results/A_warna_tanpa_mask.csv (Table II, color without masked pixels)
Same columns as above, plus `n human`, `n claude`, `n gemini` (one human page was fully masked). Holm correction over its two tests.

## results/B_kedalaman.csv (Fig. 2, Vendi scores)
| Column | Meaning |
| --- | --- |
| kedalaman | measured depth: `layar1`, `layar3`, `layar6` = first one, three, six screens; `wireframe` = first screen drawn as plain text and media boxes |
| <group> jarak | appearance diversity (DINOv3 distance) |
| <group> Vendi | Vendi score on equal subsamples of 99 pages [95% interval]; Gemini has 99 pages, so its interval is degenerate |

## results/C_antar_model.csv (cross-model and same-brief distances)
| Column | Meaning |
| --- | --- |
| dimensi | dimension |
| pasangan | pair of groups compared |
| jarak brief sama | mean distance between the two groups' pages for the same brief |
| jarak brief beda | mean distance for different briefs |
| p (brief sama lebih dekat) | permutation p that same-brief pairs are closer |

## results/D_tipografi_warna.csv (Table III, Fig. 4)
| Column | Meaning |
| --- | --- |
| kelompok, halaman | group, pages |
| font judul efektif, font isi efektif | effective number of heading and body typefaces [95% interval], equal subsamples of 99 pages, spelling variants not merged (see font_spelling_check.csv) |
| font judul teratas, font isi teratas | most common heading and body typefaces (pages) |
| judul serif | share of pages with serif headings |
| rasio skala | median ratio of the largest to the median text size |
| tema gelap | share of pages with a dark background (median lightness L* below 50) |
| porsi netral | share of near-neutral pixels (CIELAB chroma below 10), masked pixels excluded |
| keluarga aksen efektif | effective number of accent hue families [95% interval] |
| area ter-mask | mean share of the first screen covered by masking |
| tinggi halaman (median) | median page height in px |

## results/G_peran_elemen.csv (Table III, first-screen structure from the accessibility tree)
| Column | Meaning |
| --- | --- |
| judul (rata-rata) | mean number of headings |
| tombol, tautan, media | mean number of buttons, links, media elements |
| punya navigasi, punya formulir | share of pages with a navigation landmark, with a form or search field |
| judul H1 di layar pertama | share of pages with an H1 heading on the first screen |

## results/H_kontrol_waktu.csv (Table IV, same-site time control)
| Column | Meaning |
| --- | --- |
| n, n Gemini | sites in the time control (with a Gemini version) |
| 2019, 2022, Claude, Gemini | diversity of archived 2019 pages, 2022 pages, and generated versions |
| pergeseran 2019→2022, p pergeseran | change from 2019 to 2022 and its paired swap-test p |
| selisih AI (2022 - Claude), p selisih Claude | gap between 2022 pages and Claude versions, and its p |
| selisih AI (2022 - Gemini), p selisih Gemini | the same for Gemini |

## results/V_validasi_ukuran.csv (measure check, Section III-D)
Controlled perturbations of 40 generated pages at increasing strength. The first data row names the measure in each column; rows below are the perturbed dimension (`tangga`). `naik_bertahap` = share of pages whose measure rises with perturbation strength (Spearman correlation of at least 0.8; for typography, a change at every level). `rata2_tingkat3` = mean change at the strongest level.

## results/V2_nights_2afc.csv and V2_nights_per_triplet.csv (NIGHTS agreement)
`ukuran` = representation (DINOv3, CLIP, or their difference); `semua`, `ImageNet`, `non-ImageNet` = two-alternative agreement with human judgments in percent [95% interval] on all test triplets and on the two subsets. The per-triplet file gives `id` and whether each representation agreed with the human majority (`benar_DINO`, `benar_CLIP`).

## Files with English headers
- `results/repeat_variability.csv`: same-brief versus different-brief distances for the 50 briefs with three Claude generations each (all pairs).
- `results/font_spelling_check.csv`: effective heading typefaces before and after merging spelling variants.
- `results/mds_coordinates.csv`: two-dimensional MDS coordinates of the 496 main pages (Fig. 3).
- `data/*.csv`: see the README.

## results/derived/measures_P0.pkl.gz
A Python dictionary for the 596 pages of condition P0, in the row order of `page_index_P0.csv`:
| Key | Content |
| --- | --- |
| dino_model | Hugging Face identifier of the DINOv3 model |
| dino | `layar1`, `layar3`, `layar6`, `wireframe`: arrays of 596 × 768 L2-normalized DINOv3 embeddings |
| clip | 596 × 512 CLIP image embeddings of the first screen |
| rows | per-page color statistics: mask_share, dark, median_L, neutral_share, chromatic_share, accent |
| lab | 128 CIELAB pixel samples per page (128 × 3), used for the color EMD |
| layout | 192 values per page: text and media coverage of a 12 × 8 grid |
| typo | typography per page (heading_font, body_font, serif_heading, heading_differs, n_families, n_sizes, body_px, scale_ratio, bold_share); None for three pages without visible text |

## results/derived/lab_unmasked_P0.pkl.gz
A Python dictionary keyed by `notebook_index` (see `page_index_P0.csv`) for the 496 main pages: 128 CIELAB pixel samples (128 × 3) drawn only outside masked areas, or None for the one human page whose first screen is fully masked. Used for the "Color, unmasked" row of Table II.

## results/revision/ (revised paper, December 2026)
All files have English headers. Diversity is the mean pairwise distance; `ci_low`, `ci_high` are 95% bootstrap intervals (2,000 resamples, duplicated pages kept as weights).
- `table2_diversity.csv`: `dimension`, `group`, `n`, `diversity`, `ci_low`, `ci_high` (Table II).
- `table2_tests.csv`: human minus each model, permutation p (10,000 permutations) and Holm-adjusted p (over the six main tests; the unmasked color tests are adjusted over their own two tests).
- `matched_sites.csv`: the 97 sites with all three versions; diversity with intervals per group, paired differences and paired permutation p, Holm-adjusted for the six human–model tests.
- `color_by_theme.csv`: color diversity within light and within dark pages (dark = median L* below 50), difference from human pages with uncorrected permutation p; the last rows give the share of pairs that cross themes.
- `cross_model.csv`: mean appearance distance between versions of the same brief (`same_brief`) and of different briefs, on the 97 sites.
- `table4_generated_side.csv`: 2022 and generated diversity on the 141 time-control sites and the 70-site Gemini subset.
- `H_rev_kontrol_waktu.csv`: Table IV as printed by `notebooks/revision_cell_IDEAHCI2027.py`; values are "estimate [95% interval]", `human` = 2022 pages, `p` from paired permutation tests (10,000 permutations).
- `H_rev_2026.csv`: appearance diversity of 108 sites in 2019, 2022 and 2026, and the 2026 − 2022 difference.
- `H_rev_panjang_halaman.csv`: page height per group (`median`, px) and the share of pages shorter than three (`lt3`) and six (`lt6`) screens of 1,080 px.
