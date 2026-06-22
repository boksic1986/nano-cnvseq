# PLANS.md

## Purpose

This file records the current Nano-cnvseq plan and phase gates.

## Phase 0: Context Bootstrap

Status: `in_progress`

Owner:

- local Codex session

Goal:

- create project context docs, Skills, remote rules, plugin rules, and a handoff baseline.

Entry criteria:

- local source artifacts are available
- nipt-sim remote/server conventions are readable

Exit criteria:

- top-level context docs exist
- `.agents/skills/` has project Skills
- `docs/` has analysis, remote, plugin, and handoff guidance
- generated Skill frontmatter validates
- no template placeholder text remains in generated docs

## Phase 1: Repository Initialization

Status: `completed`

Goal:

- connect `D:\pipeline\Nano-cnvseq` to the existing GitHub repository and use it as the local Git authority.

Required decisions:

- local Git initialization and remote connection workflow
- whether source PPTX/XLSX remain tracked or move to a controlled data area

## Phase 2: Analysis Design

Status: `in_progress`

Goal:

- define the first reproducible CNV workflow from FASTQ to QC, binned CN, chromosome z-score, segment calls, and report comparison.

Required artifacts:

- design under `docs/superpowers/specs/`
- implementation plan under `docs/superpowers/plans/`
- fixture policy for de-identified examples
- validation criteria for QC, sex estimation, aneuploidy, and sub-chromosomal CNV calls

Current design artifacts:

- `docs/qc/low_depth_ont_bam_qc_design.md`
- `docs/qc/minimap2_library_qc.md`
- `configs/bam_qc_metric_catalog.tsv`
- `docs/superpowers/specs/2026-06-18-bam-qc-design.md`

## Phase 3: Minimal Implementation

Status: `in_progress`

Goal:

- implement the smallest tested pipeline slice after Phase 2 is approved.

Candidate first slice:

- Snakemake BAM-QC slice for `samtools quickcheck`, `flagstat`, `stats`, `idxstats`, `mosdepth`, and QC aggregation
- emit `sample_bam_qc.tsv`, `chromosome_coverage.tsv`, `bin_uniformity_summary.tsv`, `gc_bias_summary.tsv`, `qc_decisions.tsv`, and report-ready plots

Current implemented slice:

- `workflow/Snakefile`
- `workflow/scripts/aggregate_bam_qc.py`
- `workflow/qsub/run_bam_qc.sh`
- `tests/test_aggregate_bam_qc.py`
- first remote run completed for `20260604_500bp` and `20260605_1000bp`
- output tables under `/sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc/tables`
- summary report: `reports/bam_qc_summary_20260618.md`

Additional implemented slice:

- `workflow/Snakefile.minimap2_qc`
- `workflow/scripts/aggregate_library_qc.py`
- `configs/minimap2_qc_config.yaml`
- `configs/minimap2_qc_samples.tsv`
- `configs/minimap2_qc_real_config.yaml`
- `configs/minimap2_qc_real_samples.tsv`
- `configs/minimap2_qc_real_pilot_config.yaml`
- `configs/minimap2_qc_real_pilot_samples.tsv`
- `workflow/qsub/install_nanoplot.sh`
- `workflow/qsub/dry_run_minimap2_qc.sh`
- `workflow/qsub/run_minimap2_qc.sh`
- `workflow/qsub/dry_run_minimap2_qc_real.sh`
- `workflow/qsub/run_minimap2_qc_real_pilot.sh`
- `workflow/qsub/run_minimap2_qc_real.sh`
- `workflow/qsub/run_library_qc_tests.sh`
- `tests/test_aggregate_library_qc.py`
- qsub pilot run completed for the 500bp and 1000bp exploratory FASTQ directories
- output tables under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc/tables`
- summary report: `reports/minimap2_qc_summary_20260621.md`
- qsub real-sample dry-run and full run completed for two baseline samples plus three real-sample FASTQ directories
- real-sample output tables under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/tables`
- real-sample comparison table: `real_sample_library_qc_comparison.tsv`
- real-sample summary report: `reports/real_sample_library_qc_summary_20260621.md`
- explicit multi-FASTQ barcode input support via `workflow/scripts/write_fastq_file_list.py`
- barcode-level manifests for merged `BC89`-`BC96` samples and pass/fail component diagnostics
- qsub barcode dry-run, pilot, and full run completed for two run-level baselines plus eight merged barcode samples
- barcode-level output tables under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622/tables`
- barcode-level summary report: `reports/barcode_library_qc_summary_20260622.md`
- review-only downstream CNV signal workflow in `workflow/Snakefile.cnv_review`
- barcode CNV review aggregation in `workflow/scripts/aggregate_cnv_review.py`
- qsub CNV review dry-run, pilot, and full run completed for `BC89` through `BC96`
- CNV review output tables and plots under `/sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622`
- CNV signal review report: `reports/barcode_cnv_signal_review_20260622.md`
- refreshed WisecondorX-style genome-wide CN SVG rendering with horizontal bin marks, fixed log2-ratio y-axis, dotted 1n/3n references, clipping markers, and horizontal segment overlays
- barcode QC SVG outputs under `/sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622/qc_plots`
- local synced result browser at `D:\pipeline\Nano-cnvseq_results\cnv_review_barcode_20260622\index.html`

Next implementation slice:

- visual review of refreshed CNV/QC SVGs with the user
- stricter exploratory CNV candidate filter design using cross-bin-size support and confidence tiers
- focused library-loss analysis for barcode samples, including unmapped composition, low-MAPQ review, and optional NanoPlot per-sample reports

## Deferred

- production deployment
- clinical threshold locking
- formal sensitivity/specificity claims
- direct writes to production result/reference/baseline paths
- local code debugging or local bioinformatics tests
