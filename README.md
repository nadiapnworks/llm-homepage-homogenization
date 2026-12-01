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
│   └── Paper3_Data_v3_6.ipynb        full pipeline (Google Colab), outputs removed
├── results/                          tables behind every number in the paper (see mapping below)
│   └── derived/
│       ├── measures_P0.pkl.gz        per-page measures for the 596 pages of condition P0 (gzip-compressed pickle)
│       └── page_index_P0.csv         row order of measures_P0.pkl.gz
├── scripts/
│   ├── make_figures.py               regenerates Figs. 1–5
│   └── verify_measures.py            recomputes Table II appearance and layout values from results/derived/
├── figures/                          the five figures as used in the paper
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
5. `python scripts/make_figures.py` regenerates Figs. 1–4 from `results/`; add `--screens <folder>` with the masked first screens written by notebook section 9 to regenerate Fig. 5.

Software used: Python 3 on Google Colab, Playwright with headless Chromium, PyTorch and Hugging Face Transformers (`facebook/dinov3-vitb16-pretrain-lvd1689m`), scikit-learn, SciPy, pandas, matplotlib.

## Where each number in the paper comes from

| Paper | File |
| --- | --- |
| Table I (sample) | notebook sections 2–7 and 11b; `data/design.json`, `data/wayback_2019.csv` |
| Table II (diversity) | `results/A_keragaman_utama.csv`, `results/A_warna_tanpa_mask.csv` |
| Vendi scores, Fig. 2 (depth and wireframe) | `results/B_kedalaman.csv` |
| Fig. 3 (MDS map) | `results/mds_coordinates.csv` |
| Cross-model and same-brief distances (Sections IV-A, V-D) | `results/C_antar_model.csv` |
| Repeat generations (Section III-B) | `results/repeat_variability.csv` |
| Table III, Fig. 4 (design profile, typography) | `results/D_tipografi_warna.csv`, `results/G_peran_elemen.csv`, `results/font_spelling_check.csv` |
| Table IV (time control) | `results/H_kontrol_waktu.csv` |
| Measure checks (Section III-D) | `results/V_validasi_ukuran.csv`, `results/V2_nights_2afc.csv`, `results/V2_nights_per_triplet.csv` |

## Notes on the analysis

- **Pre-specified tests.** The six RQ1 tests (human versus each model on appearance, layout, and color) were fixed before data collection. All other analyses are descriptive or robustness checks.
- **Spelling variants of typefaces** (for example `proxima nova` and `proximanova-regular`) were merged in a check added after the main analysis; `results/font_spelling_check.csv` reports the values before and after merging.
- **Repeat generations.** `results/repeat_variability.csv` compares all pairs of pages from the same brief with all pairs from different briefs. An earlier notebook printout compared one page per brief and reported 0.396 for different briefs; the paper uses the all-pairs value (0.386).
- **Font rendering.** Generated pages were rendered without additional fonts installed, so typefaces declared but unavailable in the renderer (for example Iowan Old Style) were drawn with fallback fonts. The wireframe analysis, which contains no glyphs, is reported to address this.

## License

Code (notebook and scripts) is released under the MIT License (`LICENSE`). Briefs, result tables, and derived measures are released under CC BY 4.0 (`DATA_LICENSE.md`). See `DATA_LICENSE.md` for the generated pages.

## Citation

See `CITATION.cff`. Please cite the paper once it is published.

## Use of AI tools

Claude (Anthropic) was used to write and debug the code in this repository and to draft documentation, under the authors' direction. Claude Sonnet 5.5 and Gemini 3.6 Flash were also the objects of study: they wrote the briefs (Claude) and generated the pages analyzed (both).
