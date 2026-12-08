# Visual Homogenization of LLM-Generated Homepages

Data and code for the paper **"Characterizing the Visual Homogenization of LLM-Generated Homepages Using DINOv3 Embeddings and a Paired Pre-Generative Web Baseline"**, submitted to the International Conference on Design, Generative AI, UI/UX and Human–Computer Interaction (IDEA HCI 2027).

The study pairs 200 human homepages crawled in mid-2022 (WebUI dataset) with homepages generated from neutral briefs of the same sites by **Claude Sonnet 5.5** (`claude-sonnet-5-5`, 197 pages) and **Gemini 3.6 Flash** (`gemini-3.6-flash`, 99 pages), generated in November 2026. Diversity is measured separately for overall appearance (DINOv3), spatial layout, color, and typography, and the 2022 pages are compared with archived 2019 versions of the same sites.

## Repository contents

```
├── data/
│   ├── briefs.csv                    neutral briefs for the 200 main sites
│   ├── design.json                   main sample (200), 50-brief repeat subset, 100-brief Gemini subset (99 complete pages)
│   ├── generation_log.csv            model, stop reason and completeness of every generated page used
│   ├── generated_pages_P0.zip        generated HTML pages: claude/<site_id>_P0_r<rep>.html (197 + 100 repeats), gemini/ (99)
│   ├── wayback_2019.csv              2019 snapshot per site, automatic screen and manual review result
│   ├── wayback_2019_manual_review.csv  the 15 domains removed in manual review
│   └── README_review_rule.md         the rule used in the manual review
├── prompts/
│   ├── brief_system_prompt.txt       instruction used to write the briefs
│   └── generation_instruction.txt    instruction given to both models (condition P0)
├── notebooks/
│   ├── Paper3_Data_v3_6.ipynb        full pipeline (Google Colab), outputs removed
│   └── revision_cell_IDEAHCI2027.py  cell added in the revision: Table IV intervals, 2026 check, page lengths
├── results/                          tables behind every number in the paper (see mapping below)
│   ├── revision/                     tables recomputed for the revised paper (December 2026)
│   └── derived/
│       ├── measures_P0.pkl.gz        per-page measures for the 596 pages of condition P0 (gzip-compressed pickle)
│       ├── page_index_P0.csv         row order of measures_P0.pkl.gz
│       └── lab_unmasked_P0.pkl.gz    color samples drawn outside masked areas, keyed by notebook_index (496 main pages)
├── scripts/
│   ├── make_figures.py               regenerates the figures
│   ├── verify_measures.py            recomputes Table II appearance and layout values from results/derived/
│   └── revision_analysis.py          statistics added in the revision (intervals, tests, matched sites, color by theme)
├── figures/                          the five figures of the first submission (the revised paper uses Figs. 1–3 and fig5 as Fig. 4)
└── docs/
    └── DATA_DICTIONARY.md            column definitions (several result tables use Indonesian headers)
```

## What is not included, and how to obtain it

| Material | Why not included | How to obtain |
| --- | --- | --- |
| Screenshots and page records of the 200 human homepages | They belong to the site owners | Download WebUI (Wu et al., CHI 2023) and select the `site_id` values in `data/design.json` |
| 2019 archived pages | Third-party content | Open the `snapshot_url` in `data/wayback_2019.csv` |
| NIGHTS benchmark | Licensed by its authors (CC BY-NC-SA 4.0) | From the DreamSim/NIGHTS project (Fu et al., NeurIPS 2023) |
| Pages from other prompt conditions and analyses not reported in this paper | Reserved for an extended journal version | Will be added after that version is published |

The notebook contains code for some analyses that are not part of this paper. Their results are not included here.

## Reproducing the results

