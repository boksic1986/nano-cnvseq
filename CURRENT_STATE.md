# CURRENT_STATE.md

## Purpose

This file is the rolling operational snapshot for Nano-cnvseq.

## Current Main Objective

Bootstrap a maintainable development context and first BAM-QC design for the Nano-cnvseq project from the two current source artifacts:

- `齐碳测序仪CNV检测探索.pptx`
- `ncnv.xlsx`

Current work has advanced from BAM-QC design to tested FASTQ -> minimap2 -> BAM-QC library-quality workflow runs for the two exploratory FASTQ sample directories, first run-level real-sample FASTQ directories, corrected barcode-level `BC89`-`BC96` sample units, and a review-only downstream CNV signal pass for `BC89`-`BC96`. This is still R&D workflow work, not production clinical validation.

## Current Active Task Domain

Library-QC, BAM-QC, and review-only CNV signal execution for low-depth ONT WGS CNV-seq, plus project documentation, Codex context, local Skills, and plugin/server operating rules.

## Current Source Of Truth

Hard constraints:

- `AGENTS.md`

Structure and path truth:

- `REPO_MAP.md`

Plan truth:

- `PLANS.md`

Current snapshot:

- `CURRENT_STATE.md`

Supporting docs:

- `docs/README.md`
- `docs/analysis_workflow.md`
- `docs/qc/low_depth_ont_bam_qc_design.md`
- `configs/bam_qc_metric_catalog.tsv`
- `workflow/Snakefile`
- `workflow/scripts/aggregate_bam_qc.py`
- `workflow/Snakefile.minimap2_qc`
- `workflow/scripts/write_fastq_file_list.py`
- `workflow/scripts/aggregate_library_qc.py`
- `workflow/Snakefile.cnv_review`
- `workflow/scripts/aggregate_cnv_review.py`
- `reports/bam_qc_summary_20260618.md`
- `reports/minimap2_qc_summary_20260621.md`
- `reports/real_sample_library_qc_summary_20260621.md`
- `reports/barcode_library_qc_summary_20260622.md`
- `reports/barcode_cnv_signal_review_20260622.md`
- `docs/qc/minimap2_library_qc.md`
- `docs/remote_server_rules.md`
- `docs/plugin_rules.md`
- `docs/codex/context.md`

## Confirmed Facts

