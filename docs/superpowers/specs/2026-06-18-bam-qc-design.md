# BAM QC Design Spec

## Objective

Design the first Nano-cnvseq BAM-QC layer for Qitan nanopore low-depth WGS CNV-seq data. The design must support 500bp and 1000bp fragment-length sample classes while keeping CNV coverage bins as independent 100kb, 500kb, and 1Mb analysis settings.

## In Scope

- BAM/CRAM integrity and index checks.
- Alignment, MAPQ, read-length, mapped-base, duplicate/complexity, chromosome coverage, fixed-bin uniformity, and GC/mappability QC.
- Output contracts for QC TSV tables, statistical figures, and a technical report.
- Snakemake rule sketch for future remote execution.

## Out Of Scope

- Running BAM QC locally.
- Implementing Snakefiles or parsing code in this step.
- Clinical CNV validation, final CNV calling, or reportable thresholds.
- Modifying source PPTX/XLSX files.

## Evidence Used

- Project docs: `AGENTS.md`, `REPO_MAP.md`, `PLANS.md`, `CURRENT_STATE.md`, `docs/analysis_workflow.md`, `docs/remote_server_rules.md`.
- Project Skill: `.agents/skills/nano-cnvseq-analysis-and-validation/SKILL.md`.
- GitHub reference: ONT/EPI2ME `wf-human-variation` QDNAseq script.
- Method references: QDNAseq, mosdepth, samtools manuals, WisecondorX.

## Required Outputs

- `docs/qc/low_depth_ont_bam_qc_design.md`
- `configs/bam_qc_metric_catalog.tsv`
- future implementation should produce:
  - `sample_bam_qc.tsv`
  - `chromosome_coverage.tsv`
  - `bin_coverage.tsv`
  - `bin_uniformity_summary.tsv`
  - `gc_bias_summary.tsv`
  - `qc_decisions.tsv`
  - `multi_sample_qc_summary.tsv`

## Acceptance Criteria

- The design clearly separates 500bp/1000bp fragment classes from 100kb/500kb/1Mb CNV bins.
- BAM integrity hard gates are defined.
- CNV-relevant coverage uniformity metrics are defined at chromosome and bin levels.
- Duplicate handling is cautious for ONT and labels start-site collision as a proxy.
- Output tables and figures have defined grains and purposes.
- Remote execution constraints point to BS mirror plus `qsub`, with test outputs under `/sg2/33.chenjiucheng/nano-cnvseq_test`.

## Open Questions

- Which reference genome build and chromosome naming convention will be canonical?
- Which blacklist, centromere, low-mappability, and GC annotation resources will be used?
- Whether duplicate marking will be performed upstream or only reported if already present.
- How many 500bp and 1000bp negative/control samples are available for empirical threshold calibration.