1. Open `notebooks/Paper3_Data_v3_6.ipynb` in Google Colab and set a working folder in Google Drive (setting `WORK`).
2. Add the API keys as Colab secrets (`ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, and `HF_TOKEN` for DINOv3). No keys are stored in the notebook.
3. Run the sections in order. Sections 1–7 sample WebUI, write briefs and generate pages; section 8 renders pages (CPU is enough); section 10 computes the measures (GPU recommended); section 11 produces the result tables; section 11b retrieves and analyzes the 2019 snapshots.
4. `results/derived/measures_P0.pkl.gz` holds the per-page measures behind Tables II–III and Figs. 2–3 for the 596 pages of condition P0, in the row order of `results/derived/page_index_P0.csv` (for example, the appearance embeddings are `measures['dino']['layar1']`). They can be loaded with `pickle.load(gzip.open(path, 'rb'))` and analyzed directly in Python. The notebook does not read this file: its section 10 computes the measures for all pages it generated. Table IV also needs the 2019 renders, which are produced by section 11b. Model outputs change over time, so pages regenerated today will not be identical to those in `data/generated_pages_P0.zip`.
5. `python scripts/make_figures.py` regenerates the figures from `results/`; add `--screens <folder>` with the masked first screens written by notebook section 9 to regenerate the example screens. The revised paper no longer includes `figures/fig4_typography_theme.png` (its values are in Table III), so its Fig. 4 is `figures/fig5_examples.png`.
6. `python scripts/revision_analysis.py` recomputes the statistics added in the revision from `results/derived/` and writes them to `results/revision/` (add `--quick` for a fast check with fewer permutations).

Software used: Python 3 on Google Colab, Playwright with headless Chromium, PyTorch and Hugging Face Transformers (`facebook/dinov3-vitb16-pretrain-lvd1689m`), scikit-learn, SciPy, pandas, matplotlib.

## Where each number in the paper comes from

| Paper | File |
| --- | --- |
| Table I (sample) | notebook sections 2–7 and 11b; `data/design.json`, `data/wayback_2019.csv` |
| Table II (diversity, intervals, tests, light and dark pages) | `results/revision/table2_diversity.csv`, `results/revision/table2_tests.csv`, `results/revision/color_by_theme.csv` |
| Matched comparison on the 97 sites with all three versions (Section IV-A) | `results/revision/matched_sites.csv` |
| Pages shorter than three and six screens (Section IV-A) | `results/revision/H_rev_panjang_halaman.csv` |
| Vendi scores, Fig. 2 (depth and wireframe) | `results/B_kedalaman.csv` |
| Fig. 3 (MDS map) | `results/mds_coordinates.csv` |
| Cross-model and same-brief distances (Sections IV-A, V-C, V-D) | `results/C_antar_model.csv`, `results/revision/cross_model.csv` |
| Repeat generations (Section III-B) | `results/repeat_variability.csv` |
| Table III (design profile, typography) | `results/D_tipografi_warna.csv`, `results/G_peran_elemen.csv`, `results/font_spelling_check.csv` |
| Table IV (time control, with intervals) | `results/revision/H_rev_kontrol_waktu.csv`; the 2022 and generated side can be checked with `results/revision/table4_generated_side.csv` |
| Same sites in 2026 (Section IV-C) | `results/revision/H_rev_2026.csv` |
| Measure checks (Section III-D) | `results/V_validasi_ukuran.csv`, `results/V2_nights_2afc.csv`, `results/V2_nights_per_triplet.csv` |

## Notes on the analysis

- **Pre-specified tests.** The six RQ1 tests (human versus each model on appearance, layout, and color) were fixed before data collection. All other analyses are descriptive or robustness checks.
- **Revision (December 2026).** In response to the reviewers, the analysis was extended as follows. Permutation tests now use 10,000 permutations (previously 2,000). The bootstrap was corrected: the first submission kept only the distinct pages of each resample, which made the intervals too narrow; pages are now resampled with replacement, a page drawn k times gets weight k, and only the pairs of a page with its own copy are excluded (2,000 resamples). Added analyses: a matched comparison on the 97 sites with a human, a Claude and a Gemini page (paired permutation tests); color diversity within light and within dark pages (exploratory, not corrected); intervals for every value in Table IV and a row for the 2022 diversity of the 70 Gemini sites, which the Gemini differences are computed against; and a descriptive check with the same sites captured in November 2026. `results/revision/H_rev_*.csv` were copied from the printed output of `notebooks/revision_cell_IDEAHCI2027.py` (p values to six decimals; 0.0001 is the smallest possible value with 10,000 permutations). Intervals in `table4_generated_side.csv` can differ slightly from Table IV (in the third decimal) because the resampling draws differ.
- **Spelling variants of typefaces** (for example `proxima nova` and `proximanova-regular`) were merged in a check added after the main analysis; `results/font_spelling_check.csv` reports the values before and after merging.
- **Repeat generations.** `results/repeat_variability.csv` compares all pairs of pages from the same brief with all pairs from different briefs. An earlier notebook printout compared one page per brief and reported 0.396 for different briefs; the paper uses the all-pairs value (0.386).
- **Font rendering.** Generated pages were rendered without additional fonts installed, so typefaces declared but unavailable in the renderer (for example Iowan Old Style) were drawn with fallback fonts. The wireframe analysis, which contains no glyphs, is reported to address this.

## License

Code (notebook and scripts) is released under the MIT License (`LICENSE`). Briefs, result tables, and derived measures are released under CC BY 4.0 (`DATA_LICENSE.md`). See `DATA_LICENSE.md` for the generated pages.

## Citation

See `CITATION.cff`. Please cite the paper once it is published.

## Use of AI tools

Claude (Anthropic) was used to write and debug the code in this repository and to draft documentation, under the authors' direction. Claude Sonnet 5.5 and Gemini 3.6 Flash were also the objects of study: they wrote the briefs (Claude) and generated the pages analyzed (both).
