# CURRENT_STATE.md

## Purpose

This file is the rolling operational snapshot for Nano-cnvseq.

## Current Main Objective

Bootstrap a maintainable development context and first BAM-QC design for the Nano-cnvseq project from the two current source artifacts:

- `齐碳测序仪CNV检测探索.pptx`
- `ncnv.xlsx`

Current work has advanced from BAM-QC design to tested FASTQ -> minimap2 -> BAM-QC library-quality workflow runs for both the two exploratory FASTQ sample directories and the first three discoverable real-sample FASTQ directories. This is still R&D workflow work, not production clinical validation.

## Current Active Task Domain

Library-QC and BAM-QC execution for low-depth ONT WGS CNV-seq, plus project documentation, Codex context, local Skills, and plugin/server operating rules.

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
- `workflow/scripts/aggregate_library_qc.py`
- `reports/bam_qc_summary_20260618.md`
- `reports/minimap2_qc_summary_20260621.md`
- `reports/real_sample_library_qc_summary_20260621.md`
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

## Open Questions

1. Whether `minimap2 -ax map-ont` against the current GRCh38 no-alt reference should be locked as the first canonical aligner/reference combination.
2. Which bin sizes are supported for formal comparison beyond the initial 100kb, 500kb, and 1Mb QC design?
3. What thresholds define exploratory, reportable, and confirmed CNV calls?
4. Which report examples may be used as validation labels after de-identification?
5. Which reference genome build, blacklist, GC, and mappability resources should become canonical?
6. Which R packages should be treated as required for the CNV segmentation stage?
7. How many more real-sample FASTQ directories should be added to the minimap2 library-QC manifest for empirical BAM-QC threshold calibration?
8. How should chromosome coverage WARN rows be triaged into likely sex signal, likely CNV signal, GC/mappability artifact, or library artifact?
9. Should duplicate assessment remain flag-based, or should a separate markdup/duplicate-estimation step be added for library QC?
10. Why do the real samples retain only about 0.60-0.65 mapped primary bases per FASTQ base compared with about 0.88-0.90 in the two baselines?

## First Recommended Next Step

Run a review-only downstream CNV signal pass on the three real-sample BAMs from `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621`, while separately investigating the real-sample FASTQ-to-primary-mapped-base conversion loss.
