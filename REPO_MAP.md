# REPO_MAP.md

## Purpose

This file maps the current Nano-cnvseq workspace, source artifacts, planned directories, remote boundaries, and active documentation surfaces.

## Repository Boundary

### Local root

- `D:\pipeline\Nano-cnvseq`

Current status:

- project policy: local Windows is the Git repository and GitHub source authority
- canonical GitHub remote: `git@github.com:boksic1986/nano-cnvseq.git`
- local Git repository is initialized and tracks `origin/main`
- contains source evidence and generated development documentation

### Source artifacts

- `齐碳测序仪CNV检测探索.pptx`
  - exploratory Qitan nanopore CNV deck
- `ncnv.xlsx`
  - CNVseq-100K sample metadata and report examples

### Generated context and docs

- `AGENTS.md`
- `README.md`
- `REPO_MAP.md`
- `PLANS.md`
- `CURRENT_STATE.md`
- `docs/`
- `.agents/skills/`
- `configs/`
- `workflow/`
- `tests/`
- `reports/`

## Remote Roots

Current remote policy:

- BS is a mirror for debugging after local Git sync, not the source of truth.
- `node005` is a login/jump node only.
- Analysis and tests must be submitted to compute nodes with `qsub`.
- Local Windows must not run code debugging or bioinformatics tests.

Confirmed remote roots:

- BS code/docs mirror root:
  - `/sg2/33.chenjiucheng/project/nano-cnvseq`
- compute-node test/output root:
  - `/sg2/33.chenjiucheng/nano-cnvseq_test`
- shared BS Python:
  - `/sg2/33.chenjiucheng/software/miniforge3/envs/nipttest/bin/python`

## Active Documentation Families

### Project control

- `AGENTS.md`: safety boundaries and global rules
- `REPO_MAP.md`: project structure and path truth
- `PLANS.md`: current plan and phase gates
- `CURRENT_STATE.md`: current operational snapshot

### Codex context

- `docs/codex/context.md`
- `docs/plugin_rules.md`
- `.agents/skills/`

### Analysis methods

- `docs/analysis_workflow.md`
- `docs/qc/low_depth_ont_bam_qc_design.md`
- `docs/qc/minimap2_library_qc.md`
- `configs/bam_qc_metric_catalog.tsv`
- `docs/project_structure.md`

### Workflow implementation

- `workflow/Snakefile`
- `workflow/Snakefile.minimap2_qc`
- `workflow/Snakefile.cnv_review`
- `workflow/scripts/aggregate_bam_qc.py`
- `workflow/scripts/aggregate_library_qc.py`
- `workflow/scripts/aggregate_cnv_review.py`
- `workflow/scripts/write_fastq_file_list.py`
- `workflow/qsub/run_bam_qc.sh`
- `workflow/qsub/rerun_bam_qc_aggregate.sh`
- `workflow/qsub/install_nanoplot.sh`
- `workflow/qsub/dry_run_minimap2_qc.sh`
- `workflow/qsub/run_minimap2_qc.sh`
- `workflow/qsub/dry_run_minimap2_qc_real.sh`
- `workflow/qsub/run_minimap2_qc_real_pilot.sh`
- `workflow/qsub/run_minimap2_qc_real.sh`
- `workflow/qsub/dry_run_minimap2_qc_barcode.sh`
- `workflow/qsub/run_minimap2_qc_barcode_pilot.sh`
- `workflow/qsub/run_minimap2_qc_barcode.sh`
- `workflow/qsub/dry_run_cnv_review_barcode.sh`
- `workflow/qsub/run_cnv_review_barcode_pilot.sh`
- `workflow/qsub/run_cnv_review_barcode.sh`
- `workflow/qsub/run_cnv_review_tests.sh`
- `workflow/qsub/run_library_qc_tests.sh`
- `tests/test_aggregate_bam_qc.py`
- `tests/test_aggregate_library_qc.py`
- `tests/test_write_fastq_file_list.py`
- `tests/test_aggregate_cnv_review.py`

### Remote rules

- `docs/remote_server_rules.md`

### Continuity

- `docs/handoff/README.md`
- `docs/handoff/session_handoff_*.md`

## Current Design Artifacts

- `docs/qc/low_depth_ont_bam_qc_design.md`
  - low-depth ONT BAM-QC technical design and output contract
- `configs/bam_qc_metric_catalog.tsv`
  - canonical metric catalog for the BAM-QC layer
- `docs/superpowers/specs/2026-06-18-bam-qc-design.md`
  - compact design spec for the BAM-QC phase
- `reports/bam_qc_summary_20260618.md`
  - first executed BAM-QC summary for the two existing exploratory BAMs
- `reports/minimap2_qc_summary_20260621.md`
  - first executed FASTQ -> minimap2 -> BAM-QC library-quality pilot for the two exploratory FASTQ directories
- `reports/real_sample_library_qc_summary_20260621.md`
  - first executed real-sample FASTQ -> minimap2 -> BAM-QC comparison against the two exploratory baselines
- `configs/minimap2_qc_barcode_samples.tsv`
  - barcode-level manifest for merged `BC89`-`BC96` samples plus run-level baselines
- `configs/minimap2_qc_barcode_components.tsv`
  - per-chip pass/fail FASTQ component manifest for barcode-level diagnostics
- `reports/barcode_library_qc_summary_20260622.md`
  - first executed barcode-level FASTQ -> minimap2 -> BAM-QC comparison for merged `BC89`-`BC96` samples
- `configs/cnv_review_barcode_samples.tsv`
  - barcode CNV review manifest for `BC89` through `BC96`
- `configs/cnv_review_expected_categories.tsv`
  - de-identified expected report categories for `BC92` through `BC96`
- `reports/barcode_cnv_signal_review_20260622.md`
  - first executed review-only CNV signal summary for merged `BC89`-`BC96` samples

## Planned Code Areas

These directories do not need to exist until broader implementation begins:

- `src/`
  - CNV pipeline code, parsing, QC, binning, segmentation, calling
- `examples/`
  - sanitized small examples and expected outputs

## Current Data Concepts

Expected future pipeline artifacts:

- raw or clean nanopore FASTQ
- alignment outputs
- per-read QC summaries
- per-bin count tables
- GC/mappability corrected bin tables
- copy-number profiles
- chromosome-level z-score tables
- segment-level CNV calls
- sex-estimation output
- sample comparison and concordance metrics
- report-review tables linked to known CNV classifications