1. The local Windows workspace is the intended Git repository and GitHub source authority. The canonical GitHub remote already exists at `git@github.com:boksic1986/nano-cnvseq.git`.
2. The PPTX is an exploratory deck for Qitan nanopore CNV detection.
3. The XLSX includes CNVseq-100K metadata and report examples.
4. The current evidence supports low-depth whole-genome CNV exploration, including QC, alignment rate, depth, sex estimation, chromosome z-scores, and segment-level CNV calls.
5. Real-sample examples BC89-BC96 have depth around 0.17X-0.20X and alignment around 92.2%-93.9%.
6. The exploratory 500bp/1000bp samples have higher depth, about 1.4X and 3.1X.
7. The local Git repository is initialized, the default branch is `main`, and it tracks `origin/main` at `git@github.com:boksic1986/nano-cnvseq.git`.
8. BS is a remote mirror for debugging only. `node005` is a login/jump node; analysis and tests must run on compute nodes through `qsub`.
9. The confirmed BS mirror path is `/sg2/33.chenjiucheng/project/nano-cnvseq`.
10. The confirmed remote test/output path is `/sg2/33.chenjiucheng/nano-cnvseq_test`.
11. The local Windows environment does not currently expose core BAM-QC bioinformatics tools such as `samtools`, `mosdepth`, `bedtools`, `Rscript`, or `pysam` in the active toolchain.
12. In the remote `nipttest` environment, `snakemake 7.32.4`, `samtools 1.23`, `mosdepth 0.3.13`, `bedtools 2.31.1`, `minimap2 2.31-r1302`, `seqkit 2.13.0`, and `bcftools 1.23.1` are now available through `conda run -n nipttest`.
13. `Rscript (R) version 4.3.3` is confirmed available in the remote `nipttest` environment.
14. The project has not yet defined production code entrypoints, tests, or a formal clinical validation protocol.
15. The BAM-QC design treats 500bp and 1000bp as fragment-length sample classes, not coverage-bin sizes.
16. Initial CNV coverage-bin QC should evaluate 100kb, 500kb, and 1Mb bins independently from fragment class.
17. The current BAM-QC metric catalog is `configs/bam_qc_metric_catalog.tsv`.
18. The current BAM-QC technical design is `docs/qc/low_depth_ont_bam_qc_design.md`.
19. The first BAM-QC workflow implementation is `workflow/Snakefile` plus `workflow/scripts/aggregate_bam_qc.py`.
20. The first BAM-QC remote run completed on BS compute nodes for `20260604_500bp` and `20260605_1000bp`.
21. Final BAM-QC tables are under `/sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc/tables`.
22. Both existing exploratory BAMs passed hard BAM-QC gates in the first run.
23. The first local run summary is `reports/bam_qc_summary_20260618.md`.
24. `NanoPlot 1.47.1` is now installed and confirmed in the remote `nipttest` environment after qsub job `4160760`.
25. The minimap2 library-QC workflow is `workflow/Snakefile.minimap2_qc` plus `workflow/scripts/aggregate_library_qc.py`.
26. The minimap2 pilot manifest is `configs/minimap2_qc_samples.tsv`.
27. The minimap2 pilot output root is `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc`.
28. qsub dry-run job `4160766` built a 28-job DAG for the minimap2 workflow.
29. qsub pilot job `4160767` completed the two exploratory FASTQ directories and generated FASTQ QC, alignment QC, BAM-QC, and library summary tables.
30. The pilot library summary is under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc/tables/library_qc_summary.tsv`.
31. Both pilot samples passed library QC: `20260604_500bp` at 97.074% primary mapping and 1.30484X estimated autosome depth; `20260605_1000bp` at 95.9904% primary mapping and 3.044437X estimated autosome depth.
32. The real-sample minimap2 QC manifest is `configs/minimap2_qc_real_samples.tsv`; it keeps the two exploratory samples as `baseline` and adds `20260609_real1`, `20260610_real2`, and `20260610_real3` as `real`.
33. qsub dry-run job `4160847` built the 64-job real-sample DAG.
34. qsub pilot job `4160849` completed a one-real-sample pilot under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_pilot_20260621`.
35. qsub full run job `4161194` completed 64/64 steps under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621`.
36. The full real-sample run generated `real_sample_library_qc_comparison.tsv`, `library_qc_summary.tsv`, BAM-QC tables, and BAM/BAI files for all five manifest samples.
37. All three real samples are currently `WARN / needs review`, not `FAIL`: depth and 1000kb zero-bin gates passed, but primary mapping rates are 0.871646, 0.820660, and 0.873987, below the 0.90 PASS threshold.
38. The real-sample FASTQ-to-primary-mapped-base conversion is about 0.60-0.65, below the baseline median of 0.889423.
39. The current real-sample summary report is `reports/real_sample_library_qc_summary_20260621.md`.
40. The run-level real-sample IDs `20260609_real1`, `20260610_real2`, and `20260610_real3` are chip/run inputs, not final BC89-BC96 sample units.
41. The three real run barcode directories each contain pass `BC89.fastq` through `BC96.fastq` plus corresponding `_fail.fastq` files.
42. The corrected barcode-level manifest is `configs/minimap2_qc_barcode_samples.tsv`; it keeps `20260604_500bp` and `20260605_1000bp` as run-level baselines and adds merged barcode samples `BC89` through `BC96`.
43. The barcode component manifest is `configs/minimap2_qc_barcode_components.tsv`; it records pass and fail FASTQ components per run and barcode.
44. qsub dry-run job `4162084` built the 125-job barcode-level DAG.
45. qsub pilot job `4162086` completed `BC89` plus the two run-level baselines under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_pilot_20260622`.
46. qsub full run job `4162119` completed 125/125 steps under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622`.
47. The full barcode-level run generated 10 sorted BAM files, 10 quickcheck `OK` files, `barcode_component_fastq_qc.tsv`, `barcode_library_qc_summary.tsv`, and `barcode_library_qc_comparison.tsv`.
48. Each `BC89`-`BC96` main FASTQ list contains exactly three pass `BCxx.fastq` files and zero `_fail` or `none` FASTQ references.
49. The barcode component table has three pass and three fail component rows for every barcode sample.
50. Barcode-level QC currently marks `BC89` and `BC93` as `CNV-ready`; `BC90`, `BC91`, `BC92`, `BC94`, `BC95`, and `BC96` are `needs review` because primary mapping is 0.886144-0.898945, just below the 0.90 PASS threshold.
51. All barcode samples pass depth and 1000kb zero-bin gates: estimated autosome depth is 0.342925X-0.397609X and 1000kb zero-bin rate is 0.
52. The current barcode-level summary report is `reports/barcode_library_qc_summary_20260622.md`.
53. The review-only downstream CNV signal workflow is `workflow/Snakefile.cnv_review`.
54. The CNV review aggregation script is `workflow/scripts/aggregate_cnv_review.py`.
55. qsub job `4162211` passed five focused CNV review unit tests after red/green fixes for zero-depth segments and sex-chromosome expected-category matching.
56. qsub job `4162212` completed the CNV review dry-run; the DAG covered `BC89` through `BC96`, 6 core tables, and 24 SVG plots.
57. qsub job `4162216` completed the CNV review pilot for `BC89`, `BC93`, and `BC96`.
58. qsub job `4162217` completed the full CNV review for `BC89` through `BC96`.
59. The CNV review output root is `/sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622`.
60. The full CNV review generated `bin_cn_profile.tsv` (321473 lines), `chromosome_signal_summary.tsv` (193 lines), `mapping_loss_triage.tsv` (9 lines), `report_category_comparison.tsv` (6 lines), `segment_candidates.tsv` (2131 lines), `sex_chromosome_review.tsv` (9 lines), and 24 SVG genome-wide CN plots.
61. The de-identified report-category comparison contains only `BC92` through `BC96`.
62. At review-only signal level, `BC92`, `BC93`, `BC94`, and `BC95` are category-consistent; `BC96` remains `review` because the negative expected category has exploratory gain/loss candidates.
63. `BC95` 45,X-style expected category is matched through sex-chromosome chromosome-level loss signal, not autosomal segment calling.
64. The genome-wide CN SVG plots were refreshed to WisecondorX-style log2-ratio plots: bin-level horizontal marks, fixed y-axis from -1.25 to 1.0, 1n/2n/3n references, clipping markers for out-of-range bins, and horizontal segment overlays.
65. The CNV review workflow now generates five barcode QC SVG summaries under `/sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622/qc_plots`.
66. qsub job `4162703` passed seven CNV review unit tests, including plot-shape and QC-plot output regression tests.
67. qsub job `4162706` confirmed the refreshed DAG includes 24 genome-wide SVGs and five QC SVGs.
68. qsub job `4162709` completed the refreshed full CNV review; remote validation found 24 genome-wide SVGs, five QC SVGs, six core tables, and zero `<polyline>` hits in genome-wide CN plots.
69. The refreshed tables, genome-wide plots, QC plots, and logs were synced locally to `D:\pipeline\Nano-cnvseq_results\cnv_review_barcode_20260622`, with a local overview at `D:\pipeline\Nano-cnvseq_results\cnv_review_barcode_20260622\index.html`.

## Open Questions

1. Whether `minimap2 -ax map-ont` against the current GRCh38 no-alt reference should be locked as the first canonical aligner/reference combination.
2. Which bin sizes are supported for formal comparison beyond the initial 100kb, 500kb, and 1Mb QC design?
3. What thresholds define exploratory, reportable, and confirmed CNV calls?
4. Which report examples may be used as validation labels after de-identification?
5. Which reference genome build, blacklist, GC, and mappability resources should become canonical?
6. Which R packages should be treated as required for the CNV segmentation stage?
7. Which stricter filters should be applied to exploratory segment candidates before they become formal candidate CNV calls?
8. How should the six barcode samples with 88.6%-89.9% primary mapping be interpreted after focused mapping-loss decomposition?
9. How should chromosome coverage WARN rows be triaged into likely sex signal, likely CNV signal, GC/mappability artifact, or library artifact?
10. Should duplicate assessment remain flag-based, or should a separate markdup/duplicate-estimation step be added for library QC?
11. Why do the barcode samples cluster just below 90% primary mapping while retaining adequate depth and zero-bin behavior?

## First Recommended Next Step

Review the refreshed WisecondorX-style genome-wide plots and QC SVG summaries, then design the first stricter exploratory CNV candidate filter set with cross-bin-size support, low-confidence single-bin down-ranking, expected-locus prioritization, and focused mapping-loss decomposition for the six mapping-WARN barcode samples.
